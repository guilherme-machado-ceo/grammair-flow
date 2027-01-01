"""Extrai do Porttinari-base os objetos reais de cada verbo. Uso: python extrair_objetos.py PASTA_DO_CORPUS"""
import collections, json, pathlib, re, sys
V = collections.defaultdict(collections.Counter)
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.conllu")):
    for bl in f.read_text(encoding="utf-8").split("\n\n"):
        t = {c[0]: c for c in (l.split("\t") for l in bl.splitlines() if l and l[0] != "#") if c[0].isdigit()}
        for c in t.values():
            if c[7] == "obj" and c[3] == "NOUN" and t.get(c[6], [0] * 4)[3] == "VERB" and re.fullmatch(r"[a-zà-ú-]+", c[1]):
                if any(d[6] == c[0] and d[7] == "case" for d in t.values()):
                    continue
                art = next((d[1].lower() for d in t.values() if d[6] == c[0] and d[7] == "det" and d[1].lower() in ("o", "a", "os", "as")), "")
                g, n = ("Fem" in c[5]), ("Plur" in c[5])
                art = art or ("as" if g and n else "a" if g else "os" if n else "o")
                V[t[c[6]][2].lower()][f"{art} {c[1].lower()}"] += 1
d = {k: [o for o, _ in sorted(v.items(), key=lambda x: (-x[1], x[0]))] for k, v in sorted(V.items())}
pathlib.Path("objetos.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
print(len(d), "verbos com objeto")
