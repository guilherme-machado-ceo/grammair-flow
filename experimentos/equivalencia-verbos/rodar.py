"""Mede se um modelo reconhece verbos equivalentes em português.

Cada par de frases curtas recebe um escore de semelhança. O gabarito (pares.tsv) foi
fixado antes da primeira execução. Limiar escolhido por validação cruzada; "parcial"
fica fora do treino do limiar e é só descrito.
"""
import argparse, csv, gc, json, pathlib, subprocess, sys, time
import numpy as np

AQUI = pathlib.Path(__file__).parent
MODELOS = {
    "pititinga-1": ("altomar-br/pititinga-1", "", ""),
    "me5-small": ("intfloat/multilingual-e5-small", "query: ", ""),
    "me5-base": ("intfloat/multilingual-e5-base", "query: ", ""),
    "me5-large": ("intfloat/multilingual-e5-large", "query: ", ""),
    "bge-m3": ("BAAI/bge-m3", "", ""),
    "minilm-l12-multi": ("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "", ""),
    "mpnet-multi": ("sentence-transformers/paraphrase-multilingual-mpnet-base-v2", "", ""),
    "bertimbau-juridico-sts": ("stjiris/bert-large-portuguese-cased-legal-mlm-sts-v1.0", "", ""),
    "qwen3-emb-0.6b": ("Qwen/Qwen3-Embedding-0.6B", "", ""),
    "qwen3-emb-4b": ("Qwen/Qwen3-Embedding-4B", "", ""),
    "qwen3-emb-8b": ("Qwen/Qwen3-Embedding-8B", "", ""),
}
INSTRUCAO = ("Instruct: Recupere a expressão em português que descreve a mesma ação, "
             "sem confundir com ações opostas ou apenas relacionadas\nQuery: ")
for t in ("0.6b", "4b", "8b"):
    m = MODELOS[f"qwen3-emb-{t}"]
    MODELOS[f"qwen3-emb-{t}-instr"] = (m[0], INSTRUCAO, "")

PARES = list(csv.DictReader(open(AQUI / "pares.tsv", encoding="utf-8"), delimiter="\t"))
ROT = np.array([p["rotulo"] for p in PARES])


def auc(pos, neg):
    d = np.subtract.outer(pos, neg)
    return float((d > 0).mean() + 0.5 * (d == 0).mean())


def limiar(s, y):
    c = np.unique(s); c = np.concatenate([[c[0] - 1], (c[1:] + c[:-1]) / 2, [c[-1] + 1]])
    ba = [((s >= t)[y].mean() + (s < t)[~y].mean()) / 2 for t in c]
    return float(c[int(np.argmax(ba))])


def medir(s):
    m = ROT != "parcial"; x, y = s[m], ROT[m] == "igual"
    # grupos pela primeira expressão: pares aparentados não se separam entre treino e teste
    g = np.array([p["a"] for p in PARES])[m]; prev = np.zeros(len(x), bool)
    for k in np.unique(g):
        te = g == k; prev[te] = x[te] >= limiar(x[~te], y[~te])
    rng = np.random.default_rng(0); ip, ineg = np.where(y)[0], np.where(~y)[0]
    bs = [auc(x[rng.choice(ip, len(ip))], x[rng.choice(ineg, len(ineg))]) for _ in range(2000)]
    tp, fp = int((prev & y).sum()), int((prev & ~y).sum())
    # limiar que não aceita nenhum distinto: quantos iguais sobram?
    return {"auc": round(auc(x[y], x[~y]), 3), "ic95": [round(float(q), 3) for q in np.percentile(bs, [2.5, 97.5])],
            "acerto_iguais": round(tp / y.sum(), 3), "falso_igual": round(fp / (~y).sum(), 3),
            "precisao": round(tp / max(tp + fp, 1), 3), "iguais_sem_nenhum_falso": round(float((x[y] > x[~y].max()).mean()), 3),
            "limiar": round(limiar(x, y), 4), "media_parcial": round(float(s[ROT == "parcial"].mean()), 4)}


def denso(nome):
    import torch
    from sentence_transformers import SentenceTransformer
    hf, pre, _ = MODELOS[nome]
    gpu = torch.cuda.is_available()
    m = SentenceTransformer(hf, device="cuda" if gpu else "cpu",
                            model_kwargs={"torch_dtype": torch.float16} if gpu and "Qwen3" in hf else {})
    def enc(k):
        t = time.time(); v = m.encode([pre + p[k] for p in PARES], normalize_embeddings=True, batch_size=32)
        return np.asarray(v, dtype=np.float32), time.time() - t
    enc("a"); (va, t1), (vb, t2) = enc("a"), enc("b")
    n = sum(p.numel() for p in m.parameters()) + sum(b.numel() for b in m.buffers() if b.is_floating_point())
    rev = None
    try:
        from huggingface_hub import model_info
        rev = model_info(hf).sha
    except Exception: pass
    del m; gc.collect(); torch.cuda.empty_cache() if gpu else None
    return (va * vb).sum(1), {"milhoes_param": round(n / 1e6, 1), "ms_por_frase": round((t1 + t2) / (2 * len(PARES)) * 1000, 3), "rev": rev}


def ambore():
    sys.path.insert(0, str(pathlib.Path.home() / "atlantico/python"))
    from atlantico import AtlanticoModel
    with AtlanticoModel(str(pathlib.Path.home() / "ambore-1")) as m:
        def esc(a, b):
            q = dict(zip(*[list(x) for x in m.embed_sparse(a, route="query")]))
            d = dict(zip(*[list(x) for x in m.embed_sparse(b, route="document")]))
            num = sum(v * d.get(k, 0) for k, v in q.items())
            return num / max(sum(v * v for v in q.values()) ** .5 * sum(v * v for v in d.values()) ** .5, 1e-9)
        t = time.time(); s = np.array([(esc(p["a"], p["b"]) + esc(p["b"], p["a"])) / 2 for p in PARES])
    return s, {"ms_por_frase": round((time.time() - t) / (4 * len(PARES)) * 1000, 3)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("modelos", nargs="*"); ap.add_argument("--saida", default="resultados.json")
    a = ap.parse_args(); alvo = a.modelos or ["igualdade-do-verbo", "ambore-1", *MODELOS]
    res = json.load(open(a.saida)) if pathlib.Path(a.saida).exists() else {}
    for nome in alvo:
        try:
            if nome == "igualdade-do-verbo":
                s, x = np.array([float(p["a"].split()[0] == p["b"].split()[0]) for p in PARES]), {}
            else:
                s, x = ambore() if nome == "ambore-1" else denso(nome)
            res[nome] = {**medir(np.asarray(s, float)), **x, "escores": [round(float(v), 4) for v in s]}
            print("OK", nome, json.dumps({k: v for k, v in res[nome].items() if k != "escores"}), flush=True)
        except Exception as e:
            print("ERRO", nome, type(e).__name__, str(e)[:300], flush=True)
        json.dump(res, open(a.saida, "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
