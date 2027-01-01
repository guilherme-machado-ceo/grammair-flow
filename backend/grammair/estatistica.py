"""Ponte com o R: envia JSON ao script r/estatistica.R e lê JSON de volta.

Cada chamada roda em um processo próprio. Uma falha do R não derruba a análise,
e duas requisições simultâneas não dividem estado.
"""
from __future__ import annotations

import json
import os
import pathlib
import subprocess

from .verbos import lema

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "r" / "estatistica.R"
RSCRIPT = os.environ.get("RSCRIPT", "Rscript")


class ErroR(RuntimeError):
    pass


def rodar(operacao, **dados):
    entrada = json.dumps({"operacao": operacao, **dados}, ensure_ascii=False)
    try:
        r = subprocess.run([RSCRIPT, "--vanilla", str(SCRIPT)], input=entrada, capture_output=True,
                           text=True, encoding="utf-8", timeout=45,
                           env={**os.environ, "LC_ALL": "C.UTF-8"})
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ErroR(f"R indisponível: {type(e).__name__}") from e
    if r.returncode != 0:
        raise ErroR(r.stderr.strip()[-400:])
    return json.loads(r.stdout)


def conteudo(doc):
    """Lemas das palavras que carregam sentido, na ordem do texto."""
    return [lema(t) for t in doc if t.pos_ in ("NOUN", "PROPN", "VERB", "ADJ") and t.is_alpha]


def frases(doc):
    return [n for n in (sum(t.is_alpha for t in s) for s in doc.sents) if n]
