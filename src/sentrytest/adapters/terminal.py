"""Cor ANSI crua para o terminal, sem dependência de runtime nova -- o mesmo
princípio de `application/watch.py`, que não puxa uma biblioteca de watch só para
o comando mais leve do produto. Aqui a lógica é a mesma: colorama e rich resolvem
isto, mas exigi-los para o comando mais visível (o veredito na tela) trocaria
fricção de instalação por embelezamento.

Regra única: cor é sempre para o terminal, nunca para o que é persistido ou
parseado por máquina. `.sentry/reports/latest.md` e o payload de `--json` nunca
passam por aqui -- só a cópia impressa em stdout.
"""
from __future__ import annotations

import itertools
import os
import re
import shutil
import sys
import threading
import time
from typing import TextIO

RESET = "\x1b[0m"
# Os três verdes usam truecolor (38;2;R;G;B) em vez dos códigos ANSI de 16
# cores -- são os mesmos RGB de `--wordmark-bright/mid/dim` em `index.css` do
# frontend (accent #39ff14 e seus dois tons escurecidos via color-mix), para
# o verde da CLI ser visualmente o mesmo verde da landing page, não o verde
# genérico que cada terminal decide sozinho para o código 32.
_CODES = {"red": "31", "yellow": "33", "green": "38;2;35;158;12", "gray": "90", "blue": "34", "magenta": "35",
         "bright_green": "38;2;57;255;20", "dim_green": "38;2;19;87;7",
         "wordmark_1": "38;2;255;255;255", "wordmark_2": "38;2;225;255;219", "wordmark_3": "38;2;192;255;181",
         "wordmark_4": "38;2;156;255;137", "wordmark_5": "38;2;116;255;90"}

_ANSI = re.compile(r"\x1b\[[0-9;]*m")

VERDICT_COLOR = {
    "aprovado": "green",
    "aprovado com ressalvas": "yellow",
    "reprovado": "red",
    "inconclusivo": "gray",
}

# Simbolo e' texto, nao codigo de escape: aparece igual com ou sem suporte a
# cor, e sobrevive a redirecionamento para arquivo/CI sem sujar nada -- por
# isso nao tem gate de `enabled` como `paint()` tem.
VERDICT_SYMBOL = {"aprovado": "✓", "aprovado com ressalvas": "⚠", "reprovado": "✗", "inconclusivo": "○"}

# `alta` entra junto de `crítica`: o próprio catálogo de regras já trata as duas
# como "revise antes de seguir" (warning) vs. "não deveria seguir" (crítica) --
# aqui a cor marca as duas como o que precisa de atenção imediata, e só `média`
# ganha um tom mais brando.
SEVERITY_COLOR = {"crítica": "red", "alta": "red", "média": "yellow", "baixa": "gray"}
SEVERITY_SYMBOL = {"crítica": "✗", "alta": "✗", "média": "⚠", "baixa": "○"}

# So' para os comandos cuja saida nao ja' carrega um simbolo de veredito
# (masthead/resumo compacto): `run`/`review`/`status` ficariam com dois
# simbolos competindo pela mesma linha.
COMMAND_ICON = {
    "clear": "✂", "history": "↺",
}


def supports_color(stream: TextIO | None = None) -> bool:
    """NO_COLOR sempre desliga; FORCE_COLOR sempre liga, mesmo sem terminal
    interativo -- é o que permite `sentry review | less -R` continuar colorido.
    Sem nenhuma das duas, decide o próprio stream: pipe e arquivo não são tty."""
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("FORCE_COLOR") is not None:
        return True
    stream = stream if stream is not None else sys.stdout
    try:
        return bool(stream.isatty())
    except (AttributeError, ValueError):
        return False


def paint(text: str, color: str, *, enabled: bool | None = None) -> str:
    """Envolve `text` no código ANSI de `color`. Sem cor habilitada, devolve o
    texto intocado -- nunca um código vazio, que ainda seria bytes a mais em
    quem redireciona a saída para arquivo."""
    if enabled is None:
        enabled = supports_color()
    if not enabled or not text:
        return text
    return f"\x1b[{_CODES[color]}m{text}{RESET}"


def strip_ansi(text: str) -> str:
    """O inverso de `paint`, para provar que o que vai para disco está limpo."""
    return _ANSI.sub("", text)


_VERDICT_LINE = re.compile(r"(- Veredito: \*\*)([^*]+)(\*\*)")
_SEVERITY_TAG = re.compile(r"\[(crítica|alta|média|baixa)\]")


def colorize_report(markdown: str, *, enabled: bool | None = None) -> str:
    """Recolore uma CÓPIA do relatório para exibição no terminal -- o texto
    gravado em `.sentry/reports/latest.md` pela chamada a `write_reports` vem de
    antes desta função, nunca depois. O veredito e o rótulo de severidade de
    cada achado ganham símbolo sempre (texto, sem gate) e cor quando habilitada;
    o resto do relatório fica como o Markdown já o formata."""
    if enabled is None:
        enabled = supports_color()
    markdown = _VERDICT_LINE.sub(
        lambda m: m.group(1) + paint(VERDICT_SYMBOL.get(m.group(2), "?"), VERDICT_COLOR.get(m.group(2), "gray"), enabled=enabled)
        + " " + m.group(2).capitalize() + m.group(3),
        markdown,
    )
    markdown = _SEVERITY_TAG.sub(
        lambda m: "[" + paint(SEVERITY_SYMBOL.get(m.group(1), "·"), SEVERITY_COLOR.get(m.group(1), "gray"), enabled=enabled)
        + " " + m.group(1) + "]",
        markdown,
    )
    return markdown


# Braille de oito pontos: gira suave num terminal monoespacado sem precisar de
# largura variavel -- qualquer fonte que rendera UTF-8 ja tem esses oito.
_SPINNER_FRAMES = ("⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏")


def spinner_frame(tick: int) -> str:
    """Funcao pura: qual caractere mostrar no tick N. Separada do loop de
    thread para ser testavel sem depender de tempo real."""
    return _SPINNER_FRAMES[tick % len(_SPINNER_FRAMES)]


def _frame_line(tick: int, elapsed: float, message: str, *, enabled: bool | None = None, detail: str = "") -> str:
    return f"\r{paint(spinner_frame(tick), 'green', enabled=enabled)} {message}… {elapsed:.0f}s" + (f" · {detail}" if detail else "")


def _tempo_corrido(segundos: float) -> str:
    """O tempo de espera em palavras: `45 s`, `2 min 30 s`."""
    segundos = int(segundos)
    return f"{segundos // 60} min {segundos % 60} s" if segundos >= 60 else f"{segundos} s"


class Spinner:
    """Feedback de que o Sentry ainda esta trabalhando, nunca no stdout que
    `--json` promete ficar limpo para quem consome por maquina. Com stderr
    interativo, anima; sem tty (CI, pipe, arquivo), escreve uma linha estatica
    e' so -- animar ali so acumularia `\\r` ilegivel num log.

    Nao escreve nada em disco: e' decoracao de espera, nao evidencia. Um erro
    dentro do bloco `with` ainda limpa a linha antes de propagar -- caso
    contrario a mensagem de erro apareceria colada no fim do spinner.
    """

    def __init__(self, message: str = "Analisando", stream: TextIO | None = None, interval: float = 0.1, *,
                 detail=None, reminder: float = 30.0):
        self.message = message
        self.stream = stream if stream is not None else sys.stderr
        self.interval = interval
        # `detail` diz o que esta acontecendo agora (por exemplo, o ultimo arquivo que o agente mexeu); `reminder`
        # e' de quanto em quanto tempo, sem terminal interativo, uma linha lembra que ainda esta trabalhando.
        self.detail = detail
        self.reminder = reminder
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._animated = False
        self._largura = len(message) + 12

    def _detalhe(self) -> str:
        if self.detail is None:
            return ""
        try:
            return self.detail() or ""
        except Exception:
            return ""  # decoracao de espera nunca derruba o comando

    def _is_tty(self) -> bool:
        try:
            return bool(self.stream.isatty())
        except (AttributeError, ValueError):
            return False

    def _run(self) -> None:
        started = time.monotonic()
        detalhe, lido_em = "", float("-inf")
        for tick in itertools.count():
            if self._stop.is_set():
                return
            if time.monotonic() - lido_em >= 1.0:  # o detalhe pode custar um disco: no maximo uma vez por segundo
                detalhe, lido_em = self._detalhe(), time.monotonic()
            linha = _frame_line(tick, time.monotonic() - started, self.message, enabled=supports_color(self.stream), detail=detalhe)
            self._largura = max(self._largura, len(linha))
            self.stream.write(linha)
            self.stream.flush()
            self._stop.wait(self.interval)

    def _lembrar(self) -> None:
        """Sem terminal interativo nao ha animacao: de tempos em tempos, uma linha nova diz que segue trabalhando."""
        started = time.monotonic()
        while not self._stop.wait(self.reminder):
            detalhe = self._detalhe()
            self.stream.write(f"  … {_tempo_corrido(time.monotonic() - started)}" + (f" · {detalhe}" if detalhe else "") + "\n")
            self.stream.flush()

    def __enter__(self) -> "Spinner":
        self._animated = self._is_tty()
        if not self._animated:
            self.stream.write(f"{self.message}…\n")
            self.stream.flush()
            if self.reminder and self.reminder > 0:
                self._thread = threading.Thread(target=self._lembrar, daemon=True)
                self._thread.start()
            return self
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=1)
        if self._animated:
            # Sobrescreve a linha do ultimo frame com espacos, para o que vem
            # depois (o relatorio) nao ficar colado na cauda da animacao.
            self.stream.write("\r" + " " * self._largura + "\r")
            self.stream.flush()
        return False


def render_box(lines: list[str], *, title: str | None = None, meta: str | None = None) -> str:
    """Caixa Unicode simples ao redor de `lines`. A largura e' medida sem
    codigo ANSI (`strip_ansi`), senao a caixa ficaria larga demais quando as
    linhas vierem coloridas -- o codigo de escape nao ocupa coluna na tela.

    Com `title` (e opcionalmente `meta`), a borda de cima carrega os dois em
    vez de ficar em branco -- `┌─ TITULO ──── meta ─┐` -- e a largura da
    caixa cresce para caber essa linha inteira quando ela for maior que o
    conteudo."""
    content_width = max((len(strip_ansi(line)) for line in lines), default=0)
    header_prefix = f"─ {title} " if title else ""
    header_suffix = f" {meta} ─" if meta else ""
    header_core = len(header_prefix) + len(header_suffix)
    width = max(content_width, header_core)
    if header_prefix or header_suffix:
        fill = max(width - header_core + 2, 1)
        top = "┌" + header_prefix + "─" * fill + header_suffix + "┐"
    else:
        top = "┌" + "─" * (width + 2) + "┐"
    bottom = "└" + "─" * (width + 2) + "┘"
    body = [f"│ {line}{' ' * (width - len(strip_ansi(line)))} │" for line in lines]
    return "\n".join([top, *body, bottom])


# Fonte figlet "ANSI Shadow" pronta -- não é gerada, é o texto literal (a
# mesma arte que aparece em banners de outras CLIs). Largura fixa, sem
# depender de largura de terminal nem de cor truecolor: funciona em
# qualquer terminal que renderize os caracteres de desenho de caixa (Unicode
# básico, suportado por qualquer fonte monoespaçada moderna).
_WORDMARK_LINES = (
    "███████╗███████╗███╗   ██╗████████╗██████╗ ██╗   ██╗",
    "██╔════╝██╔════╝████╗  ██║╚══██╔══╝██╔══██╗╚██╗ ██╔╝",
    "███████╗█████╗  ██╔██╗ ██║   ██║   ██████╔╝ ╚████╔╝ ",
    "╚════██║██╔══╝  ██║╚██╗██║   ██║   ██╔══██╗  ╚██╔╝  ",
    "███████║███████╗██║ ╚████║   ██║   ██║  ██║   ██║   ",
    "╚══════╝╚══════╝╚═╝  ╚═══╝   ╚═╝   ╚═╝  ╚═╝   ╚═╝   ",
)
# Degradê do branco ao verde da landing (#39ff14), um tom por linha, de cima pra baixo.
_WORDMARK_GRADIENT = ("wordmark_1", "wordmark_2", "wordmark_3", "wordmark_4", "wordmark_5", "bright_green")


def render_wordmark(version: str | None = None, *, enabled: bool | None = None) -> str:
    """SENTRY na fonte figlet "ANSI Shadow", em degradê do branco (topo) ao
    verde vivo (base). Com `version`, a versão do pacote aparece no pezinho
    direito -- colada depois da última letra, na mesma linha, sem ganhar
    cabeçalho ou caixa própria."""
    if enabled is None:
        enabled = supports_color()
    rendered = [paint(line, color, enabled=enabled) for line, color in zip(_WORDMARK_LINES, _WORDMARK_GRADIENT)]
    if version:
        last_body = paint(_WORDMARK_LINES[-1].rstrip(), _WORDMARK_GRADIENT[-1], enabled=enabled)
        rendered[-1] = last_body + "  " + paint(f"v{version}", "bright_green", enabled=enabled)
    return "\n".join(rendered)


# Largura de referencia para o tracinho de preenchimento de render_section.
_LINE_WIDTH = 78


def render_section(title: str, prefix_symbol: str = "", *, enabled: bool | None = None) -> str:
    """Cabeçalho de bloco, tipo 'INICIALIZANDO' -- maiúsculo e verde, com um
    tracinho (`─`) na frente e outro depois que preenche o resto da linha
    larga do terminal, sem passar de `_LINE_WIDTH` nem estourar um terminal
    mais estreito. Os dois tracinhos usam a mesma cor apagada e o mesmo
    espaçamento de um espaço -- só o texto do título é que fica mais vivo."""
    label = title.upper()
    used = (len(prefix_symbol) + 1 if prefix_symbol else 0) + len(label) + 1
    width = min(_LINE_WIDTH, shutil.get_terminal_size(fallback=(_LINE_WIDTH, 24)).columns)
    dash = "─" * max(width - used, 3)
    prefix = f"{paint(prefix_symbol, 'dim_green', enabled=enabled)} " if prefix_symbol else ""
    return f"{prefix}{paint(label, 'bright_green', enabled=enabled)} {paint(dash, 'dim_green', enabled=enabled)}"


def render_checklist_item(text: str, *, detail: str | None = None, detail_color: str = "blue",
                          enabled: bool | None = None) -> str:
    """Uma linha do checklist do `init`: o `✓` verde, o texto e, opcionalmente,
    um detalhe colorido depois (ex.: versão do Python)."""
    line = f"{paint(VERDICT_SYMBOL['aprovado'], 'green', enabled=enabled)} {text}"
    if detail:
        line += " " + paint(detail, detail_color, enabled=enabled)
    return line


def render_git_row(branch: str, clean: bool, *, enabled: bool | None = None) -> str:
    """A linha `git repo` do `init`: informa o branch e se a árvore tem alterações. Árvore com
    alterações não é erro -- o próprio `init` acabou de criar arquivos que ninguém commitou --,
    então ela sai neutra (`○` cinza, "com alterações"), nunca com o `✗` vermelho de uma falha."""
    if clean:
        return paint(f"{VERDICT_SYMBOL['aprovado']} git repo branch {branch} limpo", "green", enabled=enabled)
    return paint(f"{VERDICT_SYMBOL['inconclusivo']} git repo branch {branch} com alterações", "gray", enabled=enabled)


def render_masthead(payload: dict, *, enabled: bool | None = None) -> str:
    """Caixa curta no topo do relatório impresso no terminal: projeto, commit e
    veredito com símbolo e cor. Recebe o mesmo formato de payload que
    `reporting.markdown_report` -- nunca escrito em disco, só impresso."""
    if enabled is None:
        enabled = supports_color()
    data = payload.get("data") or {}
    status = (data.get("verdict") or {}).get("status", "inconclusivo")
    symbol = VERDICT_SYMBOL.get(status, "?")
    veredito = f"Veredito: {paint(symbol, VERDICT_COLOR.get(status, 'gray'), enabled=enabled)} {status.capitalize()}"
    commit = data.get("commit")
    lines = [
        f"Projeto: {data.get('project', '?')}",
        f"Commit: {commit[:12] if commit else 'indisponível'}",
        veredito,
    ]
    return render_box(lines)


def render_dashboard(payload: dict, *, enabled: bool | None = None) -> str:
    """Rodapé compacto depois do relatório impresso: testes, cobertura global e
    achados por severidade. Mesma regra do masthead -- só para o terminal."""
    data = payload.get("data") or {}
    config = data.get("configuration") or {}
    execution = config.get("test_execution") or {}
    coverage = config.get("coverage") or {}
    global_percent = coverage.get("global_percent")
    cobertura = f"{global_percent:.2f}%".replace(".", ",") if global_percent is not None else "indisponível"
    by_severity: dict[str, int] = {}
    for finding in data.get("findings") or []:
        severity = finding.get("severity", "?")
        by_severity[severity] = by_severity.get(severity, 0) + 1
    achados = ", ".join(
        f"{paint(SEVERITY_SYMBOL.get(severity, '·'), SEVERITY_COLOR.get(severity, 'gray'), enabled=enabled)} {severity}={count}"
        for severity, count in by_severity.items()
    ) or "nenhum"
    lines = [
        f"Testes: {execution.get('passed', 0)} passou, {execution.get('failed', 0)} falhou" if execution
        else "Testes: não executados nesta análise",
        f"Cobertura global: {cobertura}",
        f"Achados: {achados}",
    ]
    return render_box(lines)
