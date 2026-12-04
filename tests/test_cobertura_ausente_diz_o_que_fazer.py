"""Quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer."""
from sentrytest.application.analyze import _infrastructure_errors
from sentrytest.ports.inputs import CoverageData

AUSENTE = "arquivo de cobertura ausente"


def _mensagem(comando: str, declarado: str | None = None, erro: str = AUSENTE) -> str:
    cobertura = CoverageData(None, {}, error=erro)
    erros = _infrastructure_errors(None, cobertura, comando, "coverage.py", declarado)
    assert len(erros) == 1 and erros[0].stage == "leitura de cobertura"
    return erros[0].message


# cenario: sem coverage declarado a mensagem explica o que falta declarar
def test_sem_coverage_declarado_a_mensagem_explica_o_que_falta_declarar():
    mensagem = _mensagem("npx vitest run")
    assert "sentry.toml não declara [coverage]" in mensagem
    assert "path" in mensagem and "format" in mensagem


# cenario: com coverage declarado a mensagem cita o caminho que a suite nao gerou
def test_com_coverage_declarado_a_mensagem_cita_o_caminho():
    mensagem = _mensagem("npx jest", declarado="coverage/lcov.info")
    assert "coverage/lcov.info" in mensagem and "não gerou" in mensagem
    assert "não declara [coverage]" not in mensagem


# cenario: com vitest a mensagem cita o pacote e as opcoes
def test_com_vitest_a_mensagem_cita_o_pacote_e_as_opcoes():
    mensagem = _mensagem("npx --no-install vitest run --reporter=junit")
    assert "@vitest/coverage-v8" in mensagem and "--coverage" in mensagem and "lcov" in mensagem


# cenario: com jest a mensagem cita as opcoes
def test_com_jest_a_mensagem_cita_as_opcoes():
    mensagem = _mensagem("npx jest --ci")
    assert "--coverage" in mensagem and "--coverageReporters=lcov" in mensagem
    assert "vitest" not in mensagem.lower()


# cenario: com pytest a mensagem fala do coverage py
def test_com_pytest_a_mensagem_fala_do_coverage_py():
    mensagem = _mensagem("pytest")
    assert "coverage" in mensagem and "instalado" in mensagem
    assert "[coverage]" not in mensagem


# cenario: outro comando nao recebe dica de ferramenta
def test_outro_comando_nao_recebe_dica_de_ferramenta():
    mensagem = _mensagem("go test ./...")
    assert "sentry.toml não declara [coverage]" in mensagem
    assert not any(nome in mensagem for nome in ("vitest", "jest", "pytest"))


# cenario: a mensagem continua comecando por arquivo de cobertura ausente
def test_a_mensagem_continua_comecando_por_arquivo_de_cobertura_ausente():
    for comando, declarado in (("pytest", None), ("npx vitest run", None), ("npx jest", "coverage/lcov.info")):
        assert _mensagem(comando, declarado).startswith(AUSENTE)


# cenario: outro erro de cobertura nao e alterado
def test_outro_erro_de_cobertura_nao_e_alterado():
    erro = "formato de cobertura nao reconhecido em x.xml; declare [coverage] format em sentry.toml (aceitos: lcov)"
    assert _mensagem("npx vitest run", erro=erro) == erro
