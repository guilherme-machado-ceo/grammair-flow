"""Corrige a prova cega: compara o motor com o gabarito de tests/prova_cega.json.

Uso, na pasta backend:  python scripts/prova_cega.py [--erros] [--json]
O gabarito não muda para combinar com o motor. Erro de gabarito vai para o relatório.
"""
from __future__ import annotations

import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from grammair import clareza, modelo, verbos  # noqa: E402

GABARITO = RAIZ / "tests" / "prova_cega.json"
GRUPOS = ["privacidade", "juridico", "campos", "sintaxe", "regencia", "armadilha"]
PARTES = ["verbo", "participantes", "acepcao", "regencia"]


def _nucleo(doc, p):
    return doc[p["nucleo"]].text.lower() if p["nucleo"] is not None else p["texto"].lower()


def corrigir(item, nlp):
    """Devolve o que o motor respondeu e, parte por parte, se bateu com o gabarito."""
    doc = nlp(item["texto"])
    vs = verbos.analisar_verbos(doc, item["clave"])
    avisos = [a for a in clareza.achados(doc, vs) if a["tipo"] == "regencia"]
    v = next((x for x in vs if x["lema"] == item["verbo"]), None)
    obtido = {"verbos": [x["lema"] for x in vs], "participantes": None, "acepcao": None,
              "regencia": [a["trecho"] for a in avisos]}
    certo = dict.fromkeys(PARTES, False)
    certo["regencia"] = bool(avisos) == bool(item["regencia"])
    if v is None:
        return obtido, certo
    certo["verbo"] = True
    partes = sorted((p["caso"], _nucleo(doc, p)) for p in v["participantes"])
    obtido["participantes"] = [f"{c}:{n}" for c, n in partes]
    certo["participantes"] = partes == sorted((p["caso"], p["nucleo"]) for p in item["participantes"])
    s = v["sentidos"]
    if s["base"] is None:
        obtido["acepcao"], certo["acepcao"] = None, item["acepcao"] is None
    elif s["escolhido"] is None:
        possiveis = sorted(a["id"] for a in s["possiveis"])
        obtido["acepcao"] = "ambiguo: " + ", ".join(possiveis)
        certo["acepcao"] = item["acepcao"] == "ambiguo" and possiveis == sorted(item.get("possiveis", possiveis))
    else:
        obtido["acepcao"] = f'{s["escolhido"]["id"]} ({s["base"]})'
        certo["acepcao"] = item["acepcao"] == s["escolhido"]["id"]
    return obtido, certo


def rodar(nlp=None):
    nlp = nlp or modelo.Leitor()
    itens = json.loads(GABARITO.read_text(encoding="utf-8"))["itens"]
    return [(i, *corrigir(i, nlp)) for i in itens]


def placar(resultados):
    """Acertos por grupo: o item inteiro e cada parte."""
    tabela = {g: {"itens": 0, "acertos": 0, **dict.fromkeys(PARTES, 0)} for g in GRUPOS}
    for item, _, certo in resultados:
        linha = tabela[item["grupo"]]
        linha["itens"] += 1
        linha["acertos"] += all(certo.values())
        for parte in PARTES:
            linha[parte] += certo[parte]
    return tabela


def main():
    resultados = rodar()
    tabela = placar(resultados)
    if "--json" in sys.argv:
        print(json.dumps(tabela, ensure_ascii=False))
        return
    print(f'{"grupo":<12} {"itens":>5} {"acertos":>7} ' + " ".join(f"{p:>13}" for p in PARTES))
    total = dict.fromkeys(["itens", "acertos", *PARTES], 0)
    for g, linha in tabela.items():
        print(f'{g:<12} {linha["itens"]:>5} {linha["acertos"]:>7} ' + " ".join(f"{linha[p]:>13}" for p in PARTES))
        for k in total:
            total[k] += linha[k]
    print(f'{"total":<12} {total["itens"]:>5} {total["acertos"]:>7} ' + " ".join(f"{total[p]:>13}" for p in PARTES))
    if "--erros" in sys.argv:
        for item, obtido, certo in resultados:
            faltas = [p for p in PARTES if not certo[p]]
            if faltas:
                print(f'\n{item["id"]} [{", ".join(faltas)}] {item["texto"]}  (clave {item["clave"]})')
                esperado = [f'{p["caso"]}:{p["nucleo"]}' for p in item["participantes"]]
                print(f'  esperado: {item["verbo"]} {sorted(esperado)} acepção={item["acepcao"]} regência={item["regencia"]}')
                print(f'  obtido:   verbos={obtido["verbos"]} {obtido["participantes"]} acepção={obtido["acepcao"]} '
                      f'regência={obtido["regencia"]}')


if __name__ == "__main__":
    main()
