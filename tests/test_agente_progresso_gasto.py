"""Quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou."""
import io
import json
import os
import re
import subprocess
import time
from pathlib import Path

from sentrytest import cli
from sentrytest.adapters.terminal import Spinner
from sentrytest.application import promo, slides_render

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

PADRAO = promo.Agente(["claude", "-p", "{prompt}"], "claude", padrao=True)
DECLARADO = promo.Agente(["meu-agente", "--rodar", "{prompt}"], "meu-agente", padrao=False)

RESPOSTA_JSON = json.dumps({
    "result": "pronto", "total_cost_usd": 0.0720848, "is_error": False,
    "usage": {"input_tokens": 2, "cache_creation_input_tokens": 17673, "cache_read_input_tokens": 13488, "output_tokens": 4}})


class FakeTTY(io.StringIO):
    def isatty(self):
        return True


# cenario: sem terminal o spinner escreve um lembrete com o tempo e o ultimo arquivo
def test_sem_terminal_o_spinner_escreve_um_lembrete(capsys):
    saida = io.StringIO()
    with Spinner("Trabalhando", stream=saida, reminder=0.05, detail=lambda: "último arquivo: brag-output/a.html"):
        time.sleep(0.3)
    linhas = saida.getvalue().splitlines()
    assert linhas[0] == "Trabalhando…"
    lembretes = [l for l in linhas[1:] if "…" in l]
    assert lembretes and re.search(r"… \d+ s · último arquivo: brag-output/a.html", lembretes[0])


# cenario: com terminal a animacao mostra o ultimo arquivo
def test_com_terminal_a_animacao_mostra_o_ultimo_arquivo():
    saida = FakeTTY()
    with Spinner("Trabalhando", stream=saida, interval=0.01, detail=lambda: "último arquivo: x.mp4"):
        time.sleep(0.2)
    assert "último arquivo: x.mp4" in saida.getvalue()


# cenario: sem lembrete o spinner continua com uma linha so
def test_sem_lembrete_o_spinner_continua_com_uma_linha_so():
    saida = io.StringIO()
    with Spinner("Analisando", stream=saida, detail=lambda: "nao deve aparecer"):
        pass
    assert saida.getvalue() == "Analisando…\n"


# cenario: o ultimo arquivo do brag aparece como caminho relativo
def test_ultimo_arquivo_do_brag_aparece_como_caminho_relativo(tmp_path: Path):
    assert promo.ultimo_arquivo_do_brag(tmp_path) == ""
    velho = tmp_path / "brag-output" / "brag-plan.md"
    novo = tmp_path / "brag-output-2026-12-03" / "composition" / "index.html"
    for arquivo in (velho, novo):
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text("x", encoding="utf-8")
    os.utime(velho, (1_000_000, 1_000_000))
    assert promo.ultimo_arquivo_do_brag(tmp_path) == "último arquivo: brag-output-2026-12-03/composition/index.html"


# cenario: o Sentry espera o brag soltar a pasta antes de desistir
def test_sentry_espera_o_brag_soltar_a_pasta_antes_de_desistir(tmp_path: Path, monkeypatch):
    pasta = tmp_path / "brag-output"
    (pasta / "composition").mkdir(parents=True)
    esperas = []

    def em_uso(item, novo):
        raise PermissionError(32, "em uso por outro processo")

    monkeypatch.setattr(promo, "_levar_item", em_uso)
    monkeypatch.setattr(promo.time, "sleep", lambda segundos: esperas.append(segundos))
    assert promo._levar_o_resto_do_brag(pasta, tmp_path / "destino") == ["composition"]
    assert esperas and all(espera >= 10 for espera in esperas)


# cenario: o gasto de tokens aparece com o agente padrao
def test_o_gasto_de_tokens_aparece_com_o_agente_padrao(tmp_path: Path):
    texto, gasto = promo.ler_resposta(PADRAO, RESPOSTA_JSON)
    assert texto == "pronto"
    assert gasto == "Gasto do agente: 31.163 tokens de entrada, 4 de saída, cerca de US$ 0,07"

    def run(comando, **kwargs):
        pasta = tmp_path / "brag-output"
        pasta.mkdir(exist_ok=True)
        (pasta / "v.mp4").write_bytes(b"video")
        return subprocess.CompletedProcess(comando, 0, stdout=RESPOSTA_JSON, stderr="")

    avisos = []
    promo.acionar_brag(tmp_path, "pedido", tmp_path / ".sentry" / "video" / "promo-pt.mp4", agente=PADRAO, run=run, avisar=avisos.append)
    assert avisos == [gasto]


# cenario: agente declarado nao mostra gasto
def test_agente_declarado_nao_mostra_gasto():
    assert promo.ler_resposta(DECLARADO, RESPOSTA_JSON) == (RESPOSTA_JSON, None)


# cenario: resposta que nao e json nao derruba
def test_resposta_que_nao_e_json_nao_derruba():
    assert promo.ler_resposta(PADRAO, "terminei, o video esta pronto") == ("terminei, o video esta pronto", None)
    assert promo.ler_resposta(PADRAO, "") == ("", None)
    assert promo.ler_resposta(PADRAO, json.dumps(["nao", "e", "um", "objeto"]))[1] is None


# cenario: o comando mostra o gasto depois do video
def test_comando_mostra_o_gasto_depois_do_video(tmp_path: Path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    cli.main(["init"])
    capsys.readouterr()

    def falso(root, idioma, **kwargs):
        kwargs["avisar"]("Gasto do agente: 10 tokens de entrada, 2 de saída, cerca de US$ 0,01")
        destino = root / ".sentry" / "video" / "promo-pt.mp4"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(b"v")
        return destino

    monkeypatch.setattr(cli, "gerar_promo", falso)
    assert cli.main(["promo"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    assert saida.index("vídeo promocional") < saida.index("Gasto do agente: 10 tokens")


# cenario: o comando padrao pede a resposta em json
def test_comando_padrao_pede_a_resposta_em_json(tmp_path: Path):
    skill = tmp_path / ".claude" / "skills" / "frontend-slides"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("skill", encoding="utf-8")
    agente = slides_render.checar_dependencias_slides(tmp_path, which=lambda nome: f"/bin/{nome}", home=tmp_path / "home")
    assert "--output-format" in agente.comando and agente.comando[agente.comando.index("--output-format") + 1] == "json"


# --- o lixo que o brag deixa: processos abertos e arquivos de trabalho -------------------------------------------

def _brag_que_deixa(tmp_path: Path, nomes: list[str]):
    """Um agente falso que grava o vídeo e deixa `nomes` em brag-output/ (pastas terminam com `/`)."""
    def run(comando, **kwargs):
        pasta = tmp_path / "brag-output"
        pasta.mkdir(exist_ok=True)
        (pasta / "v.mp4").write_bytes(b"video")
        for nome in nomes:
            alvo = pasta / nome.rstrip("/")
            if nome.endswith("/"):
                alvo.mkdir(parents=True, exist_ok=True)
                (alvo / "dentro.txt").write_text("x", encoding="utf-8")
            else:
                alvo.write_text("x", encoding="utf-8")
        return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")
    return run


# cenario: o Sentry encerra os processos do hyperframes que o brag deixou abertos
def test_sentry_encerra_os_processos_do_hyperframes_e_diz_quantos(tmp_path: Path):
    avisos = []
    promo.acionar_brag(tmp_path, "pedido", tmp_path / ".sentry" / "video" / "promo-pt.mp4", agente=DECLARADO,
                       run=_brag_que_deixa(tmp_path, []), avisar=avisos.append, encerrar=lambda desde: 5)
    assert any("Encerrei 5 processos do hyperframes" in aviso for aviso in avisos)


# cenario: so encerra o que nasceu depois de o agente comecar
def test_so_encerra_o_que_nasceu_depois_de_o_agente_comecar(tmp_path: Path):
    import datetime
    pedidos = []
    antes = datetime.datetime.now()
    promo.acionar_brag(tmp_path, "pedido", tmp_path / ".sentry" / "video" / "promo-pt.mp4", agente=DECLARADO,
                       run=_brag_que_deixa(tmp_path, []), avisar=lambda aviso: None, encerrar=lambda desde: pedidos.append(desde) or 0)
    depois = datetime.datetime.now()
    assert len(pedidos) == 1 and antes <= pedidos[0] <= depois


# cenario: no Windows o processo do hyperframes e encerrado de verdade
def test_no_windows_o_processo_do_hyperframes_e_encerrado_de_verdade():
    import datetime
    import sys
    import pytest
    if os.name != "nt":
        pytest.skip("o hyperframes só deixa a pasta presa no Windows")
    processo = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)", "hyperframes-de-teste"])
    try:
        time.sleep(1)
        encerrados = promo._encerrar_pelo_powershell(datetime.datetime.now() - datetime.timedelta(seconds=30))
        assert encerrados >= 1
        for _ in range(20):
            if processo.poll() is not None:
                break
            time.sleep(0.5)
        assert processo.poll() is not None
    finally:
        if processo.poll() is None:
            processo.kill()


# cenario: o Sentry descarta o que o agente deixou so para trabalhar
def test_sentry_descarta_o_que_o_agente_deixou_so_para_trabalhar(tmp_path: Path):
    avisos = []
    destino = tmp_path / ".sentry" / "video" / "promo-pt.mp4"
    promo.acionar_brag(tmp_path, "pedido", destino, agente=DECLARADO, avisar=avisos.append,
                       run=_brag_que_deixa(tmp_path, ["composition/", "brag-plan.md", "composition-brief.md", "share-copy.txt",
                                                      "brag.jpg", "build.mjs", "work/"]))
    guardado = sorted(p.name for p in destino.parent.iterdir() if p != destino)
    assert guardado == ["brag-plan.md", "brag.jpg", "composition", "composition-brief.md", "share-copy.txt"]
    assert not (tmp_path / "brag-output").exists()
    assert any("Descartei" in aviso and "build.mjs" in aviso and "work" in aviso for aviso in avisos)


# cenario: o que o projeto ja guardava continua sendo guardado
def test_o_que_o_projeto_ja_guardava_continua_sendo_guardado(tmp_path: Path):
    destino = tmp_path / ".sentry" / "video" / "promo-en.mp4"
    promo.acionar_brag(tmp_path, "pedido", destino, agente=DECLARADO, avisar=lambda aviso: None,
                       run=_brag_que_deixa(tmp_path, ["composition-en/", "share-copy-en.txt"]))
    assert (destino.parent / "composition-en" / "dentro.txt").is_file()
    assert (destino.parent / "share-copy-en.txt").is_file()


def test_aviso_de_processo_encerrado_no_singular(tmp_path: Path):
    avisos = []
    promo.acionar_brag(tmp_path, "pedido", tmp_path / ".sentry" / "video" / "promo-pt.mp4", agente=DECLARADO,
                       run=_brag_que_deixa(tmp_path, []), avisar=avisos.append, encerrar=lambda desde: 1)
    assert "Encerrei 1 processo do hyperframes que ficou aberto depois do vídeo." in avisos


# --- caminhos de erro: o que não dá para apagar ou encerrar não derruba o comando ----------------------------------

def test_item_que_nao_da_para_apagar_fica_e_nao_derruba(tmp_path: Path, monkeypatch):
    pasta = tmp_path / "brag-output"
    (pasta / "work").mkdir(parents=True)
    (pasta / "build.mjs").write_text("x", encoding="utf-8")

    def em_uso(caminho, *args, **kwargs):
        raise PermissionError(32, "em uso por outro processo")

    monkeypatch.setattr(promo.shutil, "rmtree", em_uso)
    assert promo._descartar_o_resto_do_brag(pasta) == ["build.mjs"]
    assert (pasta / "work").is_dir()


def test_powershell_que_falha_devolve_zero_sem_derrubar(monkeypatch):
    import datetime
    desde = datetime.datetime.now()

    def sem_powershell(*args, **kwargs):
        raise OSError("powershell não encontrado")

    def estoura(*args, **kwargs):
        raise subprocess.TimeoutExpired("powershell", 60)

    def responde_lixo(*args, **kwargs):
        return subprocess.CompletedProcess(args, 0, stdout="isto não é um número", stderr="")

    for falso in (sem_powershell, estoura, responde_lixo):
        monkeypatch.setattr(promo.subprocess, "run", falso)
        assert promo._encerrar_pelo_powershell(desde) == 0
