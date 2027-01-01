"""Ponte com o R: envia JSON ao script r/estatistica.R e lê JSON de volta.

Cada chamada roda em um processo próprio. Uma falha do R não derruba a análise,
e duas requisições simultâneas não dividem estado.

A mensagem de erro traz só o motivo e a chamada do R que falhou. O resto da saída
de erro do R fica de fora, porque pode repetir palavras do texto analisado.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess

from .verbos import lema

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "r" / "estatistica.R"
RSCRIPT = os.environ.get("RSCRIPT", "Rscript")
# Segundos de espera pelo R. Com a leitura do texto, fica abaixo dos 60 do AWS Lambda.
ESPERA = 45


CHAMADA = re.compile(r"Error in ([\w.$]+)")


class ErroR(RuntimeError):
    pass


def _motivo(r):
    chamada = CHAMADA.search(r.stderr or "")
    return f"o R saiu com código {r.returncode}" + (f", em {chamada.group(1)}" if chamada else "")


def rodar(operacao, **dados):
    entrada = json.dumps({"operacao": operacao, **dados}, ensure_ascii=False)
    try:
        r = subprocess.run([RSCRIPT, "--vanilla", str(SCRIPT)], input=entrada, capture_output=True,
                           text=True, encoding="utf-8", timeout=ESPERA,
                           env={**os.environ, "LC_ALL": "C.UTF-8"})
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ErroR(f"R indisponível: {type(e).__name__}") from e
    if r.returncode != 0:
        raise ErroR(_motivo(r))
    try:
        return json.loads(r.stdout)
    except ValueError:
        raise ErroR("a saída do R não é JSON") from None


def conteudo(doc):
    """Lemas das palavras que carregam sentido, na ordem do texto."""
    return [lema(t) for t in doc if t.pos_ in ("NOUN", "PROPN", "VERB", "ADJ") and t.is_alpha]


def frases(doc):
    return [n for n in (sum(t.is_alpha for t in s) for s in doc.sents) if n]
