"""`run` e `review` confiáveis: contagem certa, status por teste, motivo na saída e portão sem ruído alheio."""
from __future__ import annotations

import subprocess
from pathlib import Path

from sentrytest.adapters.case_specs import parse_cases
from sentrytest.adapters.local_tools import SuiteAdapter, _counts_from_junitxml
from sentrytest.application.analyze import analyze
from sentrytest.application.cases import build_test_cases
from sentrytest.application.error_paths import select_error_paths
from sentrytest.application.frontend_evidence import results_by_case
from sentrytest.cli import EXIT_REJECTED, main

JUNIT = """<testsuites tests="5" failures="1" errors="0" skipped="1">
<testsuite name="a.spec.ts" tests="2" failures="0" skipped="0" errors="0">
<testcase name="abre a pagina"/><testcase name="copia o comando"/></testsuite>
<testsuite name="b.spec.ts" tests="3" failures="1" skipped="1" errors="0">
<testcase name="mostra os cards"><failure>x</failure></testcase><testcase name="pulado"><skipped/></testcase>
<testcase name="fecha o menu"/></testsuite></testsuites>"""


# cenario: contagem de ponta a ponta soma todos os grupos do relatorio
def test_contagem_de_ponta_a_ponta_soma_todos_os_grupos_do_relatorio(tmp_path):
    (tmp_path / "junit.xml").write_text(JUNIT, encoding="utf-8")
    assert _counts_from_junitxml(tmp_path / "junit.xml") == (3, 1, 1, 0)


def test_relatorio_so_com_totais_continua_sendo_lido(tmp_path):
    (tmp_path / "junit.xml").write_text('<testsuites><testsuite tests="4" failures="1" skipped="1" errors="0"/>'
                                        '<testsuite tests="2" failures="0" skipped="0" errors="0"/></testsuites>', encoding="utf-8")
    assert _counts_from_junitxml(tmp_path / "junit.xml") == (4, 1, 1, 0)


def matriz(*nomes: str) -> str:
    blocos = [f"## Caso: {nome}\n\n- **Requisito:** r\n- **Camada:** frontend\n- **Tipo:** e2e\n- **Prioridade:** alta\n"
              "- **Dado:** d\n- **Quando:** q\n- **Então:** e\n" for nome in nomes]
    return "# T\n\n## Prompt\n\np\n\n" + "\n".join(blocos)


# cenario: caso de frontend recebe o resultado do proprio teste
def test_caso_de_frontend_recebe_o_resultado_do_proprio_teste(tmp_path):
    (tmp_path / "junit.xml").write_text(JUNIT, encoding="utf-8")
    e2e = tmp_path / "a.spec.ts"
    e2e.write_text('// cenario: passou\ntest("abre a pagina", async () => {});\n'
                   '// cenario: quebrou\ntest("mostra os cards", async () => {});\n'
                   '// cenario: pulou\ntest("pulado", async () => {});\n', encoding="utf-8")
    resultados = results_by_case(tmp_path / "junit.xml", [e2e])
    nomes = ("passou", "quebrou", "pulou", "sem resultado")
    rastro = {"scenarios": [{"name": nome, "tests": ["a.spec.ts"]} for nome in nomes]}
    casos = build_test_cases(parse_cases(matriz(*nomes)), rastro, tests_ran=True, e2e_failed=True, e2e_results=resultados)
    assert [caso.status.value for caso in casos] == ["coberto", "falhou", "não executado", "parcial"]


# cenario: caso de frontend recebe o resultado do proprio teste
def test_relatorio_ausente_ou_corrompido_nao_inventa_resultado(tmp_path):
    assert results_by_case(tmp_path / "nao-existe.xml", []) == {}
    (tmp_path / "junit.xml").write_text("<testsuites><testcase", encoding="utf-8")
    assert results_by_case(tmp_path / "junit.xml", []) == {}


def git(raiz: Path, *argumentos: str) -> None:
    subprocess.run(["git", *argumentos], cwd=raiz, check=True, capture_output=True)


CASO = """# {titulo}

## Prompt

somar

## Caso: {titulo} soma

- **Requisito:** somar
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** dois números
- **Quando:** a soma roda
- **Então:** devolve o total
"""
INVALIDA = "## Caso: sem titulo nem prompt\n"


def projeto(raiz: Path, specs: dict[str, str], teste: str = "def test_ok():\n    assert True\n") -> None:
    (raiz / "app.py").write_text("def soma(a, b):\n    return a + b\n", encoding="utf-8")
    (raiz / "tests").mkdir()
    (raiz / "tests" / "test_app.py").write_text("# cenario: nova soma\n# cenario: sem titulo nem prompt\n" + teste, encoding="utf-8")
    for nome, texto in specs.items():
        pasta = raiz / ".sentry" / "specs" / nome
        pasta.mkdir(parents=True)
        (pasta / "CASES.md").write_text(texto, encoding="utf-8")
    git(raiz, "init", "-q")
    git(raiz, "config", "user.email", "t@t")
    git(raiz, "config", "user.name", "t")
    git(raiz, "add", "-A")
    git(raiz, "commit", "-qm", "base")
    (raiz / "app.py").write_text("def soma(a, b):\n    return a + b\n\n\ndef dobro(a):\n    return a * 2\n", encoding="utf-8")


# cenario: run diz o motivo do veredito o teste que falhou e o proximo passo
def test_run_diz_o_motivo_do_veredito_o_teste_que_falhou_e_o_proximo_passo(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    projeto(tmp_path, {"nova": CASO.format(titulo="nova")}, teste="def test_quebrado():\n    assert 1 == 2\n")
    assert main(["run", "--run-tests"]) == EXIT_REJECTED
    saida = capsys.readouterr().out
    assert "Há testes falhando na execução" in saida
    assert "test_quebrado" in saida
    assert "sentry report" in saida and "sentry context" in saida


# cenario: raise em arquivo de teste nao conta como caminho de erro
def test_raise_em_arquivo_de_teste_nao_conta_como_caminho_de_erro(tmp_path):
    nomes = ("app.py", "tests/test_app.py", "tests/apoio.py", "src/botao.test.ts", "frontend/e2e/menu.spec.ts")
    for nome in nomes:
        arquivo = tmp_path / nome
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text("raise ValueError()\n" if nome.endswith(".py") else "throw new Error();\n", encoding="utf-8")
    achado = select_error_paths(tmp_path, {nome: (1,) for nome in nomes}, executed_lines={})
    assert [item.split(":")[0] for item in achado["uncovered"]] == ["app.py"]


# cenario: a suite roda sem as variaveis locais do git
def test_a_suite_roda_sem_as_variaveis_locais_do_git(tmp_path, monkeypatch):
    for variavel in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE"):
        monkeypatch.setenv(variavel, str(tmp_path / "de-outro-repositorio"))
    monkeypatch.setenv("GIT_AUTHOR_NAME", "fica")
    (tmp_path / "test_env.py").write_text(
        "import os\n\n\ndef test_env():\n"
        "    assert not [v for v in ('GIT_INDEX_FILE', 'GIT_DIR', 'GIT_WORK_TREE') if v in os.environ]\n"
        "    assert os.environ['GIT_AUTHOR_NAME'] == 'fica'\n", encoding="utf-8")
    execucao, _ = SuiteAdapter(tmp_path, "pytest -q -p no:cacheprovider test_env.py").run(tmp_path / "cov.json")
    assert (execucao.passed, execucao.failed) == (1, 0), execucao.output


# cenario: spec invalida que a mudanca nao tocou nao reprova o review
def test_spec_invalida_que_a_mudanca_nao_tocou_nao_reprova_o_review(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    projeto(tmp_path, {"nova": CASO.format(titulo="nova"), "velha": INVALIDA})
    assert main(["review", "--spec", "all", "--task", "t"]) != EXIT_REJECTED
    saida = capsys.readouterr().out
    assert "case-spec-invalid" not in saida
    assert "velha" in saida and "não tocada por esta mudança" in saida


# cenario: spec invalida que a mudanca tocou continua reprovando
def test_spec_invalida_que_a_mudanca_tocou_continua_reprovando(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    projeto(tmp_path, {"nova": CASO.format(titulo="nova"), "velha": INVALIDA})
    (tmp_path / ".sentry" / "specs" / "velha" / "CASES.md").write_text(INVALIDA + "\nmexida agora\n", encoding="utf-8")
    assert main(["review", "--spec", "all", "--task", "t"]) == EXIT_REJECTED
    assert "case-spec-invalid" in capsys.readouterr().out


# cenario: spec invalida fora do git continua reprovando
def test_spec_invalida_fora_do_git_continua_reprovando(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    projeto(tmp_path, {"nova": CASO.format(titulo="nova")})
    pasta = tmp_path / ".sentry" / "specs" / "solta"
    pasta.mkdir(parents=True)
    (pasta / "CASES.md").write_text(INVALIDA, encoding="utf-8")
    assert main(["review", "--spec", "all", "--task", "t"]) == EXIT_REJECTED
    assert "case-spec-invalid" in capsys.readouterr().out


# cenario: analise de uma lista de specs continua funcionando
def test_analise_de_uma_lista_de_specs_continua_funcionando(tmp_path, monkeypatch):
    """É o caminho do `sentry archive` por specs, que passa a lista de specs do módulo para a análise."""
    monkeypatch.chdir(tmp_path)
    projeto(tmp_path, {"nova": CASO.format(titulo="nova"), "velha": INVALIDA})
    execucao = analyze(tmp_path, ["nova"], run_tests=False)
    assert [caso.name for caso in execucao.test_cases] == ["nova soma"]


# cenario: check all continua acusando qualquer spec invalida
def test_check_all_continua_acusando_qualquer_spec_invalida(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    projeto(tmp_path, {"nova": CASO.format(titulo="nova"), "velha": INVALIDA})
    assert main(["check", "all"]) == 1
    assert "erro:" in capsys.readouterr().out
