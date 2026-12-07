"""A dimensão de interface só chama de e2e o caso que rodou na suíte de navegador."""
from sentrytest.adapters.case_specs import parse_cases
from sentrytest.application.cases import build_test_cases
from sentrytest.application.dimensions import _interface

DOC = """# Tela

## Prompt

Uma tela.

## Caso: caso de navegador

- **Requisito:** r
- **Camada:** frontend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** d
- **Quando:** q
- **Então:** e

## Caso: caso de componente

- **Requisito:** r
- **Camada:** frontend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** d
- **Quando:** q
- **Então:** e
"""

RASTRO = {"scenarios": [
    {"name": "caso de navegador", "tests": ["e2e/a.spec.ts"], "covered": True},
    {"name": "caso de componente", "tests": ["src/a.test.tsx"], "covered": True},
]}


def _casos(*, no_navegador: tuple[str, ...]):
    resultados = {nome: "passou" for nome in no_navegador}
    return build_test_cases(parse_cases(DOC), RASTRO, tests_ran=True, e2e_results=resultados)


def _so(casos, nome):
    return tuple(c for c in casos if c.name == nome)


# cenario: caso de interface coberto sem navegador não é chamado de e2e
def test_caso_coberto_sem_navegador_nao_e_chamado_de_e2e():
    casos = _so(_casos(no_navegador=()), "caso de componente")
    evidencia = _interface(casos)["evidence"]
    assert "teste de componente" in evidencia and "sem navegador" in evidencia
    assert "e2e" not in evidencia
    assert evidencia.startswith("1/1")


# cenario: caso de interface coberto na suíte de navegador continua e2e
def test_caso_coberto_na_suite_de_navegador_continua_e2e():
    casos = _so(_casos(no_navegador=("caso de navegador",)), "caso de navegador")
    assert _interface(casos)["evidence"] == "1/1 casos de interface com evidência de execução e2e"


# cenario: interface com os dois tipos de teste diz quantos são de cada
def test_interface_com_os_dois_tipos_diz_quantos_sao_de_cada():
    casos = _casos(no_navegador=("caso de navegador",))
    evidencia = _interface(casos)["evidence"]
    assert evidencia.startswith("2/2")
    assert "1 com evidência de navegador (e2e)" in evidencia
    assert "1 por teste de componente" in evidencia


# cenario: o caso que rodou na suíte de navegador leva a evidência de navegador
def test_o_caso_que_rodou_no_navegador_leva_a_evidencia_de_navegador():
    casos = _casos(no_navegador=("caso de navegador",))
    fontes = {c.name: {e.source for e in c.evidences} for c in casos}
    assert "navegador" in fontes["caso de navegador"]
    assert "navegador" not in fontes["caso de componente"]
