"""O padrão de nomes do manual vale também para a ajuda, os erros, os modelos do init, o README e o site."""
import re
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.skills import AGENT_GUIDE, SENTRY_CASES

RAIZ = Path(__file__).resolve().parent.parent
ANGULAR = re.compile(r"<(slug|nome|task|tarefa|modulo|módulo|tipo|pedido|url|idioma|versao|name|module|type|language|version|branch)>")
ENTIDADE = re.compile(r"&lt;(slug|nome|task|tarefa|modulo|módulo|tipo|pedido|url|idioma|versao|name|module|type|language|lang|version|branch)&gt;")
SUBCOMANDOS = ["new", "check", "run", "review", "archive", "training", "manual", "slides", "prompts"]


def _ajuda(comando, capsys):
    with pytest.raises(SystemExit):
        cli.main([comando, "-h"])
    return capsys.readouterr().out


# cenario: a ajuda de cada comando mostra o placeholder em maiúscula
def test_a_ajuda_de_cada_comando_mostra_o_placeholder_em_maiuscula(capsys):
    esperado = {"new": "sentry new NOME", "check": "sentry check [NOME]", "run": "[--spec NOME]", "review": "[--spec NOME]",
                "archive": "sentry archive MODULO", "training": "sentry training MODULO", "manual": "sentry manual [MODULO]",
                "slides": "sentry slides MODULO", "prompts": "TIPO"}
    for comando, trecho in esperado.items():
        assert trecho in _ajuda(comando, capsys), comando
    assert "[--specs NOME,NOME]" in _ajuda("archive", capsys)


# cenario: a ajuda não traz placeholder entre sinais de menor e maior
def test_a_ajuda_nao_traz_placeholder_entre_sinais_de_menor_e_maior(capsys):
    for comando in SUBCOMANDOS:
        saida = _ajuda(comando, capsys)
        assert not ANGULAR.search(saida), (comando, ANGULAR.search(saida).group(0))
        assert "A,B,C" not in saida, comando


# cenario: as mensagens de erro citam o placeholder em maiúscula
def test_as_mensagens_de_erro_citam_o_placeholder_em_maiuscula(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    cli.main(["init"])
    capsys.readouterr()
    with pytest.raises(SystemExit):
        cli.main(["review", "--task", "t", "--spec", "a", "--spec", "b"])
    erro = capsys.readouterr()
    assert "--spec NOME,NOME" in erro.out + erro.err
    assert "--spec a,b" not in erro.out + erro.err
    cli.main(["run"])
    saida = capsys.readouterr()
    texto = saida.out + saida.err
    assert not ANGULAR.search(texto), ANGULAR.search(texto).group(0)


# cenario: os modelos que o init grava usam o placeholder em maiúscula
@pytest.mark.parametrize("modelo", [AGENT_GUIDE, SENTRY_CASES], ids=["guia", "skill"])
def test_os_modelos_que_o_init_grava_usam_o_placeholder_em_maiuscula(modelo):
    achado = ANGULAR.search(modelo)
    assert not achado, achado.group(0)
    assert "A,B,C" not in modelo


# cenario: o README e o site usam o placeholder em maiúscula
def test_o_readme_e_o_site_usam_o_placeholder_em_maiuscula():
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    site = (RAIZ / "frontend" / "src" / "components" / "DocsPage.tsx").read_text(encoding="utf-8")
    for nome, texto in (("README.md", readme), ("DocsPage.tsx", site)):
        assert not ANGULAR.search(texto), (nome, ANGULAR.search(texto).group(0))
        assert not ENTIDADE.search(texto), (nome, ENTIDADE.search(texto).group(0))
        assert "A,B,C" not in texto, nome
    assert "[--specs NAME,NAME]" in readme
    assert "[--specs NOME,NOME]" in site and "[--specs NAME,NAME]" in site
