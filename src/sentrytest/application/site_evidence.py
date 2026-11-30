"""A prova de uma mudança que é só no site.

Não há cobertura de linha para o site: quando a análise deixa a pasta dele de fora, uma mudança só nele não
tem número nenhum e saía sempre `inconclusivo`, mesmo com os testes de navegador passando. Aqui a prova são
os casos da própria mudança. Exigir spec nova ou alterada é o que impede teste antigo passando de aprovar
uma novidade que ninguém testou. Isto não afirma que toda linha alterada foi executada, e o relatório diz.
"""
from __future__ import annotations

from fnmatch import fnmatch
from pathlib import Path

from ..domain.models import TestStatus
from .cases import _normalize
from .impact import SOURCE_EXTENSIONS


def site_files(all_files: tuple[str, ...], analyzed_files: tuple[str, ...], e2e_dir: str | None) -> tuple[str, ...]:
    """Os arquivos do site, se a mudança é só nele; senão, vazio.

    "Só no site": há arquivo alterado na pasta em que a suíte de navegador roda, fora do escopo da análise, e
    nenhum código dentro do escopo. Havendo código medido, quem julga continua sendo a cobertura.
    """
    folder = (e2e_dir or "").replace("\\", "/").strip("/")
    if not folder or folder == ".":
        return ()
    if any(name.lower().endswith(tuple(SOURCE_EXTENSIONS)) for name in analyzed_files):
        return ()
    analyzed = set(analyzed_files)
    return tuple(name for name in all_files
                 if name not in analyzed and name.replace("\\", "/").startswith(folder + "/"))


def browser_needed(changed: tuple[str, ...], e2e_dir: str | None, affected_by, own_specs: list[tuple[str, tuple]]) -> bool:
    """A suíte de navegador precisa rodar nesta mudança?

    Só se pula quando o projeto declara `[e2e] affected_by` (o que, fora da pasta do site, afeta os testes de
    navegador) e dá para afirmar que a mudança não toca nem o site nem esses arquivos, nem mexe numa spec com
    caso de navegador. Sem a lista, sem mudança a olhar ou na dúvida, roda.
    """
    folder = (e2e_dir or "").replace("\\", "/").strip("/")
    if not affected_by or not changed or not folder or folder == ".":
        return True
    for name in (item.replace("\\", "/") for item in changed):
        if name.startswith(folder + "/") or any(fnmatch(name, pattern) for pattern in affected_by):
            return True
    return any(case.layer.strip().casefold() == "frontend" or case.test_type.strip().casefold() == "e2e"
               for _, cases in own_specs for case in cases)


def site_test_files(root: Path, patterns, command_args: list[str]) -> tuple[str, ...]:
    """Os testes de Python que bastam numa mudança só no site, ou vazio para rodar a suíte inteira.

    `patterns` é o `[e2e] site_tests` do projeto: o Sentry não adivinha quais testes leem o site. Sem a lista,
    sem arquivo que case com ela, ou com o comando já apontando arquivos ou pastas (acrescentar outros não
    reduziria nada), roda tudo.
    """
    if not patterns or any((root / arg.split("::")[0]).exists() for arg in command_args if not arg.startswith("-")):
        return ()
    found = {path.relative_to(root).as_posix() for pattern in patterns for path in root.glob(pattern) if path.is_file()}
    if any(" " in name for name in found):
        return ()
    return tuple(sorted(found))


def judge(own_specs: list[tuple[str, tuple]], test_cases: tuple, e2e_results: dict[str, str], e2e_execution) -> dict:
    """`own_specs` são as specs que a mudança criou ou alterou, cada uma com os casos dela."""
    names = [slug for slug, _ in own_specs]

    def unproven(reason: str) -> dict:
        return {"proven": False, "reason": reason, "specs": names, "cases": 0}

    if e2e_execution is None or e2e_execution.infrastructure_error:
        return unproven("os testes de navegador não rodaram")
    if e2e_execution.failed:
        return unproven("há teste de navegador falhando")
    declared = [case for _, cases in own_specs for case in cases]
    if not declared:
        return unproven("a mudança não criou nem alterou nenhuma spec: crie a spec dela com `sentry new`, "
                        "com os casos do que mudou")
    by_name = {_normalize(case.name): case for case in test_cases}
    browser = 0
    pending = []
    for case in declared:
        result = by_name.get(_normalize(case.name))
        if result is None or result.status != TestStatus.COVERED:
            pending.append(case.name)
            continue
        if result.layer.value == "frontend" or result.test_type.value == "e2e":
            # o resultado do próprio teste: a suíte passar não prova que o teste deste caso rodou
            if e2e_results.get(_normalize(case.name)) == "passou":
                browser += 1
            else:
                pending.append(case.name)
    if pending:
        return unproven(f"caso(s) sem teste que tenha rodado e passado: {', '.join(pending[:5])}")
    if not browser:
        return unproven("a spec da mudança não tem nenhum caso testado no navegador")
    return {"proven": True, "reason": None, "specs": names, "cases": browser}
