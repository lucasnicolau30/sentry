"""`sentry training`: o vídeo de treinamento de um módulo, do roteiro ao .mp4.

O roteiro é declarativo (`.sentry/training/<modulo>.json`): ações são dados,
nunca código, para que o Sentry valide e revise o roteiro no diff sem executar
nada de ninguém. O Playwright do Python grava os passos com o tempo de cada
um -- dentro do pacote, para funcionar em qualquer projeto, sem depender de
Node nem de um `frontend/` -- e o brag, acionado pelo agente configurado como no
`promo`, monta o vídeo com as legendas.
"""
import importlib
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import brand as brand_md
from . import legendas, prompts, promo
from .promo import (
    PASTA_DE_MIDIA, SAIDA_DO_BRAG, _detalhe, acionar_brag, checar_dependencias, conferir_video, exigir_ffprobe,
    validar_idioma)

sync_playwright = None
PlaywrightError = Exception


def _carregar_playwright() -> bool:
    """(Re)carrega o Playwright; é chamado de novo depois que o Sentry o instala, para
    não obrigar o usuário a rodar o comando duas vezes."""
    global sync_playwright, PlaywrightError
    importlib.invalidate_caches()
    try:
        from playwright.sync_api import Error, sync_playwright as carregado
    except ImportError:
        sync_playwright, PlaywrightError = None, Exception
        return False
    sync_playwright, PlaywrightError = carregado, Error
    return True


_carregar_playwright()

PASTA_DE_ROTEIROS = Path(".sentry") / "training"
ACOES = ("ir", "digitar", "clicar", "apontar")
TAMANHO_MAXIMO_DO_MODULO = 64
VIEWPORT = {"width": 1920, "height": 1080}
MS_POR_PALAVRA = 380
# O preparo (passos "manual": false, como o login) se repete em todo módulo e não é o assunto do vídeo: ritmo mais curto.
MINIMO_DO_PREPARO_MS = 1600
MS_POR_PALAVRA_DO_PREPARO = 250
ATRASO_DA_DIGITACAO_MS, ATRASO_DA_DIGITACAO_DO_PREPARO_MS = 70, 35
QUADROS_DO_MOUSE, QUADROS_DO_MOUSE_DO_PREPARO = 40, 20
ESPERA_INICIAL_MS = 600  # a página de `base` já carregou (networkidle) quando a gravação começa
MINIMO_POR_PASSO_MS = 2500
# O vídeo final tem a duração da gravação: não pode ser mais curto (cortaria passos) nem passar muito dela.
# A gravação é medida pelo relógio do Sentry e o vídeo pelo ffprobe, daí 1 s de margem para baixo.
MARGEM_DA_MEDIDA_S = 1.5  # a mesma tolerância com que a gravação é aceita (TOLERANCIA_DO_RELOGIO_S)
EXCESSO_MAXIMO_S = 5
TOLERANCIA_DO_RELOGIO_S = 1.5  # quanto o .webm pode diferir do tempo que os passos levaram
GRAVACOES_POR_VIDEO = 2  # a gravação mais uma repetição
QUEM = "o vídeo do treinamento"
TEMPO_DO_SELETOR_MS = 10000
INSTALAR_PLAYWRIGHT = "pip install playwright && playwright install chromium"
TEMPO_DA_INSTALACAO_DO_PLAYWRIGHT = 900
_LOCAL_DA_INSTALACAO = re.compile(r"Install location:\s+(.+)")
_NOME_DE_MODULO = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
# Senha nunca fica escrita no roteiro: o `valor` de um passo `digitar` aceita ${NOME}, lido do ambiente na hora de gravar.
_REFERENCIA = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")
_SO_REFERENCIAS = re.compile(r"(?:\$\{[A-Za-z_][A-Za-z0-9_]*\})*")
_CAMPO_DE_SENHA = re.compile(r"password|passwd|senha", re.IGNORECASE)
MASCARA_DO_SEGREDO = "***"

IDIOMA_NO_PROMPT = {"pt": "português do Brasil (PT-BR)", "en": "English"}


def validar_modulo(modulo: str) -> str:
    """O nome vira nome de arquivo: separadores de caminho deixariam `../` ler fora da pasta."""
    if len(modulo) > TAMANHO_MAXIMO_DO_MODULO:
        raise ValueError(f"nome de módulo longo demais ({len(modulo)} caracteres); "
                         f"o máximo é {TAMANHO_MAXIMO_DO_MODULO}")
    if not _NOME_DE_MODULO.fullmatch(modulo) or ".." in modulo:
        raise ValueError(f"nome de módulo inválido: {modulo!r}; use letras, números, '.', '_' e '-'")
    return modulo


def caminho_do_roteiro(root: Path, modulo: str) -> Path:
    return root / PASTA_DE_ROTEIROS / f"{validar_modulo(modulo)}.json"


def _texto(valor) -> bool:
    return isinstance(valor, str) and bool(valor.strip())


def validar_roteiro(dados) -> list[str]:
    """Os erros do roteiro, cada um dizendo em que passo e em que campo."""
    if not isinstance(dados, dict):
        return ["o roteiro deve ser um objeto JSON"]
    erros = []
    base = dados.get("base")
    if not _texto(base) or not re.match(r"https?://", base):
        erros.append("campo 'base' ausente ou sem http(s)://")
    if not _texto(dados.get("titulo")):
        erros.append("campo 'titulo' ausente ou vazio")
    passos = dados.get("passos")
    if not isinstance(passos, list) or not passos:
        erros.append("campo 'passos' ausente ou vazio")
        return erros
    for n, passo in enumerate(passos, start=1):
        if not isinstance(passo, dict):
            erros.append(f"passo {n}: deve ser um objeto")
            continue
        for campo in ("titulo", "fala"):
            if not _texto(passo.get(campo)):
                erros.append(f"passo {n}: campo '{campo}' ausente ou vazio")
        if "manual" in passo and not isinstance(passo["manual"], bool):
            erros.append(f"passo {n}: campo 'manual' deve ser true ou false")
        erros.extend(_validar_acao(n, passo.get("acao")))
    return erros


def _validar_acao(n: int, acao) -> list[str]:
    if not isinstance(acao, dict):
        return [f"passo {n}: campo 'acao' ausente ou não é um objeto"]
    nomes = [chave for chave in acao if chave != "valor"]
    if len(nomes) != 1:
        return [f"passo {n}: 'acao' deve ter exatamente uma das ações: {', '.join(ACOES)}"]
    nome = nomes[0]
    if nome not in ACOES:
        return [f"passo {n}: ação desconhecida '{nome}'; use uma de: {', '.join(ACOES)}"]
    if not _texto(acao[nome]):
        return [f"passo {n}: a ação '{nome}' tem {'caminho' if nome == 'ir' else 'seletor'} vazio"]
    if nome == "digitar" and not isinstance(acao.get("valor"), str):
        return [f"passo {n}: a ação 'digitar' precisa de 'valor'"]
    if nome == "digitar" and _CAMPO_DE_SENHA.search(acao[nome]) and not _SO_REFERENCIAS.fullmatch(acao["valor"]):
        return [f"passo {n}: a senha não pode ficar escrita no roteiro; use ${{NOME}}, uma variável de ambiente "
                "(ou do .env do projeto), no 'valor'"]
    return []


def carregar_roteiro(root: Path, modulo: str) -> dict:
    caminho = caminho_do_roteiro(root, modulo)
    mostrado = caminho.relative_to(root).as_posix()
    if not caminho.is_file():
        raise ValueError(f"roteiro não encontrado: esperava {mostrado}")
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{mostrado}: JSON inválido na linha {error.lineno}, "
                         f"coluna {error.colno}: {error.msg}") from None
    erros = validar_roteiro(dados)
    if erros:
        raise ValueError(f"{mostrado}: " + "; ".join(erros))
    return dados


def ler_env(root: Path) -> dict[str, str]:
    """As variáveis do `.env` do projeto (`CHAVE=valor`, com `export`, aspas e comentários); sem arquivo, nenhuma."""
    try:
        linhas = (root / ".env").read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return {}
    lidas = {}
    for linha in linhas:
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, _, valor = linha.removeprefix("export ").partition("=")
        valor = valor.strip()
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
            valor = valor[1:-1]
        lidas[chave.strip()] = valor
    return lidas


def _referencias(roteiro: dict) -> list[tuple[int, str]]:
    """(passo, NOME) de cada ${NOME} no `valor` dos passos `digitar`."""
    achadas = []
    for n, passo in enumerate(roteiro["passos"], start=1):
        acao = passo["acao"]
        if "digitar" in acao:
            achadas.extend((n, nome) for nome in _REFERENCIA.findall(acao.get("valor", "")))
    return achadas


def resolver_valores(root: Path, roteiro: dict, ambiente: dict | None = None) -> tuple[dict, list[str]]:
    """O roteiro com cada ${NOME} trocado pelo valor (ambiente do processo; se faltar, o `.env`), e os valores
    lidos, para nunca aparecerem numa mensagem. Só serve para gravar: o roteiro lido do disco não muda."""
    ambiente = {**ler_env(root), **(os.environ if ambiente is None else ambiente)}
    faltando = [(n, nome) for n, nome in _referencias(roteiro) if not ambiente.get(nome)]
    if faltando:
        n, nome = faltando[0]
        raise ValueError(f"a variável {nome}, usada no passo {n} do roteiro, não está definida no ambiente nem no .env; "
                         "defina-a antes de gravar")
    segredos = []
    passos = []
    for passo in roteiro["passos"]:
        acao = passo["acao"]
        if "digitar" in acao and _REFERENCIA.search(acao.get("valor", "")):
            valor = _REFERENCIA.sub(lambda achado: ambiente[achado.group(1)], acao["valor"])
            segredos.extend(ambiente[nome] for nome in _REFERENCIA.findall(acao["valor"]))
            passo = {**passo, "acao": {**acao, "valor": valor}}
        passos.append(passo)
    return {**roteiro, "passos": passos}, segredos


def ocultar(texto: str, segredos: list[str]) -> str:
    """O texto sem nenhum dos valores secretos."""
    for segredo in sorted(set(segredos), key=len, reverse=True):
        texto = texto.replace(segredo, MASCARA_DO_SEGREDO)
    return texto


def variaveis_ausentes(root: Path) -> list[str]:
    """Para o `sentry check`: avisos das ${NOME} dos roteiros que não estão no ambiente nem no `.env`."""
    pasta = root / PASTA_DE_ROTEIROS
    ambiente = {**ler_env(root), **os.environ}
    avisos = []
    for arquivo in sorted(pasta.glob("*.json")) if pasta.is_dir() else []:
        try:
            roteiro = carregar_roteiro(root, arquivo.stem)
        except ValueError:
            continue  # roteiro inválido: quem o recusa é o `validar_roteiros_declarados`
        avisos.extend(f"{arquivo.relative_to(root).as_posix()} (passo {n}): a variável {nome} não está definida no ambiente "
                      "nem no .env" for n, nome in _referencias(roteiro) if not ambiente.get(nome))
    return avisos


def validar_roteiros_declarados(root: Path) -> list[str]:
    """Para o `sentry check`: todos os roteiros da pasta, antes de gastar uma gravação."""
    pasta = root / PASTA_DE_ROTEIROS
    erros = []
    for arquivo in sorted(pasta.glob("*.json")) if pasta.is_dir() else []:
        try:
            carregar_roteiro(root, arquivo.stem)
        except ValueError as error:
            erros.append(str(error))
    return erros


def navegador_instalado(*, python: str | None = None, run=None) -> bool:
    """O Chromium e o que o Playwright precisa para gravar vídeo estão em disco?

    Pergunta ao próprio Playwright onde cada coisa deveria estar (`--dry-run`) em vez de
    subir o driver, que imprime ruído no stderr só por ser consultado.
    """
    run = run or subprocess.run
    try:
        resultado = run([python or sys.executable, "-m", "playwright", "install", "--dry-run", "chromium"],
                        capture_output=True, timeout=60, text=True, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return False
    if resultado.returncode != 0:
        return False
    locais = [Path(achado.strip()) for achado in _LOCAL_DA_INSTALACAO.findall(resultado.stdout or "")]
    return bool(locais) and all(local.is_dir() for local in locais)


def _instalar(comando: list[str], o_que: str, run) -> None:
    try:
        resultado = run(comando, capture_output=True, timeout=TEMPO_DA_INSTALACAO_DO_PLAYWRIGHT,
                        text=True, encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as erro:
        raise ValueError(f"não foi possível instalar {o_que}: {erro}; "
                         f"instale à mão com: {INSTALAR_PLAYWRIGHT}") from None
    if resultado.returncode != 0:
        raise ValueError(f"a instalação {o_que} falhou: {_detalhe(resultado)}; "
                         f"instale à mão com: {INSTALAR_PLAYWRIGHT}")


def garantir_playwright(*, python: str | None = None, run=None, avisar=print) -> None:
    """Instala o que faltar do Playwright (pacote e Chromium) com o Python que executa o Sentry.

    O mesmo Python, e não o `pip` do PATH, porque é nele que o comando vai procurar o pacote.
    """
    python = python or sys.executable
    run = run or subprocess.run
    if sync_playwright is None:
        avisar("O Playwright não está instalado; instalando com pip...")
        _instalar([python, "-m", "pip", "install", "playwright"], "do Playwright (pip)", run)
        if not _carregar_playwright():
            raise ValueError("o pip instalou o Playwright, mas o Python do Sentry não o carregou; "
                             f"instale à mão com: {INSTALAR_PLAYWRIGHT}")
    if not navegador_instalado(python=python, run=run):
        avisar("O navegador do Playwright não está instalado; baixando o Chromium (cerca de 150 MB)...")
        _instalar([python, "-m", "playwright", "install", "chromium"], "do Chromium", run)
        if not navegador_instalado(python=python, run=run):
            raise ValueError("o Chromium foi instalado, mas o Playwright não o encontrou; "
                             f"instale à mão com: {INSTALAR_PLAYWRIGHT}")


def checar_dependencias_training(root: Path, *, agente=None, which=None, home: Path | None = None,
                                 run=None, avisar=print):
    """As do `promo` mais o Playwright, instalado se faltar. Devolve o agente a acionar."""
    acionado = checar_dependencias(root, agente=agente, which=which, home=home, run=run, avisar=avisar)
    garantir_playwright(run=run, avisar=avisar)
    return acionado


def app_responde(base: str, timeout: float = 5) -> None:
    """Qualquer resposta HTTP serve (até 404): o que importa é ter alguém na porta."""
    try:
        # App de desenvolvimento costuma ter certificado autoassinado; quem aponta o app é o próprio usuário.
        urllib.request.urlopen(base, timeout=timeout, context=ssl._create_unverified_context()).close()
    except urllib.error.HTTPError:
        return
    except (urllib.error.URLError, OSError) as error:
        motivo = getattr(error, "reason", error)
        raise ValueError(f"o app em {base} não respondeu ({motivo}); suba o app antes de gravar") from None


# O vídeo do Playwright não desenha o mouse: o cursor e a onda do clique vivem na própria página.
CURSOR_MODELO = """
(() => {
  const montar = () => {
    if (document.getElementById("__cur")) return;
    const cur = document.createElement("div");
    cur.id = "__cur";
    cur.style.cssText = "position:fixed;left:-50px;top:-50px;z-index:2147483647;pointer-events:none;width:30px;height:30px;transform:translate(-4px,-3px);filter:drop-shadow(0 2px 4px rgba(0,0,0,.6))";
    cur.innerHTML = '<svg width="30" height="30" viewBox="0 0 24 24"><path d="M4 2l15 9-6.5 1.5L9 19z" fill="__COR__" stroke="__CONTORNO__" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    document.documentElement.appendChild(cur);
    addEventListener("mousemove", (e) => { cur.style.left = e.clientX + "px"; cur.style.top = e.clientY + "px"; }, true);
    addEventListener("mousedown", (e) => {
      const r = document.createElement("div");
      r.style.cssText = `position:fixed;left:${e.clientX}px;top:${e.clientY}px;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;border:3px solid __COR__;z-index:2147483646;pointer-events:none;opacity:.9;transition:transform .55s ease-out,opacity .55s ease-out`;
      document.documentElement.appendChild(r);
      requestAnimationFrame(() => { r.style.transform = "scale(4)"; r.style.opacity = "0"; });
      setTimeout(() => r.remove(), 700);
    }, true);
  };
  if (document.readyState === "loading") addEventListener("DOMContentLoaded", montar); else montar();
})();
"""

COR_NEUTRA_DO_CURSOR = "#ffffff"
CONTORNO_ESCURO, CONTORNO_CLARO = "#0b0b0b", "#ffffff"


def _luminosidade(cor: str) -> float:
    r, g, b = brand_md.rgb(cor)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def contorno_do_cursor(cor: str) -> str:
    """Escuro sobre uma cor clara, claro sobre uma escura: o cursor continua visível em qualquer fundo."""
    return CONTORNO_ESCURO if _luminosidade(cor) > 0.5 else CONTORNO_CLARO


def cursor_js(cor: str) -> str:
    """O script do cursor e da onda do clique, na cor dada (`#RGB` ou `#RRGGBB`)."""
    cor = brand_md.normalizar_cor(cor)
    return CURSOR_MODELO.replace("__COR__", cor).replace("__CONTORNO__", contorno_do_cursor(cor))


def cor_do_cursor(root: Path, ler_cor_do_app=None) -> str:
    """A cor do cursor: o `cor_acento` do brand.md; sem ele, a que o app declara; sem ela, um neutro.

    O cursor é cosmético: uma leitura do app que falha deixa o neutro, nunca para a gravação.
    """
    atual = brand_md.carregar(root)
    if atual is not None and atual.tokens.get("cor_acento"):
        return brand_md.normalizar_cor(atual.tokens["cor_acento"])
    try:
        lida = ler_cor_do_app() if ler_cor_do_app else None
    except Exception:
        lida = None
    return brand_md.normalizar_cor(lida) if lida else COR_NEUTRA_DO_CURSOR


def _cor_que_o_app_declara(navegador, base: str) -> str | None:
    """Abre a página de `base` num contexto à parte, sem vídeo, e lê a cor de acento que ela declara."""
    from . import manual
    contexto = navegador.new_context(ignore_https_errors=True, viewport=VIEWPORT)
    try:
        pagina = contexto.new_page()
        pagina.goto(base, wait_until="networkidle")
        cor = pagina.evaluate(manual.IDENTIDADE_JS).get("cor")
    finally:
        contexto.close()
    return "#{:02x}{:02x}{:02x}".format(*cor) if cor else None


def _traduzir_erro(erro: Exception, base: str) -> str:
    bruto = str(erro)
    if re.search(r"ERR_CONNECTION_REFUSED|ECONNREFUSED|net::ERR_", bruto):
        return f"não foi possível conectar em {base}; confirme que o app está no ar"
    if "Executable doesn't exist" in bruto:
        return "falta o navegador do Playwright; rode: playwright install chromium"
    linhas = bruto.strip().splitlines()
    return linhas[0] if linhas else repr(erro)


def _ate_o_elemento(page, seletor: str, timeout_ms: int, quadros: int = QUADROS_DO_MOUSE):
    alvo = page.locator(seletor).first
    alvo.wait_for(state="visible", timeout=timeout_ms)
    caixa = alvo.bounding_box()
    page.mouse.move(caixa["x"] + caixa["width"] / 2, caixa["y"] + caixa["height"] / 2, steps=quadros)
    return alvo


def _executar(page, acao: dict, base: str, timeout_ms: int, *, aberta: bool = False, preparo: bool = False) -> None:
    quadros = QUADROS_DO_MOUSE_DO_PREPARO if preparo else QUADROS_DO_MOUSE
    if "ir" in acao:
        destino = base.rstrip("/") + "/" + acao["ir"].lstrip("/")
        # A página de `base` já está aberta quando o primeiro passo começa: abri-la de novo recarrega o app
        # (a animação de entrada recomeça) e o vídeo mostra um corte.
        # Vale também para a página em que a base terminou (`/` que redireciona para `/login`).
        ja_aberta = (base.rstrip("/"), str(getattr(page, "url", "")).rstrip("/"))
        if not (aberta and destino.rstrip("/") in ja_aberta):
            page.goto(destino, wait_until="networkidle")
    elif "digitar" in acao:
        campo = _ate_o_elemento(page, acao["digitar"], timeout_ms, quadros)
        campo.click()
        campo.fill("")
        campo.press_sequentially(acao.get("valor", ""),
                                 delay=ATRASO_DA_DIGITACAO_DO_PREPARO_MS if preparo else ATRASO_DA_DIGITACAO_MS)
    elif "clicar" in acao:
        _ate_o_elemento(page, acao["clicar"], timeout_ms, quadros).click()
    elif "apontar" in acao:
        _ate_o_elemento(page, acao["apontar"], timeout_ms, quadros)


def _executar_passo(page, n: int, passo: dict, base: str, timeout_ms: int) -> None:
    """Executa um passo; a falha diz qual foi, para o autor do roteiro achar a linha."""
    try:
        _executar(page, passo["acao"], base, timeout_ms, aberta=(n == 1), preparo=passo.get("manual") is False)
    except PlaywrightError as erro:
        raise ValueError(f"a gravação falhou no passo {n} ({passo['titulo']}): "
                         f"{_traduzir_erro(erro, base)}") from None


def gravar(root: Path, roteiro: dict, destino: Path, *, timeout_ms: int = TEMPO_DO_SELETOR_MS) -> dict:
    """Grava os passos no Playwright; devolve `{webm, duracao, passos:[{n,titulo,fala,inicio,fim}]}`.

    Cada passo dura ao menos o tempo de ler a própria fala; os instantes de
    início e fim são os que o brag usa para posicionar as legendas.
    """
    if sync_playwright is None:
        raise ValueError(f"falta o Playwright do Python; instale com: {INSTALAR_PLAYWRIGHT}")
    base = roteiro["base"]
    bruto = destino / "_bruto"
    shutil.rmtree(bruto, ignore_errors=True)
    destino.mkdir(parents=True, exist_ok=True)
    passos = []
    try:
        with sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            try:
                cor = cor_do_cursor(root, lambda: _cor_que_o_app_declara(navegador, base))
                contexto = navegador.new_context(ignore_https_errors=True, viewport=VIEWPORT, record_video_dir=str(bruto),
                                                 record_video_size=VIEWPORT)
                contexto.add_init_script(cursor_js(cor))
                page = contexto.new_page()
                t0 = time.monotonic()
                page.goto(base, wait_until="networkidle")
                page.mouse.move(VIEWPORT["width"] / 2, VIEWPORT["height"] / 2)
                page.wait_for_timeout(ESPERA_INICIAL_MS)
                for n, passo in enumerate(roteiro["passos"], start=1):
                    # O passo 1 começa no primeiro quadro: a página parada antes dele já é dele (e da legenda).
                    inicio, inicio_passo = (0.0 if n == 1 else time.monotonic() - t0), time.monotonic()
                    _executar_passo(page, n, passo, base, timeout_ms)
                    preparo = passo.get("manual") is False
                    minimo = (max(MINIMO_DO_PREPARO_MS, len(passo["fala"].split()) * MS_POR_PALAVRA_DO_PREPARO) if preparo
                              else max(MINIMO_POR_PASSO_MS, len(passo["fala"].split()) * MS_POR_PALAVRA)) / 1000
                    page.wait_for_timeout(max(0.0, minimo - (time.monotonic() - inicio_passo)) * 1000)
                    passos.append({"n": n, "titulo": passo["titulo"], "fala": passo["fala"],
                                   "inicio": inicio, "fim": time.monotonic() - t0})
                duracao = time.monotonic() - t0 + 1
                page.wait_for_timeout(1000)
                video = page.video
                contexto.close()  # finaliza o webm
                origem = Path(video.path())
            finally:
                navegador.close()
    except PlaywrightError as erro:
        raise ValueError(f"a gravação falhou: {_traduzir_erro(erro, base)}") from None
    webm = destino / "gravacao.webm"
    shutil.move(str(origem), webm)
    shutil.rmtree(bruto, ignore_errors=True)
    return {"webm": str(webm), "duracao": duracao, "passos": passos}


def montar_prompt(roteiro: dict, gravacao: dict, idioma: str, root: Path, saida: Path) -> str:
    webm = Path(gravacao["webm"])
    try:
        webm = webm.relative_to(root)
    except ValueError:
        pass
    passos = [{"n": p["n"], "titulo": p["titulo"], "fala": p["fala"],
               "inicio_s": round(p["inicio"], 2), "fim_s": round(p["fim"], 2)}
              for p in gravacao["passos"]]
    return prompts.montar(root, "training", {
        "titulo": roteiro["titulo"],
        "gravacao": webm.as_posix(),
        "duracao": f"{gravacao['duracao']:.1f}",
        "idioma": IDIOMA_NO_PROMPT[idioma],
        "saida": saida.as_posix(),
        "passos": json.dumps(passos, ensure_ascii=False, indent=2),
    })


def medir_gravacao(gravacao: dict) -> float:
    """A duração do .webm gravado, medida com o ffprobe."""
    return promo.sondar_video(Path(gravacao["webm"]))[2]


def gravar_alinhada(gravar_uma_vez, avisar=print) -> dict:
    """Grava e confere se o vídeo tem a duração do relógio dos passos; se não tem, grava de novo uma vez.

    As legendas entram nos instantes que o relógio marcou. Quando o Playwright entrega um vídeo bem mais curto
    ou mais longo que esse relógio, elas ficariam fora de sincronia com a tela."""
    for tentativa in range(1, GRAVACOES_POR_VIDEO + 1):
        gravacao = gravar_uma_vez()
        medida = medir_gravacao(gravacao)
        relogio = gravacao["duracao"]
        if abs(relogio - medida) <= TOLERANCIA_DO_RELOGIO_S:
            return gravacao
        if tentativa < GRAVACOES_POR_VIDEO:
            avisar(f"aviso: a gravação saiu com {medida:.1f} s, mas os passos levaram {relogio:.1f} s; gravando de novo")
    raise ValueError(f"a gravação saiu com {medida:.1f} s, mas os passos levaram {relogio:.1f} s, em {GRAVACOES_POR_VIDEO} "
                     "gravações seguidas; as legendas ficariam fora de sincronia com a tela; rode o comando de novo")


def _limites_da_duracao(gravacao: dict) -> dict:
    return {"minima": gravacao["duracao"] - MARGEM_DA_MEDIDA_S, "maxima": gravacao["duracao"] + EXCESSO_MAXIMO_S}


def _gerar_com_legendas_do_sentry(root: Path, roteiro: dict, modulo: str, idioma: str, *, which, run, gravar_fn, sonda,
                                  avisar, fontes) -> Path:
    """O vídeo sem agente: grava o roteiro e o Sentry desenha as legendas com o ffmpeg (`legendas.py`)."""
    erros = brand_md.validar_brand(root)
    if erros:
        raise ValueError("; ".join(erros))
    exigir_ffprobe(which)
    ffmpeg = legendas.checar_ferramentas(which=which, run=run)
    fonte = legendas.fonte_da_legenda(root, fontes)
    garantir_playwright(run=run, avisar=avisar)
    if idioma != "pt":
        avisar("aviso: o Sentry desenha as legendas com o texto do roteiro; para o vídeo sair em "
               f"{IDIOMA_NO_PROMPT[idioma]}, escreva o roteiro nesse idioma")
    app_responde(roteiro["base"])
    pasta = root / PASTA_DE_MIDIA / f"training-{modulo}"
    gravacao = (gravar_fn or gravar)(root, roteiro, pasta)
    destino = root / PASTA_DE_MIDIA / f"training-{modulo}-{idioma}.mp4"
    final = pasta / "final.mp4"
    try:
        legendas.montar_video(Path(gravacao["webm"]), gravacao["passos"], gravacao["duracao"], final,
                              cores=legendas.cores_do_projeto(root), fonte=fonte, ffmpeg=ffmpeg, run=run)
        conferir_video(final, sonda, quem=QUEM, **_limites_da_duracao(gravacao))  # antes de mexer em `destino`
        try:
            destino.unlink(missing_ok=True)
            shutil.move(str(final), str(destino))
        except PermissionError:
            raise ValueError(f"não foi possível gravar {destino.relative_to(root).as_posix()}: o arquivo está aberto em outro "
                             "programa (um player de vídeo, por exemplo); feche-o e rode o comando de novo") from None
    finally:
        final.unlink(missing_ok=True)
    return destino


def gerar_training(root: Path, modulo: str, idioma: str = "pt", *, agente=None, which=None, run=None,
                   home: Path | None = None, gravar_fn=None, sonda=None, com_agente: bool = False,
                   avisar=print, fontes=None) -> Path:
    """Valida, grava e monta o vídeo em `.sentry/video/training-<modulo>-<idioma>.mp4`.

    Por padrão o Sentry desenha as legendas sozinho, com o ffmpeg: sem agente e sem gastar token. Com
    `com_agente`, o brag monta o vídeo, como antes. Nos dois casos, tudo que dá para recusar sem gravar é
    recusado antes de abrir o navegador.
    """
    validar_idioma(idioma)
    roteiro = carregar_roteiro(root, modulo)
    gravavel, segredos = resolver_valores(root, roteiro)  # antes de qualquer coisa: variável faltando não grava nada

    def gravar_sem_vazar(raiz, _roteiro, pasta):
        try:
            return gravar_alinhada(lambda: (gravar_fn or gravar)(raiz, gravavel, pasta), avisar)
        except ValueError as erro:
            raise ValueError(ocultar(str(erro), segredos)) from None

    if not com_agente:
        return _gerar_com_legendas_do_sentry(root, roteiro, modulo, idioma, which=which, run=run, gravar_fn=gravar_sem_vazar,
                                             sonda=sonda, avisar=avisar, fontes=fontes)
    prompts.checar(root, "training")  # brand e template do projeto, antes de gravar e de gastar o agente
    exigir_ffprobe(which)
    acionado = checar_dependencias_training(root, agente=agente, which=which, home=home, run=run)
    app_responde(roteiro["base"])
    pasta = root / PASTA_DE_MIDIA / f"training-{modulo}"
    gravacao = gravar_sem_vazar(root, roteiro, pasta)
    destino = root / PASTA_DE_MIDIA / f"training-{modulo}-{idioma}.mp4"
    saida = Path(SAIDA_DO_BRAG) / f"training-{modulo}-{idioma}.mp4"
    return acionar_brag(root, montar_prompt(roteiro, gravacao, idioma, root, saida), destino,
                        agente=acionado, run=run, saida=root / saida, avisar=avisar,
                        conferir=lambda video: conferir_video(video, sonda, quem=QUEM, **_limites_da_duracao(gravacao)))
