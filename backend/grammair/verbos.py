"""O verbo no centro: quem participa, em que caso, com que sentido.

Cada verbo do texto vira uma relação com participantes marcados pelos casos da
GuruDev (NOM, ACU, DAT, GEN, INS, LOC, ABL). O dicionário é geral. A clave, isto
é, o campo do saber escolhido, ordena os sentidos que os participantes permitem.
"""
from __future__ import annotations

import json
import pathlib
import re

from .gurudev import Coordenada, canonico

DADOS = pathlib.Path(__file__).resolve().parents[1] / "dados"
REGENCIA = json.loads((DADOS / "regencia.json").read_text(encoding="utf-8"))
SENTIDOS = json.loads((DADOS / "sentidos.json").read_text(encoding="utf-8"))
CLAVES = SENTIDOS["claves"]

MODAIS = {"dever", "poder", "querer", "costumar", "precisar", "ir", "vir", "ter", "haver", "conseguir"}
ORIGEM = {"sair", "vir", "partir", "retirar", "remover", "extrair", "excluir", "afastar", "provir",
          "decorrer", "proceder", "eliminar", "obter", "receber"}
CASO_DA_PREPOSICAO = {"a": "DAT", "para": "DAT", "de": "GEN", "com": "INS", "por": "INS",
                      "mediante": "INS", "através": "INS", "em": "LOC", "sobre": "LOC", "entre": "LOC",
                      "sob": "LOC", "desde": "ABL", "perante": "LOC"}
CIRCUNSTANCIA = {"ano", "mês", "dia", "semana", "hora", "minuto", "século", "época", "período", "momento",
         "prazo", "vez", "fim", "caso"}
RELATIVOS = {"que", "qual", "quem", "onde", "cujo"}
FORA_DO_SINTAGMA = {"acl", "acl:relcl", "advcl", "conj", "parataxis", "appos", "punct", "cc", "ccomp",
                    "xcomp", "csubj", "nsubj", "obj", "obl", "cop", "mark"}


def preposicao(token):
    """Preposição que introduz o sintagma. O modelo escreve "a o" para "ao"."""
    for f in token.children:
        if f.dep_ == "case":
            return f.lemma_.lower().split()[0]
    return None


def sintagma(token):
    """Trecho contínuo em torno do núcleo, sem orações e sem coordenações."""
    dentro, fila = {token.i}, [token]
    while fila:
        for f in fila.pop().children:
            if f.dep_ not in FORA_DO_SINTAGMA:
                dentro.add(f.i)
                fila.append(f)
    ini = fim = token.i
    while ini - 1 in dentro:
        ini -= 1
    while fim + 1 in dentro:
        fim += 1
    return ini, fim + 1


def _partes_do_nome(token):
    extras = [f for f in token.children if f.dep_ in ("amod", "flat:name", "flat") and f.i > token.i]
    return sorted([token] + extras, key=lambda p: p.i)


def _identificador(palavras):
    return re.sub(r"[^\w]+", "_", "_".join(palavras).lower()).strip("_")


def nome(token):
    """Identificador como está no texto: "dados_pessoais"."""
    return _identificador(p.text for p in _partes_do_nome(token))


def chave(token):
    """Identificador pelos lemas, igual no singular e no plural: "dado_pessoal"."""
    return _identificador(p.text if p.pos_ == "PROPN" else p.lemma_ for p in _partes_do_nome(token))


TERMINACOES = {
    "ar": set("o a amos am ei ou aram ava avam ará arão aria ariam e em asse assem ando ado ada ados adas".split()),
    "er": set("o e emos em i eu eram ia iam erá erão eria eriam a am esse essem endo ido ida idos idas".split()),
    "ir": set("o e imos em i iu iram ia iam irá irão iria iriam a am isse issem indo ido ida idos idas".split()),
}
CONHECIDOS = set(REGENCIA["verbos"]) | set(SENTIDOS["verbos"]) | set(SENTIDOS["regencia"])


def _pela_terminacao(forma):
    """Infinitivo conhecido cuja conjugação regular produz a forma, se houver um só."""
    achados = {forma[:k] + fim for k in range(2, len(forma)) for fim, t in TERMINACOES.items()
               if forma[k:] in t and forma[:k] + fim in CONHECIDOS}
    return achados.pop() if len(achados) == 1 else None


def lema(token):
    """Lema em minúsculas. Corrige infinitivos que o modelo inventa ("assister", "excluír")."""
    l = token.lemma_.lower()
    if token.pos_ != "VERB" or l in CONHECIDOS:
        return l
    regular = _pela_terminacao(token.text.lower())
    if regular:
        return regular
    for fim, infinitivo in (("amos", "ar"), ("emos", "er"), ("imos", "ir"), ("ír", "ir")):
        if l.endswith(fim):
            return l[:-len(fim)] + infinitivo
    return l


def _resolver(token, verbo):
    """O relativo "que" remete ao substantivo que a oração modifica."""
    if token.lemma_.lower() in RELATIVOS and verbo.dep_.startswith("acl"):
        return verbo.head
    return token


def _caso_obliquo(token, prep, verbo):
    if token.lemma_.lower() in CIRCUNSTANCIA or token.pos_ == "NUM":
        return None
    if prep == "de" and lema(verbo) in ORIGEM:
        return "ABL"
    return CASO_DA_PREPOSICAO.get(prep)


def _classificar(filho, verbo):
    dep, prep = filho.dep_, preposicao(filho)
    if dep == "nsubj":
        # "Usamos cookies": a terminação indica "nós", logo o substantivo é o objeto
        primeira = verbo.morph.get("Person") == ["1"] and filho.pos_ == "NOUN" and filho.i > verbo.i
        return ("ACU" if primeira else "NOM"), None
    if dep == "nsubj:pass":
        return "ACU", None
    if dep == "obl:agent":
        return "NOM", prep
    if dep == "iobj":
        return "DAT", prep
    if dep == "obj" and prep is None:
        return "ACU", None
    if dep in ("obj", "obl"):
        return _caso_obliquo(filho, prep, verbo), prep
    return None, None


def _modal(verbo):
    for f in verbo.children:
        if f.dep_ == "aux" and f.lemma_.lower() in MODAIS:
            return f
    pai = verbo.head
    if verbo.dep_ == "xcomp" and pai is not verbo and pai.lemma_.lower() in MODAIS:
        return pai
    return None


def _e_modal(token):
    return token.lemma_.lower() in MODAIS and any(f.dep_ == "xcomp" and f.pos_ == "VERB" for f in token.children)


def _coordenados(token):
    """O núcleo e os termos ligados a ele por "e" ou "ou"."""
    saida = [token]
    for f in token.children:
        if f.dep_ == "conj" and f.pos_ in ("NOUN", "PROPN", "PRON"):
            saida.append(f)
    return saida


def _participantes(verbo):
    achados = []
    for f in verbo.children:
        caso, prep = _classificar(f, verbo)
        if caso:
            for t in _coordenados(_resolver(f, verbo)):
                achados.append((caso, prep, t))
    casos = {c for c, _, _ in achados}
    participio = "Part" in verbo.morph.get("VerbForm")
    if verbo.dep_ == "acl" and participio and "ACU" not in casos:
        achados.append(("ACU", None, verbo.head))
    return achados


def passiva(verbo):
    return (any(f.dep_ in ("aux:pass", "nsubj:pass") for f in verbo.children)
            or (verbo.dep_ == "acl" and "Part" in verbo.morph.get("VerbForm")))


def _herdar_sujeito(verbo, por_token):
    """"A empresa coleta e armazena": o sujeito do primeiro vale para o segundo."""
    atual = verbo
    while atual.dep_ in ("xcomp", "conj") and atual.head is not atual:
        atual = atual.head
        for caso, prep, t in por_token.get(atual.i) or _participantes(atual):
            if caso == "NOM":
                return [(caso, prep, t)]
            if caso == "ACU" and passiva(atual) and passiva(verbo):
                return [("ACU", None, t)]
            if caso == "ACU" and passiva(verbo) and atual.pos_ != "VERB":
                return [("ACU", None, t)]
        if atual.pos_ not in ("VERB", "AUX"):
            break
    return []


def _herdar_objeto(verbo, por_token):
    """"A empresa coleta e armazena dados": o objeto do segundo vale para o primeiro.

    Só para verbos que o corpus mostra com objeto na maioria dos usos.
    """
    uso = REGENCIA["verbos"].get(lema(verbo))
    if not uso or uso["n"] < 3 or uso["obj"] / uso["n"] < 0.6:
        return []
    for f in verbo.children:
        if f.dep_ == "conj" and f.i in por_token:
            return [a for a in por_token[f.i] if a[0] == "ACU"]
    return []


def _sujeito_oculto(verbo):
    """"Coletamos": a terminação do verbo já diz quem age."""
    m = verbo.morph
    if m.get("Person") == ["1"] and "Fin" in m.get("VerbForm"):
        pronome = "nós" if m.get("Number") == ["Plur"] else "eu"
        return [{"caso": "NOM", "prep": None, "texto": pronome, "nome": pronome, "chave": pronome, "lema": pronome,
                 "ini": verbo.i, "fim": verbo.i, "nucleo": None, "pronome": True}]
    return []


def _sinais(acepcao, participantes, preposicoes):
    """Participantes e preposições da frase que apontam para esta acepção."""
    sinais = acepcao.get("sinais", {})
    achados = [p["texto"] for p in participantes if p["lema"] in sinais.get(p["caso"], ())]
    return achados + [f'"{p}"' for p in sorted(preposicoes) if p in sinais.get("prep", ())]


def _linhagem(clave):
    """Da subdivisão ao geral: ciencia.direito, ciencia, geral."""
    partes = clave.split(".")
    linha = [".".join(partes[:n]) for n in range(len(partes), 0, -1)]
    return linha if clave == "geral" else linha + ["geral"]


def sentidos(verbo, clave, participantes=(), preposicoes=()):
    """Acepção do verbo: primeiro o que a frase mostra, depois o que a clave sugere.

    base:
      "participantes"  a frase aponta uma única acepção;
      "desempate"      a frase sustenta mais de uma, e a clave prefere esta;
      "clave"          a frase não decide, e só o campo escolhido a sugere;
      "geral"          nem a frase nem a clave decidem;
      "ambiguo"        mais de uma cabe, e nada as separa.
    A clave dá preferência, sem eliminar evidência: "sustentadas" traz as demais
    acepções que a frase apoia com a mesma força. "outros" traz o resto.
    """
    lista = SENTIDOS["verbos"].get(verbo, [])
    sinais = {a["id"]: _sinais(a, participantes, preposicoes) for a in lista}
    mais = max((len(s) for s in sinais.values()), default=0)
    apoiadas = [a for a in lista if mais and len(sinais[a["id"]]) == mais]
    cabem = apoiadas or lista
    campo = next((c for c in _linhagem(clave) if any(a["clave"] == c for a in cabem)), None)
    if campo is not None:
        cabem = [a for a in cabem if a["clave"] == campo]
    escolhida = cabem[0] if len(cabem) == 1 else None
    if not lista:
        base = None
    elif escolhida is None:
        base = "ambiguo"
    elif apoiadas:
        base = "participantes" if len(apoiadas) == 1 else "desempate"
    else:
        base = "geral" if campo == "geral" else "clave"

    def publica(a):
        return {"id": a["id"], "clave": a["clave"], "sentido": a["sentido"], "sinais": sinais[a["id"]]}
    sustentadas = [a for a in apoiadas if a not in cabem]
    return {"base": base, "escolhido": publica(escolhida) if escolhida else None,
            "possiveis": [publica(a) for a in cabem] if lista and not escolhida else [],
            "sustentadas": [publica(a) for a in sustentadas],
            "outros": [publica(a) for a in lista if a not in cabem and a not in sustentadas]}


def uso_observado(lema):
    """Como o verbo aparece no corpus: objeto e preposições mais comuns."""
    v = REGENCIA["verbos"].get(lema)
    if not v or v["n"] < 3:
        return None
    preps = [{"prep": p, "n": n} for p, n in v["prep"].items() if n >= 2 and n / v["n"] >= 0.08][:4]
    return {"n": v["n"], "objeto": v["obj"], "preposicoes": preps}


def coordenada(clave, voz_passiva):
    """Posição do verbo na GuruMatrix: a voz dá a categoria, e a clave, o campo.

    A subdivisão ("direito" em "ciencia.direito") é do GrammAIr Flow. A macroárea
    é conferida pela GuruDev. A categoria só classifica, sem mudar o resultado.
    """
    area = canonico("j", clave.split(".")[0])
    categoria = canonico("i", "paixao" if voz_passiva else "acao")
    return {"categoria": categoria, "campo": area, "posicao": Coordenada(i=categoria, j=area).texto()}


def _preposicoes(verbo):
    return {preposicao(f) for f in verbo.children if f.dep_ in ("obj", "obl", "iobj")} - {None}


def notacao(lema, participantes):
    args = ", ".join(f"{p['caso']}: {p['nome']}" for p in participantes)
    return f"{lema}({args});"


def analisar_verbos(doc, clave="geral"):
    tokens = [t for t in doc if t.pos_ == "VERB" and not _e_modal(t) and t.lemma_.isalpha()]
    brutos = {t.i: _participantes(t) for t in tokens}
    saida = []
    for t in tokens:
        achados = list(brutos[t.i])
        casos = {c for c, _, _ in achados}
        alvo = "ACU" if passiva(t) else "NOM"
        if alvo not in casos:
            achados += [a for a in _herdar_sujeito(t, brutos) if a[0] == alvo]
        if "ACU" not in casos and not passiva(t):
            achados += _herdar_objeto(t, brutos)
        ordem = ["NOM", "ACU", "DAT", "GEN", "INS", "LOC", "ABL"]
        achados.sort(key=lambda a: (ordem.index(a[0]), a[2].i))
        partes, vistos = [], set()
        for caso, prep, p in achados:
            if (caso, p.i) in vistos:
                continue
            vistos.add((caso, p.i))
            ini, fim = sintagma(p)
            partes.append({"caso": caso, "prep": prep, "texto": doc[ini:fim].text, "nome": nome(p), "chave": chave(p), "lema": lema(p),
                           "ini": ini, "fim": fim, "nucleo": p.i, "pronome": p.pos_ == "PRON"})
        if not any(p["caso"] == "NOM" for p in partes):
            partes = _sujeito_oculto(t) + partes
        verbo = lema(t)
        modal = _modal(t)
        saida.append({"i": t.i, "forma": t.text, "lema": verbo, "passiva": passiva(t),
                      "modal": modal.lemma_.lower() if modal is not None else None,
                      "modal_i": modal.i if modal is not None else None,
                      "participantes": partes, "sentidos": sentidos(verbo, clave, partes, _preposicoes(t)),
                      "uso": uso_observado(verbo), "gurumatrix": coordenada(clave, passiva(t)),
                      "notacao": notacao(verbo, partes)})
    return saida


def _ligados(dono, verbos):
    """Verbos de que o bloco participa: "dados" em "coleta e armazena dados" vale para os dois."""
    if dono[0] == "participante":
        return [k for k, v in enumerate(verbos)
                if any(p["ini"] == dono[3] and p["fim"] > dono[3] for p in v["participantes"])]
    return [dono[2]] if dono[0] else []


def blocos(doc, verbos):
    """Texto dividido em blocos contínuos para a glosa interlinear."""
    dono = [None] * len(doc)
    for k, v in enumerate(verbos):
        dono[v["i"]] = ("verbo", None, k)
    for k, v in enumerate(verbos):
        if v["modal_i"] is not None and dono[v["modal_i"]] is None:
            dono[v["modal_i"]] = ("modal", None, k)
    for k, v in enumerate(verbos):
        for p in v["participantes"]:
            if all(dono[i] is None for i in range(p["ini"], p["fim"])):
                for i in range(p["ini"], p["fim"]):
                    dono[i] = ("participante", p["caso"], k, p["ini"])
    frases = []
    for s in doc.sents:
        lista, atual = [], object()
        for t in s:
            if dono[t.i] is None or dono[t.i] != atual:
                if dono[t.i] is not None or not lista or lista[-1]["tipo"] is not None:
                    d = dono[t.i] or (None, None, None)
                    lista.append({"tipo": d[0], "caso": d[1], "verbo": d[2], "verbos": _ligados(d, verbos), "texto": ""})
                atual = dono[t.i]
            lista[-1]["texto"] += t.text_with_ws
        frases.append(lista)
    return frases
