"""Um caso só tem prova quando o teste dele rodou: o que ficou sem teste, ou com teste que não rodou."""
from __future__ import annotations

from pathlib import Path

from ..domain.models import TestStatus
from .cases import _normalize


def casos_pulados(marked_tests: dict[str, list[dict]], skipped_names: tuple[str, ...]) -> frozenset[str]:
    """Os casos de Python cujos testes (todos) o runner pulou. Sem relatorio por teste, nenhum: nao se afirma o que nao se leu."""
    if not skipped_names:
        return frozenset()
    pulados = [tuple(item.split("::", 1)) for item in skipped_names]

    def pulado(teste: dict) -> bool:
        modulo = Path(teste["path"]).stem
        return any(classe.rsplit(".", 1)[-1] == modulo and nome == teste["function"] for classe, nome in pulados)

    return frozenset(caso for caso, testes in marked_tests.items() if testes and all(pulado(t) for t in testes))


def sem_prova(test_cases: tuple, traceability: dict, de_proposito) -> list[str]:
    """Os casos que constam como nao executados sem que o Sentry tenha decidido nao roda-los (`de_proposito`)."""
    testes = {_normalize(item["name"]): item.get("tests", []) for item in traceability.get("scenarios", [])}
    return [caso.name for caso in test_cases
            if caso.status == TestStatus.NOT_RUN
            and not (testes.get(_normalize(caso.name)) and all(de_proposito(p) for p in testes[_normalize(caso.name)]))]
