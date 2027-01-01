"""Leitura sintática com spaCy, com correção de verbos homógrafos.

"Coleta", "consulta" e "processa" são lidos pelo modelo como substantivo ou
adjetivo mesmo em "a empresa coleta dados". Quando o contexto indica verbo, a
análise é feita com um verbo inequívoco no lugar, e o texto original é devolvido.
O mesmo vale para "assiste ao réu o direito", lido como "compete ao réu o direito".

O pretérito de verbo conhecido que o modelo lê como nome, como em "a vítima
processou o jornal", é relido do mesmo modo. A forma não deixa dúvida: "processou"
só pode ser verbo.

Trecho escrito todo em maiúsculas, comum em termos de uso, é lido em minúsculas,
porque o modelo toma cada palavra em maiúsculas por nome próprio. Sigla isolada
fica como está.
"""
from __future__ import annotations

import spacy
from spacy.tokens import Doc

from .verbos import CONHECIDOS

MODELO = "pt_core_news_md"
SUBSTITUTO = "recebe"
HOMOGRAFOS = {
    "armazena": "armazenar", "audita": "auditar", "cobra": "cobrar", "coleta": "coletar",
    "compartilha": "compartilhar", "compra": "comprar", "consulta": "consultar", "contrata": "contratar",
    "delega": "delegar", "entrega": "entregar", "guarda": "guardar", "marca": "marcar",
    "monitora": "monitorar", "multa": "multar", "notifica": "notificar", "pesquisa": "pesquisar",
    "presta": "prestar", "processa": "processar", "publica": "publicar", "pune": "punir",
    "renova": "renovar", "rescinde": "rescindir", "reserva": "reservar", "revoga": "revogar",
    "testa": "testar", "troca": "trocar", "valida": "validar",
}
ANTES_DE_NOME = set("o a os as um uma uns umas de do da dos das em no na nos nas por pelo pela para com sem "
                    "sob sobre ao à aos às esta essa aquela este esse aquele cada toda nova outra sua minha "
                    "nossa qualquer alguma nenhuma e ou".split())
DEPOIS_DE_NOME = set("de do da dos das . , ; : ) é foi será".split())


# Terminação do pretérito: conjugação e forma inequívoca que entra no lugar
PRETERITO = {"ou": ("ar", "recebeu"), "aram": ("ar", "receberam"), "eu": ("er", "recebeu"),
             "eram": ("er", "receberam"), "iu": ("ir", "recebeu"), "iram": ("ir", "receberam")}
CABIMENTO = {"assiste": "compete", "assistem": "competem"}


CABIVEIS = {"direito", "razão"}
TRECHO_MINIMO = 3
FIM_DE_FRASE = {".", "!", "?", ":", ";"}


def caixa_alta(doc):
    """Posições das palavras em trechos escritos todos em maiúsculas.

    Um trecho é uma sequência sem nenhuma palavra em minúsculas. Vale quando tem ao
    menos três palavras de duas letras ou mais: "NÃO SE RESPONSABILIZA" é trecho; "a
    ANPD e o STF", não.
    """
    dentro, trecho = set(), []

    def fechar():
        if sum(len(doc[i].text) > 1 for i in trecho) >= TRECHO_MINIMO:
            dentro.update(trecho)
        trecho.clear()

    for t in doc:
        if t.is_alpha and t.text.isupper():
            trecho.append(t.i)
        elif any(c.islower() for c in t.text):
            fechar()
    fechar()
    return dentro


def _em_minusculas(doc):
    """Forma de leitura de cada palavra em caixa alta, com maiúscula só no começo da frase."""
    formas, comeco = {}, True
    for t in doc:
        if t.is_space:
            comeco = comeco or "\n" in t.text
            continue
        formas[t.i] = t.text.capitalize() if comeco else t.text.lower()
        comeco = t.text in FIM_DE_FRASE
    dentro = caixa_alta(doc)
    return {i: f for i, f in formas.items() if i in dentro}


def _termo_cabivel(doc, i):
    """Confere, na leitura com "compete", se a sintaxe é mesmo a do cabimento.

    "O direito" ou "razão" precisa ser termo direto do verbo, sem preposição. Precisa
    haver alguém a quem ele cabe, e nenhum outro sujeito. "Assiste ao filme sobre o
    direito" falha na primeira condição; "o advogado assiste o réu", nas demais.
    Devolve a posição do termo, ou None.
    """
    def preposicao(t):
        return next((f.lemma_.lower().split()[0] for f in t.children if f.dep_ == "case"), None)
    termos = [f for f in doc[i].children if f.dep_ in ("nsubj", "obj", "obl", "iobj")]
    cabiveis = [f for f in termos if f.lemma_.lower() in CABIVEIS and preposicao(f) is None]
    a_quem = [f for f in termos if f.text.lower() in ("lhe", "lhes") or preposicao(f) == "a"]
    outro_sujeito = [f for f in termos if f.dep_ == "nsubj" and f not in cabiveis + a_quem]
    return cabiveis[0].i if len(cabiveis) == 1 and a_quem and not outro_sujeito else None


def _solto(token):
    """Espaço, quebra de linha ou símbolo, como um emoji: não conta como vizinho de uma palavra."""
    return token.is_space or not (token.is_punct or any(c.isalnum() for c in token.text))


def _vizinho(doc, i, passo):
    """Palavra ou pontuação mais próxima de doc[i] na direção dada, ou None."""
    k = i + passo
    while 0 <= k < len(doc) and _solto(doc[k]):
        k += passo
    return doc[k] if 0 <= k < len(doc) else None


class Leitor:
    def __init__(self):
        self.nlp = spacy.load(MODELO, exclude=["ner"])

    @staticmethod
    def _verbos(doc):
        achados = {}
        for t in doc:
            antes, depois = _vizinho(doc, t.i, -1), _vizinho(doc, t.i, 1)
            if (t.text in HOMOGRAFOS and antes is not None and depois is not None
                    and depois.text.lower() not in DEPOIS_DE_NOME
                    and (antes.is_alpha and antes.text.lower() not in ANTES_DE_NOME
                         or antes.text == "e" and _vizinho(doc, antes.i, -1) is not None
                         and _vizinho(doc, antes.i, -1).i in achados)):
                achados[t.i] = (HOMOGRAFOS[t.text], SUBSTITUTO)
        return achados

    @staticmethod
    def _preteritos(doc, minusculas):
        """Pretéritos de verbo conhecido que a primeira leitura não tratou como verbo.

        Nome próprio no meio da frase fica de fora: "Moscou" não é "moscar".
        """
        achados = {}
        for t in doc:
            lida = minusculas.get(t.i, t.text)
            if t.pos_ in ("VERB", "AUX") or not t.is_alpha or (lida[0].isupper() and not t.is_sent_start):
                continue
            forma = t.text.lower()
            for fim, (conjugacao, substituto) in PRETERITO.items():
                infinitivo = forma[:-len(fim)] + conjugacao
                if forma.endswith(fim) and len(forma) - len(fim) >= 2 and infinitivo in CONHECIDOS:
                    achados[t.i] = (infinitivo, substituto.capitalize() if lida[0].isupper() else substituto)
        return achados

    @staticmethod
    def _cabimentos(doc):
        """Candidatos a cabimento. A sintaxe decide depois, em _e_cabimento."""
        if not any(t.text.lower() in CABIVEIS | {"direitos"} for t in doc):
            return {}
        return {t.i: ("assistir", CABIMENTO[t.text.lower()].capitalize() if t.is_title else CABIMENTO[t.text.lower()])
                for t in doc if t.text.lower() in CABIMENTO}

    def _ler(self, cru, trocas, minusculas=None):
        """Lê com os substitutos e devolve o texto original com essa análise."""
        if not trocas and not minusculas:
            return self.nlp(cru.copy())
        espacos, minusculas = [bool(t.whitespace_) for t in cru], minusculas or {}
        lido = self.nlp(Doc(self.nlp.vocab, [trocas[t.i][1] if t.i in trocas else minusculas.get(t.i, t.text)
                                             for t in cru], espacos))
        return Doc(self.nlp.vocab, [t.text for t in cru], espacos,
                   pos=[t.pos_ for t in lido], morphs=[str(t.morph) for t in lido],
                   lemmas=[trocas[t.i][0] if t.i in trocas else t.lemma_ for t in lido],
                   heads=[t.head.i for t in lido], deps=[t.dep_ for t in lido])

    def _reler(self, cru, trocas, minusculas):
        """Lê e, se algum pretérito ficou como nome, lê de novo com ele no lugar certo."""
        doc = self._ler(cru, trocas, minusculas)
        novos = {i: p for i, p in self._preteritos(doc, minusculas).items() if i not in trocas}
        return self._ler(cru, {**trocas, **novos}, minusculas) if novos else doc

    def __call__(self, texto):
        cru = self.nlp.make_doc(texto)
        minusculas = _em_minusculas(cru)
        if minusculas:  # os homógrafos e o cabimento são procurados na forma de leitura
            cru_lido = Doc(self.nlp.vocab, [minusculas.get(t.i, t.text) for t in cru], [bool(t.whitespace_) for t in cru])
        else:
            cru_lido = cru
        trocas, cabimentos = self._verbos(cru_lido), self._cabimentos(cru_lido)
        if cabimentos:
            lido = self._ler(cru, {**trocas, **cabimentos}, minusculas)
            termos = {i: _termo_cabivel(lido, i) for i in cabimentos}
            trocas.update({i: c for i, c in cabimentos.items() if termos[i] is not None})
            doc = self._reler(cru, trocas, minusculas)
            for i, k in termos.items():
                if k is not None and doc[k].head.i == i:
                    doc[k].dep_ = "nsubj"  # o que cabe é o sujeito
            return doc
        return self._reler(cru, trocas, minusculas)
