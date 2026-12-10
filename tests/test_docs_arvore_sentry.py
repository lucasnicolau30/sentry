"""A árvore do .sentry na documentação mostra tudo o que o Sentry cria e diz o que vai para o Git."""
from __future__ import annotations

import re
from pathlib import Path

from sentrytest.init_project import GITIGNORE_ENTRIES

ROOT = Path(__file__).resolve().parent.parent
DOCS_PAGE = ROOT / "frontend" / "src" / "components" / "DocsPage.tsx"

LINHA = re.compile(
    r'\{ nome: (t\("(?P<pt>[^"]+)", "(?P<en>[^"]+)"\)(?: \+ "(?P<sufixo>[^"]*)")?|"(?P<fixo>[^"]*)"), nivel: (?P<nivel>\d)'
    r'(?:, onde: "(?P<onde>git|local)")?')


def _pagina() -> str:
    return " ".join(DOCS_PAGE.read_text(encoding="utf-8").split())


def _bloco() -> str:
    texto = DOCS_PAGE.read_text(encoding="utf-8")
    inicio = texto.index("function arvoreSentry(")
    return texto[inicio:texto.index("\n}\n", inicio)]


def _linhas() -> list[dict]:
    """As linhas da árvore, com o caminho completo e a marca (própria ou herdada da pasta)."""
    linhas, pilha = [], []
    for achado in LINHA.finditer(_bloco()):
        nome = (achado.group("fixo") if achado.group("fixo") is not None
                else achado.group("pt") + (achado.group("sufixo") or ""))
        nivel = int(achado.group("nivel"))
        del pilha[nivel:]
        pilha.append({"nome": nome, "onde": achado.group("onde")})
        herdada = next((p["onde"] for p in reversed(pilha) if p["onde"]), None)
        linhas.append({"caminho": "".join(p["nome"] for p in pilha), "nivel": nivel, "onde": herdada,
                       "propria": achado.group("onde")})
    return linhas


def _topo() -> list[str]:
    return [linha["caminho"] for linha in _linhas() if linha["nivel"] == 0]


# cenario: a arvore lista tudo o que o sentry cria em .sentry
def test_arvore_lista_tudo_o_que_o_sentry_cria():
    esperado = {"specs/", "reports/", "slides/", "prompts/", "storage/", "manual/", "generated.json", "training/",
                "video/", "brand.md", "brand/", "sentry.db", "runs/", "test-plans/"}
    assert esperado <= set(_topo()), esperado - set(_topo())
    caminhos = {linha["caminho"] for linha in _linhas()}
    assert {"specs/customer-registration/CASES.md", "manual/secoes/", "manual/fotos/"} <= {
        c.replace("cadastro-de-cliente", "customer-registration") for c in caminhos}
    # a ordem do que já existia: specs antes do manual, e o manual antes do storage ou do video
    topo = _topo()
    assert topo.index("specs/") < topo.index("manual/") and topo.index("storage/") < topo.index("video/")


# cenario: cada item da arvore diz se vai para o git ou fica so na maquina
def test_cada_item_diz_se_vai_para_o_git():
    linhas = _linhas()
    assert linhas
    for i, linha in enumerate(linhas):
        if linha["onde"] is None:   # pasta que mistura itens dos dois tipos: cada filho tem a sua marca
            filhos = [f for f in linhas[i + 1:i + 8] if f["nivel"] == linha["nivel"] + 1 and f["caminho"].startswith(linha["caminho"])]
            assert filhos and all(f["onde"] in ("git", "local") for f in filhos), linha["caminho"]
        else:
            assert linha["onde"] in ("git", "local")
    pagina = _pagina()
    for frase in ("vai para o Git", "só na máquina", "goes to Git", "local only"):
        assert frase in pagina, frase


def _ignoradas() -> list[str]:
    # `pasta/*` sem negacao no init ignora a pasta inteira, como `pasta/`
    # `reports/*` com uma negacao (`!.sentry/reports/latest-*.md`) e' pasta mista, como `manual/`: nao entra aqui
    negadas = [e[1:].rsplit("/", 1)[0] + "/*" for e in GITIGNORE_ENTRIES if e.startswith("!")]
    return [e.removeprefix(".sentry/").removesuffix("*") for e in GITIGNORE_ENTRIES
            if e.startswith(".sentry/") and "*" not in e.removesuffix("/*") and "[" not in e and e not in negadas]


# cenario: o que o init ignora aparece como so na maquina
def test_o_que_o_init_ignora_aparece_como_so_na_maquina():
    por_caminho = {linha["caminho"]: linha["onde"] for linha in _linhas()}
    for entrada in _ignoradas():
        assert por_caminho.get(entrada) == "local", f"{entrada} deveria constar como só na máquina"


# cenario: o que o init nao ignora aparece como vai para o git
def test_o_que_o_init_nao_ignora_aparece_como_vai_para_o_git():
    ignoradas = _ignoradas()
    # o relatório de cada task sobe no push: a pasta reports/ é mista, e a árvore marca esse arquivo como Git
    assert {l["caminho"]: l["onde"] for l in _linhas()}.get("reports/latest-<tarefa>.md") == "git"
    for linha in _linhas():
        if linha["onde"] == "git":
            assert not any(linha["caminho"].startswith(entrada) for entrada in ignoradas), linha["caminho"]
        else:
            # o que consta como só na máquina por padrão está mesmo no .gitignore do init
            if linha["nivel"] == 0 and linha["caminho"] not in ("manual/", "reports/"):
                assert linha["caminho"] in ignoradas, linha["caminho"]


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
