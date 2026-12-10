"""A análise guarda o próprio resultado sem reconfigurar o projeto, e o `init` não apaga o que o usuário escreveu."""
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import fotos, training
from sentrytest.application.analyze import analyze
from sentrytest.init_project import initialize_project
from sentrytest.skills import AGENT_GUIDE

GUIA = "AGENT-SENTRY.md"
SKILL = ".claude/skills/sentry-cases/SKILL.md"
MINHA_REGRA = "\nMINHA REGRA: sempre responder em português\n"


def git(raiz: Path, *argumentos: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *argumentos], cwd=raiz, capture_output=True, text=True, encoding="utf-8")


def ignorado(raiz: Path, caminho: str) -> bool:
    return git(raiz, "check-ignore", "-q", caminho).returncode == 0


@pytest.fixture
def repo(tmp_path: Path, monkeypatch) -> Path:
    if not shutil.which("git"):
        pytest.skip("o git não está instalado")
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "t@example.com")
    git(tmp_path, "config", "user.name", "T")
    (tmp_path / "app.py").write_text("def soma(a, b):\n    return a + b\n", encoding="utf-8")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "inicio")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def criar_spec(raiz: Path) -> None:
    """Uma matriz válida: sem spec, o `review` e o `status` param no erro antes de analisar."""
    pasta = raiz / ".sentry" / "specs" / "soma"
    pasta.mkdir(parents=True, exist_ok=True)
    linhas = ["# Soma", "", "## Prompt", "", "somar", "", "## Caso: soma dois numeros", "", "- **Requisito:** somar",
              "- **Camada:** backend", "- **Tipo:** unitário", "- **Prioridade:** alta", "- **Dado:** dois números",
              "- **Quando:** a soma roda", "- **Então:** devolve o total", ""]
    (pasta / "CASES.md").write_text(chr(10).join(linhas), encoding="utf-8")


def editar(raiz: Path) -> dict[str, str]:
    editados = {}
    for caminho in (GUIA, SKILL):
        arquivo = raiz / caminho
        arquivo.write_text(arquivo.read_text(encoding="utf-8") + MINHA_REGRA, encoding="utf-8")
        editados[caminho] = arquivo.read_text(encoding="utf-8")
    return editados


# cenario: analise nao altera o guia nem a skill editados
@pytest.mark.parametrize("comando", ["run", "review", "status"])
def test_analise_nao_altera_o_guia_nem_a_skill_editados(repo, comando, capsys):
    initialize_project(repo)
    criar_spec(repo)
    editados = editar(repo)
    capsys.readouterr()
    cli.main([comando, "--task", "t"] if comando == "review" else [comando])
    assert "Veredito" in capsys.readouterr().out or comando == "run"  # a análise foi até o fim
    for caminho, texto in editados.items():
        assert (repo / caminho).read_text(encoding="utf-8") == texto


# cenario: analise em projeto sem init nao cria arquivos de configuracao
def test_analise_em_projeto_sem_init_nao_cria_arquivos_de_configuracao(repo):
    analyze(repo, run_tests=False)
    for caminho in (GUIA, SKILL, "sentry.toml", ".sentry/brand.md", ".gitignore"):
        assert not (repo / caminho).exists(), caminho


# cenario: estado local de projeto sem init fica fora do git
def test_estado_local_de_projeto_sem_init_fica_fora_do_git(repo):
    analyze(repo, run_tests=False)
    for caminho in (".sentry/sentry.db", ".sentry/runs/x.json", ".sentry/reports/abc.json", ".sentry/reports/latest.md"):
        assert ignorado(repo, caminho), caminho
    # o relatório de uma task sobe no push, então a proteção do estado local o deixa de fora da regra
    assert not ignorado(repo, ".sentry/reports/latest-redesign-tela.md")
    assert git(repo, "status", "--porcelain", "--untracked-files=all").stdout.strip() == ""


# cenario: init preserva o arquivo editado e avisa
def test_init_preserva_o_arquivo_editado_e_avisa(repo, capsys):
    initialize_project(repo)
    editados = editar(repo)
    capsys.readouterr()
    assert cli.main(["init"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    for caminho, texto in editados.items():
        assert (repo / caminho).read_text(encoding="utf-8") == texto
    aviso = next(linha for linha in saida.splitlines() if "Mantive sua versão de" in linha)
    assert GUIA in aviso and SKILL in aviso


# cenario: init atualiza o arquivo que o sentry gravou e ninguem mexeu
def test_init_atualiza_o_arquivo_que_o_sentry_gravou_e_ninguem_mexeu(repo):
    initialize_project(repo)
    antigo = "# guia de uma versão anterior\n"
    (repo / GUIA).write_text(antigo, encoding="utf-8")
    registro = repo / ".sentry" / "generated.json"
    dados = json.loads(registro.read_text(encoding="utf-8"))
    dados[GUIA] = hashlib.sha256(antigo.encode("utf-8")).hexdigest()
    registro.write_text(json.dumps(dados), encoding="utf-8")
    initialize_project(repo)
    assert (repo / GUIA).read_text(encoding="utf-8") == AGENT_GUIDE


# cenario: init preserva arquivo diferente sem registro
def test_init_preserva_arquivo_diferente_sem_registro(repo):
    (repo / GUIA).write_text("# meu guia\n", encoding="utf-8")
    mantidos = []
    initialize_project(repo, preserved=mantidos)
    assert (repo / GUIA).read_text(encoding="utf-8") == "# meu guia\n" and mantidos == [GUIA]
    (repo / GUIA).unlink()
    initialize_project(repo)
    assert (repo / GUIA).read_text(encoding="utf-8") == AGENT_GUIDE


# cenario: analise avisa que o guia esta diferente sem alterar
def test_analise_avisa_que_o_guia_esta_diferente_sem_alterar(repo, capsys):
    initialize_project(repo)
    criar_spec(repo)
    editados = editar(repo)
    capsys.readouterr()
    cli.main(["status", "--json"])
    saida = capsys.readouterr()
    json.loads(saida.out)  # o JSON continua limpo
    assert GUIA in saida.err and "sentry init" in saida.err
    assert (repo / GUIA).read_text(encoding="utf-8") == editados[GUIA]


# cenario: fotos do manual ficam fora do git mesmo sem init
@pytest.mark.parametrize("negacao", [False, True])
def test_fotos_do_manual_ficam_fora_do_git_mesmo_sem_init(repo, monkeypatch, negacao):
    if negacao:
        (repo / ".gitignore").write_text("!.sentry/manual/fotos/\n", encoding="utf-8")
    pasta = repo / ".sentry" / "training"
    pasta.mkdir(parents=True)
    (pasta / "uso.json").write_text(json.dumps({"base": "http://localhost:9", "titulo": "Uso", "passos": [
        {"titulo": "Abrir", "fala": "Abra.", "acao": {"ir": "/"}}]}), encoding="utf-8")

    class Pagina:
        def goto(self, *a, **k): pass
        def wait_for_timeout(self, *_): pass
        def screenshot(self, path): Path(path).write_bytes(b"png")

    class Contexto:
        def new_page(self): return Pagina()

    class Navegador:
        def new_context(self, **k): return Contexto()
        def close(self): pass

    class Playwright:
        class chromium:
            @staticmethod
            def launch(): return Navegador()

    class Gerenciador:
        def __enter__(self): return Playwright()
        def __exit__(self, *a): return False

    monkeypatch.setattr(training, "sync_playwright", lambda: Gerenciador())
    monkeypatch.setattr(training, "_executar_passo", lambda *a, **k: None)
    fotos.fotografar(repo, "uso", app_ok=lambda base: None)
    assert ignorado(repo, ".sentry/manual/fotos/uso/passo-1.png") is not negacao


# cenario: pasta de skill invalida nao derruba a analise
def test_pasta_de_skill_invalida_nao_derruba_a_analise(repo, capsys):
    initialize_project(repo)
    criar_spec(repo)
    editar(repo)
    config = repo / "sentry.toml"
    config.write_text(config.read_text(encoding="utf-8") + chr(10) + '[init]' + chr(10) + 'skills_dirs = ["../fora"]' + chr(10), encoding="utf-8")
    capsys.readouterr()
    cli.main(["status"])
    saida = capsys.readouterr()
    assert "Veredito" in saida.out and "arquivos do agente diferentes" not in saida.err


# cenario: o aviso do init manda guardar o texto antes de apagar
def test_o_aviso_do_init_manda_guardar_o_texto_antes_de_apagar(repo, capsys):
    # o checklist não pode dizer que gravou o que foi mantido
    initialize_project(repo)
    arquivo = repo / GUIA
    arquivo.write_text(arquivo.read_text(encoding="utf-8") + MINHA_REGRA, encoding="utf-8")
    capsys.readouterr()
    cli.main(["init"])
    linhas = capsys.readouterr().out.splitlines()
    assert not any("Gravando AGENT-SENTRY.md" in linha for linha in linhas)
    i = next(n for n, linha in enumerate(linhas) if "Mantive sua versão de: AGENT-SENTRY.md" in linha)
    assert linhas[i + 1].strip() == "O arquivo está diferente da versão nova e pode ter edições suas."
    assert linhas[i + 2].strip() == "Para atualizar: guarde o que quiser manter, apague o arquivo e rode `sentry init`."


# cenario: o registro explica para que serve
def test_o_registro_explica_para_que_serve(repo):
    initialize_project(repo)
    dados = json.loads((repo / ".sentry" / "generated.json").read_text(encoding="utf-8"))
    assert list(dados)[0] == "_sobre"
    for trecho in ("Sentry", "não precisa editar", "versionar"):
        assert trecho in dados["_sobre"]
    assert GUIA in dados and SKILL in dados


# cenario: a documentacao do site conta a regra do init
def test_a_documentacao_do_site_conta_a_regra_do_init():
    pagina = (Path(__file__).resolve().parent.parent / "frontend" / "src" / "components" / "DocsPage.tsx")
    texto = " ".join(re.sub(r'<[^>]+>|\{" "\}', " ", pagina.read_text(encoding="utf-8")).split())
    for trecho in ("mantém a skill e o guia que você editou", "guarde o que quiser manter", "As análises não rodam o",
                   "keeps the skill and the guide you edited", "save what you want to keep", "Analyses don't run"):
        assert trecho in texto, trecho

