"""`sentry promo`: o vídeo promocional do projeto, gerado pela skill brag.

O brag é uma skill de agente, não um binário; o Sentry aciona por subprocess o agente
que o usuário declarou em `[video] agente` no `sentry.toml`. Sem declaração o agente é
o `claude` (`claude -p`), e só nesse caso o Sentry sabe onde procurar e como instalar o
brag. Faltou o agente, a skill ou o `ffmpeg`, ou o agente falhou: erro claro, sem
fallback silencioso -- um vídeo "gerado" por um caminho que o usuário não pediu
esconderia que o brag não rodou.
"""
import datetime
import fnmatch
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import NamedTuple

IDIOMAS = ("pt", "en")
IDIOMA_PADRAO = "pt"
SAIDA_DO_BRAG = "brag-output"
PASTA_DE_MIDIA = Path(".sentry") / "video"
TEMPO_MAXIMO = 1800
# O padrão do vídeo promocional: o template pede estes números e o Sentry confere o .mp4 contra eles.
LARGURA_DO_VIDEO, ALTURA_DO_VIDEO = 1920, 1080
DURACAO_MAXIMA_S = 60
TEMPO_DA_INSTALACAO = 300

# O agente padrão, `claude -p`, não tem quem aprove permissão: sem esta lista o brag
# pararia no primeiro `npx hyperframes`. Lista de ferramentas, não bypass geral. No
# Windows o `claude` roda comandos pela ferramenta PowerShell, não pela Bash: liberar só
# a Bash deixava o brag sem poder rodar node, npx e ffmpeg. Vale só para o padrão.
FERRAMENTAS = "Bash,PowerShell,Read,Write,Edit,Glob,Grep,Skill"

AGENTE_PADRAO = "claude"
# O `claude -p` so informa o gasto (tokens e custo) na resposta em JSON.
FORMATO_DA_RESPOSTA = ["--output-format", "json"]
MARCADOR_DO_PEDIDO = "{prompt}"
ONDE_DECLARAR = "[video] agente"
EXEMPLO_DE_AGENTE = 'agente = ["meu-agente", "--rodar", "{prompt}"]'
INSTALAR_BRAG = "/plugin marketplace add latent-spaces/brag  e depois  /plugin install brag@brag"
INSTALAR_FFMPEG = "https://ffmpeg.org/download.html"
TEMPO_DA_SONDA = 60
TENTATIVAS_DA_LIMPEZA = 3
# O que o brag deixa em `brag-output/` e vale guardar em `.sentry/video/`: a composição (refaz o vídeo sem o agente), o plano, o
# briefing, os textos de divulgação e a imagem. O resto (scripts e capturas que o agente usou para trabalhar) é descartado.
GUARDAR_DO_BRAG = ("composition", "composition-*", "brag-plan*.md", "share-copy*.txt", "brag*.jpg")
ESPERA_DA_LIMPEZA_S = 15.0  # o brag pode demorar a soltar a pasta; esperar evita deixar lixo

class Agente(NamedTuple):
    """O comando que aciona o brag. `comando` ainda traz `{prompt}` no lugar do pedido."""
    comando: list[str]
    nome: str
    padrao: bool


def agente_declarado(config: dict) -> list | None:
    """O `[video] agente` do `sentry.toml`, como foi escrito; None quando não há declaração."""
    video = config.get("video")
    return video.get("agente") if isinstance(video, dict) else None


def validar_agente(agente) -> list[str] | None:
    """O comando declarado, ou None (usa o padrão). Um comando sem `{prompt}` rodaria sem
    receber o pedido do brag, então é recusado em vez de gastar uma rodada à toa."""
    if agente is None:
        return None
    valido = (isinstance(agente, list) and agente
              and all(isinstance(parte, str) and parte.strip() for parte in agente)
              and any(MARCADOR_DO_PEDIDO in parte for parte in agente))
    if not valido:
        raise ValueError(f"{ONDE_DECLARAR} deve ser uma lista de textos com o comando do agente, e um deles "
                         f"deve conter {MARCADOR_DO_PEDIDO} no lugar do pedido; exemplo: {EXEMPLO_DE_AGENTE}")
    return list(agente)


def validar_idioma(idioma: str) -> str:
    if idioma not in IDIOMAS:
        raise ValueError(f"idioma desconhecido: {idioma!r}; use um de: {', '.join(IDIOMAS)}")
    return idioma


def _plugin_brag_instalado(home: Path) -> bool:
    """O `claude` registra os plugins em `installed_plugins.json`; a pasta de cache
    sobrevive à desinstalação, então olhar o disco acharia um brag que já saiu."""
    registro = home / ".claude" / "plugins" / "installed_plugins.json"
    try:
        plugins = json.loads(registro.read_text(encoding="utf-8")).get("plugins", {})
    except (OSError, ValueError, AttributeError):
        return False
    return any(nome.split("@")[0] == "brag" and instalacoes for nome, instalacoes in plugins.items())


def brag_instalado(root: Path, home: Path) -> bool:
    """Só para o agente padrão: a skill pode viver no projeto, na conta ou num plugin instalado."""
    if (root / ".claude" / "skills" / "brag" / "SKILL.md").is_file():
        return True
    if (home / ".claude" / "skills" / "brag" / "SKILL.md").is_file():
        return True
    return _plugin_brag_instalado(home)


def _detalhe(resultado) -> str:
    return (resultado.stderr or resultado.stdout or "").strip()[-400:]


def instalar_brag(claude: str, *, run=None, avisar=print) -> None:
    """Instala o brag pelo gerenciador de plugins do `claude`, o agente padrão.

    O marketplace já existir não é erro: quem instalou o brag antes e o removeu
    só precisa do segundo passo.
    """
    run = run or subprocess.run
    avisar("A skill brag não está instalada; instalando com `claude plugin`...")
    for argumentos in (("marketplace", "add", "latent-spaces/brag"), ("install", "brag@brag")):
        comando = [claude, "plugin", *argumentos]
        try:
            resultado = run(comando, capture_output=True, timeout=TEMPO_DA_INSTALACAO,
                            text=True, encoding="utf-8", errors="replace")
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ValueError(f"não foi possível instalar o brag ({' '.join(comando[1:])}): {error}; "
                             f"instale à mão com: {INSTALAR_BRAG}") from None
        ja_existe = "already" in _detalhe(resultado).lower()
        if resultado.returncode != 0 and not ja_existe:
            raise ValueError(f"a instalação do brag falhou ({' '.join(comando[1:])}): {_detalhe(resultado)}; "
                             f"instale à mão com: {INSTALAR_BRAG}")


def checar_dependencias(root: Path, *, agente=None, which=None, home: Path | None = None, run=None,
                        avisar=print) -> Agente:
    """Devolve o agente a acionar; levanta ValueError dizendo o que falta.

    `agente` é o `[video] agente` do `sentry.toml`. Com ele declarado, o Sentry só exige o
    executável e o `ffmpeg`: não sabe onde aquele agente guarda skills, então não procura
    nem instala o brag. Sem ele, vale o `claude`, e aí a skill brag é procurada e, se faltar,
    instalada pelo Sentry. O agente e o `ffmpeg` são checados antes, para não instalar plugin
    numa máquina que não conseguiria renderizar.
    """
    declarado = validar_agente(agente)
    # Resolvidos na chamada, não na definição: quem simula `which`/`run` troca o módulo.
    which = which or shutil.which
    home = home if home is not None else Path.home()
    nome = declarado[0] if declarado else AGENTE_PADRAO
    executavel = which(nome)
    if not executavel:
        raise ValueError(f"falta o agente (`{nome}` não está no PATH); instale-o ou declare outro em "
                         f"{ONDE_DECLARAR} no sentry.toml")
    if not which("ffmpeg"):
        raise ValueError(f"falta o `ffmpeg` (o brag renderiza com ele); instale em {INSTALAR_FFMPEG}")
    if declarado:
        return Agente([executavel, *declarado[1:]], nome, padrao=False)
    if not brag_instalado(root, home):
        instalar_brag(executavel, run=run, avisar=avisar)
        if not brag_instalado(root, home):
            raise ValueError("o brag foi instalado, mas a skill não apareceu para o agente; "
                             f"instale à mão com: {INSTALAR_BRAG}")
    comando = [executavel, "-p", MARCADOR_DO_PEDIDO, "--allowedTools", FERRAMENTAS, *FORMATO_DA_RESPOSTA]
    # A música e os efeitos do brag vivem na pasta de plugins, fora do projeto.
    plugins = home / ".claude" / "plugins"
    if plugins.is_dir():
        comando += ["--add-dir", str(plugins)]
    return Agente(comando, nome, padrao=True)


def _pedido_ao_agente(agente: Agente, prompt: str) -> str:
    """A barra `/skill` (`/brag`, `/frontend-slides`) é do `claude`; os outros agentes recebem a skill pelo nome."""
    achado = re.match(r"/([\w-]+) ", prompt)
    if not agente.padrao and achado:
        return f"Use a skill {achado.group(1)}. " + prompt[achado.end():]
    return prompt


def _milhares(numero: int) -> str:
    return f"{numero:,}".replace(",", ".")


def ler_resposta(agente: Agente, saida: str) -> tuple[str, str | None]:
    """O texto da resposta do agente e, no agente padrão, uma linha com o gasto (tokens e custo).

    O `claude -p --output-format json` devolve o texto em `result` e o uso em `usage`. Qualquer outra saída (agente
    declarado, texto simples, JSON de outro formato) volta como veio, sem linha de gasto: nunca se inventa um número."""
    if not agente.padrao:
        return saida, None
    try:
        dados = json.loads(saida)
    except (ValueError, TypeError):
        return saida, None
    if not isinstance(dados, dict) or "result" not in dados:
        return saida, None
    texto = dados.get("result") if isinstance(dados.get("result"), str) else ""
    uso = dados.get("usage")
    if not isinstance(uso, dict):
        return texto, None
    try:
        entrada = sum(int(uso.get(chave) or 0) for chave in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        saida_de_tokens = int(uso.get("output_tokens") or 0)
    except (TypeError, ValueError):
        return texto, None
    custo = dados.get("total_cost_usd")
    gasto = f"Gasto do agente: {_milhares(entrada)} tokens de entrada, {_milhares(saida_de_tokens)} de saída"
    if isinstance(custo, (int, float)):
        gasto += f", cerca de US$ {custo:.2f}".replace(".", ",")
    return texto, gasto


def ultimo_arquivo_do_brag(root: Path) -> str:
    """O último arquivo que o brag mexeu em `brag-output*/`, para dizer o que está acontecendo durante a espera."""
    recente, quando = None, -1.0
    for pasta in root.glob(f"{SAIDA_DO_BRAG}*"):
        if not pasta.is_dir():
            continue
        for arquivo in pasta.rglob("*"):
            try:
                if arquivo.is_file() and arquivo.stat().st_mtime > quando:
                    recente, quando = arquivo, arquivo.stat().st_mtime
            except OSError:
                continue
    return f"último arquivo: {recente.relative_to(root).as_posix()}" if recente else ""


def _estado_dos_videos(root: Path) -> dict[Path, int]:
    """Os .mp4 de `brag-output/` e de `brag-output-<data>/`: o brag grava numa pasta com
    data quando `brag-output/` já existe, para não sobrescrever a rodada anterior."""
    return {v: v.stat().st_mtime_ns for pasta in root.glob(f"{SAIDA_DO_BRAG}*") if pasta.is_dir()
            for v in pasta.glob("*.mp4")}


def _videos_novos(root: Path, antes: dict[Path, int]) -> list[Path]:
    """Os .mp4 que não existiam ou foram reescritos desde `antes`, o mais recente primeiro.

    Compara com o estado anterior em vez de com a hora do relógio: o relógio do
    sistema e o carimbo do arquivo têm granularidades diferentes no Windows, e
    um vídeo gravado no mesmo instante pareceria mais antigo que o início.
    """
    agora = _estado_dos_videos(root)
    return sorted((v for v, mtime in agora.items() if antes.get(v) != mtime),
                  key=lambda v: agora[v], reverse=True)


def _vale_guardar(nome: str) -> bool:
    return any(fnmatch.fnmatch(nome, padrao) for padrao in GUARDAR_DO_BRAG)


def _descartar_o_resto_do_brag(pasta: Path) -> list[str]:
    """Apaga de `pasta` o que o agente deixou só para trabalhar (scripts, capturas) e devolve os nomes apagados.
    O que não puder ser apagado (em uso) fica e é levado com o resto, como antes."""
    descartados = []
    for item in sorted(pasta.iterdir()):
        if _vale_guardar(item.name) or item.suffix.lower() == ".mp4":
            continue
        try:
            if item.is_dir() and not item.is_symlink():
                shutil.rmtree(item)
            else:
                item.unlink()
            descartados.append(item.name)
        except OSError:
            continue
    return descartados


def _encerrar_pelo_powershell(desde: datetime.datetime) -> int:
    """No Windows, o hyperframes que o brag abre (um servidor em `node` e vários Chrome) segue aberto depois de o agente
    terminar e segura a pasta `composition`. Encerra os processos com `hyperframes` na linha de comando criados desde `desde`
    e devolve quantos eram. O próprio PowerShell fica de fora: o texto dele também cita `hyperframes`."""
    inicio = desde.strftime("%Y-%m-%d %H:%M:%S")
    roteiro = (f"$desde = [DateTime]'{inicio}'; "
               "$alvos = @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'hyperframes' "
               "-and $_.CreationDate -ge $desde -and $_.ProcessId -ne $PID }); "
               "$alvos | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; $alvos.Count")
    try:
        resultado = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", roteiro],
                                   capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace")
        return int((resultado.stdout or "0").strip().splitlines()[-1])
    except (OSError, subprocess.TimeoutExpired, ValueError, IndexError):
        return 0


def encerrar_restos_do_hyperframes(desde: datetime.datetime) -> int:
    """Quantos processos do hyperframes foram encerrados. Só o Windows segura a pasta aberta: nos outros sistemas não há o que fazer."""
    return _encerrar_pelo_powershell(desde) if os.name == "nt" else 0


def _levar_item(item: Path, novo: Path) -> None:
    if novo.is_dir() and not novo.is_symlink():
        shutil.rmtree(novo)
    elif novo.exists() or novo.is_symlink():
        novo.unlink()
    shutil.move(str(item), str(novo))


def _levar_o_resto_do_brag(pasta: Path, alvo: Path) -> list[str]:
    """Move tudo que o brag deixou em `pasta` para `alvo` e remove a pasta quando fica vazia.

    O que tiver o mesmo nome em `alvo` é substituído: uma rodada nova refaz a composição
    e os textos de divulgação da anterior, em vez de empilhar versões.

    No Windows o brag pode deixar um processo aberto na composição e o sistema recusa o movimento
    (`PermissionError`). Cada item tem `TENTATIVAS_DA_LIMPEZA` tentativas; o que continua em uso fica onde
    está e é devolvido, para quem chama avisar. O vídeo já foi conferido e gravado: isto não o derruba.
    """
    ficaram = []
    for item in sorted(pasta.iterdir()):
        for tentativa in range(1, TENTATIVAS_DA_LIMPEZA + 1):
            try:
                _levar_item(item, alvo / item.name)
                break
            except OSError:
                if tentativa == TENTATIVAS_DA_LIMPEZA:
                    ficaram.append(item.name)
                else:
                    time.sleep(ESPERA_DA_LIMPEZA_S)
    if not ficaram:
        try:
            pasta.rmdir()
        except OSError:
            pass  # vazia mas ainda em uso: sobra uma pasta vazia, sem nada a avisar
    return ficaram


def rodar_agente(root: Path, prompt: str, agente: Agente, *, run=None, avisar=print) -> str:
    """Roda o agente com o pedido e devolve o que ele respondeu. Levanta ValueError se ele não roda, estoura o
    tempo ou sai com erro: quem o chama confere depois o que ele deveria ter deixado."""
    run = run or subprocess.run
    comando = [parte.replace(MARCADOR_DO_PEDIDO, _pedido_ao_agente(agente, prompt)) for parte in agente.comando]
    try:
        resultado = run(comando, cwd=root, capture_output=True, timeout=TEMPO_MAXIMO,
                        text=True, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        raise ValueError(f"o agente (`{agente.nome}`) passou de {TEMPO_MAXIMO // 60} min sem terminar; nada foi gravado") from None
    except OSError as error:
        raise ValueError(f"não foi possível executar o agente (`{agente.nome}`): {error}") from None
    if resultado.returncode != 0:
        detalhe = (resultado.stderr or resultado.stdout or "").strip()[-600:]
        raise ValueError(f"o agente (`{agente.nome}`) terminou com código {resultado.returncode}"
                         + (f": {detalhe}" if detalhe else ""))
    texto, gasto = ler_resposta(agente, resultado.stdout or "")
    if gasto:
        avisar(gasto)
    return texto


def sondar_video(video: Path, *, run=None) -> tuple[int, int, float]:
    """Largura, altura e duração (s) do vídeo, lidas pelo `ffprobe`. ValueError se ele não lê o arquivo."""
    run = run or subprocess.run
    comando = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
               "stream=width,height:format=duration", "-of", "json", str(video)]
    try:
        resultado = run(comando, capture_output=True, timeout=TEMPO_DA_SONDA, text=True, encoding="utf-8", errors="replace")
        if resultado.returncode != 0:
            raise ValueError(_detalhe(resultado))
        dados = json.loads(resultado.stdout or "{}")
        fluxo = dados["streams"][0]
        return int(fluxo["width"]), int(fluxo["height"]), float(dados["format"]["duration"])
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, IndexError, TypeError) as erro:
        raise ValueError(f"não foi possível conferir o vídeo {video.name} com o ffprobe"
                         + (f": {erro}" if str(erro) else "")) from None


def conferir_video(video: Path, sonda=None, *, minima: float | None = None, maxima: float = DURACAO_MAXIMA_S,
                   quem: str = "o vídeo") -> None:
    """Recusa o vídeo fora do padrão (1920x1080 e duração entre `minima` e `maxima`) dizendo o que está fora.
    `quem` nomeia o comando que o gerou ("o vídeo do promo"); o vídeo fica onde foi deixado."""
    largura, altura, duracao = (sonda or sondar_video)(video)
    problemas = []
    if (largura, altura) != (LARGURA_DO_VIDEO, ALTURA_DO_VIDEO):
        problemas.append(f"resolução {largura}x{altura}; o padrão é {LARGURA_DO_VIDEO}x{ALTURA_DO_VIDEO}")
    if duracao <= 0:
        problemas.append("duração zero; o vídeo não pôde ser conferido")
    elif duracao > maxima:
        problemas.append(f"duração de {duracao:g} s; o máximo é {maxima:g} s")
    elif minima is not None and duracao < minima:
        problemas.append(f"duração de {duracao:g} s; o mínimo é {minima:g} s")
    if problemas:
        raise ValueError(f"{quem} está fora do padrão e não foi gravado em {PASTA_DE_MIDIA.as_posix()}/: "
                         + "; ".join(problemas) + f" (ele ficou em {video.name})")


def exigir_ffprobe(which=None) -> None:
    """O `ffprobe` confere o vídeo entregue; sem ele o comando para antes de gastar o agente."""
    if not (which or shutil.which)("ffprobe"):
        raise ValueError(f"falta o `ffprobe` (o Sentry confere o vídeo com ele; vem junto com o `ffmpeg`); instale em {INSTALAR_FFMPEG}")


def acionar_brag(root: Path, prompt: str, destino: Path, *, agente: Agente, run=None,
                 saida: Path | None = None, conferir=None, avisar=print, encerrar=None) -> Path:
    """Roda o agente com o prompt do brag e leva a saída dele para a pasta de `destino`.

    Com `saida`, o prompt pediu esse caminho exato: um arquivo velho nele é apagado antes
    (é saída nossa, de uma rodada anterior), senão o agente o encontraria pronto e não
    geraria nada novo -- e o Sentry não distinguiria isso de uma falha.

    O vídeo novo é movido para `destino` e o resto da pasta de saída do brag
    (composição, planos, textos de divulgação) vai junto para a mesma pasta; a pasta
    do brag, já vazia, é removida. `brag-output/` não acumula nada no projeto do dev.
    """
    run = run or subprocess.run
    if saida is not None:
        saida.unlink(missing_ok=True)
    antes = _estado_dos_videos(root)
    comecou = datetime.datetime.now()
    pedido = _pedido_ao_agente(agente, prompt)
    comando = [parte.replace(MARCADOR_DO_PEDIDO, pedido) for parte in agente.comando]
    try:
        resultado = run(comando,
                        cwd=root, capture_output=True, timeout=TEMPO_MAXIMO,
                        text=True, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        raise ValueError(f"o brag passou de {TEMPO_MAXIMO // 60} min sem terminar; nada foi gravado") from None
    except OSError as error:
        raise ValueError(f"não foi possível executar o agente (`{agente.nome}`): {error}") from None
    if resultado.returncode != 0:
        detalhe = (resultado.stderr or resultado.stdout or "").strip()[-600:]
        raise ValueError(f"o agente (`{agente.nome}`) terminou com código {resultado.returncode}"
                         + (f": {detalhe}" if detalhe else ""))
    resposta, gasto = ler_resposta(agente, resultado.stdout or "")
    if gasto:
        avisar(gasto)  # gastou mesmo que o vídeo não tenha saído
    videos = [saida] if saida is not None and saida.is_file() else _videos_novos(root, antes)
    if not videos:
        # O que o agente disse é a única pista de por que o brag parou (pediu algo, negou uma
        # permissão, desistiu): sem isto o erro seria um beco sem saída.
        resposta = resposta.strip()[-800:]
        raise ValueError(f"o agente (`{agente.nome}`) terminou, mas não deixou nenhum .mp4 novo em "
                         f"{SAIDA_DO_BRAG}*/; o vídeo não foi gerado"
                         + (f". O agente respondeu: {resposta}" if resposta else ""))
    origem = videos[0]
    if conferir is not None:
        conferir(origem)  # antes de mexer em `destino`: um vídeo reprovado não substitui o anterior
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.unlink(missing_ok=True)
    shutil.move(str(origem), str(destino))
    # Antes de mexer na pasta do brag: o que o agente deixou aberto a segura, e o que ele só usou para trabalhar não fica.
    encerrados = (encerrar or encerrar_restos_do_hyperframes)(comecou)
    if encerrados:
        avisar(f"Encerrei {encerrados} processos do hyperframes que ficaram abertos depois do vídeo." if encerrados != 1
               else "Encerrei 1 processo do hyperframes que ficou aberto depois do vídeo.")
    descartados = _descartar_o_resto_do_brag(origem.parent)
    if descartados:
        avisar(f"Descartei o que o agente deixou só para trabalhar: {', '.join(descartados)}.")
    ficaram = _levar_o_resto_do_brag(origem.parent, destino.parent)
    if ficaram:
        avisar(f"aviso: o vídeo foi gravado, mas o que o brag deixou em {origem.parent.name}/ não pôde ser levado para "
               f"{PASTA_DE_MIDIA.as_posix()}/ e ficou lá: {', '.join(ficaram)} (em uso por outro processo?); "
               "feche o que o usa e mova à mão, ou apague a pasta")
    return destino


def gerar_promo(root: Path, idioma: str = IDIOMA_PADRAO, *, agente=None, which=None,
                run=None, home: Path | None = None, sonda=None, avisar=print) -> Path:
    """Roda o brag e guarda o vídeo em `.sentry/video/promo-<idioma>.mp4`, com o resto da saída dele.

    O vídeo é conferido (1920x1080, até 60 s) antes de ser gravado, e vale também para quem sobrescreve o template."""
    from . import prompts  # aqui e não no topo: o `brand` importa este módulo
    validar_idioma(idioma)
    # Brand e template do projeto são recusados antes de qualquer coisa: uma rodada do agente custa token.
    prompts.checar(root, "promo")
    exigir_ffprobe(which)
    agente = checar_dependencias(root, agente=agente, which=which, home=home, run=run, avisar=avisar)
    destino = root / PASTA_DE_MIDIA / f"promo-{idioma}.mp4"
    return acionar_brag(root, prompts.montar(root, f"promo.{idioma}", {}, idioma), destino, agente=agente, run=run, avisar=avisar,
                        conferir=lambda video: conferir_video(video, sonda, quem="o vídeo do promo"))
