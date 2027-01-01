"""Paralelismo: a mesma forma repetida com termos diferentes (PANVIEIRA).

O texto é dividido em segmentos. Segmentos seguidos entram em um grupo enquanto
o PANVIEIRA identificar neles um fator comum G, com algo que varia antes e depois.
"""
from __future__ import annotations

import re

from .panvieira import IDENTIFICADO, Politica, identificar

POLITICA = Politica(normalizacao="casefold", criterio="medial")
MAX_TOKENS = 40
VAZIAS = set("a o as os um uma de do da dos das e ou em no na nos nas por pelo pela para com que se ao à "
             "aos às é são foi não mais como seu sua seus suas".split())


def segmentos(texto):
    partes = re.split(r"(?<=[.!?;:])\s+|\n+", texto)
    return [p.strip() for p in partes if p.strip()]


def _grupo(partes):
    if any(len(p.split()) > MAX_TOKENS for p in partes):
        return None
    r = identificar(partes, POLITICA)
    if r.estado != IDENTIFICADO or not r.diferenciadores:
        return None
    termos = r.G.split()
    if not any(p not in VAZIAS and len(p) > 2 for p in termos):
        return None
    # Uma palavra repetida em duas frases é coincidência, não forma
    return r if len(termos) > 1 or len(partes) > 2 else None


def paralelismos(texto, maximo=6):
    segs, saida, i = segmentos(texto)[:400], [], 0
    while i < len(segs) - 1 and len(saida) < maximo:
        melhor, j = None, i + 2
        while j <= len(segs):
            r = _grupo(segs[i:j])
            if r is None and j > i + 2:
                break
            melhor, j = r or melhor, j + 1
        if melhor is None:
            i += 1
            continue
        saida.append({"comum": melhor.G, "instancias": [{"antes": a, "depois": d} for a, d in melhor.diferenciadores]})
        i = j - 1
    return saida
