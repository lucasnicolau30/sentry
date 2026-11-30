"""`sentry slides`: o esqueleto do deck de um módulo, em Markdown, a partir do roteiro do `training`.

É a fase 1 dos slides: sem agente e sem gastar token. O arquivo `.sentry/slides/<modulo>.md` traz a
capa (o título do roteiro), o bloco `:::passos` (um slide por passo, os mesmos do manual) e o
fechamento. O Sentry só reescreve o bloco de passos; a capa, o fechamento e qualquer slide extra
(`## Título`) são de quem escreve. A identidade (cores, fontes, logo) vem do `brand.md`, e quem exige
os cinco tokens obrigatórios é o `check`, havendo slides declarados.
"""
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import brand as brand_md
from . import manual_md, training
from .promo import IDIOMA_PADRAO, validar_idioma

PASTA_DOS_SLIDES = Path(".sentry") / "slides"
TIPOS_DE_DECK = ("ensino", "promo")
TIPO_PADRAO = "ensino"
ABRE_PASSOS, FECHA = manual_md.ABRE_PASSOS, manual_md.FECHA

TEXTOS = {
    "pt": {"fechamento": "Fechamento", "capa": "Capa: escreva aqui o subtítulo, uma frase.",
           "fecho": "Escreva aqui o fechamento: o que a pessoa leva e o próximo passo."},
    "en": {"fechamento": "Closing", "capa": "Cover: write the subtitle here, one sentence.",
           "fecho": "Write the closing here: what the audience takes away and the next step."},
}
# Os cinco movimentos do deck promocional: o texto de cada um nasce do briefing (`.sentry/promo.md`) e do brand.md.
PROMO = {
    "pt": {"secoes": ("Problema", "Solução", "Prova", "Chamada"),
           "dica": "Escreva aqui, em uma frase, o que esta seção diz ao público"},
    "en": {"secoes": ("Problem", "Solution", "Proof", "Call to action"),
           "dica": "Write here, in one sentence, what this section tells the audience"},
}
MODELO_PROMO = """---
modulo: {modulo}
tipo: promo
---
# {titulo}

<!-- {capa} -->

{secoes}
"""
MODELO = """---
modulo: {modulo}
---
# {titulo}

<!-- {capa} -->

{passos}

## {fechamento}

<!-- {fecho} -->
"""


@dataclass
class Deck:
    modulo: str
    titulo: str
    extras: list[str] = field(default_factory=list)   # os títulos dos slides `## ...` escritos à mão
    passos: int = 0                                   # os itens numerados do bloco `:::passos`
    tipo: str = TIPO_PADRAO

    @property
    def slides_esperados(self) -> int:
        """A capa, um slide por passo e um por `## Título` (o fechamento é um deles)."""
        return 1 + self.passos + len(self.extras)


def validar_tipo(tipo: str) -> str:
    if tipo not in TIPOS_DE_DECK:
        raise ValueError(f"tipo de slides desconhecido: {tipo!r}; use um de: {', '.join(TIPOS_DE_DECK)}")
    return tipo


def nome_do_deck(modulo: str, tipo: str = TIPO_PADRAO) -> str:
    """O nome-base dos arquivos do deck: o do módulo, ou `<modulo>-promo` no promocional."""
    return training.validar_modulo(modulo) + ("-promo" if validar_tipo(tipo) == "promo" else "")


def caminho_dos_slides(root: Path, modulo: str, tipo: str = TIPO_PADRAO) -> Path:
    return root / PASTA_DOS_SLIDES / f"{nome_do_deck(modulo, tipo)}.md"


def _erro(origem: str, linha: int, mensagem: str) -> ValueError:
    return ValueError(f"{origem}:{linha}: {mensagem}")


def ler_deck(texto: str, origem: str = "slides.md") -> Deck:
    """Lê e valida o deck: o bloco `---` do topo com `modulo`, um `# Título`, `## Título` não vazio em cada
    slide extra e o bloco `:::passos` fechado. Levanta ValueError com `arquivo:linha` no primeiro problema."""
    linhas = texto.replace("\r\n", "\n").split("\n")
    if linhas[0].strip() != "---":
        raise _erro(origem, 1, 'o arquivo começa com um bloco "---" com a chave modulo')
    fecha = next((n for n in range(1, len(linhas)) if linhas[n].strip() == "---"), None)
    if fecha is None:
        raise _erro(origem, len(linhas), 'o bloco "---" do topo não foi fechado')
    topo = {}
    for n in range(1, fecha):
        chave, separador, valor = linhas[n].partition(":")
        if linhas[n].strip() and not linhas[n].lstrip().startswith("#"):
            if not separador or not chave.strip():
                raise _erro(origem, n + 1, f'esperava "chave: valor", achei "{linhas[n].strip()}"')
            topo[chave.strip()] = valor.strip()
    if not topo.get("modulo"):
        raise _erro(origem, 1, "o bloco do topo precisa da chave modulo")
    titulo, extras, em_comentario, em_passos, abre_passos, passos = None, [], False, False, 0, 0
    if topo.get("tipo", TIPO_PADRAO) not in TIPOS_DE_DECK:
        raise _erro(origem, 1, f"tipo de slides desconhecido: {topo['tipo']!r}; use um de: {', '.join(TIPOS_DE_DECK)}")
    for n in range(fecha + 1, len(linhas)):
        puro = linhas[n].strip()
        if em_comentario:
            em_comentario = "-->" not in puro
            continue
        if puro.startswith("<!--"):
            em_comentario = "-->" not in puro
            continue
        if em_passos:
            em_passos = puro != FECHA
            passos += bool(em_passos and re.match(r"\d+\.\s", linhas[n]))
            continue
        if puro == ABRE_PASSOS:
            em_passos, abre_passos = True, n + 1
            continue
        if re.match(r"##\s*$", puro):
            raise _erro(origem, n + 1, "o slide não tem título (## sem texto)")
        if puro.startswith("## "):
            extras.append(puro[3:].strip())
        elif puro.startswith("# ") and titulo is None:
            titulo = puro[2:].strip()
    if em_passos:
        raise _erro(origem, abre_passos, f"o bloco {ABRE_PASSOS} não foi fechado com {FECHA}")
    if not titulo:
        raise ValueError(f'{origem}: falta o título da capa (uma linha "# Título")')
    return Deck(modulo=topo["modulo"], titulo=titulo, extras=extras, passos=passos,
                tipo=topo.get("tipo", TIPO_PADRAO))


def texto_do_deck(texto: str) -> str:
    """O deck sem o bloco do topo e sem os comentários: o que o agente lê."""
    linhas = texto.replace("\r\n", "\n").split("\n")
    fecha = next((n for n in range(1, len(linhas)) if linhas[n].strip() == "---"), 0) if linhas[0].strip() == "---" else -1
    corpo = re.sub(r"<!--.*?-->", "", "\n".join(linhas[fecha + 1:]), flags=re.S)
    return re.sub(r"\n{3,}", "\n\n", corpo).strip()


def tokens_ausentes_para_slides(root: Path) -> list[str]:
    """Os tokens obrigatórios dos slides que o `brand.md` do projeto ainda não tem."""
    try:
        return brand_md.tokens_ausentes_para_slides(brand_md.carregar(root))
    except ValueError:
        return []  # o brand malformado já é erro do check, por outro caminho


def validar_slides(root: Path) -> list[str]:
    """Para o `sentry check`: cada deck de `.sentry/slides/` e, havendo algum, os tokens do brand que o render exige."""
    pasta = root / PASTA_DOS_SLIDES
    arquivos = sorted(pasta.glob("*.md")) if pasta.is_dir() else []
    erros = []
    for arquivo in arquivos:
        try:
            ler_deck(arquivo.read_bytes().decode("utf-8"), arquivo.relative_to(root).as_posix())
        except ValueError as erro:
            erros.append(str(erro))
    faltam = tokens_ausentes_para_slides(root) if arquivos else []
    if faltam:
        erros.append(f"{brand_md.ORIGEM}: faltam os tokens obrigatórios dos slides: {', '.join(faltam)}")
    return erros


def _sincronizar_promo(root: Path, modulo: str, idioma: str) -> tuple[Path, bool]:
    """O deck promocional: capa e as quatro seções fixas, só texto. Não depende de roteiro (o título cai no nome do
    módulo) e o Sentry não o reescreve depois de criado: ele é de quem escreve."""
    arquivo = caminho_dos_slides(root, modulo, "promo")
    if arquivo.exists():
        ler_deck(arquivo.read_bytes().decode("utf-8"), arquivo.relative_to(root).as_posix())
        return arquivo, False
    try:
        titulo = training.carregar_roteiro(root, modulo)["titulo"]
    except (ValueError, OSError):
        titulo = modulo
    textos, promo = TEXTOS[idioma], PROMO[idioma]
    secoes = "\n\n".join(f"## {nome}\n\n<!-- {promo['dica']} -->" for nome in promo["secoes"])
    texto = MODELO_PROMO.format(modulo=modulo, titulo=titulo, capa=textos["capa"], secoes=secoes)
    ler_deck(texto, arquivo.relative_to(root).as_posix())
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(texto, encoding="utf-8", newline="\n")
    return arquivo, True


def sincronizar(root: Path, modulo: str, idioma: str = IDIOMA_PADRAO, tipo: str = TIPO_PADRAO) -> tuple[Path, bool]:
    """Cria o deck do módulo, ou atualiza só o bloco de passos dele a partir do roteiro.
    Devolve o arquivo e se ele foi criado agora. Nada é criado se o roteiro, o idioma ou o tipo não valem."""
    validar_idioma(idioma)
    validar_tipo(tipo)
    if tipo == "promo":
        return _sincronizar_promo(root, modulo, idioma)
    roteiro = training.carregar_roteiro(root, modulo)
    arquivo = caminho_dos_slides(root, modulo)
    origem = arquivo.relative_to(root).as_posix()
    criada = not arquivo.exists()
    if criada:
        texto = MODELO.format(modulo=modulo, titulo=roteiro["titulo"], passos=manual_md._bloco_de_passos(roteiro),
                              **{chave: valor for chave, valor in TEXTOS[idioma].items()})
    else:
        try:
            texto = manual_md.com_passos(arquivo.read_bytes().decode("utf-8"), roteiro)
        except ValueError as erro:
            raise ValueError(f"{origem}: {erro}") from None
    ler_deck(texto, origem)                      # o que sai precisa continuar válido
    if criada or texto != arquivo.read_bytes().decode("utf-8").replace("\r\n", "\n"):
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8", newline="\n")
    return arquivo, criada
