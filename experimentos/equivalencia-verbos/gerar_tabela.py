"""Propõe pares de verbos equivalentes para o GrammAIr Flow.

Etapa 1: o modelo de implicação lê todos os pares dos verbos frequentes, nas duas ordens.
Etapa 2: um leitor maior confere só os candidatos. A saída é proposta, para revisão humana.
"""
import base64, gzip, itertools, json, pathlib, sys, time
import torch
from transformers import AutoModelForCausalLM, AutoModelForSequenceClassification, AutoTokenizer
from rodar import PERGUNTA

DADOS = pathlib.Path(__file__).resolve().parents[2] / "backend" / "dados"
v = json.loads((DADOS / "regencia.json").read_text(encoding="utf-8"))["verbos"]
s = json.loads((DADOS / "sentidos.json").read_text(encoding="utf-8"))["verbos"]
VERBOS = sorted({k for k, x in v.items() if x["n"] >= 3 and k.isalpha()} | set(s))
LEITOR = sys.argv[1] if len(sys.argv) > 1 else "4B"

def etapa1():
    hf = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"; tk = AutoTokenizer.from_pretrained(hf)
    m = AutoModelForSequenceClassification.from_pretrained(hf).cuda().eval()
    r = {n.lower(): k for k, n in m.config.id2label.items()}; pares = list(itertools.combinations(VERBOS, 2))
    def lote(ps):
        x = tk([f"A ação é {a}." for a, _ in ps], [f"A ação é {b}." for _, b in ps], return_tensors="pt", padding=True).to("cuda")
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
            return m(**x).logits.float().softmax(-1)
    fica, t = [], time.time()
    for i in range(0, len(pares), 1024):
        ps = pares[i:i + 1024]; u, w = lote(ps), lote([(b, a) for a, b in ps])
        e = torch.minimum(u[:, r["entailment"]], w[:, r["entailment"]]) - torch.maximum(u[:, r["contradiction"]], w[:, r["contradiction"]])
        fica += [(*ps[k], round(float(e[k]), 4)) for k in (e > 0.9).nonzero().flatten().tolist()]
    print("ETAPA1", len(VERBOS), "verbos", len(pares), "pares", len(fica), "candidatos", round(time.time() - t), "s", flush=True)
    del m; torch.cuda.empty_cache(); return fica

def etapa2(cands):
    hf = f"Qwen/Qwen3-Reranker-{LEITOR}"; tk = AutoTokenizer.from_pretrained(hf, padding_side="left")
    m = AutoModelForCausalLM.from_pretrained(hf, torch_dtype=torch.float16).cuda().eval()
    sim, nao = tk.convert_tokens_to_ids("yes"), tk.convert_tokens_to_ids("no")
    ini = ('<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct '
           'provided. Note that the answer can only be "yes" or "no".<|im_end|>\n<|im_start|>user\n')
    fim = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    def lote(ps):
        x = tk([f"{ini}<Instruct>: {PERGUNTA}\n<Query>: {a}\n<Document>: {b}{fim}" for a, b in ps], return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
        with torch.no_grad():
            l = m(**x).logits[:, -1].float()
        return (l[:, sim] - l[:, nao]).tolist()
    out = []
    for i in range(0, len(cands), 64):
        c = cands[i:i + 64]; p = lote([(a, b) for a, b, _ in c]); q = lote([(b, a) for a, b, _ in c])
        out += [(a, b, n, round((x + y) / 2, 2)) for (a, b, n), x, y in zip(c, p, q)]
    return sorted(out, key=lambda z: -z[3])

r = etapa2(sorted(etapa1(), key=lambda z: -z[2])[:20000])
txt = "".join(f"{a}\t{b}\t{n}\t{q}\n" for a, b, n, q in r)
pathlib.Path("tabela.tsv").write_text(txt, encoding="utf-8")
print("TABELA", len(r), "pares; positivos do leitor:", sum(x[3] > 0 for x in r)); print("AMOSTRA", "; ".join(f"{a}={b}" for a, b, _, _ in r[:40]))
topo = "".join(txt.splitlines(True)[:4000]).encode()
pathlib.Path("tabela.b64").write_text(base64.b64encode(gzip.compress(topo, 9)).decode())
print("FIM DA TABELA", flush=True)
