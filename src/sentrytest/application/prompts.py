"""Os prompts do `promo` e do `training`, em templates `.md` com variáveis `{{nome}}`.

O pacote traz o padrão (`sentrytest/prompts/`); o projeto sobrescreve criando
`.sentry/prompts/<nome>.md`, o que `sentry prompts eject <tipo>` faz copiando o padrão. O Sentry
usa o do projeto se ele existir e, senão, o do pacote. Só `{{nome}}` é variável: o resto do texto,
inclusive chaves soltas, fica como foi escrito.

`{{brand}}`, `{{insumo}}` e `{{estilo}}` já trazem a quebra de linha que os separa do texto antes deles.
`{{brand}}` e `{{insumo}}` ficam vazios quando não há nada a dizer: sem `brand.md` e sem `promo.md` o
prompt é o de antes dos templates, seguido do bloco de estilo do texto (`estilo.py`).
"""
import re
from importlib import resources
from pathlib import Path

from . import brand as brand_md
from . import estilo

PASTA_DE_PROMPTS = Path(".sentry") / "prompts"
ARQUIVO_DO_BRIEFING = Path(".sentry") / "promo.md"

# O que cada template aceita: as obrigatórias precisam estar no texto; as opcionais podem faltar.
VARIAVEIS = {
    "promo.pt": {"obrigatorias": (), "opcionais": ("brand", "insumo", "estilo")},
    "promo.en": {"obrigatorias": (), "opcionais": ("brand", "insumo", "estilo")},
    "training": {"obrigatorias": ("titulo", "gravacao", "duracao", "idioma", "saida", "passos"),
                 "opcionais": ("brand", "estilo")},
    "slides": {"obrigatorias": ("titulo", "idioma", "deck", "saida"), "opcionais": ("brand", "estilo")},
    "slides.promo": {"obrigatorias": ("titulo", "idioma", "deck", "saida"),
                     "opcionais": ("brand", "insumo", "estilo")},
}
TIPOS = {"promo": ("promo.pt", "promo.en"), "training": ("training",), "slides": ("slides", "slides.promo")}

_VARIAVEL = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
_COMENTARIO_HTML = re.compile(r"<!--.*?-->", re.S)

TEXTOS = {
    "pt": {"identidade": "Identidade visual do projeto (.sentry/brand.md): siga estes valores exatamente; "
                         "não invente cor nem fonte fora deles.",
           "direcao": "Direção:", "briefing": "Briefing do projeto (.sentry/promo.md):"},
    "en": {"identidade": "Project identity (.sentry/brand.md): follow these values exactly; "
                         "do not invent colors or fonts outside them.",
           "direcao": "Direction:", "briefing": "Project brief (.sentry/promo.md):"},
}


def _normalizar(texto: str) -> str:
    return texto.replace("\r\n", "\n").rstrip("\n")


def texto_do_pacote(nome: str) -> str:
    return _normalizar(resources.files("sentrytest").joinpath("prompts", f"{nome}.md").read_text(encoding="utf-8"))


def caminho_do_projeto(root: Path, nome: str) -> Path:
    return root / PASTA_DE_PROMPTS / f"{nome}.md"


def ler_template(root: Path, nome: str) -> tuple[str, str]:
    """O template e de onde ele veio: o arquivo do projeto, se existir, senão o do pacote."""
    do_projeto = caminho_do_projeto(root, nome)
    if do_projeto.is_file():
        return _normalizar(do_projeto.read_bytes().decode("utf-8")), do_projeto.relative_to(root).as_posix()
    return texto_do_pacote(nome), f"o template padrão {nome}"


def erros_do_template(nome: str, texto: str, origem: str) -> list[str]:
    aceitas = VARIAVEIS[nome]
    todas = (*aceitas["obrigatorias"], *aceitas["opcionais"])
    erros = []
    for n, linha in enumerate(texto.split("\n"), start=1):
        for variavel in _VARIAVEL.findall(linha):
            if variavel not in todas:
                erros.append(f"{origem}:{n}: variável desconhecida {{{{{variavel}}}}}; "
                             f"aceitas em {nome}: {', '.join('{{' + v + '}}' for v in todas)}")
    usadas = set(_VARIAVEL.findall(texto))
    for variavel in aceitas["obrigatorias"]:
        if variavel not in usadas:
            erros.append(f"{origem}: falta a variável obrigatória {{{{{variavel}}}}}")
    return erros


def validar_templates_do_projeto(root: Path) -> list[str]:
    """Para o `sentry check`: cada arquivo de `.sentry/prompts/` precisa ter nome e variáveis que valem."""
    pasta = root / PASTA_DE_PROMPTS
    erros = []
    for arquivo in sorted(pasta.glob("*.md")) if pasta.is_dir() else []:
        origem = arquivo.relative_to(root).as_posix()
        if arquivo.stem not in VARIAVEIS:
            erros.append(f"{origem}: não é um template do Sentry; os nomes que valem são: "
                         f"{', '.join(f'{nome}.md' for nome in VARIAVEIS)}")
            continue
        erros += erros_do_template(arquivo.stem, _normalizar(arquivo.read_bytes().decode("utf-8")), origem)
    return erros


def renderizar(texto: str, valores: dict[str, str]) -> str:
    """Troca cada `{{nome}}` pelo valor, numa passada só: um valor que traga `{{x}}` não é substituído de novo."""
    return _VARIAVEL.sub(lambda achado: valores.get(achado.group(1), ""), texto)


def _sem_comentarios(texto: str) -> str:
    return _COMENTARIO_HTML.sub("", texto).strip()


def bloco_brand(root: Path, idioma: str = "pt") -> str:
    """A identidade do projeto para o prompt, ou vazio: só os tokens preenchidos e a prosa entram."""
    atual = brand_md.carregar(root)
    if atual is None:
        return ""
    textos = TEXTOS.get(idioma, TEXTOS["pt"])
    tokens = [f"- {chave}: {atual.tokens[chave]}" for chave in brand_md.CHAVES if atual.tokens.get(chave)]
    if not tokens and not atual.prosa:
        return ""
    partes = [textos["identidade"], *tokens]
    bloco = "\n".join(partes)
    if atual.prosa:
        bloco += f"\n\n{textos['direcao']}\n{atual.prosa}"
    return "\n\n" + bloco


def bloco_insumo(root: Path, idioma: str = "pt") -> str:
    """O briefing do promo (`.sentry/promo.md`) para o prompt, ou vazio quando não há texto além de comentários."""
    caminho = root / ARQUIVO_DO_BRIEFING
    if not caminho.is_file():
        return ""
    texto = _sem_comentarios(caminho.read_bytes().decode("utf-8"))
    if not texto:
        return ""
    return f"\n\n{TEXTOS.get(idioma, TEXTOS['pt'])['briefing']}\n{texto}"


def checar(root: Path, tipo: str) -> None:
    """O que dá para recusar antes de gastar uma rodada do agente: brand inválido e template do projeto inválido."""
    erros = brand_md.validar_brand(root)
    for nome in TIPOS[tipo]:
        do_projeto = caminho_do_projeto(root, nome)
        if do_projeto.is_file():
            erros += erros_do_template(nome, _normalizar(do_projeto.read_bytes().decode("utf-8")),
                                       do_projeto.relative_to(root).as_posix())
    if erros:
        raise ValueError("; ".join(erros))


def montar(root: Path, nome: str, valores: dict[str, str], idioma: str = "pt") -> str:
    """O prompt pronto: o template do projeto (ou do pacote) com as variáveis trocadas."""
    texto, origem = ler_template(root, nome)
    erros = erros_do_template(nome, texto, origem)
    if erros:
        raise ValueError("; ".join(erros))
    valores = dict(valores)
    if "brand" in VARIAVEIS[nome]["opcionais"]:
        valores.setdefault("brand", bloco_brand(root, idioma))
    if "insumo" in VARIAVEIS[nome]["opcionais"]:
        valores.setdefault("insumo", bloco_insumo(root, idioma))
    if "estilo" in VARIAVEIS[nome]["opcionais"]:
        valores.setdefault("estilo", estilo.bloco_estilo(root, nome.split(".")[0], idioma))
    return renderizar(texto, valores)


def ejetar(root: Path, tipo: str) -> list[Path]:
    """Copia o template padrão do tipo para `.sentry/prompts/`. Nunca sobrescreve: recusa antes de copiar qualquer um."""
    if tipo not in TIPOS:
        raise ValueError(f"tipo de template desconhecido: {tipo!r}; use um de: {', '.join(TIPOS)}")
    existentes = [caminho_do_projeto(root, nome) for nome in TIPOS[tipo] if caminho_do_projeto(root, nome).exists()]
    if existentes:
        mostrados = ", ".join(c.relative_to(root).as_posix() for c in existentes)
        raise ValueError(f"já existe: {mostrados}; apague o arquivo para ejetar de novo, ou edite-o")
    copiados = []
    for nome in TIPOS[tipo]:
        destino = caminho_do_projeto(root, nome)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes((texto_do_pacote(nome) + "\n").encode("utf-8"))
        copiados.append(destino)
    return copiados
