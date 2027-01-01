"""Rodada em GPU: modelos grandes, sistema em dois estágios e candidatos em contexto.

Nada aqui entra no produto. A tabela é lista de candidatos para triagem humana.
Uso: python rodar_gpu.py [--ensaio]   (ensaio: escores sorteados, sem modelos)
"""
import argparse, collections, csv, gc, gzip, hashlib, json, pathlib, random, time
import numpy as np

AQUI = pathlib.Path(__file__).parent
SAIDA = pathlib.Path.home() / "resultados-verbos"
NLI = ("MoritzLaurer/mDeBERTa-v3-base-mnli-xnli", "8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c")
EMB = {"emb-4b": ("Qwen/Qwen3-Embedding-4B", "5cf2132abc99cad020ac570b19d031efec650f2b"),
       "emb-8b": ("Qwen/Qwen3-Embedding-8B", "1d8ad4ca9b3dd8059ad90a75d4983776a23d44af")}
LEITORES = {"leitor-4b": ("Qwen/Qwen3-Reranker-4B", "22e683669bc0f0bd69640a1354a6d0aebcfeede5"),
            "leitor-8b": ("Qwen/Qwen3-Reranker-8B", "77d193c791ed757ca307ee72715aa132723da912")}
INSTRUCAO = ("Instruct: Recupere a expressão em português que descreve a mesma ação, "
             "sem confundir com ações opostas ou apenas relacionadas\nQuery: ")
PERGUNTA = ("Responda se as duas expressões descrevem a mesma ação em português, de modo que uma possa substituir "
            "a outra em um contrato. Ações opostas, apenas relacionadas ou com efeito jurídico diferente não contam.")
ENSAIO = False


def ler(f):
    return [tuple(r.values()) for r in csv.DictReader(open(AQUI / f, encoding="utf-8"), delimiter="\t")]


CONJUNTOS = {"v1": ler("grupos-v1.tsv"), "v2": ler("pares-v2.tsv"), "cego": ler("pares-cegos.tsv")}


def sorteado(pares):
    return np.array([int(hashlib.sha256(f"{a}|{b}".encode()).hexdigest()[:8], 16) / 2**32 for a, b in pares])


class Nli:
    """Implicação nos dois sentidos, menos contradição. De -1 a 1."""
    def __init__(self):
        if ENSAIO: return
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        self.t, (hf, rev) = torch, NLI
        self.tk = AutoTokenizer.from_pretrained(hf, revision=rev)
        self.m = AutoModelForSequenceClassification.from_pretrained(hf, revision=rev).cuda().eval()
        r = {v.lower(): k for k, v in self.m.config.id2label.items()}
        self.e, self.c = r["entailment"], r["contradiction"]

    def _p(self, ps):
        x = self.tk([f"A ação é {a}." for a, _ in ps], [f"A ação é {b}." for _, b in ps], return_tensors="pt", padding=True).to("cuda")
        with self.t.no_grad(), self.t.autocast("cuda", dtype=self.t.bfloat16):
            return self.m(**x).logits.float().softmax(-1)

    def __call__(self, pares, lote=1024):
        if ENSAIO: return sorteado(pares) * 2 - 1
        out = []
        for i in range(0, len(pares), lote):
            p = pares[i:i + lote]; u, v = self._p(p), self._p([(b, a) for a, b in p])
            out.append((self.t.minimum(u[:, self.e], v[:, self.e]) - self.t.maximum(u[:, self.c], v[:, self.c])).cpu())
        return self.t.cat(out).numpy()


class Leitor:
    """Logit de "yes" menos logit de "no", média das duas ordens."""
    INI = ('<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct '
           'provided. Note that the answer can only be "yes" or "no".<|im_end|>\n<|im_start|>user\n')
    FIM = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"

    def __init__(self, nome):
        self.nome = nome
        if ENSAIO: return
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.t, (hf, rev) = torch, LEITORES[nome]
        self.tk = AutoTokenizer.from_pretrained(hf, revision=rev, padding_side="left")
        self.m = AutoModelForCausalLM.from_pretrained(hf, revision=rev, dtype=torch.bfloat16).cuda().eval()
        self.s, self.n = self.tk.convert_tokens_to_ids("yes"), self.tk.convert_tokens_to_ids("no")

    def _p(self, ps):
        x = self.tk([f"{self.INI}<Instruct>: {PERGUNTA}\n<Query>: {a}\n<Document>: {b}{self.FIM}" for a, b in ps],
                    return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
        with self.t.no_grad():
            l = self.m(**x, logits_to_keep=1).logits[:, -1].float()
        return (l[:, self.s] - l[:, self.n]).cpu().numpy()

    def __call__(self, pares, lote=64):
        if ENSAIO: return sorteado([(a + self.nome, b) for a, b in pares]) * 8 - 4
        return np.concatenate([(self._p(pares[i:i + lote]) + self._p([(b, a) for a, b in pares[i:i + lote]])) / 2
                               for i in range(0, len(pares), lote)])


def denso(nome, pares):
    if ENSAIO: return sorteado(pares)
    import torch
    from sentence_transformers import SentenceTransformer
    hf, rev = EMB[nome]
    m = SentenceTransformer(hf, revision=rev, device="cuda", model_kwargs={"dtype": torch.bfloat16})
    va, vb = (np.asarray(m.encode([INSTRUCAO + p[k] for p in pares], normalize_embeddings=True, batch_size=32), dtype=np.float32) for k in (0, 1))
    return (va * vb).sum(1)


def livrar():
    gc.collect()
    if not ENSAIO:
        import torch; torch.cuda.empty_cache()


def auc(p, n):
    d = np.subtract.outer(p, n); return float((d > 0).mean() + 0.5 * (d == 0).mean())


def limiar(s, y):
    c = np.unique(s); c = np.concatenate([[c[0] - 1], (c[1:] + c[:-1]) / 2, [c[-1] + 1]])
    return float(c[int(np.argmax([(s >= t)[y].mean() + (s < t)[~y].mean() for t in c]))])


def taxas(ok, conj):
    """ok: decisão "igual" por par. Acerto nos iguais e falso igual por grupo."""
    g = np.array([p[3] for p in conj]); r = {}
    for k in ("igual", "parcial", "outros-distintos", "juridico-tecnico", "polissemia"):
        if (g == k).any(): r[k] = f"{int(ok[g == k].sum())}/{int((g == k).sum())}"
    y = g == "igual"; d = ~y & (g != "parcial"); tp, fp = ok[y].sum(), ok[d].sum()
    r["precisao"] = round(float(tp / max(tp + fp, 1)), 3); r["recuperacao"] = round(float(tp / y.sum()), 3)
    return r


def avaliar(esc):
    """Limiares escolhidos só na v1. A amostra cega não participa de nenhuma escolha."""
    rot = {c: np.array([p[2] for p in v]) for c, v in CONJUNTOS.items()}; rel, cortes = {}, {}
    for m, e in esc.items():
        k = rot["v1"] != "parcial"; cortes[m] = limiar(e["v1"][k], (rot["v1"] == "igual")[k])
        rel[m] = {"limiar_da_v1": round(cortes[m], 4)}
        for c, s in e.items():
            g = np.array([p[3] for p in CONJUNTOS[c]]); ig = s[g == "igual"]
            rel[m][c] = {"auc": {"geral": round(auc(ig, s[rot[c] == "distinto"]), 3),
                                 **{h: round(auc(ig, s[g == h]), 3) for h in ("juridico-tecnico", "polissemia") if (g == h).any()}},
                         "no_limiar": taxas(s >= cortes[m], CONJUNTOS[c])}
    for L in LEITORES:  # sistema completo: o que o primeiro estágio elimina conta como erro
        rel[f"nli+{L}"] = {c: {**taxas((esc["nli"][c] >= cortes["nli"]) & (esc[L][c] >= cortes[L]), CONJUNTOS[c]),
                              "iguais_perdidos_no_1o_estagio": int((esc["nli"][c] < cortes["nli"])[rot[c] == "igual"].sum())} for c in CONJUNTOS}
    return rel, cortes


def universo():
    """Verbo, outro verbo e um objeto real do primeiro, como está no corpus."""
    obj = json.loads((AQUI / "objetos.json").read_text(encoding="utf-8"))
    freq = json.loads((AQUI.parents[1] / "backend/dados/regencia.json").read_text(encoding="utf-8"))["verbos"]
    vs = [v for v in obj if freq.get(v, {}).get("n", 0) >= 5 and v.isalpha()]; vistos = set()
    for a in vs:
        for o in obj[a][:3]:
            for b in vs:
                if a != b: vistos.add((*sorted((a, b)), o))
    return vs, sorted(vistos)


def gravar(nome, linhas, cab):
    with gzip.open(SAIDA / nome, "wt", encoding="utf-8") as f:
        f.write("\t".join(cab) + "\n"); f.writelines("\t".join(map(str, l)) + "\n" for l in linhas)


def main():
    SAIDA.mkdir(exist_ok=True); t0 = time.time(); tempos = {}
    def marca(n): tempos[n] = round(time.time() - t0); print("TEMPO", n, tempos[n], "s", flush=True)
    pares = {c: [(p[0], p[1]) for p in v] for c, v in CONJUNTOS.items()}; esc = {}
    nli = Nli(); esc["nli"] = {c: nli(p) for c, p in pares.items()}
    vs, uni = universo()
    if ENSAIO: uni = random.Random(1).sample(uni, 5000)
    print("UNIVERSO", len(vs), "verbos,", len(uni), "combinacoes em contexto", flush=True)
    s1 = nli([(f"{a} {o}", f"{b} {o}") for a, b, o in uni]); del nli; livrar(); marca("nli")
    gravar("estagio1-completo.tsv.gz", ((a, b, o, f"{s:.4f}") for (a, b, o), s in zip(uni, s1) if s > 0), ["a", "b", "objeto", "nli"])
    for m in EMB:
        x = denso(m, sum(pares.values(), [])); livrar(); i = 0; esc[m] = {}
        for c, p in pares.items(): esc[m][c] = x[i:i + len(p)]; i += len(p)
        marca(m)
    ordem = np.argsort(-s1); cand = [int(i) for i in ordem if s1[i] > 0.9][:30000]
    fora = random.Random(2).sample([int(i) for i in ordem if s1[i] <= 0.9], min(2000, int((s1 <= 0.9).sum())))
    alvo = cand + fora; txt = [(f"{uni[i][0]} {uni[i][2]}", f"{uni[i][1]} {uni[i][2]}") for i in alvo]; notas = {}
    print("CANDIDATOS", len(cand), "de", int((s1 > 0.9).sum()), "; amostra dos eliminados", len(fora), flush=True)
    for L in LEITORES:
        r = Leitor(L); esc[L] = {c: r(p) for c, p in pares.items()}
        rel, _ = avaliar({**{k: v for k, v in esc.items()}, **{q: esc[L] for q in LEITORES if q not in esc}})
        salvar(esc, {k: v for k, v in rel.items() if k in esc or k == f"nli+{L}"}, tempos)  # parcial, se a máquina cair
        notas[L] = r(txt); del r; livrar(); marca(L)
        gravar(f"candidatos-{L}.tsv.gz", ((*uni[i], f"{s1[i]:.4f}", f"{n:.2f}", "candidato" if k < len(cand) else "eliminado") for k, (i, n) in enumerate(zip(alvo, notas[L]))), ["a", "b", "objeto", "nli", L, "origem"])
    rel, cortes = avaliar(esc); n = len(cand)
    rel["tabela"] = {"verbos": len(vs), "combinacoes": len(uni), "candidatos": n,
                     "aceitos": {L: int((notas[L][:n] >= cortes[L]).sum()) for L in LEITORES},
                     "aceitos_pelos_dois": int(np.logical_and(*(notas[L][:n] >= cortes[L] for L in LEITORES)).sum()),
                     "eliminados_que_o_leitor_aceitaria": {L: f"{int((notas[L][n:] >= cortes[L]).sum())}/{len(fora)}" for L in LEITORES}}
    por = collections.defaultdict(list)
    for k, i in enumerate(cand):
        if all(notas[L][k] >= cortes[L] for L in LEITORES): por[uni[i][:2]].append((uni[i][2], min(notas[L][k] for L in LEITORES)))
    gravar("triagem.tsv.gz", ((a, b, len(o), "; ".join(x for x, _ in o), f"{max(x for _, x in o):.2f}") for (a, b), o in sorted(por.items(), key=lambda z: (-len(z[1]), -max(x for _, x in z[1])))), ["a", "b", "contextos", "objetos", "maior_nota"])
    rel["tabela"]["pares_de_verbos_para_triagem"] = len(por)
    salvar(esc, rel, tempos); print("RELATORIO", json.dumps(rel, ensure_ascii=False), flush=True)
    print("AMOSTRA", "; ".join(f"{a}={b}({len(o)})" for (a, b), o in sorted(por.items(), key=lambda z: -len(z[1]))[:60])); print("FIM", flush=True)


def salvar(esc, rel, tempos):
    (SAIDA / "relatorio.json").write_text(json.dumps({"relatorio": rel, "segundos": tempos, "revisoes": {"nli": NLI, **EMB, **LEITORES}}, ensure_ascii=False, indent=1), encoding="utf-8")
    (SAIDA / "escores.json").write_text(json.dumps({m: {c: [round(float(x), 4) for x in s] for c, s in e.items()} for m, e in esc.items()}), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--ensaio", action="store_true"); ENSAIO = ap.parse_args().ensaio
    main()
