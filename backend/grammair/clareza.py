"""Achados de clareza e de regência, e o índice de leitura em português."""
from __future__ import annotations

import re

from .modelo import caixa_alta
from .verbos import RELATIVOS, SENTIDOS, preposicao

LIMITE_PALAVRAS = 25
VOGAIS = "aeiouáéíóúâêôãõàü"
FORTES = set("aeoáéóâêôãõàíú")
ACENTOS = set("áéíóúâêôãõ")
SIGLA = re.compile(r"\b[A-ZÇ]{2,}[A-Z0-9]*\b")
ROMANO = re.compile(r"^[IVXLCDM]+$")


def silabas(palavra):
    """Número de sílabas de uma palavra em português."""
    p = re.sub(r"([qg])u(?=[aeiouáéíóúâêôãõ])", r"\1", palavra.lower())
    total = 0
    for g in re.finditer(f"[{VOGAIS}]+", p):
        grupo, antes, depois = g.group(), p[:g.start()], p[g.end():]
        grupo = re.sub("ão|ãe|õe", "ã", grupo)
        n = sum(c in FORTES for c in grupo)
        if n == 0:
            total += 1
            continue
        if grupo[0] in "iu" and len(grupo) > 1:
            # "história" termina em ditongo; "energia" e "nacional", em hiato
            if not (depois in ("", "s") and any(c in ACENTOS for c in antes)):
                n += 1
        if len(grupo) > 1 and grupo[-1] in "iu" and grupo[-2] in FORTES:
            if re.match(r"([lrz]$|[mn](?![aeiouh]))", depois):
                n += 1  # raiz, cair, ainda
        total += n
    return max(total, 1)


def leitura(doc):
    """Índice Flesch na adaptação ao português de Martins e colaboradores (1996)."""
    palavras = [t.text for t in doc if t.is_alpha]
    frases = [s for s in doc.sents if any(t.is_alpha for t in s)]
    if not palavras or not frases:
        return None
    asl = len(palavras) / len(frases)
    asw = sum(map(silabas, palavras)) / len(palavras)
    indice = 248.835 - 1.015 * asl - 84.6 * asw
    faixa = ("muito fácil" if indice >= 75 else "fácil" if indice >= 50
             else "difícil" if indice >= 25 else "muito difícil")
    return {"indice": round(indice, 1), "faixa": faixa, "palavras": len(palavras), "frases": len(frases),
            "palavras_por_frase": round(asl, 1), "silabas_por_palavra": round(asw, 2)}


def _achado(tipo, titulo, trecho, explicacao, frase):
    return {"tipo": tipo, "titulo": titulo, "trecho": trecho, "explicacao": explicacao, "frase": frase}


def _sem_agente(v, doc, frase):
    if not v["passiva"] or any(p["caso"] == "NOM" for p in v["participantes"]):
        return None
    alvo = next((p["texto"] for p in v["participantes"] if p["caso"] == "ACU" and not p["pronome"]), None)
    if alvo is None or doc[v["i"]].dep_ == "acl":
        return None
    verbo = v["lema"]
    return _achado("agente", "Falta dizer quem age", f"{alvo} … {v['forma']}",
                   f"A frase diz o que acontece, mas não quem vai {verbo}. Se isso importa para o leitor, "
                   "nomeie o responsável.", frase)


def _objetos(token):
    """Complementos do verbo, cada um com o substantivo a que se refere.

    Em "as regras que os jogadores obedecem", o complemento é o relativo "que", e o
    substantivo é "regras".
    """
    saida = []
    primeira = token.morph.get("Person") == ["1"] and not any(f.dep_ == "obj" and f.lemma_.lower() not in RELATIVOS
                                                              for f in token.children)
    outro_sujeito = any(f.dep_ == "nsubj" and f.lemma_.lower() not in RELATIVOS for f in token.children)
    relativa = token.dep_.startswith("acl") and token.head.pos_ in ("NOUN", "PROPN")
    for f in token.children:
        if f.dep_ in ("obj", "obl") and f.pos_ in ("NOUN", "PROPN"):
            saida.append((f, f))
        elif relativa and f.lemma_.lower() in RELATIVOS and f.dep_ in ("obj", "obl", "nsubj"):
            # Sem outro sujeito, o "que" é o próprio sujeito: "a mulher que gosta de futebol"
            if preposicao(f) or ((outro_sujeito or primeira) and f.dep_ != "obl"):
                saida.append((f, token.head))
    return saida


def _comparacao_do_que(token):
    return any(a.text.lower() == "do" and a.i + 1 < len(a.doc) and a.nbor().text.lower() == "que"
               for a in token.subtree)


# "Chegou no Natal" é data; "chegou em Natal" é a cidade. O artigo separa os dois.
DATAS = set("natal páscoa carnaval réveillon ano-novo janeiro fevereiro março abril maio junho julho agosto "
            "setembro outubro novembro dezembro segunda terça quarta quinta sexta sábado domingo".split())


def _e_data(o):
    if o.text.lower() not in DATAS:
        return False
    return o.text.lower() != "natal" or any(f.dep_ == "case" and f.text.lower() == "no" for f in o.children)


def _fora_da_regra(regra, v, t, o):
    """A regra vale para uma acepção. Aqui saem os complementos de outras acepções."""
    if _e_data(o):
        return True
    if regra.get("so_com") and o.lemma_.lower() not in regra["so_com"]:
        if not (regra.get("nome_proprio") and o.pos_ == "PROPN"):
            return True
    casos = {p["caso"] for p in v["participantes"]}
    if regra.get("com_sujeito") and "NOM" not in casos:
        return True
    return bool(regra.get("sem_objeto")) and ("ACU" in casos or v["passiva"])


def _regencia(v, doc, frase):
    t, regra = doc[v["i"]], SENTIDOS["regencia"].get(v["lema"])
    if v["lema"] == "preferir" and _comparacao_do_que(t):
        return _achado("regencia", "Vale conferir a regência", f"{t.text} … do que",
                       "Na norma-padrão, prefere-se uma coisa a outra, sem \"do que\".", frase)
    if not regra:
        return None
    for o, nome in _objetos(t):
        if _fora_da_regra(regra, v, t, nome):
            continue
        prep, relativo = preposicao(o), o.i != nome.i
        falta = regra.get("exige") and prep is None and (relativo or o.dep_ == "obj" and o.i > t.i)
        if falta or prep in regra.get("evita", []):
            inicio = min([o.i, t.i] + [f.i for f in o.children if f.dep_ == "case"])
            trecho = doc[inicio:max(o.i, t.i) + 1].text if o.i > t.i or relativo else t.text
            return _achado("regencia", "Vale conferir a regência", trecho,
                           f"Se o sentido aqui é \"{regra['acepcao']}\", {regra['nota']}.", frase)
    return None


def _siglas(texto, fora=()):
    """Siglas sem explicação. "fora" traz os começos das palavras de trechos em caixa alta."""
    vistas = []
    for m in SIGLA.finditer(texto):
        s = m.group()
        if s in vistas or ROMANO.match(s) or m.start() in fora:
            continue
        vistas.append(s)
        if not re.search(rf"{s}\s*\(|\(\s*{s}\s*\)", texto):
            yield s


def achados(doc, verbos):
    saida = []
    tudo_maiusculo = doc.text.isupper()
    for k, s in enumerate(doc.sents):
        n = sum(t.is_alpha for t in s)
        if n > LIMITE_PALAVRAS:
            saida.append(_achado("frase", f"Frase com {n} palavras", s.text.strip()[:90] + "…",
                                 f"Acima de {LIMITE_PALAVRAS} palavras, o leitor tende a perder o fio. "
                                 "Veja se ela se divide em duas.", k))
        for v in verbos:
            if s.start <= v["i"] < s.end:
                saida += [a for a in (_sem_agente(v, doc, k), _regencia(v, doc, k)) if a]
    if not tudo_maiusculo:
        # Em "NÃO SE RESPONSABILIZA", as palavras estão em destaque e não são siglas
        for sigla in _siglas(doc.text, {doc[i].idx for i in caixa_alta(doc)}):
            saida.append(_achado("sigla", "Sigla sem explicação", sigla,
                                 "Escreva por extenso na primeira vez que ela aparece.", None))
    return saida
