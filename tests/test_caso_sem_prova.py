"""Caso sem teste, ou com teste que não rodou ou foi pulado, não pode ser aprovado."""
from pathlib import Path

from sentrytest.application.analyze import analyze

from test_mudanca_so_no_site import _caso, _escrever, _git, _mudar_o_site, _projeto, _relatorio
from test_navegador_so_quando_precisa import _montar as _montar_navegador, _mudar_python
from test_site_roda_menos import _montar as _montar_site

PULADO = "import pytest\n\n# " + "cenario: o total soma\n@pytest.mark.skip(reason='x')\ndef test_total_soma():\n    assert False\n"
CASO_PYTHON = _caso("Total", "o total soma").replace("frontend", "backend").replace("e2e", "unitário")


def _preparar(tmp_path: Path, monkeypatch) -> Path:
    """Um projeto com o caso "a home abre" (com teste de navegador) e uma mudança em Python que a cobertura mede."""
    root = _projeto(tmp_path, monkeypatch)
    _escrever(root, "loja.py", "def total():\n    return 1\n")
    _escrever(root, "tests/test_loja.py", "from loja import total\n\ndef test_total():\n    assert total() >= 1\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "loja")
    _escrever(root, "loja.py", "def total():\n    return 2\n")
    return root


def _status(run, caso: str) -> str:
    return next(c.status.value for c in run.test_cases if c.name == caso)


def _regras(run) -> list[str]:
    return [f.rule for f in run.findings]


# cenario: caso sem teste reprova a analise
def test_caso_sem_teste_reprova(tmp_path: Path, monkeypatch):
    root = _preparar(tmp_path, monkeypatch)
    (root / "frontend/e2e/antigo.spec.ts").unlink()
    run = analyze(root, "all", True)
    assert run.verdict.status.value == "reprovado"
    assert "scenario-without-test" in _regras(run)


# cenario: teste de python pulado nao conta como coberto e reprova
def test_teste_de_python_pulado_reprova(tmp_path: Path, monkeypatch):
    root = _preparar(tmp_path, monkeypatch)
    _escrever(root, ".sentry/specs/total/CASES.md", CASO_PYTHON)
    _escrever(root, "tests/test_total.py", PULADO)
    run = analyze(root, "all", True)
    assert _status(run, "o total soma") == "não executado"
    assert "scenario-test-not-run" in _regras(run)
    assert run.verdict.status.value == "reprovado"


# cenario: teste de navegador pulado reprova
def test_teste_de_navegador_pulado_reprova(tmp_path: Path, monkeypatch):
    root = _preparar(tmp_path, monkeypatch)
    fake = root / "frontend/fake_e2e.py"
    fake.write_text(fake.read_text(encoding="utf-8").replace('<testcase name="teste antigo"/>',
                                                             '<testcase name="teste antigo"><skipped/></testcase>'), encoding="utf-8")
    run = analyze(root, "all", True)
    assert _status(run, "a home abre") == "não executado"
    assert run.verdict.status.value == "reprovado"


# cenario: teste pulado de proposito nao bloqueia
def test_pulado_de_proposito_nao_bloqueia(tmp_path: Path, monkeypatch):
    # o navegador não roda porque a mudança é só em Python que não o afeta
    root = _montar_navegador(tmp_path, monkeypatch)
    _mudar_python(root)
    run = analyze(root, "all", True)
    assert run.configuration["browser_skipped"] is True
    assert _status(run, "a home abre") == "não executado"
    assert "scenario-test-not-run" not in _regras(run)
    assert run.verdict.status.value == "aprovado"


def test_suite_parcial_nao_bloqueia(tmp_path: Path, monkeypatch):
    # mudança só no site: só os testes de Python que leem o site rodam
    root = _montar_site(tmp_path, monkeypatch)
    _escrever(root, ".sentry/specs/outro/CASES.md", _caso("Outro", "o outro roda").replace("frontend", "backend").replace("e2e", "unitário"))
    _escrever(root, "tests/test_outro.py", "from pathlib import Path\n\n# " + "cenario: o outro roda\ndef test_outro():\n    Path('rodou_o_outro.txt').write_text('sim')\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "outro")
    _mudar_o_site(root)
    run = analyze(root, "all", True)
    assert not (root / "rodou_o_outro.txt").exists()
    assert _status(run, "o outro roda") == "não executado"
    assert "scenario-test-not-run" not in _regras(run)
    assert run.verdict.status.value == "aprovado"


# cenario: sem executar os testes nada e barrado por teste que nao rodou
def test_modo_instantaneo(tmp_path: Path, monkeypatch):
    root = _preparar(tmp_path, monkeypatch)
    _escrever(root, ".sentry/specs/total/CASES.md", CASO_PYTHON)
    _escrever(root, "tests/test_total.py", PULADO)
    (root / "frontend/e2e/antigo.spec.ts").unlink()
    regras = _regras(analyze(root, "all", False))
    assert "scenario-without-test" in regras
    assert "scenario-test-not-run" not in regras


# cenario: o relatorio diz qual caso ficou sem prova
def test_relatorio_cita_os_casos(tmp_path: Path, monkeypatch, capsys):
    root = _preparar(tmp_path, monkeypatch)
    _escrever(root, ".sentry/specs/total/CASES.md", CASO_PYTHON)
    _escrever(root, "tests/test_total.py", PULADO)
    (root / "frontend/e2e/antigo.spec.ts").unlink()
    texto = _relatorio(root, capsys)
    achados = [linha for linha in texto.splitlines() if linha.startswith("- [")]
    assert any("a home abre" in linha and "sem teste" in linha for linha in achados)
    assert any("o total soma" in linha and "não rodou" in linha for linha in achados)


# cenario: o projeto pode afrouxar a regra pela politica de severidades
def test_politica_afrouxa(tmp_path: Path, monkeypatch):
    root = _preparar(tmp_path, monkeypatch)
    (root / "frontend/e2e/antigo.spec.ts").unlink()
    with (root / "sentry.toml").open("a", encoding="utf-8") as arquivo:
        arquivo.write('\n[policy.severities]\nscenario-without-test = "alta"\n')
    run = analyze(root, "all", True)
    assert run.verdict.status.value == "aprovado com ressalvas"


def test_relatorio_ilegivel_nao_derruba_a_leitura_dos_testes_pulados(tmp_path: Path):
    """Sem relatorio por teste nao se afirma que algum foi pulado: devolve vazio, sem excecao."""
    from sentrytest.adapters.local_tools import _skipped_names_from_junitxml
    quebrado = tmp_path / "junit.xml"
    quebrado.write_text("<testsuites><testcase", encoding="utf-8")
    assert _skipped_names_from_junitxml(quebrado) == ()
    assert _skipped_names_from_junitxml(tmp_path / "nao-existe.xml") == ()
    quebrado.write_text('<testsuites><testsuite><testcase classname="t.test_a" name="test_x[1]"><skipped/></testcase>'
                        '<testcase classname="t.test_a" name="test_y"><failure/><skipped/></testcase></testsuite></testsuites>',
                        encoding="utf-8")
    assert _skipped_names_from_junitxml(quebrado) == ("t.test_a::test_x",)
