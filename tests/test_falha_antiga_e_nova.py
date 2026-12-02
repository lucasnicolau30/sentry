"""Quando um teste falha, o Sentry diz se já falhava antes da mudança ou se a mudança o quebrou."""
import subprocess
from pathlib import Path

from sentrytest import cli
from sentrytest.application.analyze import analyze
from sentrytest.application.falha_antes import classificar_falhas, ids_de_falhas

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

LOJA = "def total():\n    return 1\n"
TESTE_BASE = (f"from loja import total\n\n{M}o total existe\ndef test_total():\n    assert total() == 1\n\n\n"
              "def test_velho():\n    assert False\n\n\n"
              "import pytest\n\n\n@pytest.mark.parametrize('x', [1])\ndef test_param(x):\n    assert total() == x\n")


def _spec() -> str:
    return ("# Base\n\n## Prompt\n\nBase\n\n## Caso: o total existe\n\n- **Requisito:** x\n- **Camada:** backend\n"
            "- **Tipo:** unitário\n- **Prioridade:** alta\n- **Dado:** x\n- **Quando:** x\n- **Então:** x\n")


def _git(root: Path, *args: str):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _escrever(root: Path, caminho: str, texto: str):
    destino = root / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")


def _projeto(tmp_path: Path, monkeypatch) -> Path:
    """Base commitada: test_total passa, test_velho já falha. A mudança quebra o total e adiciona um teste que falha."""
    monkeypatch.chdir(tmp_path)
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    cli.main(["init"])
    _escrever(tmp_path, "loja.py", LOJA)
    _escrever(tmp_path, "tests/test_loja.py", TESTE_BASE)
    _escrever(tmp_path, ".sentry/specs/base/CASES.md", _spec())
    with (tmp_path / ".gitignore").open("a", encoding="utf-8") as arquivo:
        arquivo.write("\n__pycache__/\n.pytest_cache/\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    _escrever(tmp_path, "loja.py", "def total():\n    return 2\n")
    _escrever(tmp_path, "tests/test_novo.py", "def test_novo():\n    assert False\n")
    return tmp_path


def _origem(tmp_path: Path, monkeypatch) -> dict:
    return analyze(_projeto(tmp_path, monkeypatch), "all", True).configuration["failing_origin"]


# cenario: teste que ja falhava antes e marcado como antigo
def test_teste_que_ja_falhava_antes_e_antigo(tmp_path: Path, monkeypatch):
    origem = _origem(tmp_path, monkeypatch)
    assert origem["ja_falhavam"] == ["tests/test_loja.py::test_velho"]


# cenario: teste que passava antes e falha agora e marcado como quebrado
def test_teste_que_passava_antes_e_quebrado(tmp_path: Path, monkeypatch):
    origem = _origem(tmp_path, monkeypatch)
    assert "tests/test_loja.py::test_total" in origem["quebrados"]


# cenario: teste novo que falha e marcado como quebrado
def test_teste_novo_que_falha_e_quebrado(tmp_path: Path, monkeypatch):
    origem = _origem(tmp_path, monkeypatch)
    assert "tests/test_novo.py::test_novo" in origem["quebrados"]


# cenario: teste que nao da para conferir fica como nao verificado
def test_parametrizado_fica_como_nao_verificado(tmp_path: Path, monkeypatch):
    origem = _origem(tmp_path, monkeypatch)
    assert origem["nao_verificados"] == ["tests/test_loja.py::test_param[1]"]
    assert ids_de_falhas("FAILED tests/test_a.py::Classe::test_m - x") == ["tests/test_a.py::Classe::test_m"]
    assert classificar_falhas(["tests/test_a.py::Classe::test_m"], {}) == ([], [], ["tests/test_a.py::Classe::test_m"])


# cenario: falha continua reprovando mesmo quando ja era antiga
def test_falha_antiga_continua_reprovando(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _escrever(root, "loja.py", LOJA + "\n# ajuste\n")  # nada quebrado por esta mudança: só o teste velho falha
    (root / "tests/test_novo.py").unlink()
    run = analyze(root, "all", True)
    assert run.configuration["failing_origin"]["quebrados"] == []
    assert run.verdict.status.value == "reprovado"
    achado = next(f for f in run.findings if f.rule == "test-failing")
    assert "já falhava antes" in achado.message


# cenario: relatorio conta as falhas por origem
def test_relatorio_conta_as_falhas(tmp_path: Path, monkeypatch, capsys):
    _projeto(tmp_path, monkeypatch)
    capsys.readouterr()
    cli.main(["run", "--spec", "all", "--run-tests"])
    texto = max((tmp_path / ".sentry/reports").glob("*.md"), key=lambda p: p.stat().st_mtime).read_text(encoding="utf-8")
    linha = next(l for l in texto.splitlines() if l.startswith("- Origem das falhas"))
    assert "1 já falhavam antes" in linha and "2 quebradas por esta mudança" in linha and "1 não verificadas" in linha


def test_sem_falha_nada_e_conferido(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _escrever(root, "tests/test_loja.py", "from loja import total\n\n\ndef test_total():\n    assert total() == 2\n")
    (root / "tests/test_novo.py").unlink()
    assert "failing_origin" not in analyze(root, "all", True).configuration


# --- caminhos de erro: o que não dá para conferir fica sem veredito, sem derrubar a análise -------------------------

def test_arquivo_da_base_ilegivel_conta_como_teste_novo(tmp_path: Path):
    from sentrytest.application.falha_antes import conferir_falhas

    def base_com_arquivo_ilegivel(destino: Path) -> str:
        _escrever(destino, "tests/test_a.py", "x")
        (destino / "tests/test_a.py").write_bytes(b"\xff\xfe\x00")
        return "HEAD"

    resultado = conferir_falhas(tmp_path, base_com_arquivo_ilegivel, ["tests/test_a.py::test_a"])
    assert resultado == {"base": "HEAD", "estados": {"tests/test_a.py::test_a": "novo"}}


def test_pytest_da_base_que_estoura_o_tempo_deixa_a_falha_sem_veredito(tmp_path: Path, monkeypatch):
    from sentrytest.application import falha_antes

    def estoura(*args, **kwargs):
        raise subprocess.TimeoutExpired("pytest", 1)

    monkeypatch.setattr(falha_antes.subprocess, "run", estoura)

    def base(destino: Path) -> str:
        _escrever(destino, "tests/test_a.py", "def test_a():\n    pass\n")
        return "HEAD"

    resultado = falha_antes.conferir_falhas(tmp_path, base, ["tests/test_a.py::test_a"])
    assert resultado["estados"] == {"tests/test_a.py::test_a": None}
    assert falha_antes.classificar_falhas(["tests/test_a.py::test_a"], resultado["estados"]) == ([], [], ["tests/test_a.py::test_a"])


def test_base_que_nao_extrai_devolve_none(tmp_path: Path):
    from sentrytest.application.falha_antes import conferir_falhas
    assert conferir_falhas(tmp_path, lambda destino: None, ["tests/test_a.py::test_a"]) is None
