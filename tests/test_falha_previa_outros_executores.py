"""A prova de falha prévia também para Jest, Playwright e JUnit (Maven e Gradle)."""
import json
from pathlib import Path

from sentrytest.application import falha_antes
from sentrytest.application.falha_antes_runners import (
    RELATORIO_JSON, RELATORIO_XML, comando_efetivo, conferir_runner, detectar_executor, estados_jest,
    estados_junit_java, estados_playwright, executor_do_teste)
from sentrytest.application.traceability import build_traceability
from sentrytest.ports.inputs import SpecScenario

M = "// " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

JAVA = f"""package loja;

import org.junit.jupiter.api.Test;

class LojaTest {{
    {M}primeiro caso
    @Test
    void primeiro() {{
        assertEquals(1, 1);
    }}

    {M}segundo caso
    @Test
    void segundo() {{
        assertEquals(2, 2);
    }}
}}
"""


def _projeto_java(tmp_path: Path) -> Path:
    (tmp_path / "src" / "test").mkdir(parents=True)
    (tmp_path / "src" / "test" / "LojaTest.java").write_text(JAVA, encoding="utf-8")
    return tmp_path


def _rastro_java(tmp_path: Path) -> dict:
    casos = (SpecScenario("primeiro caso", "", "", ""), SpecScenario("segundo caso", "", "", ""))
    return build_traceability(casos, tmp_path, test_paths=("src/test",))


def alvo_de(path="src/a.test.ts", funcao="segundo título", tipo="js"):
    return {"path": path, "function": funcao, "kind": tipo, "line": 1}


# cenario: o executor sai do comando declarado
def test_o_executor_sai_do_comando_declarado(tmp_path):
    assert detectar_executor("npx --no-install jest --ci") == "jest"
    assert detectar_executor("npx vitest run") == "vitest"
    assert detectar_executor("npx playwright test") == "playwright"
    assert detectar_executor("mvn -q test") == "maven"
    assert detectar_executor("./mvnw test") == "maven"
    assert detectar_executor("./gradlew test") == "gradle"
    assert detectar_executor("npx mocha") is None and detectar_executor("") is None and detectar_executor("pytest") is None
    assert detectar_executor("npx vitest-jester") != "jest"
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"test": "jest --ci", "e2e": "playwright test"}}), encoding="utf-8")
    assert detectar_executor(comando_efetivo(tmp_path, "npm test")) == "jest"
    assert detectar_executor(comando_efetivo(tmp_path, "yarn run e2e")) == "playwright"
    assert comando_efetivo(tmp_path, "pytest") == "pytest"


# cenario: o marcador de um teste de Java aponta para o método que ele precede
def test_o_marcador_de_um_teste_de_java_aponta_para_o_metodo_que_ele_precede(tmp_path):
    marcados = _rastro_java(_projeto_java(tmp_path))["marked_tests"]
    primeiro, segundo = marcados["primeiro caso"][0], marcados["segundo caso"][0]
    assert (primeiro["path"].replace("\\", "/"), primeiro["function"], primeiro["line"], primeiro["kind"]) == (
        "src/test/LojaTest.java", "primeiro", 6, "java")
    assert (segundo["function"], segundo["line"], segundo["kind"]) == ("segundo", 12, "java")


# cenario: teste de Java alterado pela mudança entra na conferência
def test_teste_de_java_alterado_pela_mudanca_entra_na_conferencia(tmp_path):
    marcados = _rastro_java(_projeto_java(tmp_path))["marked_tests"]
    por_caso, inverificaveis = falha_antes.testes_tocados(tmp_path, marcados, {"src/test/LojaTest.java": (14,)}, set())
    assert list(por_caso) == ["segundo caso"] and not inverificaveis
    por_caso, _ = falha_antes.testes_tocados(tmp_path, marcados, {"src/test/LojaTest.java": (8,)}, set())
    assert list(por_caso) == ["primeiro caso"]
    por_caso, _ = falha_antes.testes_tocados(tmp_path, marcados, {"src/test/LojaTest.java": (3,)}, set())
    assert por_caso == {}


def _jest(*suites) -> str:
    return json.dumps({"testResults": list(suites)})


def _suite(nome="C:/p/src/a.test.ts", status="failed", mensagem="", *asserts) -> dict:
    return {"name": nome, "status": status, "message": mensagem,
            "assertionResults": [{"title": t, "fullName": f"grupo {t}", "status": s} for t, s in asserts]}


# cenario: teste de Jest que falha na base prova a mudança
def test_teste_de_jest_que_falha_na_base_prova_a_mudanca(tmp_path):
    relatorio = tmp_path / "r.json"
    relatorio.write_text(_jest(_suite("C:/p/src/a.test.ts", "failed", "", ("segundo título", "failed"), ("outro", "passed"))), encoding="utf-8")
    assert estados_jest(relatorio, [alvo_de()])[("src/a.test.ts", "segundo título")] == "falhou"


# cenario: teste de Jest que já passava na base não prova a mudança
def test_teste_de_jest_que_ja_passava_na_base_nao_prova_a_mudanca(tmp_path):
    relatorio = tmp_path / "r.json"
    relatorio.write_text(_jest(_suite("C:/p/src/a.test.ts", "passed", "", ("segundo título", "passed"))), encoding="utf-8")
    assert estados_jest(relatorio, [alvo_de()])[("src/a.test.ts", "segundo título")] == "passou"
    relatorio.write_text(_jest(_suite("C:/p/src/a.test.ts", "passed", "", ("segundo título", "pending"))), encoding="utf-8")
    assert estados_jest(relatorio, [alvo_de()])[("src/a.test.ts", "segundo título")] == "pulou"


# cenario: arquivo de Jest que não carrega só prova se o import perdido é do próprio teste
def test_arquivo_de_jest_que_nao_carrega_so_prova_se_o_import_perdido_e_do_proprio_teste(tmp_path):
    relatorio = tmp_path / "r.json"
    textos = {"src/a.test.ts": "import { dobro } from './loja';\n"}
    relatorio.write_text(_jest(_suite("C:/p/src/a.test.ts", "failed", "Cannot find module './loja' from 'src/a.test.ts'")), encoding="utf-8")
    assert estados_jest(relatorio, [alvo_de()], textos)[("src/a.test.ts", "segundo título")] == "falhou"
    relatorio.write_text(_jest(_suite("C:/p/src/a.test.ts", "failed", "Cannot find module './setup' from 'jest.config.js'")), encoding="utf-8")
    assert estados_jest(relatorio, [alvo_de()], textos)[("src/a.test.ts", "segundo título")] is None
    assert estados_jest(tmp_path / "nao-existe.json", [alvo_de()])[("src/a.test.ts", "segundo título")] is None


def _playwright(status: str, mensagem: str = "", erros_do_topo=None, titulo="segundo título") -> str:
    resultado = {"status": status, "error": {"message": mensagem}} if mensagem else {"status": status}
    spec = {"title": titulo, "file": "a.spec.ts", "tests": [{"results": [resultado]}]}
    return json.dumps({"suites": [{"title": "a.spec.ts", "specs": [], "suites": [{"title": "grupo", "specs": [spec]}]}],
                       "errors": erros_do_topo or []})


# cenario: teste de Playwright que falha numa asserção na base prova a mudança
def test_teste_de_playwright_que_falha_numa_assercao_na_base_prova_a_mudanca(tmp_path):
    relatorio = tmp_path / "r.json"
    alvo = alvo_de("e2e/a.spec.ts")
    relatorio.write_text(_playwright("failed", "Error: expect(locator).toBeVisible()\n\nLocator: getByText('x')"), encoding="utf-8")
    assert estados_playwright(relatorio, [alvo])[("e2e/a.spec.ts", "segundo título")] == "falhou"
    relatorio.write_text(_playwright("timedOut", "Error: expect(locator).toHaveText() Timeout 5000ms exceeded"), encoding="utf-8")
    assert estados_playwright(relatorio, [alvo])[("e2e/a.spec.ts", "segundo título")] == "falhou"


# cenario: falha de Playwright por causa do ambiente fica não verificada
def test_falha_de_playwright_por_causa_do_ambiente_fica_nao_verificada(tmp_path):
    relatorio = tmp_path / "r.json"
    alvo = alvo_de("e2e/a.spec.ts")
    relatorio.write_text(_playwright("failed", "page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:5173"), encoding="utf-8")
    assert estados_playwright(relatorio, [alvo])[("e2e/a.spec.ts", "segundo título")] is None
    relatorio.write_text(_playwright("failed", "Error: expect(locator).toBeVisible()", erros_do_topo=[{"message": "webServer was not able to start"}]),
                         encoding="utf-8")
    assert estados_playwright(relatorio, [alvo])[("e2e/a.spec.ts", "segundo título")] is None
    assert estados_playwright(tmp_path / "nao-existe.json", [alvo])[("e2e/a.spec.ts", "segundo título")] is None


# cenario: falha de Playwright por causa do ambiente fica não verificada
# cenario: teste de Playwright que falha numa asserção na base prova a mudança
def test_so_a_primeira_linha_da_mensagem_do_playwright_diz_se_a_falha_e_de_asserção(tmp_path):
    """Formatos reais: o `goto` recusado vem com o trecho de código (que tem `expect(`) e o `expect` vem colorido."""
    relatorio = tmp_path / "r.json"
    alvo = alvo_de("e2e/a.spec.ts")
    ambiente = "Error: page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:59999/\nCall log:\n  - navigating"
    relatorio.write_text(_playwright("failed", ambiente), encoding="utf-8")
    assert estados_playwright(relatorio, [alvo])[("e2e/a.spec.ts", "segundo título")] is None
    colorida = "Error: \x1b[2mexpect(\x1b[22m\x1b[31mlocator\x1b[39m\x1b[2m).\x1b[22mtoHaveText\x1b[2m()\x1b[22m failed"
    relatorio.write_text(_playwright("failed", colorida), encoding="utf-8")
    assert estados_playwright(relatorio, [alvo])[("e2e/a.spec.ts", "segundo título")] == "falhou"


# cenario: teste de Playwright que já passava na base não prova a mudança
def test_teste_de_playwright_que_ja_passava_na_base_nao_prova_a_mudanca(tmp_path):
    relatorio = tmp_path / "r.json"
    relatorio.write_text(_playwright("passed"), encoding="utf-8")
    assert estados_playwright(relatorio, [alvo_de("e2e/a.spec.ts")])[("e2e/a.spec.ts", "segundo título")] == "passou"
    relatorio.write_text(_playwright("skipped"), encoding="utf-8")
    assert estados_playwright(relatorio, [alvo_de("e2e/a.spec.ts")])[("e2e/a.spec.ts", "segundo título")] == "pulou"


def _surefire(pasta: Path, *casos: str, onde="target/surefire-reports") -> None:
    destino = pasta / onde
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "TEST-loja.LojaTest.xml").write_text(
        f'<?xml version="1.0"?><testsuite name="loja.LojaTest">{"".join(casos)}</testsuite>', encoding="utf-8")


def _caso_java(nome: str, falha: bool = False) -> str:
    return f'<testcase classname="loja.LojaTest" name="{nome}">' + ('<failure message="x"/>' if falha else "") + "</testcase>"


# cenario: teste de JUnit que falha na base prova a mudança
def test_teste_de_junit_que_falha_na_base_prova_a_mudanca(tmp_path):
    _surefire(tmp_path, _caso_java("segundo", falha=True), _caso_java("primeiro()"), _caso_java("terceiro[1]", falha=True))
    testes = [alvo_de("src/test/LojaTest.java", "segundo", "java"), alvo_de("src/test/LojaTest.java", "primeiro", "java"),
              alvo_de("src/test/LojaTest.java", "terceiro", "java"), alvo_de("src/test/LojaTest.java", "nao-rodou", "java")]
    estados = estados_junit_java(tmp_path, ["**/target/surefire-reports/TEST-*.xml"], testes)
    assert estados[("src/test/LojaTest.java", "segundo")] == "falhou"
    assert estados[("src/test/LojaTest.java", "primeiro")] == "passou"
    assert estados[("src/test/LojaTest.java", "terceiro")] == "falhou"
    assert estados[("src/test/LojaTest.java", "nao-rodou")] is None


# cenario: Maven sem relatório fica não verificado
def test_maven_sem_relatorio_fica_nao_verificado(tmp_path):
    testes = [alvo_de("src/test/LojaTest.java", "segundo", "java")]
    assert estados_junit_java(tmp_path, ["**/target/surefire-reports/TEST-*.xml"], testes) == {("src/test/LojaTest.java", "segundo"): None}


# cenario: Gradle lê o relatório do Gradle
def test_gradle_le_o_relatorio_do_gradle(tmp_path):
    _surefire(tmp_path, _caso_java("segundo", falha=True), onde="build/test-results/test")
    testes = [alvo_de("src/test/LojaTest.java", "segundo", "java")]
    assert estados_junit_java(tmp_path, ["**/target/surefire-reports/TEST-*.xml"], testes)[("src/test/LojaTest.java", "segundo")] is None
    assert estados_junit_java(tmp_path, ["**/build/test-results/test/TEST-*.xml"], testes)[("src/test/LojaTest.java", "segundo")] == "falhou"


# cenario: cada teste usa o executor certo
def test_cada_teste_usa_o_executor_certo(tmp_path):
    (tmp_path / "e2e").mkdir()
    (tmp_path / "e2e" / "a.spec.ts").write_text("import { test } from '@playwright/test';\n", encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.test.ts").write_text("import { it } from 'vitest';\n", encoding="utf-8")
    comandos = ["npx vitest run", "npx playwright test"]
    assert executor_do_teste(tmp_path, alvo_de("e2e/a.spec.ts"), comandos) == "playwright"
    assert executor_do_teste(tmp_path, alvo_de("src/a.test.ts"), comandos) == "vitest"
    assert executor_do_teste(tmp_path, alvo_de("src/a.test.ts"), ["npx playwright test"]) == "playwright"
    assert executor_do_teste(tmp_path, alvo_de("src/a.test.ts"), ["npx mocha"]) is None
    assert executor_do_teste(tmp_path, alvo_de("src/test/LojaTest.java", "x", "java"), ["mvn test", "npx vitest run"]) == "maven"
    assert executor_do_teste(tmp_path, alvo_de("src/test/LojaTest.java", "x", "java"), ["npx vitest run"]) is None


def _base_falsa(destino: Path):
    return "base-falsa"


# cenario: a conferência roda os testes tocados contra a base com o executor certo
def test_a_conferencia_roda_os_testes_tocados_contra_a_base_com_o_executor_certo(tmp_path):
    chamadas = []

    def executar(comando, cwd, env, timeout):
        chamadas.append((comando, env))
        if "jest" in comando:
            (Path(cwd) / RELATORIO_JSON).write_text(_jest(_suite("C:/p/src/a.test.ts", "failed", "", ("segundo título", "failed"))), encoding="utf-8")
        if "playwright" in comando:
            Path(env["PLAYWRIGHT_JSON_OUTPUT_NAME"]).write_text(_playwright("failed", "Error: expect(locator).toBeVisible()"), encoding="utf-8")
        if comando[0] in ("mvn", "./mvnw") or comando[0].startswith("mvnw"):
            _surefire(Path(cwd), _caso_java("segundo", falha=True))
        if comando[0] in ("gradle", "./gradlew") or comando[0].startswith("gradlew"):
            _surefire(Path(cwd), _caso_java("segundo", falha=True), onde="build/test-results/test")

    def conferir(executor, alvo):
        return conferir_runner(tmp_path, lambda destino: "base-falsa", {"caso": [alvo]}, [], executor, rodar=executar)

    jest = conferir("jest", alvo_de("src/a.test.ts"))
    playwright = conferir("playwright", alvo_de("e2e/a.spec.ts"))
    maven = conferir("maven", alvo_de("src/test/LojaTest.java", "segundo", "java"))
    gradle = conferir("gradle", alvo_de("src/test/LojaTest.java", "segundo", "java"))
    assert jest["estados"] == {("src/a.test.ts", "segundo título"): "falhou"} and jest["base"] == "base-falsa"
    assert playwright["estados"] == {("e2e/a.spec.ts", "segundo título"): "falhou"}
    assert maven["estados"] == {("src/test/LojaTest.java", "segundo"): "falhou"}
    assert gradle["estados"] == {("src/test/LojaTest.java", "segundo"): "falhou"}
    comandos = [c for c, _ in chamadas]
    assert comandos[0][:4] == ["npx", "--no-install", "jest", "--runTestsByPath"] and "src/a.test.ts" in comandos[0]
    assert comandos[1][:4] == ["npx", "--no-install", "playwright", "test"] and "e2e/a.spec.ts" in comandos[1] and "--reporter=json" in comandos[1]
    assert "-Dtest=LojaTest#segundo*" in comandos[2] and comandos[3][-2:] == ["--tests", "LojaTest.segundo*"]
    # a pasta da base some quando a conferência acaba, e o executor que estoura o tempo deixa tudo sem resposta
    def estoura(*_):
        raise TimeoutError

    assert conferir_runner(tmp_path, lambda d: "b", {"caso": [alvo_de()]}, [], "jest", rodar=estoura)["estados"] == {("src/a.test.ts", "segundo título"): None}
    assert conferir_runner(tmp_path, lambda d: None, {"caso": [alvo_de()]}, [], "jest", rodar=executar) is None


# --- a análise inteira ---------------------------------------------------------------------------------------------

import importlib
import subprocess

from sentrytest import cli
from sentrytest.application.analyze import analyze

RODADA = '''import pathlib
pasta = pathlib.Path("reports"); pasta.mkdir(exist_ok=True)
(pasta / "junit.xml").write_text('<testsuites><testsuite tests="1"><testcase name="dobra"/></testsuite></testsuites>')
'''

CASO = ("# Dobro\n\n## Prompt\n\nDobro\n\n## Caso: dobra o numero\n\n- **Requisito:** x\n- **Camada:** backend\n- **Tipo:** unitário\n"
        "- **Prioridade:** alta\n- **Dado:** x\n- **Quando:** x\n- **Então:** x\n")


def _git(root: Path, *args: str):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _projeto_node(tmp_path: Path, monkeypatch, script: str) -> Path:
    """Um projeto commitado, cuja suíte é o `script` (de mentira), e um teste novo de JavaScript sem commit."""
    monkeypatch.chdir(tmp_path)
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    cli.main(["init"])
    (tmp_path / "sentry.toml").write_text(
        f'[project]\nname = "loja"\n\n[specs]\npath = ".sentry/specs"\n\n[test]\ncommand = "python {script}"\n'
        'junit_xml = "reports/junit.xml"\n\n[tests]\npaths = ["tests"]\n', encoding="utf-8")
    (tmp_path / script).write_text(RODADA, encoding="utf-8")
    (tmp_path / "loja.js").write_text("exports.total = () => 1;\n", encoding="utf-8")
    with (tmp_path / ".gitignore").open("a", encoding="utf-8") as arquivo:
        arquivo.write("\nreports/\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "dobro.test.js").write_text(f"{M}dobra o numero\ntest('dobra', () => {{}});\n", encoding="utf-8")
    (tmp_path / ".sentry" / "specs" / "novo").mkdir(parents=True)
    (tmp_path / ".sentry" / "specs" / "novo" / "CASES.md").write_text(CASO, encoding="utf-8")
    _git(tmp_path, "add", "-A")        # na hora do commit os arquivos já estão no índice
    return tmp_path


# cenario: a análise confere o teste de Jest contra a base
def test_a_analise_confere_o_teste_de_jest_contra_a_base(tmp_path, monkeypatch):
    root = _projeto_node(tmp_path, monkeypatch, "jest.py")
    modulo = importlib.import_module("sentrytest.application.analyze")
    chamadas = []

    def conferir_de_mentira(raiz, extrair_base, por_caso, arquivos, executor, *args, **kwargs):
        chamadas.append((executor, sorted(por_caso), list(arquivos)))
        return {"base": "HEAD", "estados": {(x["path"], x["function"]): "passou" for testes in por_caso.values() for x in testes}}

    monkeypatch.setattr(modulo, "conferir_runner", conferir_de_mentira)
    run = analyze(root, "all", True)
    assert chamadas and chamadas[0][0] == "jest" and chamadas[0][1] == ["dobra o numero"]
    assert run.configuration["red_proof"]["passaram_antes"] == ["dobra o numero"]
    assert "test-passed-before" in [f.rule for f in run.findings]
    assert run.verdict.status.value == "reprovado"


# cenario: executor sem prova continua não verificado
def test_executor_sem_prova_continua_nao_verificado(tmp_path, monkeypatch):
    root = _projeto_node(tmp_path, monkeypatch, "mocha.py")
    modulo = importlib.import_module("sentrytest.application.analyze")
    monkeypatch.setattr(modulo, "conferir_runner", lambda *a, **k: (_ for _ in ()).throw(AssertionError("não devia rodar a base")))
    run = analyze(root, "all", True)
    assert run.configuration["red_proof"]["nao_verificados"] == ["dobra o numero"]
    assert "test-passed-before" not in [f.rule for f in run.findings]


# cenario: o executor sai do comando declarado
def test_package_json_ilegivel_nao_derruba_a_deteccao(tmp_path):
    assert comando_efetivo(tmp_path, "npm test") == "npm test"                          # sem package.json
    (tmp_path / "package.json").write_text("{ isto nao e json", encoding="utf-8")
    assert comando_efetivo(tmp_path, "npm test") == "npm test"
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {}}), encoding="utf-8")
    assert comando_efetivo(tmp_path, "npm test") == "npm test"                          # script que não existe


# cenario: cada teste usa o executor certo
def test_arquivo_de_teste_ilegivel_nao_derruba_a_escolha_do_executor(tmp_path):
    assert executor_do_teste(tmp_path, alvo_de("nao-existe.spec.ts"), ["npx playwright test"]) == "playwright"
    assert executor_do_teste(tmp_path, alvo_de("nao-existe.test.ts"), ["npx vitest run", "npx playwright test"]) == "vitest"


# cenario: teste de JUnit que falha na base prova a mudança
def test_relatorio_xml_corrompido_do_junit_nao_derruba_a_conferencia(tmp_path):
    pasta = tmp_path / "target" / "surefire-reports"
    pasta.mkdir(parents=True)
    (pasta / "TEST-quebrado.xml").write_text("<testsuite><nao fecha", encoding="utf-8")
    _surefire(tmp_path, _caso_java("segundo", falha=True))
    estados = estados_junit_java(tmp_path, ["**/target/surefire-reports/TEST-*.xml"], [alvo_de("src/test/LojaTest.java", "segundo", "java")])
    assert estados[("src/test/LojaTest.java", "segundo")] == "falhou"


# cenario: Gradle lê o relatório do Gradle
def test_gradle_nomeia_o_teste_parametrizado_so_pelo_valor(tmp_path):
    """No Gradle o teste parametrizado vem como `[1] valor`: vale para o único método da classe sem par."""
    destino = tmp_path / "build" / "test-results" / "test"
    destino.mkdir(parents=True)
    corpo = '<testcase classname="loja.LojaTest" name="[1] 1"/><testcase classname="loja.LojaTest" name="[2] 2"><failure message="x"/></testcase>'
    (destino / "TEST-loja.LojaTest.xml").write_text(f'<?xml version="1.0"?><testsuite name="loja.LojaTest">{corpo}</testsuite>', encoding="utf-8")
    arquivo = "src/test/LojaTest.java"
    padrao = ["**/build/test-results/test/TEST-*.xml"]
    um = estados_junit_java(tmp_path, padrao, [alvo_de(arquivo, "dobraVarios", "java")])
    assert um[(arquivo, "dobraVarios")] == "falhou"
    (destino / "TEST-loja.LojaTest.xml").write_text(
        f'<?xml version="1.0"?><testsuite name="loja.LojaTest">{corpo}<testcase classname="loja.LojaTest" name="simples()"/></testsuite>', encoding="utf-8")
    dois = estados_junit_java(tmp_path, padrao, [alvo_de(arquivo, "dobraVarios", "java"), alvo_de(arquivo, "outroVarios", "java"),
                                                 alvo_de(arquivo, "simples", "java")])
    assert dois[(arquivo, "dobraVarios")] is None and dois[(arquivo, "outroVarios")] is None      # dois sem par: ambíguo
    assert dois[(arquivo, "simples")] == "passou"


# cenario: JUnit 4 parametrizado
def test_junit4_parametrizado_se_chama_metodo_entre_colchetes(tmp_path):
    """O JUnit 4 (`@RunWith(Parameterized.class)`) escreve `dobraVarios[0]`: um que falha faz o método falhar."""
    destino = tmp_path / "target" / "surefire-reports"
    destino.mkdir(parents=True)
    corpo = ('<testcase classname="loja.DobraVariosTest" name="dobraVarios[0]"/>'
             '<testcase classname="loja.DobraVariosTest" name="dobraVarios[1]"><failure message="x"/></testcase>')
    (destino / "TEST-loja.DobraVariosTest.xml").write_text(f'<?xml version="1.0"?><testsuite>{corpo}</testsuite>', encoding="utf-8")
    arquivo = "src/test/java/loja/DobraVariosTest.java"
    estados = estados_junit_java(tmp_path, ["**/target/surefire-reports/TEST-*.xml"], [alvo_de(arquivo, "dobraVarios", "java")])
    assert estados[(arquivo, "dobraVarios")] == "falhou"


def _projeto_python_com_classe(tmp_path: Path, monkeypatch, script: str) -> Path:
    """Como `_projeto_node`, mas o teste novo é um método de classe em Python."""
    root = _projeto_node(tmp_path, monkeypatch, script)
    (root / "tests" / "dobro.test.js").unlink()
    (root / "tests" / "test_dobro.py").write_text(
        "class T:\n    " + "# " + "cenario: dobra o numero\n    def test_dobra(self):\n        assert False\n", encoding="utf-8")
    _git(root, "add", "-A")
    return root


# cenario: Django com manage.py test confere o teste de classe pelo próprio manage.py
def test_com_manage_py_test_declarado_o_teste_de_classe_vai_para_o_runner_do_django(tmp_path, monkeypatch):
    root = _projeto_python_com_classe(tmp_path, monkeypatch, "manage.py")
    modulo = importlib.import_module("sentrytest.application.analyze")
    chamadas = []

    def django_de_mentira(raiz, extrair_base, por_caso, arquivos, *args, **kwargs):
        chamadas.append((sorted(por_caso), [t.get("classe") for ts in por_caso.values() for t in ts], list(arquivos)))
        return {"base": "HEAD", "estados": {(x["path"], x["function"]): "falhou" for ts in por_caso.values() for x in ts}}

    monkeypatch.setattr(modulo, "conferir_django", django_de_mentira)
    monkeypatch.setattr(modulo, "conferir", lambda *a, **k: (_ for _ in ()).throw(AssertionError("o pytest não devia rodar")))
    run = analyze(root, "all", True)
    assert chamadas == [(["dobra o numero"], ["T"], [chamadas[0][2][0]])] and chamadas[0][2][0].replace("\\", "/") == "tests/test_dobro.py"
    assert run.configuration["red_proof"]["provados"] == ["dobra o numero"]


# cenario: sem manage.py test o teste de classe vai para o pytest
def test_sem_manage_py_o_teste_de_classe_vai_para_o_pytest_com_a_classe(tmp_path, monkeypatch):
    root = _projeto_python_com_classe(tmp_path, monkeypatch, "suite.py")
    modulo = importlib.import_module("sentrytest.application.analyze")
    vistos = []

    def pytest_de_mentira(raiz, extrair_base, por_caso, arquivos, *args, **kwargs):
        vistos.append([t.get("classe") for ts in por_caso.values() for t in ts])
        return {"base": "HEAD", "estados": {(x["path"], x["function"]): "passou" for ts in por_caso.values() for x in ts}}

    monkeypatch.setattr(modulo, "conferir", pytest_de_mentira)
    monkeypatch.setattr(modulo, "conferir_django", lambda *a, **k: (_ for _ in ()).throw(AssertionError("o Django não devia rodar")))
    run = analyze(root, "all", True)
    assert vistos == [["T"]] and run.configuration["red_proof"]["passaram_antes"] == ["dobra o numero"]
