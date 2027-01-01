import shutil

import pytest
from fastapi.testclient import TestClient

import main
from grammair import clareza, estatistica, paralelismo, verbos

cliente = TestClient(main.app)
com_r = pytest.mark.skipif(shutil.which(estatistica.RSCRIPT) is None, reason="R não instalado")


def analisar(texto, clave="geral"):
    r = cliente.post("/api/analisar", json={"texto": texto, "clave": clave})
    assert r.status_code == 200
    return r.json()


def casos(v):
    return {(p["caso"], p["nome"]) for p in v["participantes"]}


def verbo(resposta, lema):
    return next(v for v in resposta["verbos"] if v["lema"] == lema)


def test_voz_passiva_mantem_os_papeis():
    ativa = verbo(analisar("O operador trata os dados."), "tratar")
    passiva = verbo(analisar("Os dados são tratados pelo operador."), "tratar")
    assert casos(ativa) == casos(passiva) == {("NOM", "operador"), ("ACU", "dados")}


def test_dativo_e_modal():
    v = verbo(analisar("O controlador deve comunicar à autoridade nacional a ocorrência."), "comunicar")
    assert v["modal"] == "dever"
    assert ("DAT", "autoridade_nacional") in casos(v)


def test_relativo_remete_ao_substantivo():
    v = verbo(analisar("A empresa guarda as informações que o usuário fornece."), "fornecer")
    assert casos(v) == {("NOM", "usuário"), ("ACU", "informações")}


@pytest.mark.parametrize("texto,lema,sujeito", [
    ("A empresa coleta dados pessoais.", "coletar", "empresa"),
    ("A empresa coleta e armazena informações.", "armazenar", "empresa"),
    ("O controlador processa os dados.", "processar", "controlador"),
])
def test_verbo_homografo(texto, lema, sujeito):
    assert ("NOM", sujeito) in casos(verbo(analisar(texto), lema))


def test_homografo_substantivo_continua_substantivo():
    assert [v["lema"] for v in analisar("A coleta de dados depende do usuário.")["verbos"]] == ["depender"]


def test_objeto_partilhado_e_sujeito_oculto():
    v = verbo(analisar("A empresa coleta e armazena dados."), "coletar")
    assert casos(v) == {("NOM", "empresa"), ("ACU", "dados")}
    assert casos(verbo(analisar("Coletamos dados."), "coletar")) == {("NOM", "nós"), ("ACU", "dados")}
    assert casos(verbo(analisar("Usamos cookies."), "usar")) == {("NOM", "nós"), ("ACU", "cookies")}


def test_clave_escolhe_o_sentido():
    frase = "O médico trata o paciente."
    saude = verbo(analisar(frase, "ciencia.saude"), "tratar")["sentidos"]
    direito = verbo(analisar(frase, "ciencia.direito"), "tratar")["sentidos"]
    assert saude["escolhido"] != direito["escolhido"]
    assert verbo(analisar(frase, "arte"), "tratar")["sentidos"]["clave"] == "geral"


def test_dicionario_de_sentidos_consistente():
    for lista in verbos.SENTIDOS["verbos"].values():
        campos = [c for c, _ in lista]
        assert campos[0] == "geral" and len(set(campos)) == len(campos) and set(campos) <= set(verbos.CLAVES)


@pytest.mark.parametrize("texto,tipo", [
    ("Seus dados serão compartilhados com parceiros.", "agente"),
    ("A mudança implica em custos.", "regencia"),
    ("O tutor assistiu o filme.", "regencia"),
    ("A ANPD publicou a norma.", "sigla"),
])
def test_achados(texto, tipo):
    assert tipo in {a["tipo"] for a in analisar(texto)["achados"]}


@pytest.mark.parametrize("texto", [
    "Os dados são tratados pelo operador.",
    "A mudança implica custos.",
    "O tutor assistiu ao filme.",
    "O médico assistiu o paciente.",
    "A ANPD (Autoridade Nacional de Proteção de Dados) publicou a norma.",
])
def test_sem_achado_quando_esta_certo(texto):
    assert analisar(texto)["achados"] == []


@pytest.mark.parametrize("palavra,n", [("história", 3), ("energia", 4), ("nacional", 4), ("raiz", 2),
                                       ("ainda", 3), ("água", 2), ("quatro", 2), ("informações", 4), ("mais", 1)])
def test_silabas(palavra, n):
    assert clareza.silabas(palavra) == n


def test_paralelismo_panvieira():
    texto = ("Os espinhos são os corações embaraçados com cuidados. As pedras são os corações duros. "
             "Os caminhos são os corações inquietos.")
    p = paralelismo.paralelismos(texto)
    assert p[0]["comum"] == "são os corações" and len(p[0]["instancias"]) == 3


def test_blocos_reconstroem_o_texto():
    texto = "A empresa coleta dados, e o usuário autoriza o uso. Depois, tudo é excluído do servidor."
    assert "".join(b["texto"] for f in analisar(texto)["frases"] for b in f) == texto


@pytest.mark.parametrize("corpo", [{"texto": "..."}, {"texto": "oi", "clave": "x"}, {"texto": "a" * 20001}])
def test_entrada_invalida(corpo):
    assert cliente.post("/api/analisar", json=corpo).status_code == 422


@com_r
def test_r_perfil():
    r = cliente.post("/api/estatistica", json={"texto": "O gato dorme no telhado. O gato come peixe."}).json()
    assert r["frequentes"][0] == {"termo": "gato", "n": 2}
    assert sum(r["frases"]["contagens"]) == 2 and "quanteda" in r["r"]


@com_r
def test_r_comparar_e_dominios():
    d = cliente.post("/api/comparar", json={"a": "A empresa armazena os dados.", "b": "A escola armazena as fotos."}).json()
    assert 0 < d["r"]["cosseno"] < 1
    assert {"armazenar-nom", "armazenar-acu"} <= {p["nome"] for p in d["dominios"]["a"]["predicados"]}


@com_r
def test_r_texto_minimo():
    assert cliente.post("/api/estatistica", json={"texto": "Oi"}).status_code == 200


def test_r_fora_do_ar(monkeypatch):
    monkeypatch.setattr(estatistica, "RSCRIPT", "inexistente")
    assert cliente.post("/api/estatistica", json={"texto": "Oi."}).status_code == 503


def test_palavra_repetida_em_duas_frases_nao_e_paralelismo():
    assert paralelismo.paralelismos("Seus dados serão usados. Você pode pedir os dados agora.") == []


def test_participante_partilhado_liga_os_dois_verbos():
    frase = analisar("A empresa coleta e armazena dados.")["frases"][0]
    assert [b["verbos"] for b in frase if b["caso"] == "ACU"] == [[0, 1]]


def test_gurumatrix_da_gurudev():
    passiva = verbo(analisar("Os dados são tratados pelo operador.", "ciencia.direito"), "tratar")["gurumatrix"]
    ativa = verbo(analisar("O operador trata os dados."), "tratar")["gurumatrix"]
    assert passiva == {"categoria": "paixao", "campo": "ciencia", "posicao": "GuruMatrix[10][2][-][-][-]"}
    assert ativa["posicao"] == "GuruMatrix[9][-][-][-][-]"


def test_todas_as_claves_existem_na_gurudev():
    for clave in verbos.CLAVES:
        verbos.coordenada(clave, False)
