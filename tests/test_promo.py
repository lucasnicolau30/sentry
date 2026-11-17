"""`sentry promo`: o brag acionado pelo agente (o `claude -p` por padrão), sem gastar token nem exigir login.

O agente é simulado: o que importa aqui é o que o Sentry decide antes e depois
dele (pré-requisitos, idioma, onde o vídeo cai, quando recusa afirmar sucesso).
"""
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import promo


@pytest.fixture
def ambiente(tmp_path: Path, monkeypatch):
    """Projeto com tudo instalado e um `claude` que grava um .mp4 em brag-output/."""
    home = tmp_path / "home"
    skill = home / ".claude" / "skills" / "brag"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: brag\n---\n", encoding="utf-8")
    projeto = tmp_path / "projeto"
    projeto.mkdir()
    chamadas = []
    instalacoes = []

    def which(nome):
        return f"/bin/{nome}"

    def run(comando, **kwargs):
        if comando[1] == "plugin":  # a instalação do brag pelo Claude Code
            instalacoes.append(comando[2:])
            if comando[2] == "install":
                skill.mkdir(parents=True, exist_ok=True)
                (skill / "SKILL.md").write_text("---\nname: brag\n---\n", encoding="utf-8")
            return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")
        chamadas.append(comando)
        saida = projeto / "brag-output"
        saida.mkdir(exist_ok=True)
        arquivo = saida / "brag.mp4"
        arquivo.write_bytes(b"video-" + comando[2].encode())
        # Duas chamadas seguidas regravam o mesmo arquivo e podem cair no mesmo tick do
        # relógio do sistema; o promo reconhece vídeo novo pela mudança da hora de
        # modificação. Cada gravação ganha uma hora distinta, para o teste não depender
        # da granularidade do relógio.
        hora = time.time_ns() + len(chamadas) * 1_000_000_000
        os.utime(arquivo, ns=(hora, hora))
        return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")

    monkeypatch.setattr(promo.Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(promo.shutil, "which", which)
    monkeypatch.setattr(promo.subprocess, "run", run)
    # O ffprobe é simulado: o .mp4 do teste é um texto qualquer. Cada teste muda `medidas` para
    # entregar o vídeo que quer (largura, altura, duração em segundos).
    medidas = {"valor": (1920, 1080, 25.0)}
    monkeypatch.setattr(promo, "sondar_video", lambda video, **kwargs: medidas["valor"])
    monkeypatch.chdir(projeto)
    return {"projeto": projeto, "home": home, "chamadas": chamadas, "which": which, "run": run,
            "instalacoes": instalacoes, "medidas": medidas}


def sem(ambiente, monkeypatch, ausente):
    original = ambiente["which"]
    monkeypatch.setattr(promo.shutil, "which", lambda nome: None if nome == ausente else original(nome))


# cenario: promo gera o video em portugues por padrao
# cenario: sem agente declarado o padrao continua sendo o claude
def test_promo_gera_o_video_em_portugues_por_padrao(ambiente, capsys):
    codigo = cli.main(["promo"])
    assert codigo == cli.EXIT_OK
    assert len(ambiente["chamadas"]) == 1
    comando = ambiente["chamadas"][0]
    assert comando[1] == "-p"
    assert comando[2].startswith("/brag")
    assert "português" in comando[2]
    video = ambiente["projeto"] / ".sentry" / "video" / "promo-pt.mp4"
    assert video.read_bytes().startswith(b"video-")
    # o brag não deixa nada para trás: o vídeo foi movido e a pasta dele sumiu
    assert not (ambiente["projeto"] / "brag-output").exists()
    assert ".sentry/video/promo-pt.mp4" in capsys.readouterr().out


def test_promo_acha_o_video_na_pasta_com_data_que_o_brag_cria(ambiente, monkeypatch):
    """Com `brag-output/` já existente, o brag grava em `brag-output-<data>/`."""
    (ambiente["projeto"] / "brag-output").mkdir()
    (ambiente["projeto"] / "brag-output" / "antigo.mp4").write_bytes(b"ANTIGO")

    def run(comando, **kwargs):
        if comando[1] == "plugin":
            return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")
        nova = ambiente["projeto"] / "brag-output-2026-10-01-110000"
        nova.mkdir()
        (nova / "brag.mp4").write_bytes(b"NOVO")
        return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")
    monkeypatch.setattr(promo.subprocess, "run", run)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert (ambiente["projeto"] / ".sentry" / "video" / "promo-pt.mp4").read_bytes() == b"NOVO"


def _brag_que_deixa_a_composicao(ambiente, monkeypatch, *, texto="primeira"):
    """Um `claude` que, além do .mp4, deixa a composição e o texto de divulgação do brag."""
    def run(comando, **kwargs):
        if comando[1] == "plugin":
            return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")
        saida = ambiente["projeto"] / "brag-output"
        (saida / "composition").mkdir(parents=True, exist_ok=True)
        (saida / "composition" / "index.html").write_text(f"<html>{texto}</html>", encoding="utf-8")
        (saida / "share-copy.txt").write_text(texto, encoding="utf-8")
        (saida / "brag.mp4").write_bytes(b"video-" + texto.encode())
        hora = time.time_ns() + int(texto == "segunda") * 5_000_000_000
        os.utime(saida / "brag.mp4", ns=(hora, hora))
        return subprocess.CompletedProcess(comando, 0, stdout="", stderr="")
    monkeypatch.setattr(promo.subprocess, "run", run)


# cenario: promo leva a pasta inteira do brag para o sentry
def test_promo_leva_a_pasta_inteira_do_brag_para_o_sentry(ambiente, monkeypatch):
    _brag_que_deixa_a_composicao(ambiente, monkeypatch)
    assert cli.main(["promo"]) == cli.EXIT_OK
    video = ambiente["projeto"] / ".sentry" / "video"
    assert (video / "promo-pt.mp4").read_bytes() == b"video-primeira"
    assert (video / "composition" / "index.html").read_text(encoding="utf-8") == "<html>primeira</html>"
    assert (video / "share-copy.txt").read_text(encoding="utf-8") == "primeira"
    assert not (ambiente["projeto"] / "brag-output").exists()


# cenario: uma rodada nova do promo refaz a composicao da anterior
def test_uma_rodada_nova_do_promo_refaz_a_composicao_da_anterior(ambiente, monkeypatch):
    _brag_que_deixa_a_composicao(ambiente, monkeypatch, texto="primeira")
    assert cli.main(["promo"]) == cli.EXIT_OK
    velho = ambiente["projeto"] / ".sentry" / "video" / "composition" / "so-da-primeira.txt"
    velho.write_text("sobra", encoding="utf-8")
    _brag_que_deixa_a_composicao(ambiente, monkeypatch, texto="segunda")
    assert cli.main(["promo"]) == cli.EXIT_OK
    video = ambiente["projeto"] / ".sentry" / "video"
    assert (video / "promo-pt.mp4").read_bytes() == b"video-segunda"
    assert (video / "composition" / "index.html").read_text(encoding="utf-8") == "<html>segunda</html>"
    assert not velho.exists()


def test_promo_libera_a_powershell_e_a_pasta_de_plugins_para_o_brag(ambiente):
    (ambiente["home"] / ".claude" / "plugins").mkdir(parents=True)
    assert cli.main(["promo"]) == cli.EXIT_OK
    comando = ambiente["chamadas"][0]
    assert "PowerShell" in comando[comando.index("--allowedTools") + 1].split(",")
    assert comando[comando.index("--add-dir") + 1].endswith("plugins")


# cenario: promo com lang en roda o brag de novo em ingles
def test_promo_com_lang_en_roda_o_brag_de_novo_em_ingles(ambiente):
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert cli.main(["promo", "--lang", "en"]) == cli.EXIT_OK
    assert len(ambiente["chamadas"]) == 2
    assert "English" in ambiente["chamadas"][1][2]
    pasta = ambiente["projeto"] / ".sentry" / "video"
    pt, en = (pasta / "promo-pt.mp4").read_bytes(), (pasta / "promo-en.mp4").read_bytes()
    assert pt != en


# cenario: promo recusa idioma desconhecido
def test_promo_recusa_idioma_desconhecido(ambiente, capsys):
    codigo = cli.main(["promo", "--lang", "fr"])
    assert codigo == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "pt" in saida and "en" in saida
    assert ambiente["chamadas"] == []


# cenario: promo para quando o claude nao esta no PATH
def test_promo_para_quando_o_claude_nao_esta_no_path(ambiente, monkeypatch, capsys):
    sem(ambiente, monkeypatch, "claude")
    codigo = cli.main(["promo"])
    assert codigo == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "falta o agente" in saida and "`claude`" in saida and "Claude Code" not in saida
    assert not (ambiente["projeto"] / ".sentry" / "video").exists()
    assert ambiente["chamadas"] == []


# cenario: promo instala o brag quando ele esta ausente
def test_promo_instala_o_brag_quando_ele_esta_ausente(ambiente, capsys):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()
    codigo = cli.main(["promo"])
    assert codigo == cli.EXIT_OK
    assert ambiente["instalacoes"] == [["marketplace", "add", "latent-spaces/brag"],
                                       ["install", "brag@brag"]]
    assert len(ambiente["chamadas"]) == 1  # só depois de instalar o claude -p roda
    assert "instalando" in capsys.readouterr().out
    assert (ambiente["projeto"] / ".sentry" / "video" / "promo-pt.mp4").exists()


# cenario: promo para quando a instalacao do brag falha
def test_promo_para_quando_a_instalacao_do_brag_falha(ambiente, monkeypatch, capsys):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()

    def falha(comando, **kwargs):
        return subprocess.CompletedProcess(comando, 1, stdout="", stderr="marketplace inacessível")
    monkeypatch.setattr(promo.subprocess, "run", falha)
    codigo = cli.main(["promo"])
    assert codigo == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "marketplace inacessível" in saida and "latent-spaces/brag" in saida
    assert ambiente["chamadas"] == []


def registrar_plugins(home, conteudo):
    pasta = home / ".claude" / "plugins"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "installed_plugins.json").write_text(conteudo, encoding="utf-8")


def test_brag_instalado_como_plugin_conta_como_instalado(ambiente):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()
    registrar_plugins(ambiente["home"], '{"plugins": {"brag@brag": [{"scope": "user"}]}}')
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert ambiente["instalacoes"] == []


def test_cache_de_plugin_desinstalado_nao_conta_como_instalado(ambiente):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()
    cache = ambiente["home"] / ".claude" / "plugins" / "cache" / "brag" / "brag" / "0.4.0" / "skills" / "brag"
    cache.mkdir(parents=True)
    (cache / "SKILL.md").write_text("---\nname: brag\n---\n", encoding="utf-8")
    registrar_plugins(ambiente["home"], '{"plugins": {"outro@mercado": [{"scope": "user"}]}}')
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert ["install", "brag@brag"] in ambiente["instalacoes"]


@pytest.mark.parametrize("conteudo", ["isto não é json", "[]", '{"plugins": {"brag@brag": []}}'])
def test_registro_de_plugins_ilegivel_ou_vazio_conta_como_brag_ausente(ambiente, conteudo):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()
    registrar_plugins(ambiente["home"], conteudo)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert ["install", "brag@brag"] in ambiente["instalacoes"]


def test_promo_aceita_marketplace_ja_adicionado(ambiente, monkeypatch):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()
    original = ambiente["run"]

    def run(comando, **kwargs):
        if comando[2:4] == ["marketplace", "add"]:
            return subprocess.CompletedProcess(comando, 1, stdout="", stderr="Marketplace already exists")
        return original(comando, **kwargs)
    monkeypatch.setattr(promo.subprocess, "run", run)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert ambiente["instalacoes"] == [["install", "brag@brag"]]


@pytest.mark.parametrize("falha", [subprocess.TimeoutExpired("claude", 300), OSError("sem permissão")])
def test_promo_explica_quando_a_instalacao_nao_executa(ambiente, monkeypatch, capsys, falha):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()

    def quebra(comando, **kwargs):
        raise falha
    monkeypatch.setattr(promo.subprocess, "run", quebra)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert "latent-spaces/brag" in capsys.readouterr().out


def test_promo_avisa_quando_o_brag_nao_aparece_depois_de_instalar(ambiente, monkeypatch, capsys):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()
    monkeypatch.setattr(promo.subprocess, "run",
                        lambda comando, **kw: subprocess.CompletedProcess(comando, 0, stdout="", stderr=""))
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert "não apareceu" in capsys.readouterr().out


# cenario: promo para quando o ffmpeg esta ausente
def test_promo_para_quando_o_ffmpeg_esta_ausente(ambiente, monkeypatch, capsys):
    sem(ambiente, monkeypatch, "ffmpeg")
    codigo = cli.main(["promo"])
    assert codigo == cli.EXIT_INFRA
    assert "ffmpeg" in capsys.readouterr().out
    assert ambiente["chamadas"] == []


# cenario: promo propaga a falha do claude sem deixar video parcial
def test_promo_propaga_a_falha_do_claude_sem_deixar_video_parcial(ambiente, monkeypatch, capsys):
    def falha(comando, **kwargs):
        return subprocess.CompletedProcess(comando, 7, stdout="", stderr="sessão expirada")
    monkeypatch.setattr(promo.subprocess, "run", falha)
    codigo = cli.main(["promo"])
    assert codigo == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "sessão expirada" in saida
    assert not list((ambiente["projeto"] / ".sentry" / "video").glob("*.mp4")) \
        if (ambiente["projeto"] / ".sentry" / "video").exists() else True


# cenario: promo nao afirma sucesso quando o claude nao gerou o video
def test_promo_nao_afirma_sucesso_quando_o_claude_nao_gerou_o_video(ambiente, monkeypatch, capsys):
    def sem_video(comando, **kwargs):
        return subprocess.CompletedProcess(comando, 0, stdout="pronto!", stderr="")
    monkeypatch.setattr(promo.subprocess, "run", sem_video)
    codigo = cli.main(["promo"])
    assert codigo == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "não foi gerado" in saida
    assert "pronto!" in saida  # o que o claude disse, para o usuário entender por que parou
    assert not (ambiente["projeto"] / ".sentry" / "video" / "promo-pt.mp4").exists()


# cenario: promo propaga a falha do claude sem deixar video parcial
def test_promo_explica_quando_o_claude_estoura_o_tempo(ambiente, monkeypatch, capsys):
    def demora(comando, **kwargs):
        raise subprocess.TimeoutExpired(comando, kwargs["timeout"])
    monkeypatch.setattr(promo.subprocess, "run", demora)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert "sem terminar" in capsys.readouterr().out
    assert not (ambiente["projeto"] / ".sentry" / "video" / "promo-pt.mp4").exists()


# cenario: promo propaga a falha do claude sem deixar video parcial
def test_promo_explica_quando_o_claude_nao_executa(ambiente, monkeypatch, capsys):
    def quebra(comando, **kwargs):
        raise OSError("acesso negado")
    monkeypatch.setattr(promo.subprocess, "run", quebra)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert "acesso negado" in capsys.readouterr().out


def _declarar_agente(ambiente, agente: str) -> None:
    (ambiente["projeto"] / "sentry.toml").write_text(f"[video]\nagente = {agente}\n", encoding="utf-8")


# cenario: promo roda o agente declarado no sentry toml
def test_promo_roda_o_agente_declarado_no_sentry_toml(ambiente):
    _declarar_agente(ambiente, '["meu-agente", "--rodar", "{prompt}"]')
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert len(ambiente["chamadas"]) == 1
    comando = ambiente["chamadas"][0]
    assert comando[:2] == ["/bin/meu-agente", "--rodar"] and len(comando) == 3
    assert "{prompt}" not in comando[2]
    # a barra `/brag` é do claude: o agente declarado recebe o pedido pelo nome da skill
    assert not comando[2].startswith("/brag") and "skill brag" in comando[2] and "português" in comando[2]
    assert (ambiente["projeto"] / ".sentry" / "video" / "promo-pt.mp4").read_bytes().startswith(b"video-")


# cenario: agente declarado dispensa procurar e instalar o brag do claude
def test_agente_declarado_dispensa_procurar_e_instalar_o_brag_do_claude(ambiente):
    (ambiente["home"] / ".claude" / "skills" / "brag" / "SKILL.md").unlink()
    _declarar_agente(ambiente, '["meu-agente", "--rodar", "{prompt}"]')
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert ambiente["instalacoes"] == []
    assert len(ambiente["chamadas"]) == 1 and ambiente["chamadas"][0][0] == "/bin/meu-agente"


# cenario: promo para quando o agente declarado nao esta no PATH
def test_promo_para_quando_o_agente_declarado_nao_esta_no_path(ambiente, monkeypatch, capsys):
    _declarar_agente(ambiente, '["meu-agente", "{prompt}"]')
    sem(ambiente, monkeypatch, "meu-agente")
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "agente" in saida and "`meu-agente`" in saida
    assert ambiente["chamadas"] == []  # não cai no claude por conta própria
    assert not (ambiente["projeto"] / ".sentry" / "video").exists()


@pytest.mark.parametrize("agente", ['"claude"', "[]", '["meu-agente", ""]', '["meu-agente", "--rodar"]',
                                    '[1, "{prompt}"]'])
# cenario: promo recusa agente declarado sem o marcador do pedido
def test_promo_recusa_agente_declarado_sem_o_marcador_do_pedido(ambiente, capsys, agente):
    _declarar_agente(ambiente, agente)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "[video] agente" in saida and "{prompt}" in saida
    assert ambiente["chamadas"] == [] and ambiente["instalacoes"] == []


# cenario: as falhas do agente falam em agente e nao em Claude Code
def test_as_falhas_do_agente_falam_em_agente_e_nao_em_claude_code(ambiente, monkeypatch, capsys):
    def falha(comando, **kwargs):
        return subprocess.CompletedProcess(comando, 7, stdout="", stderr="sessão expirada")

    def sem_video(comando, **kwargs):
        return subprocess.CompletedProcess(comando, 0, stdout="pronto!", stderr="")

    def quebra(comando, **kwargs):
        raise OSError("acesso negado")

    def demora(comando, **kwargs):
        raise subprocess.TimeoutExpired(comando, kwargs["timeout"])

    for simulado in (falha, sem_video, quebra):
        monkeypatch.setattr(promo.subprocess, "run", simulado)
        assert cli.main(["promo"]) == cli.EXIT_INFRA
        saida = capsys.readouterr().out
        assert "agente (`claude`)" in saida or "o agente" in saida
        assert "Claude Code" not in saida
    monkeypatch.setattr(promo.subprocess, "run", demora)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert "Claude Code" not in capsys.readouterr().out
    sem(ambiente, monkeypatch, "claude")
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "falta o agente" in saida and "`claude`" in saida and "[video] agente" in saida
    assert "Claude Code" not in saida


# cenario: sem agente declarado o padrao continua sendo o claude
def test_video_que_nao_e_tabela_nao_declara_agente():
    assert promo.agente_declarado({}) is None
    assert promo.agente_declarado({"video": "texto"}) is None
    assert promo.agente_declarado({"video": {"agente": ["a", "{prompt}"]}}) == ["a", "{prompt}"]


# cenario: brand.md invalido recusa o promo antes de acionar o agente
def test_brand_md_invalido_recusa_o_promo_antes_de_acionar_o_agente(ambiente, capsys):
    brand = ambiente["projeto"] / ".sentry" / "brand.md"
    brand.parent.mkdir(parents=True, exist_ok=True)
    brand.write_text("---\ncor_acento: verde\n---\n", encoding="utf-8")
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert ".sentry/brand.md" in saida and "cor_acento" in saida
    assert ambiente["chamadas"] == []
    assert not (ambiente["projeto"] / ".sentry" / "video").exists()


PASTA = Path(".sentry") / "video" / "promo-pt.mp4"


# cenario: promo grava o video que esta no padrao
def test_promo_grava_o_video_que_esta_no_padrao(ambiente):
    ambiente["medidas"]["valor"] = (1920, 1080, 25.0)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert (ambiente["projeto"] / PASTA).is_file()


# cenario: promo aceita video de exatamente 60 segundos
def test_promo_aceita_video_de_exatamente_60_segundos(ambiente):
    ambiente["medidas"]["valor"] = (1920, 1080, 60.0)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert (ambiente["projeto"] / PASTA).is_file()


# cenario: promo recusa video com resolucao fora do padrao sem gravar
def test_promo_recusa_video_com_resolucao_fora_do_padrao_sem_gravar(ambiente, capsys):
    ambiente["medidas"]["valor"] = (1280, 720, 25.0)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "1280x720" in saida and "1920x1080" in saida
    assert not (ambiente["projeto"] / PASTA).exists()


# cenario: promo recusa video com mais de 60 segundos sem gravar
def test_promo_recusa_video_com_mais_de_60_segundos_sem_gravar(ambiente, capsys):
    ambiente["medidas"]["valor"] = (1920, 1080, 75.0)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "75 s" in saida and "60 s" in saida
    assert not (ambiente["projeto"] / PASTA).exists()


# cenario: promo recusa video que o ffprobe nao consegue ler
@pytest.mark.parametrize("ilegivel", ["falha", "duracao_zero"])
def test_promo_recusa_video_que_o_ffprobe_nao_consegue_ler(ambiente, monkeypatch, capsys, ilegivel):
    if ilegivel == "falha":
        def run(comando, **kwargs):
            return subprocess.CompletedProcess(comando, 1, stdout="", stderr="Invalid data found")
        monkeypatch.setattr(promo, "sondar_video", lambda video, **kwargs: sondar_real(video, run=run))
    else:
        ambiente["medidas"]["valor"] = (1920, 1080, 0.0)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert "confer" in capsys.readouterr().out
    assert not (ambiente["projeto"] / PASTA).exists()


sondar_real = promo.sondar_video


def test_sondar_video_le_largura_altura_e_duracao_do_json_do_ffprobe(tmp_path):
    def run(comando, **kwargs):
        assert comando[0] == "ffprobe"
        return subprocess.CompletedProcess(
            comando, 0, stdout='{"streams":[{"width":1920,"height":1080}],"format":{"duration":"21.280000"}}', stderr="")
    assert sondar_real(tmp_path / "v.mp4", run=run) == (1920, 1080, 21.28)


# cenario: video reprovado nao substitui o promo anterior
def test_video_reprovado_nao_substitui_o_promo_anterior(ambiente):
    anterior = ambiente["projeto"] / PASTA
    anterior.parent.mkdir(parents=True)
    anterior.write_bytes(b"ANTERIOR")
    ambiente["medidas"]["valor"] = (1280, 720, 25.0)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert anterior.read_bytes() == b"ANTERIOR"


# cenario: promo para antes de acionar o agente quando falta o ffprobe
def test_promo_para_antes_de_acionar_o_agente_quando_falta_o_ffprobe(ambiente, monkeypatch, capsys):
    sem(ambiente, monkeypatch, "ffprobe")
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert "ffprobe" in capsys.readouterr().out
    assert ambiente["chamadas"] == []


# cenario: conferencia vale tambem para template sobrescrito pelo projeto
def test_conferencia_vale_tambem_para_template_sobrescrito_pelo_projeto(ambiente, capsys):
    modelo = ambiente["projeto"] / ".sentry" / "prompts" / "promo.pt.md"
    modelo.parent.mkdir(parents=True)
    modelo.write_text("/brag Faça um vídeo curto.{{brand}}\n", encoding="utf-8")
    ambiente["medidas"]["valor"] = (1280, 720, 25.0)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    assert "1280x720" in capsys.readouterr().out
    assert not (ambiente["projeto"] / PASTA).exists()


CENAS = {"pt": ("Gancho", "Uso", "Fluxo", "Resultado", "Fecho"), "en": ("Hook", "Use", "Flow", "Result", "Closing")}


# cenario: template do promo em portugues fixa as cinco cenas na ordem
# cenario: template do promo em ingles fixa as mesmas cinco cenas
@pytest.mark.parametrize("idioma", ["pt", "en"])
def test_template_do_promo_fixa_as_cinco_cenas_na_ordem(tmp_path, idioma):
    from sentrytest.application import prompts
    texto = prompts.montar(tmp_path, f"promo.{idioma}", {}, idioma)
    posicoes = [texto.index(f"{n}. {nome}:") for n, nome in enumerate(CENAS[idioma], start=1)]
    assert posicoes == sorted(posicoes)
    assert ("English" if idioma == "en" else "PT-BR") in texto


# cenario: template fixa o formato e a duracao maxima do video
@pytest.mark.parametrize("idioma", ["pt", "en"])
def test_template_fixa_o_formato_e_a_duracao_maxima_do_video(tmp_path, idioma):
    from sentrytest.application import prompts
    texto = prompts.montar(tmp_path, f"promo.{idioma}", {}, idioma)
    assert f"{promo.LARGURA_DO_VIDEO}x{promo.ALTURA_DO_VIDEO}" in texto
    assert str(promo.DURACAO_MAXIMA_S) in texto
    assert "logo" in texto and ("acento" in texto or "accent" in texto)


def pasta_em_uso(monkeypatch, *, falhas=None):
    """O `shutil.move` recusa a `composition` (PermissionError, como o WinError 32) `falhas` vezes; None é sempre.
    Devolve a lista das tentativas de mover a composição."""
    tentativas = []
    original = shutil.move

    def mover(origem, destino, *args, **kwargs):
        if Path(origem).name == "composition":
            tentativas.append(origem)
            if falhas is None or len(tentativas) <= falhas:
                raise PermissionError(32, "O arquivo já está sendo usado por outro processo")
        return original(origem, destino, *args, **kwargs)
    monkeypatch.setattr(promo.shutil, "move", mover)
    monkeypatch.setattr(promo.time, "sleep", lambda segundos: None)
    return tentativas


# cenario: promo grava o video e avisa o que ficou quando a pasta do brag esta em uso
# cenario: sentry desiste depois de tres tentativas
def test_promo_grava_o_video_e_avisa_o_que_ficou_quando_a_pasta_do_brag_esta_em_uso(ambiente, monkeypatch, capsys):
    _brag_que_deixa_a_composicao(ambiente, monkeypatch)
    tentativas = pasta_em_uso(monkeypatch)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert len(tentativas) == promo.TENTATIVAS_DA_LIMPEZA == 3
    saida = capsys.readouterr().out
    assert "aviso" in saida and "composition" in saida and "brag-output" in saida
    assert (ambiente["projeto"] / ".sentry" / "video" / "promo-pt.mp4").read_bytes() == b"video-primeira"
    assert (ambiente["projeto"] / "brag-output" / "composition" / "index.html").is_file()


# cenario: sentry tenta de novo e leva tudo quando o uso passa
def test_sentry_tenta_de_novo_e_leva_tudo_quando_o_uso_passa(ambiente, monkeypatch, capsys):
    _brag_que_deixa_a_composicao(ambiente, monkeypatch)
    tentativas = pasta_em_uso(monkeypatch, falhas=2)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert len(tentativas) == 3
    assert "aviso" not in capsys.readouterr().out
    assert (ambiente["projeto"] / ".sentry" / "video" / "composition" / "index.html").is_file()
    assert not (ambiente["projeto"] / "brag-output").exists()


# cenario: item em uso nao impede que os outros sejam levados
def test_item_em_uso_nao_impede_que_os_outros_sejam_levados(ambiente, monkeypatch, capsys):
    _brag_que_deixa_a_composicao(ambiente, monkeypatch)
    pasta_em_uso(monkeypatch)
    assert cli.main(["promo"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    assert (ambiente["projeto"] / ".sentry" / "video" / "share-copy.txt").read_text(encoding="utf-8") == "primeira"
    assert "composition" in saida and "share-copy.txt" not in saida


# cenario: composicao antiga em uso no destino tambem vira aviso
def test_composicao_antiga_em_uso_no_destino_tambem_vira_aviso(ambiente, monkeypatch, capsys):
    antiga = ambiente["projeto"] / ".sentry" / "video" / "composition"
    antiga.mkdir(parents=True)
    (antiga / "velho.txt").write_text("velho", encoding="utf-8")
    _brag_que_deixa_a_composicao(ambiente, monkeypatch)
    original = shutil.rmtree

    def apagar(caminho, *args, **kwargs):
        if Path(caminho).name == "composition" and ".sentry" in Path(caminho).parts:
            raise PermissionError(32, "O arquivo já está sendo usado por outro processo")
        return original(caminho, *args, **kwargs)
    monkeypatch.setattr(promo.shutil, "rmtree", apagar)
    monkeypatch.setattr(promo.time, "sleep", lambda segundos: None)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert "composition" in capsys.readouterr().out
    assert (ambiente["projeto"] / ".sentry" / "video" / "promo-pt.mp4").read_bytes() == b"video-primeira"


def test_pasta_do_brag_vazia_mas_em_uso_nao_derruba_nem_avisa(ambiente, monkeypatch, capsys):
    _brag_que_deixa_a_composicao(ambiente, monkeypatch)
    original = Path.rmdir

    def rmdir(self):
        if self.name == "brag-output":
            raise PermissionError(32, "O arquivo já está sendo usado por outro processo")
        return original(self)
    monkeypatch.setattr(Path, "rmdir", rmdir)
    assert cli.main(["promo"]) == cli.EXIT_OK
    assert "aviso" not in capsys.readouterr().out
    assert (ambiente["projeto"] / ".sentry" / "video" / "composition" / "index.html").is_file()


def prompt_do_promo(tmp_path, idioma):
    from sentrytest.application import prompts
    return prompts.montar(tmp_path, f"promo.{idioma}", {}, idioma)


# cenario: gancho do promo nomeia o problema que o produto resolve
def test_gancho_do_promo_nomeia_o_problema_que_o_produto_resolve(tmp_path):
    texto = prompt_do_promo(tmp_path, "pt")
    gancho = texto.split("1. Gancho:")[1].split("2. Uso:")[0]
    for trecho in ("o logo", "o nome do produto", "diz o que ele faz", "nomeia o problema que ele resolve"):
        assert trecho in gancho


# cenario: gancho do promo em ingles nomeia o problema que o produto resolve
def test_gancho_do_promo_em_ingles_nomeia_o_problema_que_o_produto_resolve(tmp_path):
    texto = prompt_do_promo(tmp_path, "en")
    gancho = texto.split("1. Hook:")[1].split("2. Use:")[0]
    for trecho in ("the logo", "the product name", "says what it does", "names the problem it solves"):
        assert trecho in gancho


# cenario: cenas uso e fluxo se adaptam ao tipo de produto em portugues
def test_cenas_uso_e_fluxo_se_adaptam_ao_tipo_de_produto_em_portugues(tmp_path):
    texto = prompt_do_promo(tmp_path, "pt")
    uso = texto.split("2. Uso:")[1].split("3. Fluxo:")[0]
    fluxo = texto.split("3. Fluxo:")[1].split("4. Resultado:")[0]
    assert "linha de comando" in uso and "o comando digitado e a saída real" in uso
    assert "tem interface" in uso and "tela principal real do app em uso" in uso
    assert "comandos com a saída" in fluxo and "telas e as ações da interface" in fluxo


# cenario: cenas uso e fluxo se adaptam ao tipo de produto em ingles
def test_cenas_uso_e_fluxo_se_adaptam_ao_tipo_de_produto_em_ingles(tmp_path):
    texto = prompt_do_promo(tmp_path, "en")
    uso = texto.split("2. Use:")[1].split("3. Flow:")[0]
    fluxo = texto.split("3. Flow:")[1].split("4. Result:")[0]
    assert "command line tool" in uso and "the typed command and the real output" in uso
    assert "has an interface" in uso and "real main screen of the app in use" in uso
    assert "commands with their output" in fluxo and "interface screens and actions" in fluxo


# cenario: template manda mostrar telas reais e proibe inventar tela
def test_template_manda_mostrar_telas_reais_e_proibe_inventar_tela(tmp_path):
    pt = prompt_do_promo(tmp_path, "pt")
    for trecho in ("capture o app em execução", "imagens já arquivadas do projeto",
                   "nunca desenhe uma tela que não existe", "mostre o terminal e diga isso na resposta"):
        assert trecho in pt
    en = prompt_do_promo(tmp_path, "en")
    for trecho in ("capture the running app", "images already archived in the project",
                   "never draw a screen that does not exist", "show the terminal and say so in your answer"):
        assert trecho in en


# cenario: template deixa a instalacao so para o fecho
def test_template_deixa_a_instalacao_so_para_o_fecho(tmp_path):
    assert "só aparecem no fecho" in prompt_do_promo(tmp_path, "pt")
    assert "appear only in the closing" in prompt_do_promo(tmp_path, "en")


# cenario: ajuste preserva as cinco cenas na ordem e o formato
@pytest.mark.parametrize("idioma", ["pt", "en"])
def test_ajuste_preserva_as_cinco_cenas_na_ordem_e_o_formato(tmp_path, idioma):
    texto = prompt_do_promo(tmp_path, idioma)
    posicoes = [texto.index(f"{n}. {nome}:") for n, nome in enumerate(CENAS[idioma], start=1)]
    assert posicoes == sorted(posicoes)
    assert "1920x1080" in texto and str(promo.DURACAO_MAXIMA_S) in texto


# cenario: erro de video do promo nomeia o promo
def test_erro_de_video_do_promo_nomeia_o_promo(ambiente, capsys):
    ambiente["medidas"]["valor"] = (1280, 720, 25.0)
    assert cli.main(["promo"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "o vídeo do promo está fora do padrão" in saida and "gerado pelo agente" not in saida
