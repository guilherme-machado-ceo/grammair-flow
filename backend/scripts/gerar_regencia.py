"""Gera dados/regencia.json a partir do corpus Porttinari-base.

Uso:
    git clone --depth 1 https://github.com/UniversalDependencies/UD_Portuguese-Porttinari
    python scripts/gerar_regencia.py CAMINHO/UD_Portuguese-Porttinari

Para cada verbo, conta em quantas ocorrências há objeto e quais preposições
introduzem complementos ligados diretamente a ele. A saída depende só do corpus.
"""
import collections
import json
import pathlib
import subprocess
import sys

SAIDA = pathlib.Path(__file__).resolve().parents[1] / "dados" / "regencia.json"
OBJETO = {"obj", "ccomp", "ccomp:speech", "xcomp", "nsubj:pass", "csubj:pass"}


def sentencas(pasta):
    for arq in sorted(pasta.glob("*.conllu")):
        for bloco in arq.read_text(encoding="utf-8").split("\n\n"):
            linhas = [l.split("\t") for l in bloco.splitlines() if l and not l.startswith("#")]
            tokens = [c for c in linhas if c[0].isdigit()]
            if tokens:
                yield tokens


def contar(pasta):
    verbos = collections.defaultdict(lambda: [0, 0, collections.Counter()])
    for tokens in sentencas(pasta):
        filhos = collections.defaultdict(list)
        for c in tokens:
            filhos[c[6]].append(c)
        for c in tokens:
            if c[3] != "VERB":
                continue
            v = verbos[c[2].lower()]
            v[0] += 1
            v[1] += any(d[7] in OBJETO for d in filhos[c[0]])
            preps = set()
            for d in filhos[c[0]]:
                if d[7] in ("obl", "iobj", "obj"):
                    caso = next((x[2].lower() for x in filhos[d[0]] if x[7] == "case"), None)
                    if caso:
                        preps.add(caso)
            v[2].update(preps)
    return verbos


def main():
    pasta = pathlib.Path(sys.argv[1])
    verbos = contar(pasta)
    commit = subprocess.run(["git", "-C", str(pasta), "rev-parse", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    dados = {
        "fonte": {
            "nome": "UD Portuguese-Porttinari (Porttinari-base)",
            "autores": "Duran, Lopes, Nunes e Pardo (Universidade de São Paulo)",
            "licenca": "CC BY 4.0",
            "url": "https://github.com/UniversalDependencies/UD_Portuguese-Porttinari",
            "commit": commit,
            "alteracoes": "contagem de objeto e de preposições por verbo",
        },
        "verbos": {k: {"n": n, "obj": o, "prep": dict(sorted(p.items(), key=lambda x: (-x[1], x[0])))}
                   for k, (n, o, p) in sorted(verbos.items())},
    }
    SAIDA.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(verbos), "verbos,", sum(v[0] for v in verbos.values()), "ocorrências")


if __name__ == "__main__":
    main()
