"""Linha executada com ramo nunca percorrido não conta como executada na cobertura alterada."""
from pathlib import Path

from sentrytest.adapters.local_tools import CoverageAdapter
from sentrytest.application.coverage_context import calculate_changed_coverage
from sentrytest.ports.inputs import GitChange

COM_RAMO_PERDIDO = """TN:
SF:src/app.js
DA:1,1
DA:2,3
DA:3,2
BRDA:2,0,0,0
BRDA:2,0,1,5
BRDA:3,1,0,2
end_of_record
"""

COM_RAMO_NAO_AVALIADO = """SF:src/app.js
DA:1,1
DA:2,3
BRDA:2,0,0,-
end_of_record
"""

SEM_RAMOS = """SF:src/app.js
DA:1,1
DA:2,0
DA:3,4
end_of_record
"""


def _le(tmp_path: Path, texto: str):
    arquivo = tmp_path / "lcov.info"
    arquivo.write_text(texto, encoding="utf-8")
    return CoverageAdapter().read(arquivo, "lcov")


# cenario: linha executada com ramo nunca percorrido não conta como executada
def test_linha_executada_com_ramo_nunca_percorrido_nao_conta_como_executada(tmp_path):
    cobertura = _le(tmp_path, COM_RAMO_PERDIDO)
    assert cobertura.executed_lines["src/app.js"] == (1, 3)


# cenario: ramo nunca avaliado, marcado com traço, também conta como não percorrido
def test_ramo_nunca_avaliado_marcado_com_traco_tambem_conta(tmp_path):
    cobertura = _le(tmp_path, COM_RAMO_NAO_AVALIADO)
    assert cobertura.executed_lines["src/app.js"] == (1,)


# cenario: a cobertura alterada cai quando a linha alterada tem ramo não percorrido
def test_a_cobertura_alterada_cai_quando_a_linha_alterada_tem_ramo_nao_percorrido(tmp_path):
    cobertura = _le(tmp_path, COM_RAMO_PERDIDO)
    mudanca = GitChange("head", "base", ("src/app.js",), changed_lines={"src/app.js": (2, 3)})
    assert calculate_changed_coverage(mudanca, cobertura).changed_percent == 50.0


# cenario: a cobertura global e a por arquivo continuam por linha
def test_a_cobertura_global_e_a_por_arquivo_continuam_por_linha(tmp_path):
    cobertura = _le(tmp_path, COM_RAMO_PERDIDO)
    assert cobertura.files["src/app.js"] == 100.0
    assert cobertura.global_percent == 100.0
    assert cobertura.measured_lines["src/app.js"] == (1, 2, 3)


# cenario: lcov sem ramos continua lido como antes
def test_lcov_sem_ramos_continua_lido_como_antes(tmp_path):
    cobertura = _le(tmp_path, SEM_RAMOS)
    assert cobertura.executed_lines["src/app.js"] == (1, 3)
    assert cobertura.files["src/app.js"] == (2 / 3) * 100
