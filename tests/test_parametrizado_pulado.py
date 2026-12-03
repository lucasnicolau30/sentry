"""Um teste parametrizado só conta como pulado quando todas as rodadas foram puladas."""
import subprocess
from pathlib import Path

from sentrytest import cli
from sentrytest.adapters.local_tools import _skipped_names_from_junitxml
from sentrytest.application.analyze import analyze

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

LOJA = "def total():\n    return 1\n"


def _teste(rodadas: str) -> str:
    return (f"import pytest\nfrom loja import total\n\n{M}o total existe\n"
            f"@pytest.mark.parametrize('x', [{rodadas}])\ndef test_total(x):\n    assert total() == 1\n")


UMA_PULADA = _teste("1, 2, pytest.param(3, marks=pytest.mark.skip(reason='so no linux'))")
TODAS_PULADAS = _teste("pytest.param(1, marks=pytest.mark.skip(reason='a')), pytest.param(2, marks=pytest.mark.skip(reason='b'))")


def _git(root: Path, *args: str):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _projeto(tmp_path: Path, monkeypatch, teste: str) -> Path:
    monkeypatch.chdir(tmp_path)
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    cli.main(["init"])
    (tmp_path / "loja.py").write_text(LOJA, encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_loja.py").write_text(teste, encoding="utf-8")
    spec = tmp_path / ".sentry/specs/base"
    spec.mkdir(parents=True)
    (spec / "CASES.md").write_text(
        "# Base\n\n## Prompt\n\nBase\n\n## Caso: o total existe\n\n- **Requisito:** x\n- **Camada:** backend\n- **Tipo:** unitário\n"
        "- **Prioridade:** alta\n- **Dado:** x\n- **Quando:** x\n- **Então:** x\n", encoding="utf-8")
    with (tmp_path / ".gitignore").open("a", encoding="utf-8") as arquivo:
        arquivo.write("\n__pycache__/\n.pytest_cache/\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    (tmp_path / "loja.py").write_text(LOJA + "\n# ajuste\n", encoding="utf-8")
    return tmp_path


def _junit(tmp_path: Path, casos: str) -> Path:
    arquivo = tmp_path / "junit.xml"
    arquivo.write_text(f"<testsuites><testsuite>{casos}</testsuite></testsuites>", encoding="utf-8")
    return arquivo


# cenario: parametrizado com uma rodada pulada e as outras passando conta como rodado
def test_uma_rodada_pulada_e_as_outras_passando_conta_como_rodado(tmp_path: Path, monkeypatch):
    raiz = _projeto(tmp_path, monkeypatch, UMA_PULADA)
    run = analyze(raiz, "all", True)
    regras = [f.rule for f in run.findings]
    assert "scenario-test-not-run" not in regras
    assert run.verdict.status.value == "aprovado"


# cenario: parametrizado com todas as rodadas puladas conta como pulado
def test_todas_as_rodadas_puladas_conta_como_pulado(tmp_path: Path, monkeypatch):
    raiz = _projeto(tmp_path, monkeypatch, TODAS_PULADAS)
    run = analyze(raiz, "all", True)
    assert "scenario-test-not-run" in [f.rule for f in run.findings]


# cenario: parametrizado com uma rodada pulada e outra falhando nao conta como pulado
def test_rodada_pulada_com_outra_falhando_nao_conta_como_pulada(tmp_path: Path):
    relatorio = _junit(tmp_path,
                       '<testcase classname="tests.test_a" name="test_x[1]"><skipped/></testcase>'
                       '<testcase classname="tests.test_a" name="test_x[2]"><failure message="x"/></testcase>')
    assert _skipped_names_from_junitxml(relatorio) == ()


def test_so_as_rodadas_puladas_contam(tmp_path: Path):
    relatorio = _junit(tmp_path,
                       '<testcase classname="tests.test_a" name="test_x[1]"><skipped/></testcase>'
                       '<testcase classname="tests.test_a" name="test_x[2]"><skipped/></testcase>'
                       '<testcase classname="tests.test_a" name="test_y[1]"><skipped/></testcase>'
                       '<testcase classname="tests.test_a" name="test_y[2]"/>')
    assert _skipped_names_from_junitxml(relatorio) == ("tests.test_a::test_x",)
