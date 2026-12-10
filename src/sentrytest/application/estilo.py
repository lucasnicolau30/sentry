"""O estilo de texto do projeto: o que o `sentry check` avisa e o que os prompts pedem ao agente.

Os padrões de texto genérico em português (palavras e frases de enchimento, "não é X, é Y",
gerundismo) vivem aqui, no pacote, para a validação rodar em qualquer máquina. A fonte onde se
edita a lista é `escrita-direta/padroes-pt-br.md` no vault do Lucas; quando ela muda, esta é atualizada
à mão. A lista é de português: com `idioma: en` no `brand.md` o texto não é verificado.

Tudo aqui é aviso, nunca erro: um texto fora do padrão não reprova o `check`. As regras de
procedimento (limite de palavras, uma ação por frase) valem para as falas dos roteiros; o parágrafo
de uma seção do manual só passa pelas regras contra texto genérico.
"""
import json
import re
import unicodedata
from pathlib import Path

from . import brand as brand_md

LIMITE_PADRAO = 20
PASTA_DOS_ROTEIROS = Path(".sentry") / "training"
PASTA_DAS_SECOES = Path(".sentry") / "manual" / "secoes"
PASTA_DOS_SLIDES = Path(".sentry") / "slides"


def _formas(masculino: str) -> tuple[str, ...]:
    """`robusto` -> robusto, robusta, robustos, robustas."""
    radical = masculino[:-1]
    return masculino, f"{radical}a", f"{radical}os", f"{radical}as"


PALAVRAS = (
    *_formas("robusto"), *_formas("poderoso"), *_formas("revolucionário"), *_formas("disruptivo"),
    *_formas("imersivo"), *_formas("holístico"), "inovador", "inovadora", "inovadores", "inovadoras",
    "transformador", "transformadora", "transformadores", "transformadoras",
    "de ponta", "de última geração", "ecossistema", "sinergia", "seamless", "game changer", "next level",
    "alavancar", "potencializar", "impulsionar", "empoderar", "descomplicar", "desbravar", "desvendar",
    "simplesmente", "realmente", "verdadeiramente", "fundamentalmente", "essencialmente",
    "absolutamente", "literalmente", "incrivelmente", "extremamente",
)
FRASES = (
    "solução completa", "vale ressaltar", "é importante destacar", "cabe mencionar", "nos dias de hoje",
    "no mundo atual", "em um cenário cada vez mais", "na era da", "no universo de", "vamos lá",
    "sem mais delongas", "confira abaixo", "neste artigo vamos", "em suma", "em resumo", "em conclusão",
    "o futuro é agora", "especialistas afirmam", "estudos mostram", "muitos acreditam",
    "desempenha um papel fundamental", "é de suma importância", "marca um momento decisivo",
    "reforça o compromisso", "o que ninguém te conta", "o que a maioria erra", "e se eu te dissesse",
    "já parou para pensar", "pavimentar o caminho", "abrir portas",
)
# Avaliados sobre o texto sem acento e em minúsculas.
PADROES = (
    ("não é X, é Y", re.compile(r"\bnao e [^.!?;,]{1,60}[,;] (?:e|mas) ")),
    ("não é X, é Y", re.compile(r"\bnao se trata de [^.!?]{1,60}, mas de ")),
    ("não é X, é Y", re.compile(r"\bmais do que [^.!?;,]{1,40}, e ")),
    ("gerundismo", re.compile(r"\b(?:vou|vamos|irei|iremos|estarei|estaremos) estar \w+(?:ando|endo|indo)\b")),
    ("gerundismo", re.compile(r"\b(?:estarei|estaremos) \w+(?:ando|endo|indo)\b")),
)
# Os verbos de ação de tela, no imperativo: mais de um na mesma frase é mais de uma ação.
ACOES = ("abra", "clique", "digite", "selecione", "preencha", "escolha", "confirme", "marque", "desmarque",
         "feche", "role", "volte", "copie", "cole", "arraste", "pressione", "aperte", "informe", "envie",
         "salve", "cadastre", "acesse", "navegue", "aponte")


def _sem_acento(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").lower()


def _contem(texto_normalizado: str, termo: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(_sem_acento(termo))}(?!\w)", texto_normalizado) is not None


def avisos_do_texto(texto: str, origem: str, *, limite: int = LIMITE_PADRAO, evitar=(), procedimento: bool = False) -> list[str]:
    """Os avisos de um trecho: `origem` abre cada um. Só as falas (`procedimento=True`) têm limite e uma ação por frase."""
    normalizado = _sem_acento(texto)
    avisos = []
    for termo in (*PALAVRAS, *FRASES):
        if _contem(normalizado, termo):
            avisos.append(f"{origem}: texto genérico: \"{termo}\"")
    for termo in evitar:
        if _contem(normalizado, termo):
            avisos.append(f"{origem}: o projeto pediu para evitar \"{termo}\"")
    vistos = set()
    for nome, padrao in PADROES:
        if nome not in vistos and padrao.search(normalizado):
            vistos.add(nome)  # um aviso por nome de padrão, mesmo que mais de uma variante bata
            avisos.append(f"{origem}: padrão \"{nome}\"")
    if texto.count("—") > 1:
        avisos.append(f"{origem}: {texto.count('—')} travessões no mesmo trecho; use no máximo um")
    if procedimento:
        for frase in re.split(r"(?<=[.!?])\s+", texto.strip()):
            palavras = len(re.findall(r"[\w'-]+", frase))
            if palavras > limite:
                avisos.append(f"{origem}: frase com {palavras} palavras; o limite é {limite} (\"{frase[:40]}...\")")
            achadas = [verbo for verbo in ACOES if _contem(_sem_acento(frase), verbo)]
            if len(achadas) > 1:
                avisos.append(f"{origem}: mais de uma ação na mesma frase ({', '.join(achadas)}); uma ação por frase")
    return avisos


def _brand_do_projeto(root: Path):
    try:
        return brand_md.carregar(root)
    except ValueError:
        return None  # o brand malformado já é erro do check; o estilo segue com os padrões


def _avisos_das_falas(root: Path, limite: int, evitar: list[str]) -> list[str]:
    avisos = []
    pasta = root / PASTA_DOS_ROTEIROS
    for arquivo in sorted(pasta.glob("*.json")) if pasta.is_dir() else []:
        try:
            passos = json.loads(arquivo.read_bytes().decode("utf-8")).get("passos")
        except (ValueError, AttributeError):
            continue  # roteiro inválido: quem o recusa é o `validar_roteiros_declarados`
        for n, passo in enumerate(passos if isinstance(passos, list) else [], start=1):
            fala = passo.get("fala") if isinstance(passo, dict) else None
            if isinstance(fala, str):
                avisos += avisos_do_texto(fala, f"{arquivo.relative_to(root).as_posix()} (passo {n})",
                                          limite=limite, evitar=evitar, procedimento=True)
    return avisos


def _linhas_de_quem_escreve(texto: str):
    """As linhas de uma seção do manual que são texto de quem escreve: sem o front matter, os comentários,
    o bloco `:::passos` (que vem do roteiro) e os blocos de código. Devolve (número da linha, texto limpo)."""
    em_front, em_comentario, em_passos, em_codigo = False, False, False, False
    for n, linha in enumerate(texto.splitlines(), start=1):
        puro = linha.strip()
        if n == 1 and puro == "---":
            em_front = True
            continue
        if em_front:
            em_front = puro != "---"
            continue
        if em_comentario:
            em_comentario = "-->" not in puro
            continue
        if puro.startswith("<!--"):
            em_comentario = "-->" not in puro
            continue
        if puro.startswith("```"):
            em_codigo = not em_codigo
            continue
        if em_codigo:
            continue
        if puro.startswith(":::passos"):
            em_passos = True
            continue
        if em_passos:
            em_passos = puro != ":::"
            continue
        limpo = re.sub(r"^(?:>\s*(?:\[![A-Za-zçãÇÃ]+\]\s*)?|#+\s*)", "", puro).replace("**", "").strip()
        if limpo and limpo != ":::" and not limpo.startswith(":::"):
            yield n, limpo


def _avisos_dos_textos_escritos_a_mao(root: Path, evitar: list[str]) -> list[str]:
    """Das seções do manual e dos slides: o que o Sentry gera (o bloco de passos) fica de fora."""
    avisos = []
    from .manual_md import pasta_do_idioma
    for pasta in (pasta_do_idioma(root), root / PASTA_DOS_SLIDES):
        for arquivo in sorted(pasta.glob("*.md")) if pasta.is_dir() else []:
            origem = arquivo.relative_to(root).as_posix()
            for n, linha in _linhas_de_quem_escreve(arquivo.read_bytes().decode("utf-8")):
                avisos += avisos_do_texto(linha, f"{origem}:{n}", evitar=evitar, procedimento=False)
    return avisos


def avisos_do_projeto(root: Path) -> list[str]:
    """Para o `sentry check`: os avisos das falas dos roteiros e do texto escrito à mão das seções do manual e dos slides."""
    atual = _brand_do_projeto(root)
    if atual is not None and atual.tokens.get("idioma") == "en":
        return []
    limite = (atual.limite_palavras if atual else None) or LIMITE_PADRAO
    evitar = atual.evitar if atual else []
    return _avisos_das_falas(root, limite, evitar) + _avisos_dos_textos_escritos_a_mao(root, evitar)


TEXTOS_DO_BLOCO = {
    "pt": {
        "titulo": "Estilo do texto (vale para todo texto que você escrever ou traduzir):",
        "procedimento": "- Modo procedimento: comece pelo verbo no imperativo, uma ação por frase, até {limite} palavras por frase, "
                        "um termo para cada coisa, sem metáfora nem expressão idiomática.",
        "generico": "- Sem texto genérico de IA: nada de \"robusto\", \"poderoso\", \"solução completa\", \"vale ressaltar\" nem "
                    "\"não é X, é Y\". Se a frase serviria igual em outro produto, troque por um fato específico.",
        "evitar": "- O projeto também evita: {termos}.",
    },
    "en": {
        "titulo": "Text style (applies to all copy you write):",
        "procedimento": "- Procedure mode: start with an imperative verb, one action per sentence, up to {limite} words per sentence, "
                        "one term per thing, no metaphors or idioms.",
        "generico": "- No generic AI phrasing: avoid words like \"robust\", \"powerful\" and \"seamless\" and constructions like "
                    "\"not X, but Y\". If the sentence would work as well for another product, replace it with a specific fact.",
        "evitar": "- The project also avoids: {termos}.",
    },
}


def bloco_estilo(root: Path, tipo: str, idioma: str = "pt") -> str:
    """O bloco `{{estilo}}` dos prompts. O modo procedimento é do `training` (e dos slides, depois);
    o `promo` recebe só a parte contra texto genérico. Começa com a quebra de linha que o separa do texto antes dele."""
    textos = TEXTOS_DO_BLOCO.get(idioma, TEXTOS_DO_BLOCO["pt"])
    atual = _brand_do_projeto(root)
    limite = (atual.limite_palavras if atual else None) or LIMITE_PADRAO
    linhas = [textos["titulo"]]
    if tipo != "promo":
        linhas.append(textos["procedimento"].format(limite=limite))
    linhas.append(textos["generico"])
    if atual and atual.evitar:
        linhas.append(textos["evitar"].format(termos=", ".join(atual.evitar)))
    return "\n\n" + "\n".join(linhas)
