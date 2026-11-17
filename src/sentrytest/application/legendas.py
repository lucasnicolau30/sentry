"""`sentry training` sem agente: o Sentry monta o vídeo e desenha as legendas com o `ffmpeg`.

O Sentry já grava o roteiro no Playwright e sabe o texto e o instante de cada passo; falta só pôr as
legendas no quadro. Desenhá-las aqui, e não pedir ao agente, torna a legenda obrigatória e igual em todo
vídeo: a faixa tem sempre o mesmo tamanho e o mesmo lugar, uma legenda por passo, e só mudam as cores e a
fonte do `brand.md`. Não gasta token e leva segundos.

Layout fixo, em 1920x1080: a gravação reduzida a 1707x960 e centralizada em cima, sobre um fundo na cor do
brand; embaixo, uma faixa de 120 px separada por uma linha na cor de acento, com a legenda centralizada.
"""
import os
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

from . import brand as brand_md

LARGURA, ALTURA = 1920, 1080
FAIXA = 120
QUADRO_LARGURA, QUADRO_ALTURA = 1707, ALTURA - FAIXA
LINHA_DE_ACENTO = 2
QUADROS_POR_SEGUNDO = 30
TEMPO_DA_MONTAGEM = 900
TEMPO_DA_CONSULTA = 60

# Tamanho da legenda e quantos caracteres cabem por linha na largura da faixa. Duas linhas no tamanho
# normal; se a fala for longa, três linhas no tamanho pequeno; passou disso, é cortada com reticências.
TAMANHO_NORMAL, LARGURA_NORMAL, LINHAS_NORMAL = 38, 80, 2
TAMANHO_PEQUENO, LARGURA_PEQUENA, LINHAS_PEQUENA = 28, 108, 3

COR_FUNDO_PADRAO = "#111111"
COR_TEXTO_PADRAO = "#ffffff"
COR_ACENTO_PADRAO = "#39ff14"
FONTES_DE_RESERVA = ("arial.ttf", "dejavusans.ttf", "liberationsans-regular.ttf", "helvetica.ttc", "arialuni.ttf")
INSTALAR_FFMPEG = "https://ffmpeg.org/download.html"
_EXTENSOES_DE_FONTE = (".ttf", ".otf", ".ttc")
_ESTILOS = ("bold", "italic", "oblique", "light", "thin", "black", "medium", "semibold", "condensed")


def pastas_de_fontes() -> list[Path]:
    """Onde o sistema guarda fontes, no Windows, no macOS e no Linux; as que não existem ficam de fora."""
    casa = Path.home()
    candidatas = [
        Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
        Path(os.environ.get("LOCALAPPDATA", casa / "AppData" / "Local")) / "Microsoft" / "Windows" / "Fonts",
        Path("/Library/Fonts"), Path("/System/Library/Fonts"), casa / "Library" / "Fonts",
        Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), casa / ".fonts", casa / ".local" / "share" / "fonts",
    ]
    return [pasta for pasta in candidatas if pasta.is_dir()]


def _normalizar(nome: str) -> str:
    return re.sub(r"[^a-z0-9]", "", nome.lower())


def procurar_fonte(nome: str, pastas: list[Path] | None = None) -> Path | None:
    """O arquivo da fonte `nome` (ex.: "Noto Sans" acha NotoSans-Regular.ttf); o estilo normal vem antes do negrito."""
    alvo = _normalizar(nome)
    achados = []
    for pasta in pastas if pastas is not None else pastas_de_fontes():
        for arquivo in pasta.rglob("*"):
            if arquivo.suffix.lower() in _EXTENSOES_DE_FONTE and _normalizar(arquivo.stem).startswith(alvo):
                estilos = sum(estilo in arquivo.stem.lower() for estilo in _ESTILOS)
                achados.append((estilos, len(arquivo.stem), arquivo))
    return min(achados, key=lambda item: item[:2])[2] if achados else None


def fonte_da_legenda(root: Path, pastas: list[Path] | None = None) -> Path:
    """A `fonte_corpo` do brand.md; sem ela, ou sem achá-la, Arial ou DejaVu Sans. Sem nenhuma, erro claro."""
    atual = brand_md.carregar(root)
    pedida = atual.tokens.get("fonte_corpo") if atual else None
    if pedida:
        achada = procurar_fonte(pedida, pastas)
        if achada:
            return achada
    for reserva in FONTES_DE_RESERVA:
        achada = procurar_fonte(Path(reserva).stem, pastas)
        if achada:
            return achada
    raise ValueError(f"não achei a fonte das legendas ({pedida or 'Arial'}) nem uma reserva (Arial ou DejaVu Sans) nas fontes "
                     "do sistema; instale uma delas, ou declare em fonte_corpo, no .sentry/brand.md, uma fonte instalada")


def cores_do_projeto(root: Path) -> dict[str, str]:
    """Fundo, texto e acento da legenda, em `#rrggbb`: os do brand.md e, onde faltam, os padrões do Sentry."""
    atual = brand_md.carregar(root)
    tokens = atual.tokens if atual else {}
    return {"fundo": brand_md.normalizar_cor(tokens.get("cor_fundo") or COR_FUNDO_PADRAO),
            "texto": brand_md.normalizar_cor(tokens.get("cor_texto") or COR_TEXTO_PADRAO),
            "acento": brand_md.normalizar_cor(tokens.get("cor_acento") or COR_ACENTO_PADRAO)}


def quebrar(texto: str) -> tuple[list[str], int]:
    """As linhas da legenda e o tamanho da fonte: sempre cabe na faixa."""
    limpo = " ".join(texto.split())
    linhas = textwrap.wrap(limpo, LARGURA_NORMAL)
    if len(linhas) <= LINHAS_NORMAL:
        return linhas, TAMANHO_NORMAL
    linhas = textwrap.wrap(limpo, LARGURA_PEQUENA)
    if len(linhas) <= LINHAS_PEQUENA:
        return linhas, TAMANHO_PEQUENO
    linhas = linhas[:LINHAS_PEQUENA]
    linhas[-1] = linhas[-1][:LARGURA_PEQUENA - 1].rstrip() + "…"
    return linhas, TAMANHO_PEQUENO


def _cor(cor: str) -> str:
    return "0x" + cor.lstrip("#").upper()


def intervalos(passos: list[dict], duracao: float) -> list[tuple[float, float]]:
    """Cada legenda vai do início do seu passo ao início do próximo; a última, até o fim da gravação."""
    inicios = [float(passo["inicio"]) for passo in passos]
    fins = inicios[1:] + [max(float(duracao), inicios[-1] + 1)]
    return list(zip(inicios, fins))


def montar_filtro(passos: list[dict], duracao: float, cores: dict[str, str], fonte: str, arquivos: list[str]) -> str:
    """O grafo de filtros do ffmpeg: fundo, gravação reduzida em cima, linha de acento e uma legenda por passo."""
    partes = [
        f"color=c={_cor(cores['fundo'])}:s={LARGURA}x{ALTURA}:r={QUADROS_POR_SEGUNDO}[fundo]",
        f"[0:v]scale={QUADRO_LARGURA}:{QUADRO_ALTURA}:flags=lanczos,fps={QUADROS_POR_SEGUNDO},setsar=1[quadro]",
        "[fundo][quadro]overlay=x=(W-w)/2:y=0:shortest=1[b0]",
        f"[b0]drawbox=x=0:y={QUADRO_ALTURA}:w={LARGURA}:h={LINHA_DE_ACENTO}:color={_cor(cores['acento'])}:t=fill[b1]",
    ]
    rotulo = 1
    for (inicio, fim), arquivo, passo in zip(intervalos(passos, duracao), arquivos, passos):
        tamanho = quebrar(passo["fala"])[1]
        partes.append(
            f"[b{rotulo}]drawtext=fontfile={fonte}:textfile={arquivo}:fontsize={tamanho}:fontcolor={_cor(cores['texto'])}"
            f":line_spacing=8:x=(w-text_w)/2:y={QUADRO_ALTURA + LINHA_DE_ACENTO}+({FAIXA - LINHA_DE_ACENTO}-text_h)/2"
            f":enable='between(t,{inicio:.3f},{fim:.3f})'[b{rotulo + 1}]")
        rotulo += 1
    partes.append(f"[b{rotulo}]format=yuv420p[saida]")
    return ";".join(partes)


def ffmpeg_tem_drawtext(ffmpeg: str = "ffmpeg", *, run=None) -> bool:
    """Sem o filtro `drawtext` o ffmpeg não escreve texto no quadro (builds enxutos não o trazem)."""
    run = run or subprocess.run
    try:
        resultado = run([ffmpeg, "-hide_banner", "-filters"], capture_output=True, timeout=TEMPO_DA_CONSULTA,
                        text=True, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return False
    return resultado.returncode == 0 and re.search(r"\bdrawtext\b", resultado.stdout or "") is not None


def checar_ferramentas(*, which=None, run=None) -> str:
    """O caminho do ffmpeg, depois de conferir que ele e o ffprobe existem e que o ffmpeg desenha texto."""
    which = which or shutil.which
    for nome in ("ffmpeg", "ffprobe"):
        if not which(nome):
            raise ValueError(f"falta o `{nome}` (o Sentry monta e confere o vídeo com ele); instale em {INSTALAR_FFMPEG}")
    ffmpeg = which("ffmpeg")
    if not ffmpeg_tem_drawtext(ffmpeg, run=run):
        raise ValueError("este `ffmpeg` não desenha texto (falta o filtro drawtext), e sem ele não há legenda; "
                         f"instale a versão completa (full build) em {INSTALAR_FFMPEG}")
    return ffmpeg


def montar_video(webm: Path, passos: list[dict], duracao: float, saida: Path, *, cores: dict[str, str], fonte: Path,
                 ffmpeg: str = "ffmpeg", run=None) -> Path:
    """Grava em `saida` o vídeo final: a gravação com uma legenda por passo. ValueError, sem deixar arquivo parcial."""
    run = run or subprocess.run
    pasta = saida.parent / "_legendas"
    shutil.rmtree(pasta, ignore_errors=True)
    pasta.mkdir(parents=True)
    try:
        arquivos = []
        for n, passo in enumerate(passos, start=1):
            arquivo = f"legenda-{n}.txt"
            (pasta / arquivo).write_text("\n".join(quebrar(passo["fala"])[0]), encoding="utf-8", newline="\n")
            arquivos.append(arquivo)
        nome_da_fonte = "fonte" + fonte.suffix.lower()
        shutil.copyfile(fonte, pasta / nome_da_fonte)
        grafo = montar_filtro(passos, duracao, cores, nome_da_fonte, arquivos)
        comando = [ffmpeg, "-y", "-v", "error", "-i", str(webm.resolve()), "-filter_complex", grafo, "-map", "[saida]", "-an",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                   str(saida.resolve())]
        try:
            # Caminhos relativos (a fonte e os textos) rodam dentro da pasta: o `:` da letra do disco quebra o drawtext.
            resultado = run(comando, cwd=pasta, capture_output=True, timeout=TEMPO_DA_MONTAGEM,
                            text=True, encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            raise ValueError(f"o ffmpeg passou de {TEMPO_DA_MONTAGEM // 60} min sem terminar de montar o vídeo") from None
        except OSError as erro:
            raise ValueError(f"não foi possível executar o ffmpeg: {erro}") from None
        if resultado.returncode != 0:
            saida.unlink(missing_ok=True)
            detalhe = (resultado.stderr or resultado.stdout or "").strip()[-500:]
            raise ValueError(f"o ffmpeg terminou com código {resultado.returncode} ao montar as legendas"
                             + (f": {detalhe}" if detalhe else ""))
        return saida
    finally:
        shutil.rmtree(pasta, ignore_errors=True)
