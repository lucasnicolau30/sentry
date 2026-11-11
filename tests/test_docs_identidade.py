"""Os documentos explicam o `brand.md`, o estilo de texto e as flags novas, sem divergir do código.

A lista de tokens vem de `brand.CHAVES` e as flags, do parser da própria CLI: a fonte da verdade é o código.
"""
import argparse
from pathlib import Path

import pytest

from sentrytest.application.brand import CHAVES
from sentrytest.cli import build_parser
from sentrytest.skills import AGENT_GUIDE

ROOT = Path(__file__).resolve().parent.parent
DOCS_PAGE = ROOT / "frontend" / "src" / "components" / "DocsPage.tsx"


def _texto(nome: str) -> str:
    if nome == "guia do skills.py":
        return AGENT_GUIDE
    caminho = DOCS_PAGE if nome == "DocsPage.tsx" else ROOT / nome
    return caminho.read_text(encoding="utf-8")


def _flags_de(comando: str) -> set[str]:
    parser = build_parser()
    for acao in parser._subparsers._group_actions:
        if isinstance(acao, argparse._SubParsersAction):
            return {opcao for a in acao.choices[comando]._actions for opcao in a.option_strings}
    return set()


@pytest.mark.parametrize("nome", ["README.md", "README.pt.md", "AGENT-SENTRY.md", "guia do skills.py"])
# cenario: todo token do brand.md aparece nos READMEs e no guia do agente
def test_todo_token_do_brand_md_aparece_nos_readmes_e_no_guia_do_agente(nome: str):
    texto = _texto(nome)
    faltando = [chave for chave in CHAVES if f"`{chave}`" not in texto]
    assert not faltando, f"{nome} não cita os tokens: {', '.join(faltando)}"


@pytest.mark.parametrize("nome", ["README.md", "README.pt.md", "AGENT-SENTRY.md", "DocsPage.tsx"])
# cenario: as flags novas aparecem nos quatro documentos
def test_as_flags_novas_aparecem_nos_quatro_documentos(nome: str):
    assert "--app-url" in _flags_de("init") and "--render" in _flags_de("slides")
    texto = _texto(nome)
    assert "--app-url" in texto and "--render" in texto, f"{nome} não cita --app-url e --render"


# cenario: a aba de videos ganha a secao de identidade em portugues e em ingles
def test_a_aba_de_videos_ganha_a_secao_de_identidade_em_portugues_e_em_ingles():
    pagina = _texto("DocsPage.tsx")
    assert pagina.count('id: "identidade"') == 2  # a navegação de cada idioma
    corpo = pagina[pagina.index('<h2 id="identidade"'):pagina.index('<h2 id="onde-ficam"')]
    pt, en = corpo.split(") : (", 1)
    for trecho in (pt, en):
        assert ".sentry/brand.md" in trecho and "sentry slides" in trecho and "sentry prompts eject" in trecho
