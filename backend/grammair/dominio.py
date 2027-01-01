"""Converte os verbos de um texto em domínio relacional do HexaSign.

Entidades são os participantes. Cada caso vira uma relação de um termo, e cada
par agente e outro participante, uma relação de dois termos. O motor do HexaSign
compara relações, não palavras.
"""
from __future__ import annotations

LIMITE = 60


def dominio(doc, verbos, identificador):
    entidades, predicados, relacoes, vistas = {}, {}, [], set()

    def relacao(predicado, *nomes):
        chave = (predicado, *nomes)
        if chave in vistas or len(set(nomes)) != len(nomes):
            return
        if any(n not in entidades for n in nomes) and len(entidades) + len(nomes) > LIMITE:
            return
        vistas.add(chave)
        for n in nomes:
            entidades.setdefault(n, {"id": n, "atributos": {}, "capacidades": []})
        predicados[predicado] = {"nome": predicado, "aridade": len(nomes), "classe": "comum", "simetrico": False}
        relacoes.append({"id": f"r{len(relacoes) + 1}", "predicado": predicado,
                         "args": [{"tipo": "entidade", "id": n} for n in nomes]})

    for v in verbos:
        partes = [p for p in v["participantes"] if not p["pronome"] and p["chave"]]
        for p in partes:
            relacao(f"{v['lema']}-{p['caso'].lower()}", p["chave"])
        for a in (p for p in partes if p["caso"] == "NOM"):
            for b in (p for p in partes if p["caso"] != "NOM"):
                relacao(f"{v['lema']}-nom-{b['caso'].lower()}", a["chave"], b["chave"])
    return {"id": identificador, "esquemaAtributos": {}, "entidades": list(entidades.values()),
            "predicados": list(predicados.values()), "relacoes": relacoes}
