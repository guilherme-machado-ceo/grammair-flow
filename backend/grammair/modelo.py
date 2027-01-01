"""Leitura sintática com spaCy, com correção de verbos homógrafos.

"Coleta", "consulta" e "processa" são lidos pelo modelo como substantivo ou
adjetivo mesmo em "a empresa coleta dados". Quando o contexto indica verbo, a
análise é feita com um verbo inequívoco no lugar, e o texto original é devolvido.
O mesmo vale para "assiste ao réu o direito", lido como "compete ao réu o direito".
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


CABIMENTO = {"assiste": "compete", "assistem": "competem"}


CABIVEIS = {"direito", "razão"}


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
        return achados

    @staticmethod
    def _cabimentos(doc):
        """Candidatos a cabimento. A sintaxe decide depois, em _e_cabimento."""
        if not any(t.text.lower() in CABIVEIS | {"direitos"} for t in doc):
            return {}
        return {t.i: ("assistir", CABIMENTO[t.text.lower()].capitalize() if t.is_title else CABIMENTO[t.text.lower()])
                for t in doc if t.text.lower() in CABIMENTO}

    def _ler(self, cru, trocas):
        """Lê com os substitutos e devolve o texto original com essa análise."""
        if not trocas:
            return self.nlp(cru.copy())
        espacos = [bool(t.whitespace_) for t in cru]
        lido = self.nlp(Doc(self.nlp.vocab, [trocas[t.i][1] if t.i in trocas else t.text for t in cru], espacos))
        return Doc(self.nlp.vocab, [t.text for t in cru], espacos,
                   pos=[t.pos_ for t in lido], morphs=[str(t.morph) for t in lido],
                   lemmas=[trocas[t.i][0] if t.i in trocas else t.lemma_ for t in lido],
                   heads=[t.head.i for t in lido], deps=[t.dep_ for t in lido])

    def __call__(self, texto):
        cru = self.nlp.make_doc(texto)
        trocas, cabimentos = self._verbos(cru), self._cabimentos(cru)
        if cabimentos:
            lido = self._ler(cru, {**trocas, **cabimentos})
            termos = {i: _termo_cabivel(lido, i) for i in cabimentos}
            trocas.update({i: c for i, c in cabimentos.items() if termos[i] is not None})
            doc = self._ler(cru, trocas)
            for i, k in termos.items():
                if k is not None and doc[k].head.i == i:
                    doc[k].dep_ = "nsubj"  # o que cabe é o sujeito
            return doc
        return self._ler(cru, trocas)
