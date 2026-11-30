"""`sentry training` sem agente: o Sentry desenha as legendas com o ffmpeg.

O ffmpeg, o ffprobe e o navegador são simulados: o que importa aqui é o que o Sentry monta (o filtro, as
legendas, as cores), o que ele recusa e o que ele não faz (acionar agente). Um teste usa o ffmpeg de verdade
e é pulado onde ele não está instalado.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import legendas, promo, training

ROTEIRO = {"base": "http://127.0.0.1:8100", "titulo": "Como criar uma conta", "passos": [
    {"titulo": "Entrar", "fala": "Entre com a sua conta.", "acao": {"ir": "/login"}, "manual": False},
    {"titulo": "Abrir", "fala": "Esta é a tela de cadastro.", "acao": {"ir": "/cadastro"}, "manual": False},
    {"titulo": "Salvar", "fala": "Clique em Salvar.", "acao": {"clicar": "#salvar"}}]}

PASSOS = [{"n": 1, "titulo": "a", "fala": "Primeira fala.", "inicio": 1.5, "fim": 6.0},
          {"n": 2, "titulo": "b", "fala": "Segunda fala.", "inicio": 6.0, "fim": 11.0},
          {"n": 3, "titulo": "c", "fala": "Terceira fala.", "inicio": 11.0, "fim": 15.0}]
CORES = {"fundo": "#112233", "texto": "#eeeeee", "acento": "#ff8800"}
SONDAR_ORIGINAL = promo.sondar_video
MEDIR_ORIGINAL = training.medir_gravacao


def escrever_roteiro(projeto: Path, nome: str, dados: dict) -> None:
    caminho = projeto / ".sentry" / "training" / f"{nome}.json"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados), encoding="utf-8")


@pytest.fixture
def ambiente(tmp_path: Path, monkeypatch):
    """Projeto com um roteiro `cadastro`, um ffmpeg que grava o .mp4 e nenhum agente no PATH."""
    projeto = tmp_path / "projeto"
    projeto.mkdir()
    escrever_roteiro(projeto, "cadastro", ROTEIRO)
    fonte = tmp_path / "fonte.ttf"
    fonte.write_bytes(b"fonte")
    estado = {"ausentes": {"claude"}, "drawtext": True, "ffmpeg_falha": False, "ffmpeg": [], "agente": [], "gravacoes": [],
              "medidas": (1920, 1080, 14.0)}

    def which(nome):
        return None if nome in estado["ausentes"] else f"/bin/{nome}"

    def run(comando, **kwargs):
        if comando[0].endswith("ffmpeg"):
            if "-filters" in comando:
                saida = " T.. drawtext V->V Draw text on top of video frames." if estado["drawtext"] else " ... scale V->V"
                return subprocess.CompletedProcess(comando, 0, stdout=saida, stderr="")
            estado["ffmpeg"].append({"comando": comando, "cwd": kwargs.get("cwd")})
            if estado["ffmpeg_falha"]:
                return subprocess.CompletedProcess(comando, 1, stdout="", stderr="Error: boom no filtro")
            Path(comando[-1]).write_bytes(b"video-com-legendas")
            return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")
        estado["agente"].append(comando)
        return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")

    def gravar(root, roteiro, destino):
        estado["gravacoes"].append(roteiro)
        destino.mkdir(parents=True, exist_ok=True)
        webm = destino / "gravacao.webm"
        webm.write_bytes(b"webm")
        return {"webm": str(webm), "duracao": 12.5,
                "passos": [{"n": i, "titulo": p["titulo"], "fala": p["fala"], "inicio": 2.0 * i, "fim": 2.0 * i + 1.8}
                           for i, p in enumerate(roteiro["passos"], start=1)]}

    monkeypatch.setattr(promo.shutil, "which", which)
    monkeypatch.setattr(promo.subprocess, "run", run)
    monkeypatch.setattr(training, "app_responde", lambda base, timeout=5: None)
    monkeypatch.setattr(training, "navegador_instalado", lambda **kwargs: True)
    monkeypatch.setattr(training, "sync_playwright", object())
    monkeypatch.setattr(training, "gravar", gravar)
    monkeypatch.setattr(legendas, "procurar_fonte", lambda nome, pastas=None: fonte)
    monkeypatch.setattr(promo, "sondar_video", lambda video, **kwargs: estado["medidas"])
    # A medida do .webm é a do relógio dos passos, salvo nos testes da gravação alinhada.
    monkeypatch.setattr(training, "medir_gravacao", lambda gravacao: gravacao["duracao"])
    monkeypatch.chdir(projeto)
    estado.update(projeto=projeto, fonte=fonte, which=which)
    return estado


def com_brand(projeto: Path, texto: str) -> None:
    (projeto / ".sentry").mkdir(exist_ok=True)
    (projeto / ".sentry" / "brand.md").write_text(texto, encoding="utf-8")


VIDEO = Path(".sentry") / "video" / "training-cadastro-pt.mp4"


# cenario: training desenha uma legenda por passo na faixa fixa
def test_training_desenha_uma_legenda_por_passo_na_faixa_fixa():
    arquivos = [f"legenda-{n}.txt" for n in range(1, 4)]
    grafo = legendas.montar_filtro(PASSOS, 15.0, CORES, "fonte.ttf", arquivos)
    assert grafo.count("drawtext=") == len(PASSOS) == 3
    for arquivo in arquivos:
        assert f"textfile={arquivo}" in grafo
    assert "scale=1707:960" in grafo and "overlay=x=(W-w)/2:y=0" in grafo
    assert f"drawbox=x=0:y=960:w=1920:h={legendas.LINHA_DE_ACENTO}" in grafo
    assert "s=1920x1080" in grafo and "format=yuv420p" in grafo
    assert legendas.FAIXA == 120


def test_o_ambiente_monta_uma_legenda_para_cada_passo_do_roteiro_inclusive_os_do_login(ambiente):
    assert cli.main(["training", "cadastro"]) == cli.EXIT_OK
    grafo = ambiente["ffmpeg"][0]["comando"][ambiente["ffmpeg"][0]["comando"].index("-filter_complex") + 1]
    assert grafo.count("drawtext=") == len(ROTEIRO["passos"]) == 3  # dois passos têm "manual": false


# cenario: legenda fica na tela ate o inicio do proximo passo
def test_legenda_fica_na_tela_ate_o_inicio_do_proximo_passo():
    assert legendas.intervalos(PASSOS, 15.0) == [(1.5, 6.0), (6.0, 11.0), (11.0, 15.0)]
    grafo = legendas.montar_filtro(PASSOS, 15.0, CORES, "fonte.ttf", ["a.txt", "b.txt", "c.txt"])
    for inicio, fim in ((1.5, 6.0), (6.0, 11.0), (11.0, 15.0)):
        assert f"enable='between(t,{inicio:.3f},{fim:.3f})'" in grafo


# cenario: legenda usa as cores e a fonte do brand
def test_legenda_usa_as_cores_e_a_fonte_do_brand(tmp_path):
    projeto = tmp_path / "p"
    projeto.mkdir()
    com_brand(projeto, "---\ncor_fundo: #102030\ncor_texto: #fafafa\ncor_acento: #ff8800\nfonte_corpo: Noto Sans\n---\n")
    cores = legendas.cores_do_projeto(projeto)
    assert cores == {"fundo": "#102030", "texto": "#fafafa", "acento": "#ff8800"}
    grafo = legendas.montar_filtro(PASSOS, 15.0, cores, "fonte.ttf", ["a.txt", "b.txt", "c.txt"])
    assert "c=0x102030" in grafo and "fontcolor=0xFAFAFA" in grafo and "color=0xFF8800" in grafo
    fontes = tmp_path / "fontes"
    fontes.mkdir()
    for nome in ("NotoSans-Bold.ttf", "NotoSans-Regular.ttf", "Outra.ttf"):
        (fontes / nome).write_bytes(b"x")
    assert legendas.fonte_da_legenda(projeto, [fontes]).name == "NotoSans-Regular.ttf"


# cenario: sem brand a legenda usa cores e fonte padrao
def test_sem_brand_a_legenda_usa_cores_e_fonte_padrao(tmp_path):
    projeto = tmp_path / "p"
    projeto.mkdir()
    assert legendas.cores_do_projeto(projeto) == {"fundo": legendas.COR_FUNDO_PADRAO, "texto": legendas.COR_TEXTO_PADRAO,
                                                  "acento": legendas.COR_ACENTO_PADRAO}
    fontes = tmp_path / "fontes"
    fontes.mkdir()
    (fontes / "DejaVuSans.ttf").write_bytes(b"x")
    assert legendas.fonte_da_legenda(projeto, [fontes]).name == "DejaVuSans.ttf"


# cenario: texto longo quebra em linhas e reduz a fonte
def test_texto_longo_quebra_em_linhas_e_reduz_a_fonte():
    palavra = "palavra "
    curto, medio, longo = (palavra * 5).strip(), (palavra * 15).strip(), (palavra * 32).strip()
    assert (len(curto), len(medio), len(longo)) == (39, 119, 255)
    linhas, tamanho = legendas.quebrar(curto)
    assert (len(linhas), tamanho) == (1, legendas.TAMANHO_NORMAL)
    linhas, tamanho = legendas.quebrar(medio)
    assert (len(linhas), tamanho) == (2, legendas.TAMANHO_NORMAL)
    linhas, tamanho = legendas.quebrar(longo)
    assert (len(linhas), tamanho) == (3, legendas.TAMANHO_PEQUENO)
    assert all(len(linha) <= legendas.LARGURA_PEQUENA for linha in linhas)
    linhas, tamanho = legendas.quebrar(palavra * 80)  # passou do que cabe: corta com reticências
    assert len(linhas) == 3 and linhas[-1].endswith("…")


# cenario: training nao aciona agente nem gasta tokens
def test_training_nao_aciona_agente_nem_gasta_tokens(ambiente, capsys):
    assert ambiente["which"]("claude") is None  # nem o agente está instalado
    assert cli.main(["training", "cadastro"]) == cli.EXIT_OK
    assert ambiente["agente"] == []
    assert (ambiente["projeto"] / VIDEO).read_bytes() == b"video-com-legendas"
    assert ".sentry/video/training-cadastro-pt.mp4" in capsys.readouterr().out


def test_o_ffmpeg_roda_na_pasta_das_legendas_e_nao_deixa_rastro(ambiente):
    assert cli.main(["training", "cadastro"]) == cli.EXIT_OK
    chamada = ambiente["ffmpeg"][0]
    assert chamada["cwd"].name == "_legendas"
    assert not chamada["cwd"].exists() and not (chamada["cwd"].parent / "final.mp4").exists()


# cenario: video final passa na conferencia e substitui o anterior
def test_video_final_passa_na_conferencia_e_substitui_o_anterior(ambiente):
    anterior = ambiente["projeto"] / VIDEO
    anterior.parent.mkdir(parents=True)
    anterior.write_bytes(b"ANTERIOR")
    assert cli.main(["training", "cadastro"]) == cli.EXIT_OK
    assert anterior.read_bytes() == b"video-com-legendas"


# cenario: montagem fora do padrao nao grava nem substitui o anterior
def test_montagem_fora_do_padrao_nao_grava_nem_substitui_o_anterior(ambiente, capsys):
    anterior = ambiente["projeto"] / VIDEO
    anterior.parent.mkdir(parents=True)
    anterior.write_bytes(b"ANTERIOR")
    ambiente["medidas"] = (1280, 720, 14.0)
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "1280x720" in saida and "1920x1080" in saida
    assert anterior.read_bytes() == b"ANTERIOR"


# cenario: training para claro quando falta o ffmpeg ou o ffprobe
@pytest.mark.parametrize("faltando", ["ffmpeg", "ffprobe"])
def test_training_para_claro_quando_falta_o_ffmpeg_ou_o_ffprobe(ambiente, capsys, faltando):
    ambiente["ausentes"].add(faltando)
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert f"falta o `{faltando}`" in saida and "ffmpeg.org" in saida
    assert ambiente["gravacoes"] == []  # parou antes de abrir o navegador


# cenario: training para claro quando o ffmpeg nao tem o filtro de texto
def test_training_para_claro_quando_o_ffmpeg_nao_tem_o_filtro_de_texto(ambiente, capsys):
    ambiente["drawtext"] = False
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "drawtext" in saida and "versão completa" in saida
    assert ambiente["gravacoes"] == []


# cenario: training para claro quando nao acha a fonte
def test_training_para_claro_quando_nao_acha_a_fonte(ambiente, monkeypatch, capsys):
    monkeypatch.setattr(legendas, "procurar_fonte", lambda nome, pastas=None: None)
    com_brand(ambiente["projeto"], "---\nfonte_corpo: Fonte Que Nao Existe\n---\n")
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "Fonte Que Nao Existe" in saida and "fonte_corpo" in saida
    assert ambiente["gravacoes"] == []


# cenario: falha do ffmpeg vira erro claro sem deixar video parcial
def test_falha_do_ffmpeg_vira_erro_claro_sem_deixar_video_parcial(ambiente, capsys):
    ambiente["ffmpeg_falha"] = True
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    assert "boom no filtro" in capsys.readouterr().out
    assert not (ambiente["projeto"] / VIDEO).exists()
    assert not list((ambiente["projeto"] / ".sentry" / "video").rglob("final.mp4"))
    assert not list((ambiente["projeto"] / ".sentry" / "video").rglob("_legendas"))


# cenario: lang en avisa que a legenda usa o texto do roteiro
def test_lang_en_avisa_que_a_legenda_usa_o_texto_do_roteiro(ambiente, capsys):
    assert cli.main(["training", "cadastro", "--lang", "en"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    assert "texto do roteiro" in saida and "escreva o roteiro nesse idioma" in saida
    assert (ambiente["projeto"] / ".sentry" / "video" / "training-cadastro-en.mp4").is_file()


def test_o_app_fora_do_ar_para_antes_de_gravar_no_fluxo_padrao(ambiente, monkeypatch, capsys):
    def fora(base, timeout=5):
        raise ValueError(f"o app em {base} não respondeu (recusou); suba o app antes de gravar")
    monkeypatch.setattr(training, "app_responde", fora)
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    assert "não respondeu" in capsys.readouterr().out
    assert ambiente["gravacoes"] == [] and ambiente["ffmpeg"] == []


def test_brand_invalido_recusa_o_fluxo_padrao_antes_de_gravar(ambiente, capsys):
    com_brand(ambiente["projeto"], "---\ncor_fundo: azul\n---\n")
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    assert ambiente["gravacoes"] == []


def test_procurar_fonte_acha_pelo_nome_sem_espacos_e_prefere_o_estilo_normal(tmp_path):
    (tmp_path / "sub").mkdir()
    for nome in ("sub/Inter-Bold.ttf", "sub/Inter-Regular.ttf", "sub/InterVariable.ttf", "LeiaMe.txt"):
        (tmp_path / nome).write_bytes(b"x")
    assert legendas.procurar_fonte("Inter", [tmp_path]).name in ("Inter-Regular.ttf", "InterVariable.ttf")  # nunca a Bold
    assert legendas.procurar_fonte("Nao Existe", [tmp_path]) is None


def ffmpeg_real_com_drawtext() -> bool:
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe") and legendas.ffmpeg_tem_drawtext(shutil.which("ffmpeg")))


# cenario: ffmpeg real desenha as legendas num video de teste
def test_ffmpeg_real_desenha_as_legendas_num_video_de_teste(tmp_path):
    if not ffmpeg_real_com_drawtext():
        pytest.skip("o ffmpeg com o filtro drawtext não está instalado")
    fonte = legendas.procurar_fonte("arial") or legendas.procurar_fonte("dejavusans")
    if fonte is None:
        pytest.skip("não há Arial nem DejaVu Sans instaladas")
    entrada = tmp_path / "entrada.webm"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=white:s=1920x1080:r=25:d=6",
                    "-c:v", "libvpx", "-b:v", "1M", str(entrada)], check=True)
    passos = [{"n": 1, "titulo": "a", "fala": "Primeira legenda do passo um.", "inicio": 0.5, "fim": 3.0},
              {"n": 2, "titulo": "b", "fala": "Outra legenda bem diferente, do passo dois.", "inicio": 3.0, "fim": 6.0}]
    saida = tmp_path / "final.mp4"
    legendas.montar_video(entrada, passos, 6.0, saida, cores=CORES, fonte=fonte)
    sonda = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                     "stream=width,height:format=duration", "-of", "json", str(saida)])
    dados = json.loads(sonda)
    assert (dados["streams"][0]["width"], dados["streams"][0]["height"]) == (1920, 1080)
    assert float(dados["format"]["duration"]) == pytest.approx(6.0, abs=0.5)

    def faixa(tempo):
        return subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(tempo), "-i", str(saida), "-frames:v", "1",
                                        "-vf", f"crop=1920:{legendas.FAIXA - 4}:0:{1080 - legendas.FAIXA + 4},scale=96:12,format=gray",
                                        "-f", "rawvideo", "-"])
    def contraste(pixels):
        return max(pixels) - min(pixels)

    um, dois, sem_legenda = faixa(2.0), faixa(4.5), faixa(0.1)
    assert um != dois                                  # a legenda mudou de um passo para o outro
    assert contraste(um) > 30 and contraste(dois) > 30  # a faixa tem texto
    assert contraste(sem_legenda) <= 4                 # antes do primeiro passo está vazia (só o ruído da compressão)


@pytest.mark.parametrize("erro", [OSError("sem permissão"), subprocess.TimeoutExpired("ffmpeg", 60)])
def test_ffmpeg_que_nao_responde_a_consulta_de_filtros_conta_como_sem_drawtext(erro):
    def run(comando, **kwargs):
        raise erro
    assert legendas.ffmpeg_tem_drawtext("ffmpeg", run=run) is False


@pytest.mark.parametrize("erro, trecho", [(subprocess.TimeoutExpired("ffmpeg", 900), "passou de 15 min"),
                                         (OSError("acesso negado"), "não foi possível executar o ffmpeg: acesso negado")])
def test_ffmpeg_que_estoura_o_tempo_ou_nao_executa_vira_erro_claro_e_limpa_a_pasta(tmp_path, erro, trecho):
    webm, fonte = tmp_path / "g.webm", tmp_path / "f.ttf"
    webm.write_bytes(b"w")
    fonte.write_bytes(b"f")

    def run(comando, **kwargs):
        raise erro
    with pytest.raises(ValueError, match=trecho):
        legendas.montar_video(webm, PASSOS, 15.0, tmp_path / "final.mp4", cores=CORES, fonte=fonte, run=run)
    assert not (tmp_path / "_legendas").exists() and not (tmp_path / "final.mp4").exists()


# --- a senha do roteiro vem do ambiente, nunca do arquivo ---------------------------------------------------

SENHA_REAL = "s3nha-de-teste-9"
PASSO_DA_SENHA = {"titulo": "Senha", "fala": "Informe a senha.",
                  "acao": {"digitar": "input[type=password]", "valor": "${SENHA_DO_APP}"}}
ROTEIRO_COM_SENHA = {**ROTEIRO, "passos": [ROTEIRO["passos"][0], PASSO_DA_SENHA, ROTEIRO["passos"][2]]}


def passo_digitado(roteiro: dict) -> dict:
    return next(p for p in roteiro["passos"] if "digitar" in p["acao"])


# cenario: digitar usa o valor da variavel de ambiente
def test_digitar_usa_o_valor_da_variavel_de_ambiente(tmp_path):
    pronto, segredos = training.resolver_valores(tmp_path, ROTEIRO_COM_SENHA, {"SENHA_DO_APP": SENHA_REAL})
    assert passo_digitado(pronto)["acao"]["valor"] == SENHA_REAL
    assert segredos == [SENHA_REAL]
    assert passo_digitado(ROTEIRO_COM_SENHA)["acao"]["valor"] == "${SENHA_DO_APP}"  # o original não muda


# cenario: variavel ausente do ambiente e lida do env do projeto
def test_variavel_ausente_do_ambiente_e_lida_do_env_do_projeto(tmp_path):
    (tmp_path / ".env").write_text('# senha de teste\n\nOUTRA=1\nexport SENHA_DO_APP="abc123"\nsem igual\n', encoding="utf-8")
    pronto, _ = training.resolver_valores(tmp_path, ROTEIRO_COM_SENHA, {})
    assert passo_digitado(pronto)["acao"]["valor"] == "abc123"
    (tmp_path / ".env").write_text("SENHA_DO_APP='com aspas simples'\n", encoding="utf-8")
    assert training.ler_env(tmp_path)["SENHA_DO_APP"] == "com aspas simples"
    assert training.ler_env(tmp_path / "nao-existe") == {}


# cenario: ambiente do processo vence o env do projeto
def test_ambiente_do_processo_vence_o_env_do_projeto(tmp_path):
    (tmp_path / ".env").write_text("SENHA_DO_APP=do-env\n", encoding="utf-8")
    pronto, _ = training.resolver_valores(tmp_path, ROTEIRO_COM_SENHA, {"SENHA_DO_APP": "do-ambiente"})
    assert passo_digitado(pronto)["acao"]["valor"] == "do-ambiente"


# cenario: variavel indefinida para antes de gravar e nao mostra valor
def test_variavel_indefinida_para_antes_de_gravar_e_nao_mostra_valor(ambiente, monkeypatch, capsys):
    monkeypatch.delenv("SENHA_DO_APP", raising=False)
    escrever_roteiro(ambiente["projeto"], "entrar", ROTEIRO_COM_SENHA)
    codigo = cli.main(["training", "entrar"])
    saida = capsys.readouterr().out
    assert codigo == cli.EXIT_INFRA
    assert "SENHA_DO_APP" in saida and "passo 2" in saida
    assert ambiente["gravacoes"] == [] and ambiente["ffmpeg"] == []


# cenario: check recusa senha escrita a mao em campo de senha
@pytest.mark.parametrize("seletor", ["input[type=password]", ".password-field input", "#SENHA", "[name=passwd]"])
def test_check_recusa_senha_escrita_a_mao_em_campo_de_senha(seletor):
    passo = {"titulo": "Senha", "fala": "Informe a senha.", "acao": {"digitar": seletor, "valor": "admin123"}}
    erros = training.validar_roteiro({**ROTEIRO, "passos": [passo]})
    assert len(erros) == 1 and "passo 1" in erros[0] and "${NOME}" in erros[0]
    assert "admin123" not in erros[0]


# cenario: check aceita campo de senha com referencia
@pytest.mark.parametrize("valor", ["${SENHA_DO_APP}", "", "${A}${B}"])
def test_check_aceita_campo_de_senha_com_referencia(valor):
    passo = {"titulo": "Senha", "fala": "Informe a senha.", "acao": {"digitar": "input[type=password]", "valor": valor}}
    assert training.validar_roteiro({**ROTEIRO, "passos": [passo]}) == []


# cenario: campo que nao e de senha aceita valor literal
def test_campo_que_nao_e_de_senha_aceita_valor_literal():
    passo = {"titulo": "E-mail", "fala": "Informe o e-mail.", "acao": {"digitar": "input[type=email]", "valor": "nome@empresa.com"}}
    assert training.validar_roteiro({**ROTEIRO, "passos": [passo]}) == []


# cenario: check avisa quando a variavel nao esta definida
def test_check_avisa_quando_a_variavel_nao_esta_definida(ambiente, monkeypatch, capsys):
    monkeypatch.delenv("SENHA_DO_APP", raising=False)
    escrever_roteiro(ambiente["projeto"], "entrar", ROTEIRO_COM_SENHA)
    spec = ambiente["projeto"] / ".sentry" / "specs" / "x"
    spec.mkdir(parents=True)
    (spec / "CASES.md").write_text(
        "# X\n\n## Prompt\n\np\n\n## Campos\n\n- **a**: livre — a\n\n"
        "## Caso: c\n\n- **Requisito:** r\n- **Camada:** backend\n- **Tipo:** unitário\n"
        "- **Prioridade:** alta\n- **Classe:** a/valido\n- **Dado:** d\n- **Quando:** q\n"
        "- **Então:** e\n", encoding="utf-8")
    assert cli.main(["check", "x"]) == 0
    saida = capsys.readouterr().out
    assert "SENHA_DO_APP" in saida and "passo 2" in saida
    monkeypatch.setenv("SENHA_DO_APP", SENHA_REAL)
    assert training.variaveis_ausentes(ambiente["projeto"]) == []
    (ambiente["projeto"] / ".sentry" / "training" / "quebrado.json").write_text("{", encoding="utf-8")
    assert training.variaveis_ausentes(ambiente["projeto"]) == []  # roteiro inválido: outro erro, não este aviso


# cenario: erro de gravacao nao revela a senha
def test_erro_de_gravacao_nao_revela_a_senha(ambiente, monkeypatch, capsys):
    monkeypatch.setenv("SENHA_DO_APP", SENHA_REAL)
    escrever_roteiro(ambiente["projeto"], "entrar", ROTEIRO_COM_SENHA)

    def gravar_que_falha(root, roteiro, destino):
        raise ValueError(f"a gravação falhou no passo 2 (Senha): não achei o campo para '{passo_digitado(roteiro)['acao']['valor']}'")

    monkeypatch.setattr(training, "gravar", gravar_que_falha)
    codigo = cli.main(["training", "entrar"])
    saida = capsys.readouterr().out
    assert codigo == cli.EXIT_INFRA
    assert SENHA_REAL not in saida and "***" in saida
    assert training.ocultar("sem segredo", []) == "sem segredo"


# cenario: manual e slides continuam com a referencia
def test_manual_e_slides_continuam_com_a_referencia(ambiente, monkeypatch):
    monkeypatch.setenv("SENHA_DO_APP", SENHA_REAL)
    escrever_roteiro(ambiente["projeto"], "entrar", ROTEIRO_COM_SENHA)
    assert cli.main(["training", "entrar"]) == cli.EXIT_OK
    carregado = training.carregar_roteiro(ambiente["projeto"], "entrar")
    assert passo_digitado(carregado)["acao"]["valor"] == "${SENHA_DO_APP}"
    # a gravação recebeu o valor; nada que o Sentry grava em .sentry/ o contém
    assert passo_digitado(ambiente["gravacoes"][0])["acao"]["valor"] == SENHA_REAL
    gravados = [p for p in (ambiente["projeto"] / ".sentry").rglob("*") if p.is_file()]
    assert all(SENHA_REAL.encode() not in p.read_bytes() for p in gravados)


# --- a gravação alinhada com o relógio, e o erro que nomeia o comando ----------------------------------------


def medidas_do_webm(monkeypatch, valores: list[float]) -> None:
    """O .webm de cada gravação mede o próximo valor da lista (o relógio dos passos marca 12,5 s)."""
    fila = iter(valores)
    monkeypatch.setattr(training, "medir_gravacao", lambda gravacao: next(fila))


# cenario: gravacao que bate com o relogio nao e repetida
def test_gravacao_que_bate_com_o_relogio_nao_e_repetida(ambiente, monkeypatch):
    medidas_do_webm(monkeypatch, [13.0])
    assert cli.main(["training", "cadastro"]) == cli.EXIT_OK
    assert len(ambiente["gravacoes"]) == 1
    assert (ambiente["projeto"] / VIDEO).is_file()


# cenario: gravacao mais curta que o relogio e repetida uma vez
def test_gravacao_mais_curta_que_o_relogio_e_repetida_uma_vez(ambiente, monkeypatch, capsys):
    medidas_do_webm(monkeypatch, [1.5, 12.5])
    assert cli.main(["training", "cadastro"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    assert len(ambiente["gravacoes"]) == 2
    assert "gravando de novo" in saida and "1.5 s" in saida and "12.5 s" in saida
    assert (ambiente["projeto"] / VIDEO).is_file()


# cenario: gravacao que continua divergindo para com erro claro
def test_gravacao_que_continua_divergindo_para_com_erro_claro(ambiente, monkeypatch, capsys):
    anterior = ambiente["projeto"] / VIDEO
    anterior.parent.mkdir(parents=True)
    anterior.write_bytes(b"ANTERIOR")
    medidas_do_webm(monkeypatch, [1.5, 1.7])
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert len(ambiente["gravacoes"]) == training.GRAVACOES_POR_VIDEO == 2
    assert "1.7 s" in saida and "12.5 s" in saida and "fora de sincronia" in saida
    assert ambiente["ffmpeg"] == [] and anterior.read_bytes() == b"ANTERIOR"


def test_a_medida_do_webm_vem_do_ffprobe(monkeypatch):
    monkeypatch.setattr(promo, "sondar_video", lambda video, **kwargs: (1920, 1080, 33.2))
    assert MEDIR_ORIGINAL({"webm": "gravacao.webm"}) == 33.2


# cenario: erro de video do training nomeia o treinamento
def test_erro_de_video_do_training_nomeia_o_treinamento_sem_agente(ambiente, capsys):
    ambiente["medidas"] = (1280, 720, 14.0)
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "o vídeo do treinamento está fora do padrão" in saida and "agente" not in saida.split("erro:")[1]


# cenario: video anterior aberto em outro programa da erro claro
def test_video_anterior_aberto_em_outro_programa_da_erro_claro(ambiente, monkeypatch, capsys):
    anterior = ambiente["projeto"] / VIDEO
    anterior.parent.mkdir(parents=True)
    anterior.write_bytes(b"ANTERIOR")
    original = Path.unlink

    def unlink_travado(self, *args, **kwargs):
        if self.name == anterior.name:
            raise PermissionError(32, "O arquivo já está sendo usado por outro processo")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", unlink_travado)
    assert cli.main(["training", "cadastro"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "aberto em outro programa" in saida and "training-cadastro-pt.mp4" in saida
    assert "Traceback" not in saida
    monkeypatch.undo()
    assert anterior.read_bytes() == b"ANTERIOR"


# cenario: video final aceita a mesma tolerancia da gravacao alinhada
def test_video_final_aceita_a_mesma_tolerancia_da_gravacao_alinhada(ambiente, monkeypatch):
    assert training.MARGEM_DA_MEDIDA_S == training.TOLERANCIA_DO_RELOGIO_S
    medidas_do_webm(monkeypatch, [12.5 - 1.2])
    ambiente["medidas"] = (1920, 1080, 12.5 - 1.2)
    assert cli.main(["training", "cadastro"]) == cli.EXIT_OK
    assert (ambiente["projeto"] / VIDEO).is_file()
