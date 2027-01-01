"""Testes do refino do motor: cada correção tem um caso que a prova e um que a limita.

As frases da prova cega ficam em prova_cega.json, com o gabarito escrito antes de o
motor rodar. Aqui ficam os testes de cada causa corrigida.
"""
import pathlib
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import main
import prova_cega
from grammair import verbos

cliente = TestClient(main.app)


def analisar(texto, clave="geral"):
    r = cliente.post("/api/analisar", json={"texto": texto, "clave": clave})
    assert r.status_code == 200
    return r.json()


def lemas(texto):
    return [v["lema"] for v in analisar(texto)["verbos"]]


def verbo(texto, lema, clave="geral"):
    return next(v for v in analisar(texto, clave)["verbos"] if v["lema"] == lema)


def casos(texto, lema):
    """Pares de caso e núcleo do participante, como na prova cega."""
    doc = main.nlp(texto)
    v = next(x for x in verbos.analisar_verbos(doc) if x["lema"] == lema)
    return {(p["caso"], doc[p["nucleo"]].text.lower() if p["nucleo"] is not None else p["texto"])
            for p in v["participantes"]}


def avisos(texto):
    return [a["trecho"] for a in analisar(texto)["achados"] if a["tipo"] == "regencia"]


# Pronome preso ao verbo por hífen

@pytest.mark.parametrize("texto,lema,esperado", [
    ("Exige-se o consentimento do titular.", "exigir", {("ACU", "consentimento")}),
    ("Coletam-se dados de localização.", "coletar", {("ACU", "dados")}),
    ("Precisa-se de técnicos experientes.", "precisar", {("GEN", "técnicos")}),
])
def test_verbo_com_pronome_preso_por_hifen(texto, lema, esperado):
    assert casos(texto, lema) == esperado


def test_infinitivo_com_pronome_recupera_o_r():
    assert "tratar" in lemas("O médico quer tratá-lo.")


@pytest.mark.parametrize("texto,esperado", [
    ("O e-mail chegou.", ["chegar"]),
    ("O bem-estar importa.", ["importar"]),
])
def test_hifen_sem_pronome_nao_vira_verbo(texto, esperado):
    assert lemas(texto) == esperado


# Lema de forma irregular

@pytest.mark.parametrize("texto,lema", [
    ("O sistema registra o acesso e bloqueia a conta.", "bloquear"),
    ("Prefiro o trem ao ônibus.", "preferir"),
    ("As partes compuseram o litígio por acordo.", "compor"),
    ("Os arquivos foram copiados.", "copiar"),
])
def test_lema_de_forma_irregular(texto, lema):
    assert lema in lemas(texto)


@pytest.mark.parametrize("forma,infinitivo", [("bloqueia", "bloquear"), ("prefiro", "preferir"), ("adiro", "aderir"),
                                              ("durmo", "dormir"), ("compuseram", "compor"), ("compõe", "compor")])
def test_alternancia_chega_a_verbo_conhecido(forma, infinitivo):
    assert verbos._pela_alternancia(forma) == infinitivo


@pytest.mark.parametrize("forma", ["sigo", "copio", "trem", "livro", "ao"])
def test_alternancia_nao_inventa_verbo(forma):
    assert verbos._pela_alternancia(forma) is None


def test_substantivo_em_ado_nao_ganha_infinitivo():
    assert lemas("O aprendizado foi lento.") == []


# Pretérito que o modelo lê como nome

@pytest.mark.parametrize("texto,esperado", [
    ("A vítima processou o jornal por danos morais.", {("NOM", "vítima"), ("ACU", "jornal"), ("INS", "danos")}),
    ("A secretaria processou o requerimento do autor.", {("NOM", "secretaria"), ("ACU", "requerimento")}),
    ("O hospital onde o réu trabalha processou os dados do paciente.", {("NOM", "hospital"), ("ACU", "dados")}),
])
def test_preterito_lido_como_nome(texto, esperado):
    assert casos(texto, "processar") == esperado


@pytest.mark.parametrize("texto,esperado", [
    ("O museu abriu.", ["abrir"]),
    ("A delegação visitou Moscou ontem.", ["visitar"]),
    ("O réu chegou.", ["chegar"]),
])
def test_nome_que_termina_como_preterito_continua_nome(texto, esperado):
    assert lemas(texto) == esperado


def test_releitura_do_preterito_devolve_o_texto_original():
    texto = "A vítima processou o jornal, e o juiz julgou o caso."
    assert "".join(b["texto"] for f in analisar(texto)["frases"] for b in f) == texto


# Circunstância de tempo e comparação

def test_mes_e_circunstancia_e_nao_participante():
    assert casos("A multa chegou ao escritório em dezembro.", "chegar") == {("NOM", "multa"), ("DAT", "escritório")}
    assert casos("Os turistas chegaram ao hotel à noite.", "chegar") == {("NOM", "turistas"), ("DAT", "hotel")}


def test_mes_como_sujeito_e_lugar_com_em_continuam_participantes():
    assert casos("Dezembro chegou.", "chegar") == {("NOM", "dezembro")}
    assert casos("A empresa investiu em tecnologia.", "investir") == {("NOM", "empresa"), ("LOC", "tecnologia")}


def test_do_que_compara_e_nao_introduz_complemento():
    assert casos("Prefiro café do que chá.", "preferir") == {("NOM", "eu"), ("ACU", "café")}
    assert avisos("Prefiro café do que chá.") == ["Prefiro … do que"]


def test_de_continua_a_introduzir_complemento():
    assert casos("As crianças gostam de histórias.", "gostar") == {("NOM", "crianças"), ("GEN", "histórias")}
    assert avisos("Prefiro o trem ao ônibus.") == []


# Agente da passiva

def test_agente_da_passiva_com_artigo():
    assert casos("Os cookies são armazenados no seu navegador pelo nosso site.", "armazenar") == {
        ("NOM", "site"), ("ACU", "cookies"), ("LOC", "navegador")}


def test_parte_do_dia_na_passiva_nao_e_agente():
    assert casos("O pacote foi entregue pela manhã.", "entregar") == {("ACU", "pacote")}


def test_por_sem_artigo_na_passiva_nao_e_agente():
    v = verbo("O nome foi aprovado por unanimidade.", "aprovar")
    assert {(p["caso"], p["nome"]) for p in v["participantes"]} == {("ACU", "nome"), ("INS", "unanimidade")}
    assert "agente" in {a["tipo"] for a in analisar("O nome foi aprovado por unanimidade.")["achados"]}


# Sujeito posposto que é objeto

def test_segundo_sujeito_depois_do_verbo_e_objeto():
    assert casos("Depois do filme, o diretor revelou o segredo aos amigos.", "revelar") == {
        ("NOM", "diretor"), ("ACU", "segredo"), ("DAT", "amigos")}


def test_sujeitos_coordenados_continuam_sujeitos():
    assert casos("O diretor e o produtor revelaram o segredo.", "revelar") == {
        ("NOM", "diretor"), ("NOM", "produtor"), ("ACU", "segredo")}


def test_se_com_termo_posposto():
    assert casos("Não se admitem recursos contra a decisão.", "admitir") == {("ACU", "recursos")}
    assert casos("Aqui se vendem casas.", "vender") == {("ACU", "casas")}


@pytest.mark.parametrize("texto,lema,quem", [
    ("Queixou-se a vítima ao delegado.", "queixar", "vítima"),
    ("Arrependeu-se o réu do crime.", "arrepender", "réu"),
])
def test_se_que_faz_parte_do_verbo_mantem_quem_faz(texto, lema, quem):
    obtido = casos(texto, lema)
    assert ("NOM", quem) in obtido and ("ACU", quem) not in obtido


def test_se_reflexivo_mantem_o_sujeito():
    assert casos("O usuário se cadastra na plataforma.", "cadastrar") == {("NOM", "usuário"), ("LOC", "plataforma")}


# Coordenação na passiva e sujeito partilhado

def test_participio_coordenado_divide_o_auxiliar():
    texto = "Os dados foram copiados e apagados pelo técnico."
    assert verbo(texto, "apagar")["passiva"] is True
    assert casos(texto, "apagar") == {("NOM", "técnico"), ("ACU", "dados")}


@pytest.mark.parametrize("texto,lema,esperado", [
    ("A empresa tinha copiado e apagado os dados.", "apagar", {("NOM", "empresa")}),
    ("Os dados foram copiados e o técnico saiu.", "sair", {("NOM", "técnico")}),
])
def test_participio_ativo_e_verbo_com_sujeito_proprio_nao_viram_passiva(texto, lema, esperado):
    assert verbo(texto, lema)["passiva"] is False
    assert casos(texto, lema) == esperado


def test_o_que_se_divide_e_o_sujeito_e_nao_o_agente():
    assert casos("O relatório foi escrito pela equipe e agradou o cliente.", "agradar") == {
        ("NOM", "relatório"), ("ACU", "cliente")}
    assert casos("A empresa coletou os dados e foi multada.", "multar") == {("ACU", "empresa")}


def test_sujeito_da_ativa_continua_partilhado():
    assert casos("A equipe escreveu o relatório e agradou o cliente.", "agradar") == {
        ("NOM", "equipe"), ("ACU", "cliente")}


# Forma que parece verbo e não é

def test_adjetivo_em_ar_nao_e_verbo_nem_participante():
    texto = "O tribunal converteu a prisão em medida cautelar."
    assert lemas(texto) == ["converter"]
    assert casos(texto, "converter") == {("NOM", "tribunal"), ("ACU", "prisão"), ("LOC", "medida")}


def test_infinitivo_de_verbo_conhecido_continua_verbo():
    assert lemas("O juiz mandou o réu falar.") == ["mandar", "falar"]


def test_forma_verbal_com_artigo_e_nome():
    assert lemas("O encarregado responde às solicitações dos titulares.") == ["responder"]
    assert lemas("Os dois grupos combatem uma só ameaça.") == ["combater"]
    assert casos("Os dois grupos combatem uma só ameaça.", "combater") == {("NOM", "grupos"), ("ACU", "ameaça")}


def test_participio_que_modifica_o_nome_continua_verbo():
    texto = "Os dados coletados pelo aplicativo são enviados aos nossos servidores."
    assert casos(texto, "coletar") == {("NOM", "aplicativo"), ("ACU", "dados")}


def test_verbo_conjugado_nao_e_participante():
    assert casos("O paciente que o médico assistiu melhorou.", "assistir") == {("NOM", "médico"), ("ACU", "paciente")}


# Oração relativa

def test_relativo_com_verbo_na_primeira_pessoa_e_objeto():
    assert casos("O filme que assisti era longo.", "assistir") == {("NOM", "eu"), ("ACU", "filme")}
    assert casos("O contrato que assinamos prevê multa.", "assinar") == {("NOM", "nós"), ("ACU", "contrato")}


def test_relativo_sujeito_continua_sujeito():
    assert casos("O filme que estreou ontem era longo.", "estrear") == {("NOM", "filme")}


@pytest.mark.parametrize("texto,trecho", [
    ("As regras que os jogadores obedecem são antigas.", "que os jogadores obedecem"),
    ("O filme que assisti era longo.", "que assisti"),
    ("A cidade em que chegamos é pequena.", "em que chegamos"),
])
def test_regencia_na_oracao_relativa(texto, trecho):
    assert avisos(texto) == [trecho]


@pytest.mark.parametrize("texto", [
    "As ordens a que o soldado desobedeceu eram ilegais.",
    "Toda mulher que gosta de futebol já nasce driblando.",
    "O paciente que o médico assistiu melhorou.",
    "Os jogadores obedecem às regras que o clube aprovou.",
])
def test_regencia_correta_na_oracao_relativa(texto):
    assert avisos(texto) == []


# Dicionário de sentidos

@pytest.mark.parametrize("clave", ["geral", "ciencia.direito"])
def test_responder_a_e_dar_resposta(clave):
    s = verbo("O encarregado responde às solicitações dos titulares.", "responder", clave)["sentidos"]
    assert s["escolhido"]["id"] == "responder-1"


@pytest.mark.parametrize("texto,clave,acepcao", [
    ("A empresa responde pelos danos causados aos usuários.", "geral", "responder-2"),
    ("A paciente respondeu bem ao tratamento.", "geral", "responder-3"),
    ("A paciente respondeu bem ao tratamento.", "ciencia.direito", "responder-3"),
])
def test_responder_por_e_responder_a_tratamento_nao_mudam(texto, clave, acepcao):
    s = verbo(texto, "responder", clave)["sentidos"]
    assert s["escolhido"]["id"] == acepcao and s["base"] == "participantes"


@pytest.mark.parametrize("texto", ["O réu responde a processo criminal.", "O servidor responde a inquérito."])
def test_responder_a_processo_e_ser_responsavel(texto):
    s = verbo(texto, "responder", "ciencia.direito")["sentidos"]
    assert s["escolhido"]["id"] == "responder-2"


@pytest.mark.parametrize("clave", ["geral", "ciencia.direito"])
def test_direito_solto_depois_de_assistir_nao_prova_cabimento(clave):
    s = verbo("O aluno não assiste direito às aulas.", "assistir", clave)["sentidos"]
    assert s["escolhido"]["id"] == "assistir-1" and s["base"] == "participantes"


def test_cabimento_com_sintaxe_propria_continua_reconhecido():
    s = verbo("Assiste à autora o direito de recorrer.", "assistir", "ciencia.direito")["sentidos"]
    assert s["escolhido"]["id"] == "assistir-4" and s["base"] == "participantes"


# Prova cega

ACERTOS = {"privacidade": 24, "juridico": 19, "campos": 14, "sintaxe": 20, "regencia": 17, "armadilha": 14}


def test_prova_cega_nao_regride():
    """Piso de acertos por grupo. O gabarito não muda; se o motor melhorar, suba o piso."""
    itens = prova_cega.rodar(main.nlp)
    assert len(itens) == 120
    placar = prova_cega.placar(itens)
    abaixo = {g: (placar[g]["acertos"], piso) for g, piso in ACERTOS.items() if placar[g]["acertos"] < piso}
    assert not abaixo, f"acertos abaixo do piso (obtido, piso): {abaixo}"
