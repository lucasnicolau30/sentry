"""Com a suíte em paralelo (`pytest -n`), a cobertura de todos os processos precisa chegar ao relatório."""
import json
from pathlib import Path

from sentrytest.adapters.local_tools import SuiteAdapter

CONFTEST = (Path(__file__).resolve().parent / "conftest.py").read_text(encoding="utf-8")


def _projeto(tmp_path: Path, paralelo: bool) -> Path:
    (tmp_path / "loja.py").write_text("def soma(a, b):\n    return a + b\n\n\ndef dobro(a):\n    return a * 2\n",
                                      encoding="utf-8")
    (tmp_path / "test_soma.py").write_text("from loja import soma\n\ndef test_soma():\n    assert soma(1, 2) == 3\n",
                                           encoding="utf-8")
    (tmp_path / "test_dobro.py").write_text("from loja import dobro\n\ndef test_dobro():\n    assert dobro(2) == 4\n",
                                            encoding="utf-8")
    (tmp_path / "conftest.py").write_text(CONFTEST, encoding="utf-8")
    if paralelo:
        (tmp_path / ".coveragerc").write_text("[run]\nparallel = true\npatch = subprocess\n", encoding="utf-8")
    return tmp_path


def _linhas_executadas(arquivo: Path) -> list[int]:
    arquivos = json.loads(arquivo.read_text(encoding="utf-8"))["files"]
    return next(v["executed_lines"] for k, v in arquivos.items() if k.endswith("loja.py"))


# cenario: a suite em paralelo leva a cobertura de todos os processos ao relatorio
def test_junta_os_dados_dos_processos(tmp_path: Path):
    root = _projeto(tmp_path, paralelo=True)
    execucao, _ = SuiteAdapter(root, "pytest -n 2 -p no:cacheprovider").run(root / "cov.json")
    assert execucao.passed == 2 and not execucao.infrastructure_error
    assert _linhas_executadas(root / "cov.json") == [1, 2, 5, 6]


# cenario: dados que sobraram de outra execucao paralela nao entram na medicao
def test_descarta_sobras(tmp_path: Path):
    root = _projeto(tmp_path, paralelo=True)
    sobra = root / ".coverage.maquina.1.sobra"
    sobra.write_bytes(b"nao e um banco de cobertura")
    SuiteAdapter(root, "pytest -n 2 -p no:cacheprovider").run(root / "cov.json")
    assert not sobra.exists()
    assert _linhas_executadas(root / "cov.json") == [1, 2, 5, 6]


# cenario: sem paralelo nada muda na medicao
def test_sem_paralelo_nada_muda(tmp_path: Path):
    root = _projeto(tmp_path, paralelo=False)
    outro = root / ".coverage.guardado"
    outro.write_bytes(b"x")
    SuiteAdapter(root, "pytest -p no:cacheprovider").run(root / "cov.json")
    assert outro.exists()
    assert _linhas_executadas(root / "cov.json") == [1, 2, 5, 6]
