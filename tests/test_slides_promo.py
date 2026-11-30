import json
from pathlib import Path

import pytest

from sentrytest.application import prompts, slides, slides_render

ROTEIRO = {"base": "http://localhost:9", "titulo": "Uso", "passos": [
    {"titulo": "Entrar", "fala": "Abra a tela.", "acao": {"ir": "/"}},
    {"titulo": "Senha", "fala": "Digite a senha.", "acao": {"digitar": "#s", "valor": "${SENHA_X}"}},
]}


def _roteiro(root: Path):
    pasta = root / ".sentry" / "training"
    pasta.mkdir(parents=True)
    (pasta / "uso.json").write_text(json.dumps(ROTEIRO), encoding="utf-8")


# cenario: esqueleto promocional tem a estrutura fixa
def test_esqueleto_promo_tem_capa_e_quatro_secoes_sem_passos(tmp_path):
    arquivo, criado = slides.sincronizar(tmp_path, "uso", "pt", "promo")
    texto = arquivo.read_text(encoding="utf-8")
    assert criado and arquivo.name == "uso-promo.md"
    assert [linha for linha in texto.splitlines() if linha.startswith("## ")] == [
        "## Problema", "## Solução", "## Prova", "## Chamada"]
    assert ":::passos" not in texto
    deck = slides.ler_deck(texto)
    assert deck.tipo == "promo" and deck.slides_esperados == 5


# cenario: o deck de ensino continua o mesmo
def test_deck_de_ensino_segue_com_passos_e_nome_de_antes(tmp_path):
    _roteiro(tmp_path)
    arquivo, _ = slides.sincronizar(tmp_path, "uso", "pt")
    texto = arquivo.read_text(encoding="utf-8")
    assert arquivo.name == "uso.md" and ":::passos" in texto
    assert slides.ler_deck(texto).tipo == "ensino"


# cenario: tipo desconhecido é recusado
def test_tipo_desconhecido_e_recusado_e_nada_e_criado(tmp_path):
    with pytest.raises(ValueError, match="ensino, promo"):
        slides.sincronizar(tmp_path, "uso", "pt", "curso")
    assert not (tmp_path / ".sentry").exists()


# cenario: prompt promocional usa o briefing
def test_prompt_promo_traz_o_briefing_e_nao_o_texto_de_passos(tmp_path):
    (tmp_path / ".sentry").mkdir()
    (tmp_path / ".sentry" / "promo.md").write_text("Somos a ferramenta que prova o que o agente fez.", encoding="utf-8")
    arquivo, _ = slides.sincronizar(tmp_path, "uso", "pt", "promo")
    pedido = slides_render.montar_prompt(tmp_path, "uso", "pt", arquivo.read_text(encoding="utf-8"),
                                         Path(".sentry/slides/uso-promo-pt.html"), "promo")
    assert "ferramenta que prova o que o agente fez" in pedido
    assert "## Problema" in pedido and "slides promocionais" in pedido
    assert "item numerado" not in pedido


def test_template_promo_e_ejetavel_e_valido():
    assert "slides.promo" in prompts.TIPOS["slides"]
    assert prompts.erros_do_template("slides.promo", prompts.texto_do_pacote("slides.promo"), "pacote") == []


def test_deck_com_tipo_desconhecido_no_topo_e_recusado_com_arquivo_e_linha():
    with pytest.raises(ValueError, match=r"deck\.md:1: tipo de slides desconhecido: 'curso'"):
        slides.ler_deck("---\nmodulo: uso\ntipo: curso\n---\n# Titulo\n", "deck.md")


def test_cli_recusa_tipo_desconhecido(tmp_path, monkeypatch, capsys):
    from sentrytest import cli
    monkeypatch.chdir(tmp_path)
    assert cli.main(["slides", "uso", "--type", "curso"]) == cli.EXIT_INFRA
    assert "ensino, promo" in capsys.readouterr().out


def test_cli_cria_o_deck_promo_sem_roteiro(tmp_path, monkeypatch, capsys):
    from sentrytest import cli
    monkeypatch.chdir(tmp_path)
    assert cli.main(["slides", "uso", "--type", "promo"]) == cli.EXIT_OK
    assert (tmp_path / ".sentry" / "slides" / "uso-promo.md").is_file()


# cenario: slides não têm mais --photo
def test_slides_recusa_a_flag_fotos(tmp_path, monkeypatch, capsys):
    from sentrytest import cli
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as saida:
        cli.main(["slides", "uso", "--photo"])
    assert saida.value.code != 0
    assert "--photo" in capsys.readouterr().err
