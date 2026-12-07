"""Com [coverage] path declarado, o cache lê a cópia da cobertura guardada com a execução, nunca o arquivo compartilhado."""
from __future__ import annotations

import json
from pathlib import Path

from sentrytest.adapters.local_tools import SuiteAdapter
from sentrytest.application.analyze import analyze
from sentrytest.domain import models
from sentrytest.ports import inputs
from test_cache import COBERTURA, _projeto

OUTRA = json.dumps({"totals": {"percent_covered": 10.0},
                    "files": {"app.py": {"summary": {"percent_covered": 10.0}, "executed_lines": [], "missing_lines": [1, 2, 4, 5]}}})


def _com_cobertura_declarada(root: Path) -> Path:
    (root / "sentry.toml").write_text('[coverage]\npath = ".sentry/runs/coverage/cobertura.json"\nformat = "coverage.py"\n', encoding="utf-8")
    return root / ".sentry" / "runs" / "coverage" / "cobertura.json"


def _suite_que_grava_o_declarado(monkeypatch, declarado: Path) -> list[int]:
    chamadas: list[int] = []

    def executar(self, coverage_file: Path, timeout_seconds: int = 300):
        chamadas.append(1)
        declarado.parent.mkdir(parents=True, exist_ok=True)
        declarado.write_text(COBERTURA, encoding="utf-8")
        return inputs.TestExecution("pytest", passed=2, output="2 passed",
                                    status=models.TestStatus.COVERED, duration_seconds=1.0), 87.5

    monkeypatch.setattr(SuiteAdapter, "run", executar)
    return chamadas


# cenario: o cache lê a cópia guardada mesmo com o arquivo declarado apagado
def test_o_cache_le_a_copia_guardada_mesmo_com_o_declarado_apagado(tmp_path, monkeypatch):
    _projeto(tmp_path)
    declarado = _com_cobertura_declarada(tmp_path)
    chamadas = _suite_que_grava_o_declarado(monkeypatch, declarado)
    primeira = analyze(tmp_path, run_tests=True)
    declarado.unlink()
    segunda = analyze(tmp_path, run_tests=True)
    assert len(chamadas) == 1
    assert segunda.configuration["from_cache"] is True
    assert segunda.configuration["coverage"]["error"] is None
    assert segunda.configuration["coverage"]["changed_percent"] == primeira.configuration["coverage"]["changed_percent"]
    assert segunda.verdict.status == primeira.verdict.status


# cenario: o cache usa a cobertura da execução e não a do arquivo declarado de agora
def test_o_cache_usa_a_cobertura_da_execucao_e_nao_a_do_declarado_de_agora(tmp_path, monkeypatch):
    _projeto(tmp_path)
    declarado = _com_cobertura_declarada(tmp_path)
    _suite_que_grava_o_declarado(monkeypatch, declarado)
    primeira = analyze(tmp_path, run_tests=True)
    declarado.write_text(OUTRA, encoding="utf-8")
    segunda = analyze(tmp_path, run_tests=True)
    assert segunda.configuration["from_cache"] is True
    assert segunda.configuration["coverage"]["global_percent"] == primeira.configuration["coverage"]["global_percent"] == 87.5


# cenario: sem a cópia da cobertura o cache não acerta e a suíte roda de novo
def test_sem_a_copia_da_cobertura_o_cache_nao_acerta(tmp_path, monkeypatch):
    _projeto(tmp_path)
    declarado = _com_cobertura_declarada(tmp_path)
    chamadas = _suite_que_grava_o_declarado(monkeypatch, declarado)
    primeira = analyze(tmp_path, run_tests=True)
    for copia in (tmp_path / ".sentry" / "runs").glob(f"{primeira.id}-coverage-declarada*"):
        copia.unlink()
    declarado.unlink()
    segunda = analyze(tmp_path, run_tests=True)
    assert len(chamadas) == 2
    assert segunda.configuration["from_cache"] is False
    assert segunda.configuration["coverage"]["error"] is None


# cenario: falha ao guardar a cópia não derruba a análise
def test_falha_ao_guardar_a_copia_nao_derruba_a_analise(tmp_path, monkeypatch):
    from sentrytest.application import analyze as modulo

    _projeto(tmp_path)
    declarado = _com_cobertura_declarada(tmp_path)
    chamadas = _suite_que_grava_o_declarado(monkeypatch, declarado)

    def nega(origem, destino):
        raise OSError("sem espaço")

    monkeypatch.setattr(modulo.shutil, "copyfile", nega)
    primeira = analyze(tmp_path, run_tests=True)
    assert primeira.configuration["coverage"]["error"] is None
    segunda = analyze(tmp_path, run_tests=True)
    assert len(chamadas) == 2
    assert segunda.configuration["from_cache"] is False
