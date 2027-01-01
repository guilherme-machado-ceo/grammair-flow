"""Robustez da API: textos grandes ou estranhos, falha do R, simultaneidade e sigilo do texto."""
import logging
import shutil
import stat
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

import main
from grammair import estatistica

cliente = TestClient(main.app, raise_server_exceptions=False)
com_r = pytest.mark.skipif(shutil.which(estatistica.RSCRIPT) is None, reason="R não instalado")

POLITICA = ("A empresa coleta e armazena seu nome, seu e-mail e sua localização. Seus dados poderão ser "
            "compartilhados com parceiros comerciais. Você pode pedir a exclusão dos dados a qualquer momento. ")
SEGREDO = "abracadabra"


def analisar(texto, clave="geral"):
    r = cliente.post("/api/analisar", json={"texto": texto, "clave": clave})
    assert r.status_code == 200, r.text[:200]
    return r.json()


def notacoes(texto):
    return [v["notacao"] for v in analisar(texto)["verbos"]]


def texto_devolvido(resposta):
    return "".join(b["texto"] for f in resposta["frases"] for b in f)


# Tamanho e forma do texto

@pytest.mark.parametrize("texto", [
    (POLITICA * 100)[:20000],
    " ".join(f"O gato {v}." for v in ["dorme", "come", "corre", "pula"] * 100),
    ("a empresa coleta dados e o usuário autoriza o uso e o controlador comunica o incidente e " * 230)[:20000],
    "a" * 20000,
], ids=["20 mil caracteres", "400 frases curtas", "frase única enorme", "uma palavra de 20 mil letras"])
def test_texto_no_limite(texto):
    inicio = time.perf_counter()
    resposta = analisar(texto)
    # O AWS Lambda corta em 60 segundos; a folga aqui é larga para não depender da máquina
    assert time.perf_counter() - inicio < 30
    assert texto_devolvido(resposta) == texto


@pytest.mark.parametrize("texto", [
    "A empresa 😀 coleta dados 🚀🔥 do usuário 👍. O titular ❤️ pede a exclusão 🗑️!",
    "Política de privacidade\n\nA empresa coleta dados.\r\nO usuário\nautoriza o uso.\n\n\n- item um\n\tTabulado.",
    "A  empresa   coleta    dados.   O usuário  autoriza.",
    "The company collects and stores your personal data. Die Firma sammelt Daten.",
    "A empresa coleta dados... e depois?! Sim — \"armazena\" (tudo); ok: fim.",
    "Em 2026, 35% dos 1.200 usuários aceitaram 3 termos.",
], ids=["emojis", "quebras de linha", "espaços repetidos", "outro idioma", "pontuação", "números"])
def test_texto_estranho_e_analisado_e_devolvido_igual(texto):
    assert texto_devolvido(analisar(texto)) == texto


def test_emoji_e_quebra_de_linha_nao_escondem_o_verbo():
    assert notacoes("A empresa 😀 coleta dados 🚀.") == ["coletar(NOM: empresa, ACU: dados);"]
    assert notacoes("A empresa coleta dados.\n\nO usuário autoriza o uso.") == [
        "coletar(NOM: empresa, ACU: dados);", "autorizar(NOM: usuário, ACU: uso);"]


def test_quebra_de_linha_e_emoji_antes_de_verbo_homografo():
    for texto in ("A empresa\ncoleta dados.", "A empresa 😀 coleta dados.", "A empresa coleta\ndados."):
        assert notacoes(texto) == ["coletar(NOM: empresa, ACU: dados);"]


def test_homografo_substantivo_continua_substantivo_com_quebra_de_linha():
    for texto in ("A coleta\nde dados depende do usuário.", "A\ncoleta de dados depende do usuário."):
        assert [v["lema"] for v in analisar(texto)["verbos"]] == ["depender"]


# Caixa alta

@pytest.mark.parametrize("texto", [
    "A empresa coleta e armazena os dados pessoais dos usuários.",
    "O controlador deve comunicar o incidente ao titular.",
    "A empresa não se responsabiliza por danos causados por terceiros.",
    "A vítima processou o jornal por danos morais.",
])
def test_caixa_alta_e_lida_como_minuscula(texto):
    alta, baixa = analisar(texto.upper()), analisar(texto)
    assert [v["notacao"] for v in alta["verbos"]] == [v["notacao"] for v in baixa["verbos"]] != []
    assert texto_devolvido(alta) == texto.upper()


def test_trecho_em_caixa_alta_no_meio_do_texto():
    resposta = analisar("CLÁUSULA 5. A Empresa NÃO SE RESPONSABILIZA por danos.")
    assert [v["lema"] for v in resposta["verbos"]] == ["responsabilizar"]
    assert [a for a in resposta["achados"] if a["tipo"] == "sigla"] == []


def test_sigla_isolada_continua_sigla():
    resposta = analisar("A ANPD e o STF decidiram o caso.")
    assert [a["trecho"] for a in resposta["achados"] if a["tipo"] == "sigla"] == ["ANPD", "STF"]
    assert [v["notacao"] for v in resposta["verbos"]] == ["decidir(NOM: anpd, NOM: stf, ACU: caso);"]


# Caracteres invisíveis

@pytest.mark.parametrize("texto", [
    "A empresa\u200b coleta\u200c dados\ufeff.",
    "A\u00a0empresa\u00a0coleta\u202fdados.",
    "A em\u00adpresa coleta dados.",
    "A empresa\x00coleta\x07dados.",
], ids=["largura zero", "espaço rígido", "hífen oculto", "controle"])
def test_caractere_invisivel_nao_atrapalha(texto):
    assert notacoes(texto) == ["coletar(NOM: empresa, ACU: dados);"]


def test_substituto_solto_nao_derruba_a_api():
    corpo = b'{"texto": "A empresa \\ud800 coleta dados.", "clave": "geral"}'
    r = cliente.post("/api/analisar", content=corpo, headers={"Content-Type": "application/json"})
    assert r.status_code == 200
    assert [v["lema"] for v in r.json()["verbos"]] == ["coletar"]


def test_emoji_composto_e_acento_ficam_como_estao():
    texto = "A família 👨‍👩‍👧 lê a política à noite."
    assert texto_devolvido(analisar(texto)) == texto


# Sigilo do texto

@pytest.mark.parametrize("corpo", [
    {"texto": f"{SEGREDO} " * 2000},
    {"texto": f"{SEGREDO}", "clave": "inexistente"},
    {"texto": [SEGREDO]},
    {"texto": "12345", "clave": SEGREDO},
])
def test_erro_de_entrada_nao_devolve_o_texto(corpo):
    r = cliente.post("/api/analisar", json=corpo)
    assert r.status_code == 422
    assert SEGREDO not in r.text
    assert all(set(e) == {"loc", "msg", "type"} for e in r.json()["detail"])


def test_erro_de_entrada_ainda_diz_o_campo():
    r = cliente.post("/api/analisar", json={"texto": "oi", "clave": "x"})
    assert r.json()["detail"][0]["loc"] == ["body", "clave"]
    r = cliente.post("/api/comparar", json={"a": "oi", "b": "..."})
    assert r.json()["detail"][0]["loc"] == ["body", "b"]


def _r_falso(pasta, corpo):
    falso = pasta / "rscript-falso"
    falso.write_text("#!/bin/sh\n" + corpo, encoding="utf-8")
    falso.chmod(falso.stat().st_mode | stat.S_IXUSR)
    return str(falso)


@pytest.mark.parametrize("corpo,motivo", [
    ("cat >&2\nexit 1\n", "o R saiu com código 1"),
    ("cat > /dev/null\necho 'isto não é JSON'\n", "a saída do R não é JSON"),
    ("cat > /dev/null\necho 'Error in perfil(e) : falhou' >&2\nexit 3\n", "o R saiu com código 3, em perfil"),
], ids=["erro com o texto na saída", "saída ilegível", "erro com a chamada"])
def test_falha_do_r_nao_leva_o_texto_ao_log(tmp_path, monkeypatch, caplog, corpo, motivo):
    monkeypatch.setattr(estatistica, "RSCRIPT", _r_falso(tmp_path, corpo))
    with caplog.at_level(logging.DEBUG):
        r = cliente.post("/api/estatistica", json={"texto": f"O {SEGREDO} dorme."})
    assert r.status_code == 503 and SEGREDO not in r.text
    assert SEGREDO not in caplog.text and motivo in caplog.text


def test_r_ausente_e_r_lento_viram_503(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(estatistica, "RSCRIPT", str(tmp_path / "nao-existe"))
    assert cliente.post("/api/estatistica", json={"texto": "O gato dorme."}).status_code == 503
    assert cliente.post("/api/comparar", json={"a": "O gato dorme.", "b": "O cão late."}).status_code == 503
    monkeypatch.setattr(estatistica, "RSCRIPT", _r_falso(tmp_path, "sleep 5\n"))
    monkeypatch.setattr(estatistica, "ESPERA", 0.2)
    assert cliente.post("/api/estatistica", json={"texto": "O gato dorme."}).status_code == 503
    assert "TimeoutExpired" in caplog.text


def test_analise_nao_depende_do_r(monkeypatch):
    monkeypatch.setattr(estatistica, "RSCRIPT", "inexistente")
    assert notacoes("A empresa coleta dados.") == ["coletar(NOM: empresa, ACU: dados);"]


def test_analise_nao_registra_o_texto(caplog):
    with caplog.at_level(logging.DEBUG):
        analisar(f"O {SEGREDO} coleta dados.")
        cliente.post("/api/analisar", json={"texto": f"{SEGREDO} " * 2000})
    assert SEGREDO not in caplog.text


# Estatística em R

@com_r
@pytest.mark.parametrize("texto", ["Ele é. Nós não.", "😀 a", "Oi"])
def test_r_com_texto_sem_palavra_de_conteudo(texto):
    r = cliente.post("/api/estatistica", json={"texto": texto})
    assert r.status_code == 200
    assert r.json()["frequentes"] in ([], [{"termo": "oi", "n": 1}])


@com_r
def test_r_no_limite_cabe_no_tempo_do_lambda():
    texto = (POLITICA * 100)[:20000]
    for rota, corpo in (("/api/estatistica", {"texto": texto}), ("/api/comparar", {"a": texto, "b": texto[:10000]})):
        inicio = time.perf_counter()
        assert cliente.post(rota, json=corpo).status_code == 200
        assert time.perf_counter() - inicio < 30


# Simultaneidade

def test_requisicoes_simultaneas_dao_o_mesmo_resultado():
    verbos = ["coleta", "armazena", "processa", "compartilha", "guarda", "valida", "monitora", "publica"]
    textos = [f"A empresa {v} os dados do usuário {k}. Os dados foram copiados e apagados pelo técnico." * 5
              for k, v in enumerate(verbos * 3)]
    em_fila = [analisar(t) for t in textos]
    with ThreadPoolExecutor(8) as executor:
        juntas = list(executor.map(analisar, textos))
    assert juntas == em_fila
