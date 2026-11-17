"""`.sentry/brand.md`: a identidade do projeto, lida por todas as saídas de apresentação.

Os tokens (cores, fontes, logo, idioma, limite de palavras) ficam num bloco `---` no topo, uma
`chave: valor` por linha, com chaves em português. O resto do arquivo é prosa de direção, de quem
escreve: o Sentry nunca a toca. O `check` só valida o que está preenchido; quem exige os cinco
tokens obrigatórios é o comando que os usa (os slides), via `tokens_ausentes_para_slides`.

O arquivo nasce no `sentry init` e, com `--app-url`, os tokens vazios são preenchidos com o que o
app no ar declara. Um token já escrito nunca é sobrescrito.
"""
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from .promo import IDIOMAS

ARQUIVO = Path(".sentry") / "brand.md"
ORIGEM = ARQUIVO.as_posix()

CORES = ("cor_fundo", "cor_texto", "cor_acento", "cor_info", "cor_sucesso", "cor_atencao")
FONTES = ("fonte_titulo", "fonte_corpo")
CHAVES = ("nome", "logo", "idioma", "limite_palavras", "evitar", *CORES, *FONTES)
OBRIGATORIOS_DOS_SLIDES = ("cor_fundo", "cor_texto", "cor_acento", "fonte_titulo", "fonte_corpo")

DESCRICOES = {
    "nome": "o nome do produto, como aparece na capa e no cabeçalho",
    "logo": "endereço (http) ou caminho do logo, em PNG ou JPEG",
    "idioma": "idioma padrão dos textos: pt ou en",
    "limite_palavras": "palavras por frase de procedimento (inteiro, 1 ou mais); sugestão: 20",
    "evitar": "termos que o projeto proíbe nos textos, separados por vírgula; somam-se à lista padrão",
    "cor_fundo": "cor de fundo das telas e dos slides, em #RGB ou #RRGGBB",
    "cor_texto": "cor do texto sobre o fundo",
    "cor_acento": "a cor de destaque do app: botões, números, o cursor do vídeo",
    "cor_info": "cor dos avisos informativos",
    "cor_sucesso": "cor dos avisos de conclusão",
    "cor_atencao": "cor dos avisos de atenção",
    "fonte_titulo": "família tipográfica dos títulos",
    "fonte_corpo": "família tipográfica do texto corrido",
}

TITULO_DA_DIRECAO = "# Direção da identidade"
_COMENTARIO_HTML = re.compile(r"<!--.*?-->", re.S)
_HEX = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")
_INTEIRO = re.compile(r"-?\d+")
_FRONT_MATTER = "---"
FAMILIAS_GENERICAS = frozenset({"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui",
                                "ui-serif", "ui-sans-serif", "ui-monospace", "ui-rounded", "emoji", "math"})

# O que a página declara de si: o fundo, o texto e a família do título e do corpo. O nome, a cor de
# acento e o logo vêm da leitura de identidade do manual (`manual.IDENTIDADE_JS`).
TEMA_JS = """
() => {
  const rgb = (css) => {
    const tela = document.createElement("canvas");
    tela.width = tela.height = 1;
    const ctx = tela.getContext("2d");
    ctx.fillStyle = css;
    ctx.fillRect(0, 0, 1, 1);
    const d = ctx.getImageData(0, 0, 1, 1).data;
    return d[3] === 255 ? [d[0], d[1], d[2]] : null;
  };
  const familia = (el) => (getComputedStyle(el).fontFamily.split(",")[0] || "").trim().replace(/^["']|["']$/g, "");
  let fundo = null;
  for (const el of [document.body, document.documentElement]) {
    fundo = rgb(getComputedStyle(el).backgroundColor);
    if (fundo) break;
  }
  const titulo = document.querySelector("h1, h2");
  return {
    fundo: fundo || [255, 255, 255],
    texto: rgb(getComputedStyle(document.body).color),
    fonte_titulo: titulo ? familia(titulo) : "",
    fonte_corpo: familia(document.body),
  };
}
"""


@dataclass
class Entrada:
    linha: int
    chave: str
    valor: str
    entre_aspas: bool


@dataclass
class Brand:
    """O `brand.md` lido: os tokens preenchidos, a prosa e, para a validação, cada linha do topo."""
    tokens: dict[str, str] = field(default_factory=dict)
    corpo: str = ""
    entradas: list[Entrada] = field(default_factory=list)
    fim: int | None = None  # a linha (1 a partir do topo) do `---` que fecha o bloco; None sem bloco

    @property
    def prosa(self) -> str:
        """A prosa de direção sem os comentários HTML e sem o título que o `init` põe: vazia no esqueleto."""
        texto = _COMENTARIO_HTML.sub("", self.corpo)
        return "\n".join(l for l in texto.splitlines() if l.strip() != TITULO_DA_DIRECAO).strip()

    @property
    def evitar(self) -> list[str]:
        """Os termos do token `evitar`, sem espaços nas pontas e sem itens vazios."""
        return [item.strip() for item in self.tokens.get("evitar", "").split(",") if item.strip()]

    @property
    def limite_palavras(self) -> int | None:
        valor = self.tokens.get("limite_palavras", "")
        return int(valor) if _INTEIRO.fullmatch(valor) else None


def _erro(linha: int, mensagem: str) -> ValueError:
    return ValueError(f"{ORIGEM}:{linha}: {mensagem}")


def _desaspar(bruto: str) -> tuple[str, bool]:
    bruto = bruto.strip()
    if len(bruto) >= 2 and bruto[0] == bruto[-1] and bruto[0] in "\"'":
        return bruto[1:-1], True
    return bruto, False


def ler(texto: str) -> Brand:
    """Lê o bloco `---` do topo. Sem ele o arquivo é só prosa: nenhum token, nenhum erro."""
    linhas = texto.splitlines()
    if not linhas or linhas[0].strip() != _FRONT_MATTER:
        return Brand(corpo=texto)
    entradas: list[Entrada] = []
    for n, linha in enumerate(linhas[1:], start=2):
        if linha.strip() == _FRONT_MATTER:
            tokens = {e.chave: e.valor for e in entradas if e.chave in CHAVES and e.valor.strip()}
            return Brand(tokens=tokens, corpo="\n".join(linhas[n:]), entradas=entradas, fim=n)
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        chave, separador, valor = linha.partition(":")
        if not separador or not chave.strip():
            raise _erro(n, f'esperava "chave: valor", achei "{linha.strip()}"')
        valor, entre_aspas = _desaspar(valor)
        entradas.append(Entrada(n, chave.strip(), valor, entre_aspas))
    raise _erro(len(linhas), 'o bloco "---" do topo não foi fechado')


def erros_do_brand(brand: Brand) -> list[str]:
    """Só o que está preenchido é validado: token sem valor é ignorado."""
    erros = []
    for e in brand.entradas:
        base = f"{ORIGEM}:{e.linha}: {e.chave}"
        if e.chave not in CHAVES:
            erros.append(f"{ORIGEM}:{e.linha}: chave desconhecida '{e.chave}'; use uma de: {', '.join(CHAVES)}")
        elif e.entre_aspas and not e.valor.strip():
            erros.append(f"{base}: o valor está vazio; apague as aspas para deixar o token ausente")
        elif not e.valor.strip():
            continue
        elif e.chave in CORES and not _HEX.fullmatch(e.valor):
            erros.append(f"{base}: '{e.valor}' não é uma cor; use #RGB ou #RRGGBB")
        elif e.chave == "idioma" and e.valor not in IDIOMAS:
            erros.append(f"{base}: '{e.valor}' não é um idioma; use {' ou '.join(IDIOMAS)}")
        elif e.chave == "evitar" and any(not item.strip() for item in e.valor.split(",")):
            erros.append(f"{base}: há um item vazio na lista; separe os termos com vírgula, sem vírgula sobrando")
        elif e.chave == "limite_palavras" and not (_INTEIRO.fullmatch(e.valor) and int(e.valor) >= 1):
            erros.append(f"{base}: '{e.valor}' não vale; o limite deve ser um inteiro maior ou igual a 1")
    return erros


def validar_brand(root: Path) -> list[str]:
    """Os erros do `.sentry/brand.md`, para o `sentry check`. Sem o arquivo, não há o que validar."""
    caminho = root / ARQUIVO
    if not caminho.is_file():
        return []
    try:
        return erros_do_brand(ler(caminho.read_bytes().decode("utf-8")))
    except ValueError as erro:
        return [str(erro)]


def carregar(root: Path) -> Brand | None:
    """O brand do projeto; None quando não há `.sentry/brand.md`. Levanta ValueError se o bloco do topo está malformado."""
    caminho = root / ARQUIVO
    if not caminho.is_file():
        return None
    return ler(caminho.read_bytes().decode("utf-8"))


def normalizar_cor(valor: str) -> str:
    """`#RGB` ou `#RRGGBB`, em qualquer caixa, como `#rrggbb` minúsculo."""
    cor = valor.strip().lower()
    return "#" + "".join(digito * 2 for digito in cor[1:]) if len(cor) == 4 else cor


def rgb(valor: str) -> tuple[int, int, int]:
    cor = normalizar_cor(valor)
    return int(cor[1:3], 16), int(cor[3:5], 16), int(cor[5:7], 16)


def tokens_ausentes_para_slides(brand: Brand | None) -> list[str]:
    """Os tokens obrigatórios dos slides que faltam (ou sem valor), na ordem de `OBRIGATORIOS_DOS_SLIDES`."""
    tokens = brand.tokens if brand else {}
    return [chave for chave in OBRIGATORIOS_DOS_SLIDES if not tokens.get(chave)]


def esqueleto() -> str:
    """O `brand.md` que o `init` cria: os 12 tokens sem valor, cada um com o seu comentário."""
    linhas = [
        _FRONT_MATTER,
        "# A identidade do projeto, lida por promo, training, manual e slides.",
        "# Preencha à mão ou rode `sentry init --app-url <url>` para ler o app no ar.",
        "# Token sem valor é ignorado, e o Sentry nunca sobrescreve um valor que você escreveu.",
        f"# Obrigatórios para os slides: {', '.join(OBRIGATORIOS_DOS_SLIDES)}.",
        "",
    ]
    for chave in CHAVES:
        linhas += [f"# {DESCRICOES[chave]}", f"{chave}:"]
    linhas += [
        _FRONT_MATTER,
        "",
        TITULO_DA_DIRECAO,
        "",
        "<!-- Escreva aqui, em prosa, o tom de voz, o que evitar e o glossário: um termo por conceito. -->",
        "",
    ]
    return "\n".join(linhas)


def _linha_do_token(chave: str, valor: str) -> str:
    return f"{chave}: {' '.join(valor.split())}"


def preencher(texto: str, valores: dict[str, str]) -> tuple[str, list[str]]:
    """O texto com os tokens vazios preenchidos por `valores`, e as chaves que foram preenchidas.

    Um token com valor fica como está. O resto do arquivo (comentários, prosa, ordem das linhas e o
    fim de linha de cada uma) é preservado.
    """
    brand = ler(texto)
    novos = {chave: valores[chave] for chave in CHAVES if valores.get(chave, "").strip() and chave not in brand.tokens}
    if not novos:
        return texto, []
    if brand.fim is None:
        bloco = [_FRONT_MATTER, *(_linha_do_token(c, v) for c, v in novos.items()), _FRONT_MATTER]
        return "\n".join(bloco) + "\n" + texto, list(novos)
    linhas = texto.splitlines(keepends=True)
    sem_linha = dict(novos)
    for e in brand.entradas:
        if e.chave in sem_linha:
            original = linhas[e.linha - 1]
            fim_de_linha = original[len(original.rstrip("\r\n")):]
            linhas[e.linha - 1] = _linha_do_token(e.chave, sem_linha.pop(e.chave)) + fim_de_linha
    if sem_linha:
        fecho = linhas[brand.fim - 1]
        fim_de_linha = fecho[len(fecho.rstrip("\r\n")):] or "\n"
        linhas[brand.fim - 1:brand.fim - 1] = [_linha_do_token(c, v) + fim_de_linha for c, v in sem_linha.items()]
    return "".join(linhas), list(novos)


def preencher_arquivo(root: Path, valores: dict[str, str]) -> list[str]:
    """Preenche os tokens vazios do `.sentry/brand.md`; devolve as chaves preenchidas e só grava se houve alguma."""
    caminho = root / ARQUIVO
    texto = caminho.read_bytes().decode("utf-8") if caminho.is_file() else esqueleto()
    novo, preenchidas = preencher(texto, valores)
    if preenchidas:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_bytes(novo.encode("utf-8"))
    return preenchidas


def validar_url(url: str) -> str:
    partes = urlparse(url)
    if partes.scheme not in ("http", "https") or not partes.netloc:
        raise ValueError(f"o endereço do app deve começar com http:// ou https://; recebi {url!r}")
    return url


def _hex(cor) -> str:
    return "#{:02x}{:02x}{:02x}".format(*cor)


def _familia(nome: str) -> str:
    """O nome da família, ou vazio quando a página só declara uma genérica (serif, system-ui...)."""
    nome = (nome or "").strip()
    return "" if nome.lower() in FAMILIAS_GENERICAS else nome


def valores_do_app(lido: dict, tema: dict, url: str) -> dict[str, str]:
    """Os tokens que a página declara. O que a página não declara fica de fora: não se inventa valor."""
    valores = {
        "nome": lido.get("nome") or urlparse(url).hostname or "",
        "cor_acento": _hex(lido["cor"]) if lido.get("cor") else "",
        "logo": lido.get("logo") or "",
        "cor_fundo": _hex(tema["fundo"]) if tema.get("fundo") else "",
        "cor_texto": _hex(tema["texto"]) if tema.get("texto") else "",
        "fonte_titulo": _familia(tema.get("fonte_titulo")),
        "fonte_corpo": _familia(tema.get("fonte_corpo")),
    }
    return {chave: valor for chave, valor in valores.items() if valor}


def ler_identidade_do_app(url: str) -> dict[str, str]:
    """Abre o app no Playwright (o mesmo do `manual`) e devolve os tokens que ele declara.

    Tudo que dá para recusar sem abrir o navegador é recusado antes; nada é instalado sozinho.
    """
    from . import manual, training
    validar_url(url)
    if training.sync_playwright is None:
        raise ValueError(f"falta o Playwright do Python; instale com: {training.INSTALAR_PLAYWRIGHT}")
    training.app_responde(url)
    try:
        with training.sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            try:
                pagina = navegador.new_context(ignore_https_errors=True, viewport=training.VIEWPORT).new_page()
                pagina.goto(url, wait_until="networkidle")
                lido = pagina.evaluate(manual.IDENTIDADE_JS)
                tema = pagina.evaluate(TEMA_JS)
            finally:
                navegador.close()
    except training.PlaywrightError as erro:
        raise ValueError(f"a leitura falhou: {training._traduzir_erro(erro, url)}") from None
    return valores_do_app(lido, tema, url)
