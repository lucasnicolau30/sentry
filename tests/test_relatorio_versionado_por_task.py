"""O relatório de cada task sobe no push: `sentry review --task` o grava em latest-<task>.md e o init o deixa no Git."""
import subprocess
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application.reporting import task_slug
from sentrytest.init_project import initialize_project

_CASO = ("# {nome}\n\n## Prompt\n\n{nome}\n\n## Caso: {caso}\n\n- **Requisito:** x\n- **Camada:** backend\n"
         "- **Tipo:** unitário\n- **Prioridade:** alta\n- **Dado:** x\n- **Quando:** x\n- **Então:** x\n")


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def _projeto(tmp_path: Path, monkeypatch, *specs: str, branch: str = "feature/login") -> Path:
    monkeypatch.chdir(tmp_path)
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "symbolic-ref", "HEAD", f"refs/heads/{branch}")
    cli.main(["init"])
    for nome in specs:
        pasta = tmp_path / ".sentry" / "specs" / nome
        pasta.mkdir(parents=True)
        (pasta / "CASES.md").write_text(_CASO.format(nome=nome, caso=f"caso do {nome}"), encoding="utf-8")
    return tmp_path


def _relatorios(repo: Path) -> list[str]:
    return sorted(p.name for p in (repo / ".sentry" / "reports").glob("latest-*.md"))


# cenario: o review sem --task não roda e sugere o nome da branch
def test_o_review_sem_task_nao_roda_e_sugere_o_nome_da_branch(tmp_path, monkeypatch, capsys):
    repo = _projeto(tmp_path, monkeypatch, "demo")
    capsys.readouterr()
    assert cli.main(["review", "--spec", "demo", "--no-tests"]) != 0
    saida = capsys.readouterr()
    texto = saida.out + saida.err
    assert "--task é obrigatória" in texto and "--task feature-login" in texto
    assert _relatorios(repo) == []


# cenario: o review grava o relatório com o nome da task
def test_o_review_grava_o_relatorio_com_o_nome_da_task(tmp_path, monkeypatch, capsys):
    repo = _projeto(tmp_path, monkeypatch, "demo")
    capsys.readouterr()
    cli.main(["review", "--spec", "demo", "--task", "redesign-tela", "--no-tests"])
    saida = capsys.readouterr().out
    arquivo = repo / ".sentry" / "reports" / "latest-redesign-tela.md"
    assert arquivo.is_file() and "# Sentry Report" in arquivo.read_text(encoding="utf-8")
    assert "Relatório completo: .sentry/reports/latest-redesign-tela.md" in saida


# cenario: o relatório de outra task continua na pasta
def test_o_relatorio_de_outra_task_continua_na_pasta(tmp_path, monkeypatch):
    repo = _projeto(tmp_path, monkeypatch, "demo")
    cli.main(["review", "--spec", "demo", "--task", "redesign-tela", "--no-tests"])
    primeiro = (repo / ".sentry" / "reports" / "latest-redesign-tela.md").read_bytes()
    cli.main(["review", "--spec", "demo", "--task", "login-com-senha", "--no-tests"])
    assert _relatorios(repo) == ["latest-login-com-senha.md", "latest-redesign-tela.md"]
    assert (repo / ".sentry" / "reports" / "latest-redesign-tela.md").read_bytes() == primeiro


# cenario: rodar a mesma task de novo sobrescreve o relatório dela
def test_rodar_a_mesma_task_de_novo_sobrescreve_o_relatorio_dela(tmp_path, monkeypatch):
    repo = _projeto(tmp_path, monkeypatch, "demo")
    arquivo = repo / ".sentry" / "reports" / "latest-redesign-tela.md"
    cli.main(["review", "--spec", "demo", "--task", "redesign-tela", "--no-tests"])
    antes = arquivo.read_text(encoding="utf-8")
    cli.main(["review", "--spec", "demo", "--task", "redesign-tela", "--no-tests"])
    assert _relatorios(repo) == ["latest-redesign-tela.md"]
    assert arquivo.read_text(encoding="utf-8") != antes


# cenario: o nome da task vira nome de arquivo seguro
@pytest.mark.parametrize("digitado, esperado", [
    ("feature/login", "feature-login"),
    ("refs/heads/fix/cadastro", "fix-cadastro"),
    ("1000-redesign-tela", "1000-redesign-tela"),
    ("../fora", "fora"),
    ("a b/c", "a-b-c"),
    ("20261207-150000", "20261207-150000"),
    ("latest", "latest"),
])
def test_o_nome_da_task_vira_nome_de_arquivo_seguro(digitado, esperado):
    assert task_slug(digitado) == esperado


def test_nome_de_task_vazio_e_recusado():
    for vazio in ("", "   ", "...", "/"):
        with pytest.raises(ValueError, match="--task precisa de um nome"):
            task_slug(vazio)


# cenario: os outros comandos gravam o relatório local latest.md
def test_os_outros_comandos_gravam_o_relatorio_local_latest_md(tmp_path, monkeypatch):
    repo = _projeto(tmp_path, monkeypatch, "demo")
    cli.main(["review", "--spec", "demo", "--task", "redesign-tela", "--no-tests"])
    cli.main(["run", "--spec", "demo"])
    cli.main(["run", "--spec", "demo"])
    pasta = repo / ".sentry" / "reports"
    assert "latest-redesign-tela.md" in _relatorios(repo)
    assert (pasta / "latest.md").exists()
    assert not [n for n in _relatorios(repo) if n != "latest-redesign-tela.md"]


# cenario: o --spec aceita uma lista de specs
def test_o_spec_aceita_uma_lista_de_specs(tmp_path, monkeypatch, capsys):
    repo = _projeto(tmp_path, monkeypatch, "cadastro", "login")
    cli.main(["review", "--spec", "cadastro,login", "--task", "redesign-tela", "--no-tests"])
    texto = (repo / ".sentry" / "reports" / "latest-redesign-tela.md").read_text(encoding="utf-8")
    assert "caso do cadastro" in texto and "caso do login" in texto
    capsys.readouterr()
    assert cli.main(["review", "--spec", "cadastro,nao-existe", "--task", "t", "--no-tests"]) != 0
    assert "nao-existe" in capsys.readouterr().out
    assert cli.main(["review", "--spec", "cadastro,all", "--task", "t", "--no-tests"]) != 0
    assert "--spec all já confere todas" in capsys.readouterr().out


# cenario: o --spec repetido continua recusado
def test_o_spec_repetido_continua_recusado(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as saida:
        cli.main(["review", "--spec", "a", "--spec", "b", "--task", "t"])
    assert saida.value.code != 0
    texto = capsys.readouterr()
    assert "--spec NOME,NOME" in texto.out + texto.err


# cenario: o init versiona o relatório da task e ignora o resto
def test_o_init_versiona_o_relatorio_da_task_e_ignora_o_resto(tmp_path):
    _git(tmp_path, "init", "-q")
    initialize_project(tmp_path)
    assert _git(tmp_path, "check-ignore", "-q", ".sentry/reports/latest-redesign-tela.md").returncode == 1
    assert _git(tmp_path, "check-ignore", "-q", ".sentry/reports/latest-1000-redesign-tela.md").returncode == 1
    assert _git(tmp_path, "check-ignore", "-q", ".sentry/reports/latest.md").returncode == 0
    assert _git(tmp_path, "check-ignore", "-q", ".sentry/reports/abc.json").returncode == 0


# cenario: o init atualiza o .gitignore de um projeto que já tinha o init
def test_o_init_atualiza_o_gitignore_de_um_projeto_que_ja_tinha_o_init(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / ".gitignore").write_text(
        "# Estado local do Sentry\n.sentry/sentry.db\n.sentry/reports/*\n.sentry/runs/\n.sentry/test-plans/\n",
        encoding="utf-8")
    initialize_project(tmp_path)
    depois = (tmp_path / ".gitignore").read_text(encoding="utf-8")
    linhas = depois.splitlines()
    assert linhas.count("!.sentry/reports/latest-*.md") == 1
    assert linhas.index("!.sentry/reports/latest-*.md") > linhas.index(".sentry/reports/*")
    assert _git(tmp_path, "check-ignore", "-q", ".sentry/reports/latest-redesign-tela.md").returncode == 1
    assert _git(tmp_path, "check-ignore", "-q", ".sentry/reports/latest.md").returncode == 0
    initialize_project(tmp_path)
    assert (tmp_path / ".gitignore").read_text(encoding="utf-8") == depois


def test_branch_sem_nome_aproveitavel_nao_gera_sugestao(tmp_path, monkeypatch):
    _projeto(tmp_path, monkeypatch, "demo")
    monkeypatch.setattr("sentrytest.adapters.local_tools.LocalGitAdapter.branch_name", lambda self: "...")
    with pytest.raises(ValueError) as erro:
        cli._nome_da_task(tmp_path, None)
    assert "--task é obrigatória" in str(erro.value) and "Sugestão" not in str(erro.value)


# cenario: o relatório local não é confundido com o de uma task
def test_o_relatorio_local_nao_e_confundido_com_o_de_uma_task(tmp_path):
    from sentrytest.application.reporting import latest_reports, write_reports
    carga = {"data": {"id": "r1", "project": "demo", "timestamp": None,
                      "verdict": {"status": "aprovado"}, "findings": []}}
    pasta = tmp_path / ".sentry" / "reports"
    assert latest_reports(pasta) == []
    write_reports(tmp_path, carga, task="redesign-tela")
    assert latest_reports(pasta) == []
    write_reports(tmp_path, carga)
    assert [p.name for p in latest_reports(pasta)] == ["latest.md"]
    write_reports(tmp_path, carga)
    assert (pasta / "latest-redesign-tela.md").exists()
    assert sorted(p.name for p in pasta.glob("latest*.md")) == ["latest-redesign-tela.md", "latest.md"]
