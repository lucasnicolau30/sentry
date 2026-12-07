"""A prova de falha prévia também para teste de Vitest: roda o arquivo de teste contra a base e lê o JUnit."""
from pathlib import Path

from sentrytest.application import falha_antes
from sentrytest.application.falha_antes import RELATORIO_BASE, conferir_vitest, julgar, ligar_node_modules, usa_vitest
from sentrytest.application.traceability import build_traceability
from sentrytest.ports.inputs import SpecScenario

M = "// " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

TESTE = f"""import {{ describe, expect, it }} from 'vitest';

{M}primeiro caso
it('primeiro título', () => {{
  expect(1).toBe(1);
}});

describe('grupo', () => {{
  {M}segundo caso
  it('segundo título', async () => {{
    expect(2).toBe(2);
  }});
}});
"""


def _projeto(tmp_path: Path) -> Path:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.test.tsx").write_text(TESTE, encoding="utf-8")
    return tmp_path


def _rastro(tmp_path: Path) -> dict:
    casos = (SpecScenario("primeiro caso", "", "", ""), SpecScenario("segundo caso", "", "", ""))
    return build_traceability(casos, tmp_path, test_paths=("src",))


def _normal(texto: str) -> str:
    return texto.replace("\\", "/")


# cenario: o marcador de um teste de Vitest aponta para o teste que ele precede
def test_o_marcador_de_um_teste_de_vitest_aponta_para_o_teste_que_ele_precede(tmp_path):
    marcados = _rastro(_projeto(tmp_path))["marked_tests"]
    primeiro = marcados["primeiro caso"][0]
    segundo = marcados["segundo caso"][0]
    assert (_normal(primeiro["path"]), primeiro["function"], primeiro["line"], primeiro["kind"]) == ("src/a.test.tsx", "primeiro título", 3, "js")
    assert (segundo["function"], segundo["line"], segundo["kind"]) == ("segundo título", 9, "js")


# cenario: teste de Vitest alterado pela mudança entra na conferência
def test_teste_de_vitest_alterado_pela_mudanca_entra_na_conferencia(tmp_path):
    marcados = _rastro(_projeto(tmp_path))["marked_tests"]
    por_caso, inverificaveis = falha_antes.testes_tocados(tmp_path, marcados, {"src/a.test.tsx": (11, 12)}, set())
    assert list(por_caso) == ["segundo caso"] and not inverificaveis
    por_caso, _ = falha_antes.testes_tocados(tmp_path, marcados, {"src/a.test.tsx": (4,)}, set())
    assert list(por_caso) == ["primeiro caso"]
    por_caso, _ = falha_antes.testes_tocados(tmp_path, marcados, {"src/a.test.tsx": (7,)}, set())
    assert por_caso == {}


def _junit(corpo: str) -> str:
    return f'<?xml version="1.0"?><testsuites><testsuite name="src/a.test.tsx">{corpo}</testsuite></testsuites>'


def _executar_com(relatorio: str | None):
    def executar(comando, cwd, env, timeout):
        if relatorio is not None:
            (Path(cwd) / RELATORIO_BASE).write_text(relatorio, encoding="utf-8")
    return executar


def _confere(tmp_path, relatorio, comando="npx --no-install vitest run"):
    marcados = _rastro(_projeto(tmp_path))["marked_tests"]
    por_caso = {"segundo caso": marcados["segundo caso"]}
    feito = conferir_vitest(tmp_path, lambda destino: "HEAD", por_caso, ["src/a.test.tsx"], comando, executar=_executar_com(relatorio))
    return por_caso, feito


# cenario: teste de Vitest que falha na base prova a mudança
def test_teste_de_vitest_que_falha_na_base_prova_a_mudanca(tmp_path):
    relatorio = _junit('<testcase classname="src/a.test.tsx" name="grupo &gt; segundo título"><failure message="x"/></testcase>')
    por_caso, feito = _confere(tmp_path, relatorio)
    assert julgar(por_caso, feito["estados"], {"segundo caso": "Segundo caso"}) == (["Segundo caso"], [], [])


# cenario: teste de Vitest que passa na base não prova nada
def test_teste_de_vitest_que_passa_na_base_nao_prova_nada(tmp_path):
    relatorio = _junit('<testcase classname="src/a.test.tsx" name="grupo &gt; segundo título"/>')
    por_caso, feito = _confere(tmp_path, relatorio)
    assert julgar(por_caso, feito["estados"], {"segundo caso": "Segundo caso"}) == ([], ["Segundo caso"], [])


def _carrega_erro(tmp_path, mensagem: str, importa: str | None = None):
    projeto = _projeto(tmp_path)
    if importa:
        arquivo = projeto / "src" / "a.test.tsx"
        arquivo.write_text(f"import '{importa}';\n" + arquivo.read_text(encoding="utf-8"), encoding="utf-8")
    relatorio = _junit(f'<testcase classname="src/a.test.tsx" name="src/a.test.tsx"><error message="{mensagem}"/></testcase>')
    marcados = _rastro(projeto)["marked_tests"]
    por_caso = {"segundo caso": marcados["segundo caso"]}
    feito = conferir_vitest(projeto, lambda destino: "HEAD", por_caso, ["src/a.test.tsx"], "vitest run", executar=_executar_com(relatorio))
    return julgar(por_caso, feito["estados"], {"segundo caso": "Segundo caso"})


# cenario: arquivo de teste que importa algo que a base não tem conta como falha
def test_arquivo_de_teste_que_importa_algo_que_a_base_nao_tem_conta_como_falha(tmp_path):
    mensagem = 'Failed to resolve import &quot;./novo&quot; from &quot;src/a.test.tsx&quot;. Does the file exist?'
    assert _carrega_erro(tmp_path, mensagem, importa="./novo") == (["Segundo caso"], [], [])


# cenario: erro ao carregar que não vem dos imports do teste fica não verificado
def test_erro_ao_carregar_que_nao_vem_dos_imports_do_teste_fica_nao_verificado(tmp_path):
    mensagem = "Failed to load url /base/apps/web/src/test/setup.ts. Does the file exist?"
    assert _carrega_erro(tmp_path, mensagem) == ([], [], ["Segundo caso"])
    # um import de outro arquivo, que o teste não faz, também não é prova
    (tmp_path / "outro").mkdir()
    assert _carrega_erro(tmp_path / "outro", 'Failed to resolve import &quot;./alheio&quot; from &quot;src/x.ts&quot;.') == ([], [], ["Segundo caso"])


# cenario: sem relatório legível a prova fica não verificada
def test_sem_relatorio_legivel_a_prova_fica_nao_verificada(tmp_path):
    por_caso, feito = _confere(tmp_path, None)
    assert julgar(por_caso, feito["estados"], {"segundo caso": "Segundo caso"}) == ([], [], ["Segundo caso"])

    def estoura(comando, cwd, env, timeout):
        raise TimeoutError("passou do tempo")

    marcados = _rastro(tmp_path)["marked_tests"]
    por_caso = {"segundo caso": marcados["segundo caso"]}
    feito = conferir_vitest(tmp_path, lambda destino: "HEAD", por_caso, ["src/a.test.tsx"], "vitest run", executar=estoura)
    assert julgar(por_caso, feito["estados"], {"segundo caso": "Segundo caso"}) == ([], [], ["Segundo caso"])


# cenario: o node_modules do projeto é ligado à base sem ser copiado
def test_o_node_modules_do_projeto_e_ligado_a_base_sem_ser_copiado(tmp_path):
    projeto = tmp_path / "projeto"
    base = tmp_path / "base"
    for pasta in (projeto / "node_modules" / "pacote", projeto / "apps" / "web" / "node_modules" / "outro", base):
        pasta.mkdir(parents=True)
    (projeto / "node_modules" / "pacote" / "a.txt").write_text("a", encoding="utf-8")
    ligados = ligar_node_modules(projeto, base)
    assert sorted(_normal(item) for item in ligados) == ["apps/web/node_modules", "node_modules"]
    assert (base / "node_modules" / "pacote" / "a.txt").read_text(encoding="utf-8") == "a"
    # não é cópia: o que aparece depois no projeto aparece na base
    (projeto / "node_modules" / "pacote" / "depois.txt").write_text("b", encoding="utf-8")
    assert (base / "node_modules" / "pacote" / "depois.txt").exists()
    assert (base / "apps" / "web" / "node_modules" / "outro").is_dir()


# cenario: só o Vitest é conferido, outro runner continua não verificado
def test_so_o_vitest_e_conferido_outro_runner_continua_nao_verificado():
    assert usa_vitest("npx --no-install vitest run --reporter=junit --coverage") is True
    assert usa_vitest("npx jest --ci") is False
    assert usa_vitest("pytest") is False
    assert usa_vitest("") is False


# cenario: arquivo de teste ilegível não derruba a conferência
def test_arquivo_de_teste_ilegivel_nao_derruba_a_conferencia(tmp_path, monkeypatch):
    projeto = _projeto(tmp_path)
    marcados = _rastro(projeto)["marked_tests"]
    por_caso = {"segundo caso": marcados["segundo caso"]}
    relatorio = _junit('<testcase classname="src/a.test.tsx" name="src/a.test.tsx"><error message="Failed to resolve import &quot;./novo&quot;"/></testcase>')
    original = Path.read_text

    def le(self, *args, **kwargs):
        if self.name == "a.test.tsx" and self.parent == projeto / "src":
            raise PermissionError("sem acesso")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", le)
    feito = conferir_vitest(projeto, lambda destino: "HEAD", por_caso, [], "vitest run", executar=_executar_com(relatorio))
    assert julgar(por_caso, feito["estados"], {"segundo caso": "Segundo caso"}) == ([], [], ["Segundo caso"])
