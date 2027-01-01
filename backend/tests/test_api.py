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


def sentido(texto, lema, clave="geral"):
    return verbo(analisar(texto, clave), lema)["sentidos"]


@pytest.mark.parametrize("clave", ["geral", "arte", "ciencia.saude", "ciencia.direito"])
def test_participantes_valem_mais_que_a_clave(clave):
    s = sentido("O médico trata o paciente.", "tratar", clave)
    assert s["base"] == "participantes" and s["escolhido"]["id"] == "tratar-3"
    assert s["escolhido"]["sinais"] == ["O médico", "o paciente"] and s["sustentadas"] == []


def test_lema_inventado_pelo_modelo_e_corrigido():
    for texto in ("O estudante assiste à palestra.", "O estudante assistia à palestra sobre o tema."):
        assert verbo(analisar(texto), "assistir")


def test_clave_sugere_quando_a_frase_nao_decide():
    direito = sentido("Ela representa Ana.", "representar", "ciencia.direito")
    arte = sentido("Ela representa Ana.", "representar", "arte")
    assert direito["base"] == arte["base"] == "clave"
    assert direito["escolhido"]["clave"] == "ciencia.direito" and arte["escolhido"]["clave"] == "arte"


def test_clave_desempata_acepcoes_compativeis():
    frase = "A empresa trata os dados."
    juridico = sentido(frase, "tratar", "ciencia.direito")
    assert juridico["base"] == "desempate" and juridico["escolhido"]["clave"] == "ciencia.direito"
    assert sentido(frase, "tratar", "ciencia.tecnologia")["escolhido"]["clave"] == "ciencia.tecnologia"
    sem_campo = sentido(frase, "tratar", "arte")
    assert sem_campo["base"] == "ambiguo" and len(sem_campo["possiveis"]) == 2


def test_duas_acepcoes_na_mesma_clave():
    amparo = sentido("O advogado assiste o réu.", "assistir", "ciencia.direito")
    cabimento = sentido("Assiste ao réu o direito de defesa.", "assistir", "ciencia.direito")
    assert amparo["escolhido"]["id"] == "assistir-3"
    assert cabimento["escolhido"]["id"] == "assistir-4"
    invertida = sentido("Ao réu assiste o direito de defesa.", "assistir", "ciencia.direito")
    assert invertida["escolhido"]["id"] == "assistir-4"


def test_desempate_preserva_as_acepcoes_sustentadas():
    s = sentido("A empresa trata os dados.", "tratar", "ciencia.direito")
    assert [a["id"] for a in s["sustentadas"]] == ["tratar-6"]
    assert s["sustentadas"][0]["sinais"] == s["escolhido"]["sinais"] == ["os dados"]
    assert all(a["sinais"] == [] for a in s["outros"])
    # A clave troca a preferência, mas não o conjunto que a frase sustenta
    t = sentido("A empresa trata os dados.", "tratar", "ciencia.tecnologia")
    assert {s["escolhido"]["id"], "tratar-6"} == {t["escolhido"]["id"], t["sustentadas"][0]["id"]}


@pytest.mark.parametrize("texto,acepcao", [
    ("O aluno assiste ao filme sobre o direito penal.", "assistir-1"),
    ("O estudante assiste à palestra sobre a razão humana.", "assistir-1"),
    ("O advogado assiste o réu que reivindica o direito à defesa.", "assistir-3"),
    ("O aluno de direito assiste à aula.", "assistir-1"),
    ("O médico assiste o paciente, e o direito garante isso.", "assistir-2"),
    ("Assiste ao réu o direito de defesa.", "assistir-4"),
    ("Assiste razão ao autor.", "assistir-4"),
    ("Não lhe assiste razão.", "assistir-4"),
])
@pytest.mark.parametrize("clave", ["geral", "ciencia.direito"])
def test_cabimento_exige_sintaxe(texto, acepcao, clave):
    s = sentido(texto, "assistir", clave)
    assert s["escolhido"] and s["escolhido"]["id"] == acepcao and s["base"] == "participantes"


def test_ambiguidade_declarada():
    s = sentido("Ela constituiu aquilo.", "constituir", "ciencia.direito")
    assert s["base"] == "ambiguo" and s["escolhido"] is None and len(s["possiveis"]) == 3


def test_dicionario_de_sentidos_consistente():
    ids = [a["id"] for lista in verbos.SENTIDOS["verbos"].values() for a in lista]
    assert len(set(ids)) == len(ids)
    for v, lista in verbos.SENTIDOS["verbos"].items():
        assert lista[0]["clave"] == "geral"
        for a in lista:
            assert a["id"].startswith(f"{v}-") and a["clave"] in verbos.CLAVES and a["sentido"]
            assert set(a.get("sinais", {})) <= {"NOM", "ACU", "DAT", "GEN", "INS", "LOC", "ABL", "prep"}


REGENCIA_A_CONFERIR = [
    "O cliente aderiu o contrato.", "O plano consiste de três fases.", "O filho desobedeceu o pai.",
    "O motorista obedece o regulamento.", "O tutor assistiu o filme.", "A mudança implica em custos.",
    "O juiz procedeu o julgamento.", "A empresa chegou na cidade.",
    "O navio chegou em Natal.",
]
REGENCIA_CORRETA = [
    "O cliente aderiu ao contrato.", "O plano consiste em três fases.", "O resultado depende do juiz.",
    "O aluno gosta de música.", "O motorista obedece ao regulamento.", "O tutor assistiu ao filme.",
    "O médico assiste o paciente.", "A mudança implica custos.", "O professor implica com o aluno.",
    "O depoimento implicou o deputado em fraude.", "O juiz procedeu à análise.",
    "O documento procede de Brasília.", "A empresa chegou em dezembro.", "A empresa chegou em 2026.",
    "A empresa chegou à cidade.", "O primo chegou no Natal.", "O pedido chegou em Dezembro.",
]


@pytest.mark.parametrize("texto", REGENCIA_A_CONFERIR)
def test_regencia_a_conferir(texto):
    achados = [a for a in analisar(texto)["achados"] if a["tipo"] == "regencia"]
    assert len(achados) == 1 and "sentido aqui" in achados[0]["explicacao"]


@pytest.mark.parametrize("texto", REGENCIA_CORRETA)
def test_regencia_correta(texto):
    assert not [a for a in analisar(texto)["achados"] if a["tipo"] == "regencia"]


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
