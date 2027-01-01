"""Leitura sintática com spaCy, com correção de verbos homógrafos.

"Coleta", "consulta" e "processa" são lidos pelo modelo como substantivo ou
adjetivo mesmo em "a empresa coleta dados". Quando o contexto indica verbo, a
análise é feita com um verbo inequívoco no lugar, e o texto original é devolvido.
O mesmo vale para "assiste ao réu o direito", lido como "cabe ao réu o direito".
"""
from __future__ import annotations

import spacy
from spacy.tokens import Doc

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


CABIMENTO = {"assiste": "cabe", "assistem": "cabem"}


def _cabe_direito(t):
    """Há "o direito" ou "razão" perto do verbo, na mesma frase."""
    fim = next((k for k in range(t.i, len(t.doc)) if t.doc[k].text in ".;!?"), len(t.doc))
    for k in range(t.i + 1, min(fim, t.i + 12)):
        antes = t.doc[k - 1].text.lower()
        if t.doc[k].text.lower() in ("direito", "direitos") and antes in ("o", "os", "esse", "tal", "igual"):
            return True
        if t.doc[k].text.lower() == "razão":
            return True
    return False


class Leitor:
    def __init__(self):
        self.nlp = spacy.load(MODELO, exclude=["ner"])

    @staticmethod
    def _verbos(doc):
        achados = {}
        for t in doc[1:-1]:
            forma, antes, depois = t.text, doc[t.i - 1], doc[t.i + 1]
            if (forma in HOMOGRAFOS and depois.text.lower() not in DEPOIS_DE_NOME and not depois.is_space
                    and (antes.is_alpha and antes.text.lower() not in ANTES_DE_NOME
                         or antes.text == "e" and t.i - 2 in achados)):
                achados[t.i] = (HOMOGRAFOS[forma], SUBSTITUTO)
        for t in doc:
            forma = t.text.lower()
            if forma in CABIMENTO and _cabe_direito(t):
                achados[t.i] = ("assistir", CABIMENTO[forma].capitalize() if t.is_title else CABIMENTO[forma])
        return achados

    def __call__(self, texto):
        cru = self.nlp.make_doc(texto)
        trocas = self._verbos(cru)
        if not trocas:
            return self.nlp(cru)
        espacos = [bool(t.whitespace_) for t in cru]
        lido = self.nlp(Doc(self.nlp.vocab, [trocas[t.i][1] if t.i in trocas else t.text for t in cru], espacos))
        return Doc(self.nlp.vocab, [t.text for t in cru], espacos,
                   pos=[t.pos_ for t in lido], morphs=[str(t.morph) for t in lido],
                   lemmas=[trocas[t.i][0] if t.i in trocas else t.lemma_ for t in lido],
                   heads=[t.head.i for t in lido], deps=[t.dep_ for t in lido])
