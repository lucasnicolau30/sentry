"""`sentry slides --render`: o agente monta o HTML dos slides e o Sentry exporta o PDF.

É a fase 2 dos slides. O Sentry entrega ao agente o deck em Markdown (`.sentry/slides/<modulo>.md`), a
identidade do `brand.md` e o template `slides.md`; o agente grava um HTML único. O PDF não é do
agente: o Sentry o gera pelo Playwright, uma página por slide, em 1920x1080. Gasta tokens, só quando o
usuário pede, e nunca toca no veredito.

Tudo que dá para recusar antes de gastar uma rodada do agente é recusado antes: brand inválido ou sem
os cinco tokens obrigatórios, template do projeto inválido, deck inválido, agente e skill ausentes.
Faltou algo, ou o agente falhou, ou não deixou o HTML: erro claro, sem fallback silencioso.
"""
import shutil
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from fpdf import FPDF

from . import prompts, slides, training
from .promo import (
    AGENTE_PADRAO, FERRAMENTAS, FORMATO_DA_RESPOSTA, MARCADOR_DO_PEDIDO, ONDE_DECLARAR, Agente, rodar_agente, validar_agente,
    validar_idioma)

SKILL_DOS_SLIDES = "frontend-slides"
LARGURA, ALTURA = 1920, 1080
ESPERA_DA_ANIMACAO_MS = 2000

# Mostra só o slide `i`: a skill controla a visibilidade pelas classes `active` e `visible`.
ATIVAR_SLIDE_JS = """
(i) => {
  document.querySelectorAll(".slide").forEach((el, k) => {
    el.classList.toggle("active", k === i);
    el.classList.toggle("visible", k === i);
  });
}
"""


@dataclass
class Resultado:
    markdown: Path
    html: Path
    pdf: Path
    criado: bool


def skill_instalada(root: Path, home: Path) -> bool:
    return any((base / ".claude" / "skills" / SKILL_DOS_SLIDES / "SKILL.md").is_file() for base in (root, home))


def checar_dependencias_slides(root: Path, *, agente=None, which=None, home: Path | None = None) -> Agente:
    """O agente a acionar. Com `[video] agente` declarado só se exige o executável: o Sentry não sabe onde aquele
    agente guarda skills. No padrão (`claude`), a skill `frontend-slides` precisa estar no projeto ou na conta."""
    declarado = validar_agente(agente)
    which = which or shutil.which
    home = home if home is not None else Path.home()
    nome = declarado[0] if declarado else AGENTE_PADRAO
    executavel = which(nome)
    if not executavel:
        raise ValueError(f"falta o agente (`{nome}` não está no PATH); instale-o ou declare outro em "
                         f"{ONDE_DECLARAR} no sentry.toml")
    if declarado:
        return Agente([executavel, *declarado[1:]], nome, padrao=False)
    if not skill_instalada(root, home):
        raise ValueError(f"falta a skill {SKILL_DOS_SLIDES}: o Sentry a procura em .claude/skills/{SKILL_DOS_SLIDES}/ "
                         f"do projeto e em ~/.claude/skills/{SKILL_DOS_SLIDES}/; instale-a e rode de novo")
    return Agente([executavel, "-p", MARCADOR_DO_PEDIDO, "--allowedTools", FERRAMENTAS, *FORMATO_DA_RESPOSTA], nome, padrao=True)


def montar_prompt(root: Path, modulo: str, idioma: str, deck_md: str, saida: Path, tipo: str = slides.TIPO_PADRAO) -> str:
    leitura = slides.ler_deck(deck_md, f"{slides.PASTA_DOS_SLIDES.as_posix()}/{slides.nome_do_deck(modulo, tipo)}.md")
    valores = {
        "titulo": leitura.titulo,
        "idioma": training.IDIOMA_NO_PROMPT[idioma],
        "deck": slides.texto_do_deck(deck_md),
        "saida": saida.as_posix(),
    }
    if tipo == "promo":
        return prompts.montar(root, "slides.promo", valores, idioma)
    return prompts.montar(root, "slides", valores, idioma)


def medir_html(html: Path) -> tuple[int, int, int]:
    """Quantos slides o HTML tem e a largura e a altura do slide ativo com a janela em 1920x1080."""
    if training.sync_playwright is None:
        raise ValueError(f"falta o Playwright do Python; instale com: {training.INSTALAR_PLAYWRIGHT}")
    try:
        with training.sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            try:
                pagina = navegador.new_page(viewport={"width": LARGURA, "height": ALTURA})
                pagina.goto(html.resolve().as_uri(), wait_until="networkidle")
                total = pagina.evaluate('document.querySelectorAll(".slide").length')
                if not total:
                    return 0, 0, 0
                pagina.evaluate(ATIVAR_SLIDE_JS, 0)
                pagina.wait_for_timeout(ESPERA_DA_ANIMACAO_MS)
                largura, altura = pagina.evaluate(
                    '(() => { const r = document.querySelector(".slide.active").getBoundingClientRect(); return [r.width, r.height]; })()')
                return total, round(largura), round(altura)
            finally:
                navegador.close()
    except training.PlaywrightError as erro:
        raise ValueError(f"a conferência do HTML falhou: {training._traduzir_erro(erro, html.name)}") from None


def conferir_html(total: int, largura: int, altura: int, *, esperados: int) -> None:
    """Recusa o HTML fora do padrão: um slide por item do deck e o palco de 1920x1080. Diz o que está fora."""
    problemas = []
    if total != esperados:
        problemas.append(f"{total} slide(s) no HTML; o deck tem {esperados}")
    if total and (largura, altura) != (LARGURA, ALTURA):
        problemas.append(f"palco de {largura}x{altura}; o padrão é {LARGURA}x{ALTURA}")
    if problemas:
        raise ValueError("o HTML do agente está fora do padrão e o PDF não foi gerado: " + "; ".join(problemas))


def exportar_pdf(html: Path, pdf: Path) -> Path:
    """Uma página por slide, 1920x1080, na ordem do HTML: o Playwright mostra um slide de cada vez e o fotografa."""
    if training.sync_playwright is None:
        raise ValueError(f"falta o Playwright do Python; instale com: {training.INSTALAR_PLAYWRIGHT}")
    imagens = []
    try:
        with training.sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            try:
                pagina = navegador.new_page(viewport={"width": LARGURA, "height": ALTURA})
                pagina.goto(html.resolve().as_uri(), wait_until="networkidle")
                total = pagina.evaluate('document.querySelectorAll(".slide").length')
                if not total:
                    raise ValueError(f'o HTML não tem nenhum slide: o Sentry reconhece cada slide por class="slide" '
                                     f"({html.name})")
                for i in range(total):
                    pagina.evaluate(ATIVAR_SLIDE_JS, i)
                    pagina.wait_for_timeout(ESPERA_DA_ANIMACAO_MS)
                    imagens.append(pagina.screenshot(type="png"))
            finally:
                navegador.close()
    except training.PlaywrightError as erro:
        raise ValueError(f"a exportação do PDF falhou: {training._traduzir_erro(erro, html.name)}") from None
    documento = FPDF(unit="pt", format=(LARGURA * 0.75, ALTURA * 0.75))
    documento.set_auto_page_break(False)
    for imagem in imagens:
        documento.add_page()
        documento.image(BytesIO(imagem), x=0, y=0, w=LARGURA * 0.75, h=ALTURA * 0.75)
    pdf.parent.mkdir(parents=True, exist_ok=True)
    documento.output(str(pdf))
    return pdf


def gerar_slides(root: Path, modulo: str, idioma: str = "pt", *, agente=None, which=None, run=None,
                 home: Path | None = None, exportar=None, medir=None, tipo: str = slides.TIPO_PADRAO, avisar=print) -> Resultado:
    """Monta o deck do módulo, aciona o agente para o HTML e exporta o PDF, em `.sentry/slides/`."""
    validar_idioma(idioma)
    slides.validar_tipo(tipo)
    prompts.checar(root, "slides")                       # brand e template do projeto
    faltam = slides.tokens_ausentes_para_slides(root)
    if faltam:
        raise ValueError(f"faltam em .sentry/brand.md os tokens obrigatórios dos slides: {', '.join(faltam)}")
    acionado = checar_dependencias_slides(root, agente=agente, which=which, home=home)
    arquivo, criado = slides.sincronizar(root, modulo, idioma, tipo)       # recusa roteiro e deck inválidos
    training.garantir_playwright()
    nome = slides.nome_do_deck(modulo, tipo)
    html = root / slides.PASTA_DOS_SLIDES / f"{nome}-{idioma}.html"
    pdf = root / slides.PASTA_DOS_SLIDES / f"{nome}-{idioma}.pdf"
    html.unlink(missing_ok=True)                        # um HTML de outra rodada não passa por saída nova
    pdf.unlink(missing_ok=True)
    pedido = montar_prompt(root, modulo, idioma, arquivo.read_bytes().decode("utf-8"), html.relative_to(root), tipo)
    resposta = rodar_agente(root, pedido, acionado, run=run, avisar=avisar)
    if not html.is_file():
        raise ValueError(f"o agente (`{acionado.nome}`) terminou, mas não deixou o HTML em "
                         f"{html.relative_to(root).as_posix()}; os slides não foram gerados"
                         + (f". O agente respondeu: {resposta.strip()[-800:]}" if resposta.strip() else ""))
    deck = slides.ler_deck(arquivo.read_bytes().decode("utf-8"), arquivo.relative_to(root).as_posix())
    conferir_html(*(medir or medir_html)(html), esperados=deck.slides_esperados)
    (exportar or exportar_pdf)(html, pdf)
    return Resultado(markdown=arquivo, html=html, pdf=pdf, criado=criado)
