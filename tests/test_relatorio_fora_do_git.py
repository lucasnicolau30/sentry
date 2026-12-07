"""O relatório é evidência local: o init o ignora e o hook de commit não o adiciona."""
import subprocess
from pathlib import Path

from sentrytest.cli import main
from sentrytest.init_project import initialize_project


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def _ignorado(repo: Path, caminho: str) -> bool:
    return _git(repo, "check-ignore", "-q", caminho).returncode == 0


# cenario: o hook não adiciona nada ao commit
def test_o_hook_nao_adiciona_nada_ao_commit(tmp_path, monkeypatch):
    _git(tmp_path, "init", "-q")
    monkeypatch.chdir(tmp_path)
    assert main(["hook", "install"]) == 0
    texto = (tmp_path / ".git" / "hooks" / "pre-commit").read_text(encoding="utf-8")
    assert "git add" not in texto
    assert ".sentry/reports" not in texto


# cenario: o init ignora o relatório atual
def test_o_init_ignora_o_relatorio_atual(tmp_path):
    _git(tmp_path, "init", "-q")
    initialize_project(tmp_path)
    assert _ignorado(tmp_path, ".sentry/reports/latest-20261207-150000.md")
    assert _ignorado(tmp_path, ".sentry/reports/abc.json")
    linhas = (tmp_path / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "!.sentry/reports/latest-*.md" not in linhas


# cenario: quem versiona o relatório de propósito continua versionando
def test_quem_versiona_o_relatorio_de_proposito_continua_versionando(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / ".gitignore").write_text(".sentry/reports/*\n!.sentry/reports/latest-*.md\n", encoding="utf-8")
    initialize_project(tmp_path)
    linhas = (tmp_path / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "!.sentry/reports/latest-*.md" in linhas
    assert linhas.count(".sentry/reports/*") == 1
    assert not _ignorado(tmp_path, ".sentry/reports/latest-20261207-150000.md")
    assert _ignorado(tmp_path, ".sentry/reports/abc.json")
    antes = (tmp_path / ".gitignore").read_text(encoding="utf-8")
    initialize_project(tmp_path)
    assert (tmp_path / ".gitignore").read_text(encoding="utf-8") == antes
