"""Uma seção vazia no CASES.md não pode engolir o título seguinte."""
from sentrytest.adapters.case_specs import parse_cases

CASO = """## Caso: soma dois numeros

- **Requisito:** somar
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** dois números
- **Quando:** a soma roda
- **Então:** devolve o total
"""


# cenario: secao vazia nao engole o caso seguinte
def test_secao_vazia_nao_engole_o_caso_seguinte():
    documento = parse_cases("# Soma\n\n## Prompt\n\nsomar\n\n## Campos\n\n" + CASO)
    assert [caso.name for caso in documento.cases] == ["soma dois numeros"]
    assert documento.fields == () and documento.prompt == "somar"


# cenario: prompt vazio nao engole os campos
def test_prompt_vazio_nao_engole_os_campos():
    documento = parse_cases("# Soma\n\n## Prompt\n\n## Campos\n\n- **total**: inteiro — a soma\n\n" + CASO)
    assert documento.prompt == ""
    assert [campo.name for campo in documento.fields] == ["total"]
    assert [caso.name for caso in documento.cases] == ["soma dois numeros"]
