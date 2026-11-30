"""Mudança em Python que não afeta o site não precisa dos testes de navegador."""
from pathlib import Path

from sentrytest.application.analyze import analyze

from test_mudanca_so_no_site import _caso, _escrever, _git, _projeto, _relatorio


def _montar(tmp_path: Path, monkeypatch, lista: str | None = '["telas/*"]') -> Path:
    root = _projeto(tmp_path, monkeypatch)
    _escrever(root, "loja.py", "def total():\n    return 1\n")
    _escrever(root, "tests/test_loja.py", "from loja import total\n\ndef test_total():\n    assert total() >= 1\n")
    _escrever(root, "telas/captura.py", "def foto():\n    return 1\n")
    _escrever(root, "tests/test_captura.py",
              "from telas.captura import foto\n\ndef test_foto():\n    assert foto() >= 1\n")
    _escrever(root, "conftest.py", "")
    if lista is not None:
        toml = (root / "sentry.toml").read_text(encoding="utf-8")
        (root / "sentry.toml").write_text(
            toml.replace('cwd = "frontend"\n', f'cwd = "frontend"\naffected_by = {lista}\n'), encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "loja")
    return root


def _mudar_python(root: Path, arquivo: str = "loja.py", funcao: str = "total"):
    _escrever(root, arquivo, f"def {funcao}():\n    return 2\n")


def _rodou_navegador(run) -> bool:
    return "e2e_execution" in run.configuration


# cenario: mudanca em python que nao afeta o site pula o navegador
def test_pula_o_navegador(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    _mudar_python(root)
    run = analyze(root, "all", True)
    assert not _rodou_navegador(run)
    assert run.configuration["browser_skipped"] is True
    assert run.configuration["test_execution"]["passed"] == 3
    assert run.verdict.status.value == "aprovado"


# cenario: casos de navegador que nao rodaram aparecem como nao executados
def test_casos_nao_executados(tmp_path: Path, monkeypatch, capsys):
    root = _montar(tmp_path, monkeypatch)
    _mudar_python(root)
    texto = _relatorio(root, capsys)
    assert "Testes de navegador não rodaram" in texto
    assert "`coberto` **a home abre**" not in texto
    assert "a home abre" in texto


# cenario: sem a lista declarada o navegador continua rodando
def test_sem_lista_roda(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch, lista=None)
    _mudar_python(root)
    assert _rodou_navegador(analyze(root, "all", True))


# cenario: mudanca num arquivo da lista roda o navegador
def test_arquivo_da_lista_roda(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    _mudar_python(root, "telas/captura.py", "foto")
    assert _rodou_navegador(analyze(root, "all", True))


# cenario: mudanca no site junto com python roda o navegador
def test_site_junto_roda(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    _mudar_python(root)
    _escrever(root, "frontend/src/Seta.tsx", "export const Seta = 3;\n")
    assert _rodou_navegador(analyze(root, "all", True))


# cenario: spec nova com caso de navegador roda o navegador
def test_spec_nova_de_navegador_roda(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    _mudar_python(root)
    _escrever(root, ".sentry/specs/nova/CASES.md", _caso("Nova", "a tela nova abre"))
    assert _rodou_navegador(analyze(root, "all", True))


# cenario: status e arvore sem mudanca rodam o navegador
def test_status_e_sem_mudanca_rodam(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    assert _rodou_navegador(analyze(root, "all", True))
    _mudar_python(root)
    assert _rodou_navegador(analyze(root, "all", True, whole_project=True))
