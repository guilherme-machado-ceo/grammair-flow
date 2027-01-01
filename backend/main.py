"""API do GrammAIr Flow. Na imagem de produção, também serve a interface."""
import logging
import os
import re

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from grammair import clareza, dominio, estatistica, modelo, paralelismo, verbos

logger = logging.getLogger("grammair")
VERSAO = "2.0.0"
MAXIMO = 20_000
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

app = FastAPI(title="GrammAIr Flow", version=VERSAO)
nlp = modelo.Leitor()


@app.middleware("http")
async def cabecalhos(request: Request, call_next):
    resposta = await call_next(request)
    resposta.headers.setdefault("X-Content-Type-Options", "nosniff")
    resposta.headers.setdefault("X-Frame-Options", "DENY")
    resposta.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return resposta


@app.exception_handler(RequestValidationError)
async def entrada_invalida(request: Request, erro: RequestValidationError):
    """Diz o que está errado sem devolver o texto recebido."""
    return JSONResponse({"detail": [{"loc": e["loc"], "msg": e["msg"], "type": e["type"]} for e in erro.errors()]},
                        status_code=422)


# Caracteres que não se veem e atrapalham a leitura de texto colado de página ou de PDF
INVISIVEIS = re.compile("[\u200b\u200c\u2060\ufeff\u00ad]")
ESPACOS = re.compile("[\u00a0\u2007\u202f]")
CONTROLE = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff]")


def _com_palavras(texto):
    """Limpa o que não se vê e exige ao menos uma letra. Roda antes da conferência de tipo e de tamanho."""
    if not isinstance(texto, str):
        return texto
    texto = CONTROLE.sub(" ", ESPACOS.sub(" ", INVISIVEIS.sub("", texto)))
    if not any(c.isalpha() for c in texto):
        raise ValueError("o texto precisa ter palavras")
    return texto


class Texto(BaseModel):
    texto: str = Field(max_length=MAXIMO)
    clave: str = "geral"

    _conteudo = field_validator("texto", mode="before")(_com_palavras)

    @field_validator("clave")
    @classmethod
    def _clave_conhecida(cls, v):
        if v not in verbos.CLAVES:
            raise ValueError("clave desconhecida")
        return v


class Par(BaseModel):
    a: str = Field(max_length=MAXIMO)
    b: str = Field(max_length=MAXIMO)

    _conteudo = field_validator("a", "b", mode="before")(_com_palavras)


@app.get("/health")
def health():
    return {"status": "ok", "versao": VERSAO, "spacy": True}


@app.get("/api/claves")
def claves():
    base = verbos.REGENCIA["verbos"]
    return {"claves": verbos.CLAVES, "verbos": len(base), "ocorrencias": sum(v["n"] for v in base.values()),
            "fonte": verbos.REGENCIA["fonte"]}


@app.post("/api/analisar")
def analisar(req: Texto):
    doc = nlp(req.texto)
    vs = verbos.analisar_verbos(doc, req.clave)
    return {"clave": req.clave, "leitura": clareza.leitura(doc), "frases": verbos.blocos(doc, vs),
            "verbos": vs, "achados": clareza.achados(doc, vs),
            "paralelismos": paralelismo.paralelismos(req.texto)}


def _r(operacao, **dados):
    try:
        return estatistica.rodar(operacao, **dados)
    except estatistica.ErroR as erro:
        # Só o motivo, sem a saída do R, que pode repetir palavras do texto
        logger.error("falha no R em %s: %s", operacao, erro)
        raise HTTPException(503, "A estatística em R não respondeu. Tente de novo em instantes.")


@app.post("/api/estatistica")
def estatistica_r(req: Texto):
    doc = nlp(req.texto)
    return _r("perfil", palavras=[t.text for t in doc if t.is_alpha],
              lemas=estatistica.conteudo(doc), frases=estatistica.frases(doc))


@app.post("/api/comparar")
def comparar(req: Par):
    a, b = nlp(req.a), nlp(req.b)
    la, lb = estatistica.conteudo(a), estatistica.conteudo(b)
    if not la or not lb:
        raise HTTPException(422, "Cada texto precisa ter substantivos, verbos ou adjetivos.")
    return {"r": _r("comparar", a=la, b=lb),
            "dominios": {"a": dominio.dominio(a, verbos.analisar_verbos(a), "texto-a"),
                         "b": dominio.dominio(b, verbos.analisar_verbos(b), "texto-b")}}


# No fim do arquivo, para não encobrir as rotas da API.
if os.path.isdir(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
