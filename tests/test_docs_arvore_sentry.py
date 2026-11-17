"""A página de documentação mostra as pastas dos vídeos na árvore do .sentry e na seção de versionamento."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_PAGE = ROOT / "frontend" / "src" / "components" / "DocsPage.tsx"


def _pagina() -> str:
    return " ".join(DOCS_PAGE.read_text(encoding="utf-8").split())


def _arvore() -> str:
    pagina = _pagina()
    inicio = pagina.index('<TerminalWindow title="tree">')
    return pagina[inicio:pagina.index("</TerminalWindow>", inicio)]


# cenario: a arvore do sentry mostra os videos e so o que vai para o git
def test_arvore_do_sentry_mostra_os_videos_e_so_o_que_vai_para_o_git():
    arvore = _arvore()
    assert "training/" not in arvore.replace("training-", "")      # o roteiro do training fica fora do Git por padrão: não está na árvore
    assert '{t("# o roteiro que gera o treinamento"' not in arvore
    assert '{t("# o roteiro e a composição que geram o promo", "# the script and composition that make the promo")}' in arvore
    assert "├── video/" in arvore
    assert "├── composition/" in arvore and "├── share-copy.txt" in arvore
    assert re.search(r"promo-\{t\(\"pt\", \"en\"\)\}\.mp4", arvore)
    assert re.search(r"training-\{t\(\"cadastro-de-cliente\", \"customer-registration\"\)\}-\{t\(\"pt\", \"en\"\)\}\.mp4", arvore)
    # ao lado dos .mp4, a nota de que podem ser versionados; a pasta de trabalho do brag não entra na árvore
    assert arvore.count('{t("# pode ser versionado", "# can be versioned")}') == 2
    assert "brag-output/" not in arvore
    # a ordem do que já existia não muda: specs, storage e reports continuam na árvore
    assert arvore.index("├── specs/") < arvore.index("├── manual/") < arvore.index("├── storage/")
    assert arvore.index("├── storage/") < arvore.index("├── video/") < arvore.index("└── reports/")


# cenario: a arvore do sentry mostra do manual so o pdf, que vai para o git
def test_arvore_do_sentry_mostra_do_manual_so_o_pdf_que_vai_para_o_git():
    arvore = _arvore()
    assert "├── manual/" in arvore
    assert re.search(r"manual-\{t\(\"pt\", \"en\"\)\}\.pdf", arvore)
    assert '{t("# o manual do usuário, um PDF só", "# the user manual, a single PDF")}' in arvore
    assert "secoes" not in arvore                      # as seções ficam fora do Git por padrão: a árvore só mostra o que vai
    # o manual vem logo depois das specs e antes do que vem a seguir
    assert arvore.index("├── specs/") < arvore.index("├── manual/") < arvore.index("├── storage/")


# cenario: a secao o que fica versionado diz o que vai para o git
def test_secao_de_versionamento_diz_o_que_vai_para_o_git():
    pagina = _pagina()
    trecho = pagina[pagina.index('{t("O que fica versionado", "What gets versioned")}'):]
    trecho = trecho[:trecho.index("<PageFooter")]
    # sem as marcas JSX, o texto corrido de cada idioma
    texto = re.sub(r"<[^>]+>|\{\" \"\}", " ", trecho)
    texto = " ".join(texto.split())
    assert "Os roteiros de vídeo em .sentry/training/ e as seções do manual em .sentry/manual/secoes/ também ficam fora do Git por padrão" in texto
    # os vídeos: uma frase aqui; o detalhe (como versionar, brag-output/, clear) mora na aba Vídeos
    assert re.search(r"Os vídeos em .sentry/video/ ?ficam fora do Git por padrão; para versionar, veja a aba Vídeos", texto)
    assert re.search(r"The videos in .sentry/video/ ?stay out of Git by default; to version them, see the Videos tab", texto)
    assert ".sentry/media/" not in texto
