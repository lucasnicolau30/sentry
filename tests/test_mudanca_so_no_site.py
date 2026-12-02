"""Mudança só no site não tem cobertura de linha: quem a julga são os testes de navegador dos casos dela."""
import subprocess
from pathlib import Path

from sentrytest import cli
from sentrytest.application.analyze import analyze

M = "// " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

# A bateria de navegador de mentira: grava o relatório com o resultado escrito em `resultado.txt`.
E2E = '''import pathlib, sys
resultado = pathlib.Path("resultado.txt").read_text().strip()
extra = {"passou": "", "pulado": "<skipped/>", "falhou": "<failure/>"}[resultado]
pasta = pathlib.Path("reports"); pasta.mkdir(exist_ok=True)
(pasta / "junit.xml").write_text(
    f'<testsuites><testsuite tests="2"><testcase name="mostra a seta">{extra}</testcase>'
    '<testcase name="teste antigo"/></testsuite></testsuites>')
print(f"2 {'failed' if resultado == 'falhou' else 'passed'}")
sys.exit(1 if resultado == "falhou" else 0)
'''

TOML = '''[project]
name = "loja"

[specs]
path = ".sentry/specs"

[tests]
paths = ["tests", "frontend/e2e"]

[analysis]
exclude = ["frontend/"]
'''

E2E_TOML = '''
[e2e]
command = "python fake_e2e.py"
junit_xml = "frontend/reports/junit.xml"
cwd = "frontend"
paths = ["frontend/e2e"]
'''


def _caso(titulo: str, nome: str) -> str:
    return (f"# {titulo}\n\n## Prompt\n\n{titulo}\n\n## Caso: {nome}\n\n- **Requisito:** x\n- **Camada:** frontend\n"
            "- **Tipo:** e2e\n- **Prioridade:** alta\n- **Dado:** x\n- **Quando:** x\n- **Então:** x\n")


def _escrever(root: Path, caminho: str, texto: str):
    destino = root / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(texto, encoding="utf-8")


def _git(root: Path, *args: str):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _projeto(tmp_path: Path, monkeypatch, e2e: bool = True) -> Path:
    """Um projeto com uma spec antiga do site já commitada."""
    monkeypatch.chdir(tmp_path)
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    cli.main(["init"])
    _escrever(tmp_path, "sentry.toml", TOML + (E2E_TOML if e2e else ""))
    _escrever(tmp_path, "tests/test_ok.py", "def test_ok():\n    assert True\n")
    _escrever(tmp_path, "frontend/fake_e2e.py", E2E)
    _escrever(tmp_path, "frontend/resultado.txt", "passou")
    _escrever(tmp_path, "frontend/src/Seta.tsx", "export const Seta = 1;\n")
    _escrever(tmp_path, "frontend/e2e/antigo.spec.ts", M + 'a home abre\ntest("teste antigo", () => {});\n')
    _escrever(tmp_path, ".sentry/specs/home/CASES.md", _caso("Home", "a home abre"))
    with (tmp_path / ".gitignore").open("a", encoding="utf-8") as arquivo:
        arquivo.write("\nfrontend/reports/\n__pycache__/\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    return tmp_path


def _mudar_o_site(root: Path, com_spec: bool = True, resultado: str = "passou"):
    _escrever(root, "frontend/src/Seta.tsx", "export const Seta = 2;\n")
    _escrever(root, "frontend/resultado.txt", resultado)
    if com_spec:
        _escrever(root, "frontend/e2e/seta.spec.ts", M + 'a seta aparece\ntest("mostra a seta", () => {});\n')
        _escrever(root, ".sentry/specs/seta/CASES.md", _caso("Seta", "a seta aparece"))


def _analisar(root: Path):
    run = analyze(root, "all", True)
    return run.verdict.status.value, run.configuration.get("site_evidence")


# cenario: mudanca so no site com spec propria e testes passando e aprovada
def test_aprova_com_spec_propria(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root)
    veredito, prova = _analisar(root)
    assert veredito == "aprovado"
    assert prova["proven"] and prova["specs"] == ["seta"] and prova["cases"] == 1


# cenario: spec escolhida pelo nome e nova tambem aprova
def test_aprova_pelo_nome_da_spec(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root)
    assert analyze(root, "seta", True).verdict.status.value == "aprovado"


# cenario: mudanca so no site sem spec nova ou alterada fica inconclusiva
def test_sem_spec_propria(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root, com_spec=False)
    veredito, prova = _analisar(root)
    assert veredito == "inconclusivo"
    assert not prova["proven"] and "spec" in prova["reason"]


# cenario: spec antiga escolhida pelo nome nao aprova mudanca no site
def test_spec_antiga_pelo_nome_nao_aprova(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root, com_spec=False)
    assert analyze(root, "home", True).verdict.status.value == "inconclusivo"


# cenario: caso de navegador pulado nao aprova
def test_teste_pulado_nao_aprova(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root, resultado="pulado")
    veredito, prova = _analisar(root)
    assert veredito == "reprovado"
    assert "a seta aparece" in prova["reason"]


# cenario: teste de navegador falhando reprova
def test_teste_falhando_reprova(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root, resultado="falhou")
    veredito, prova = _analisar(root)
    assert veredito == "reprovado"
    assert not prova["proven"]


# cenario: sem suite de navegador a mudanca no site fica inconclusiva
def test_sem_suite_de_navegador(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch, e2e=False)
    _mudar_o_site(root)
    veredito, prova = _analisar(root)
    assert veredito == "inconclusivo"
    assert prova is None


def _relatorio(root: Path, capsys) -> str:
    capsys.readouterr()
    cli.main(["run", "--spec", "all", "--run-tests"])
    return max((root / ".sentry/reports").glob("*.md"), key=lambda p: p.stat().st_mtime).read_text(encoding="utf-8")


# cenario: o relatorio diz que a aprovacao veio dos casos do navegador
def test_relatorio_diz_de_onde_veio_a_aprovacao(tmp_path: Path, monkeypatch, capsys):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root)
    texto = _relatorio(root, capsys)
    assert "casos testados no navegador" in texto
    assert "não por cobertura de linhas" in texto


# cenario: o relatorio diz por que a mudanca no site ficou sem prova
def test_relatorio_diz_por_que_ficou_sem_prova(tmp_path: Path, monkeypatch, capsys):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root, com_spec=False)
    assert "Mudança só no site, sem prova suficiente" in _relatorio(root, capsys)


# cenario: mudanca que tambem tem python continua julgada pela cobertura
def test_com_python_vale_a_cobertura(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _mudar_o_site(root)
    _escrever(root, "loja.py", "def total():\n    return 1\n")
    _, prova = _analisar(root)
    assert prova is None


# cenario: mudanca so em texto nao e tratada como mudanca no site
def test_so_texto_nao_e_site(tmp_path: Path, monkeypatch):
    root = _projeto(tmp_path, monkeypatch)
    _escrever(root, "LEIAME.md", "oi\n")
    veredito, prova = _analisar(root)
    assert prova is None
    # Sem nada a medir, com os testes passando: aprovado (antes saia inconclusivo, sem motivo).
    assert veredito == "aprovado"
