"""O teste de um caso novo ou alterado precisa falhar com o código de antes da mudança."""
import os
import subprocess
from pathlib import Path

from sentrytest import cli
from sentrytest.adapters.case_specs import parse_cases, validate_document
from sentrytest.application.analyze import analyze

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

LOJA = "def total():\n    return 1\n"
LOJA_NOVA = LOJA + "\n\ndef dobro(a):\n    return a * 2\n"
TESTE_BASE = f"from loja import total\n\n{M}o total existe\ndef test_total():\n    assert total() == 1\n"
FALHA_ANTES = f"from loja import dobro\n\n{M}dobra o numero\ndef test_dobro():\n    assert dobro(2) == 4\n"
PASSA_ANTES = f"{M}dobra o numero\ndef test_dobro():\n    assert True\n"


def _caso(nome: str, camada: str = "backend", extra: str = "") -> str:
    tipo = "e2e" if camada == "frontend" else "unitário"
    return (f"## Caso: {nome}\n\n- **Requisito:** x\n- **Camada:** {camada}\n- **Tipo:** {tipo}\n- **Prioridade:** alta\n"
            f"- **Dado:** x\n- **Quando:** x\n- **Então:** x\n{extra}")


def _spec(titulo: str, *casos: str) -> str:
    return f"# {titulo}\n\n## Prompt\n\n{titulo}\n\n" + "\n".join(casos)


def _git(root: Path, *args: str):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _escrever(root: Path, caminho: str, texto: str):
    destino = root / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")


def _base(tmp_path: Path, monkeypatch) -> Path:
    """Um projeto commitado com um caso antigo e o teste dele."""
    monkeypatch.chdir(tmp_path)
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    cli.main(["init"])
    _escrever(tmp_path, "loja.py", LOJA)
    _escrever(tmp_path, "tests/test_loja.py", TESTE_BASE)
    _escrever(tmp_path, ".sentry/specs/base/CASES.md", _spec("Base", _caso("o total existe")))
    with (tmp_path / ".gitignore").open("a", encoding="utf-8") as arquivo:
        arquivo.write("\n__pycache__/\n.pytest_cache/\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    return tmp_path


def _novo_caso(root: Path, teste: str, extra: str = "", camada: str = "backend", arquivo: str = "tests/test_dobro.py"):
    _escrever(root, "loja.py", LOJA_NOVA)
    _escrever(root, arquivo, teste)
    _escrever(root, ".sentry/specs/novo/CASES.md", _spec("Novo", _caso("dobra o numero", camada, extra)))


def _regras(run) -> list[str]:
    return [f.rule for f in run.findings]


# cenario: teste que passava antes da mudanca reprova
def test_teste_que_passava_antes_reprova(tmp_path: Path, monkeypatch):
    root = _base(tmp_path, monkeypatch)
    _novo_caso(root, PASSA_ANTES)
    run = analyze(root, "all", True)
    assert "test-passed-before" in _regras(run)
    assert run.verdict.status.value == "reprovado"


# cenario: teste que falhava antes e passa depois prova a mudanca
def test_teste_que_falhava_antes_prova(tmp_path: Path, monkeypatch):
    root = _base(tmp_path, monkeypatch)
    _novo_caso(root, FALHA_ANTES)
    run = analyze(root, "all", True)
    assert "test-passed-before" not in _regras(run)
    assert run.configuration["red_proof"]["provados"] == ["dobra o numero"]
    assert run.verdict.status.value == "aprovado"


# cenario: caso com comportamento preservado nao e cobrado
def test_comportamento_preservado_nao_e_cobrado(tmp_path: Path, monkeypatch):
    root = _base(tmp_path, monkeypatch)
    _novo_caso(root, PASSA_ANTES, extra="- **Comportamento:** preservado\n")
    run = analyze(root, "all", True)
    assert "test-passed-before" not in _regras(run)
    assert run.verdict.status.value == "aprovado"


# cenario: teste que a mudanca nao tocou nao e conferido
def test_teste_nao_tocado_nao_e_conferido(tmp_path: Path, monkeypatch):
    root = _base(tmp_path, monkeypatch)
    _escrever(root, "loja.py", LOJA + "\n# ajuste\n")
    run = analyze(root, "all", True)
    assert "red_proof" not in run.configuration
    assert "test-passed-before" not in _regras(run)


# cenario: teste que nao e de pytest fica como nao verificado
def test_outro_runner_fica_como_nao_verificado(tmp_path: Path, monkeypatch):
    root = _base(tmp_path, monkeypatch)
    _novo_caso(root, f"// {M[2:]}dobra o numero\ntest('dobra', () => {{}});\n", arquivo="tests/tela.test.js")
    run = analyze(root, "all", True)
    assert run.configuration["red_proof"]["nao_verificados"] == ["dobra o numero"]
    assert "test-passed-before" not in _regras(run)


# cenario: o relatorio diz quantos casos provaram a mudanca
def test_relatorio_conta_os_casos(tmp_path: Path, monkeypatch, capsys):
    root = _base(tmp_path, monkeypatch)
    _novo_caso(root, FALHA_ANTES)
    capsys.readouterr()
    cli.main(["run", "--spec", "all", "--run-tests"])
    texto = max((root / ".sentry/reports").glob("*.md"), key=lambda p: p.stat().st_mtime).read_text(encoding="utf-8")
    linha = next(l for l in texto.splitlines() if l.startswith("- Prova de falha prévia"))
    assert "1 caso(s) conferido(s)" in linha and "1 provaram" in linha and "HEAD" in linha


# cenario: sem executar os testes ou no status nada e conferido
def test_instantaneo_e_status_nao_conferem(tmp_path: Path, monkeypatch):
    root = _base(tmp_path, monkeypatch)
    _novo_caso(root, PASSA_ANTES)
    assert "red_proof" not in analyze(root, "all", False).configuration
    assert "red_proof" not in analyze(root, whole_project=True).configuration


# cenario: o projeto pode baixar a severidade da falha previa
def test_politica_baixa_a_severidade(tmp_path: Path, monkeypatch):
    root = _base(tmp_path, monkeypatch)
    _novo_caso(root, PASSA_ANTES)
    with (root / "sentry.toml").open("a", encoding="utf-8") as arquivo:
        arquivo.write('\n[policy.severities]\ntest-passed-before = "alta"\n')
    assert analyze(root, "all", True).verdict.status.value == "aprovado com ressalvas"


# cenario: comportamento com valor invalido e recusado pelo check
def test_comportamento_invalido_e_recusado():
    erros = validate_document(parse_cases(_spec("X", _caso("a", extra="- **Comportamento:** quase\n"))))
    assert any("comportamento" in e.lower() and "quase" in e for e in erros)
    assert not validate_document(parse_cases(_spec("X", _caso("a", extra="- **Comportamento:** preservado\n"))))


# --- caminhos de erro: o que fica de fora, sem derrubar a analise ---------------------------------------------

def test_arquivo_de_teste_com_erro_de_sintaxe_nao_derruba():
    from sentrytest.application.falha_antes import _funcoes
    assert _funcoes("def test_x(:\n") == {}


def test_teste_ilegivel_ou_dentro_de_classe_nao_derruba(tmp_path: Path):
    from sentrytest.application.falha_antes import testes_tocados
    _escrever(tmp_path, "tests/test_a.py", "class T:\n    def test_m(self):\n        pass\n")
    marcados = {"caso a": [{"path": "tests/test_a.py", "function": "test_m", "line": 1}],
                "caso b": [{"path": "tests/nao_existe.py", "function": "test_b", "line": 1}]}
    por_caso, inverificaveis = testes_tocados(tmp_path, marcados, {"tests/test_a.py": (1, 2), "tests/nao_existe.py": (1,)}, set())
    assert por_caso == {"caso a": [{**marcados["caso a"][0], "classe": "T"}]} and inverificaveis == set()


def test_funcao_aninhada_continua_sem_como_rodar_so_ela(tmp_path: Path):
    from sentrytest.application.falha_antes import testes_tocados
    _escrever(tmp_path, "tests/test_a.py", "def test_fora():\n    def test_dentro():\n        pass\n")
    marcados = {"caso": [{"path": "tests/test_a.py", "function": "test_dentro", "line": 1}]}
    por_caso, inverificaveis = testes_tocados(tmp_path, marcados, {"tests/test_a.py": (1, 2, 3)}, set())
    assert por_caso == {} and inverificaveis == {"caso"}


def test_relatorio_da_base_ilegivel_deixa_os_testes_sem_veredito(tmp_path: Path):
    from sentrytest.application.falha_antes import _estados
    quebrado = tmp_path / "junit.xml"
    quebrado.write_text("<testsuites><testcase", encoding="utf-8")
    assert _estados(quebrado, [{"path": "tests/test_a.py", "function": "test_a"}]) == {("tests/test_a.py", "test_a"): None}


def test_pytest_da_base_que_estoura_o_tempo_deixa_os_testes_sem_veredito(tmp_path: Path, monkeypatch):
    from sentrytest.application import falha_antes
    def estoura(*args, **kwargs):
        raise subprocess.TimeoutExpired("pytest", 1)
    monkeypatch.setattr(falha_antes.subprocess, "run", estoura)
    teste = {"path": "tests/test_a.py", "function": "test_a"}
    resultado = falha_antes.conferir(tmp_path, lambda destino: "HEAD", {"caso": [teste]}, [])
    assert resultado == {"base": "HEAD", "estados": {("tests/test_a.py", "test_a"): None}}
    assert falha_antes.julgar({"caso": [teste]}, resultado["estados"], {"caso": "Caso"}) == ([], [], ["Caso"])


def test_base_que_nao_vira_arquivo_devolve_none(tmp_path: Path, monkeypatch):
    import tarfile
    from sentrytest.adapters.local_tools import LocalGitAdapter
    root = _base(tmp_path, monkeypatch)
    def quebra(*args, **kwargs):
        raise tarfile.ReadError("não é um tar")
    monkeypatch.setattr(tarfile, "open", quebra)
    assert LocalGitAdapter(root).extrair_base(None, tmp_path / "saida") is None
    assert LocalGitAdapter(root).extrair_base("referencia-que-nao-existe", tmp_path / "saida") is None
