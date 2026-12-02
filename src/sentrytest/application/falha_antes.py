"""O teste de um caso novo ou alterado só prova a mudança se falhava com o código de antes dela.

Para cada caso cujo teste (Python, pytest) a mudança escreveu ou alterou, o teste roda de novo contra a versão
do código anterior à mudança. Falhou lá: prova. Passou lá: não prova nada, o código antigo já fazia aquilo.
O que não dá para conferir (outro runner, método de classe, base ilegível) consta como não verificado.
"""
from __future__ import annotations

import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from ..adapters.local_tools import _suite_env
from .context import _failing_tests


def _normal(caminho: str) -> str:
    return caminho.replace("\\", "/")


def _funcoes(texto: str) -> dict[str, tuple[int, int]]:
    """As funções de nível de módulo: nome -> (primeira linha, com decoradores, e última)."""
    try:
        arvore = ast.parse(texto)
    except SyntaxError:
        return {}
    funcoes = {}
    for no in arvore.body:
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funcoes[no.name] = (min([no.lineno, *(d.lineno for d in no.decorator_list)]), no.end_lineno or no.lineno)
    return funcoes


def testes_tocados(root: Path, marked_tests: dict[str, list[dict]], changed_lines: dict[str, tuple[int, ...]],
                   preservados: set[str]) -> tuple[dict[str, list[dict]], set[str]]:
    """Os testes (por caso) que a mudança escreveu ou alterou, e os casos cujo teste mudou mas não dá para conferir."""
    alterados = {_normal(nome): set(linhas) for nome, linhas in changed_lines.items()}
    por_caso: dict[str, list[dict]] = {}
    inverificaveis: set[str] = set()
    for caso, testes in marked_tests.items():
        if caso in preservados:
            continue
        for teste in testes:
            linhas = alterados.get(_normal(teste["path"]))
            if not linhas:
                continue
            try:
                texto = (root / teste["path"]).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            intervalo = _funcoes(texto).get(teste["function"])
            if intervalo is None:
                inverificaveis.add(caso)  # método de classe ou função aninhada: não há como rodar só ele
                continue
            inicio = min(intervalo[0], teste.get("line") or intervalo[0])
            if any(inicio <= linha <= intervalo[1] for linha in linhas):
                por_caso.setdefault(caso, []).append(teste)
    return por_caso, inverificaveis


def _estados(relatorio: Path, testes: list[dict]) -> dict[tuple[str, str], str | None]:
    """Resultado de cada teste no relatório: falhou, passou, pulou; None quando não dá para saber."""
    try:
        raiz = ET.parse(relatorio).getroot()
    except (ET.ParseError, OSError):
        return {(t["path"], t["function"]): None for t in testes}
    casos = list(raiz.iter("testcase"))
    com_erro_de_coleta = any(c.find("error") is not None or c.find("failure") is not None for c in casos)
    estados = {}
    for teste in testes:
        modulo = Path(teste["path"]).stem
        achados = [c for c in casos
                   if (c.get("classname") or "").rsplit(".", 1)[-1] == modulo
                   and ((c.get("name") or "") == teste["function"] or (c.get("name") or "").startswith(teste["function"] + "["))]
        if any(c.find("failure") is not None or c.find("error") is not None for c in achados):
            estados[(teste["path"], teste["function"])] = "falhou"
        elif achados and all(c.find("skipped") is not None for c in achados):
            estados[(teste["path"], teste["function"])] = "pulou"
        elif achados:
            estados[(teste["path"], teste["function"])] = "passou"
        else:
            # nem rodou: o arquivo nem carregou (importa algo que a base não tem) conta como falha; sem erro nenhum, é dúvida
            estados[(teste["path"], teste["function"])] = "falhou" if com_erro_de_coleta else None
    return estados


def conferir(root: Path, extrair_base, por_caso: dict[str, list[dict]], arquivos_de_teste: list[str],
             timeout: int = 180) -> dict | None:
    """Roda os testes tocados contra a base. `extrair_base(destino)` devolve o nome da base ou None."""
    testes = [t for ts in por_caso.values() for t in ts]
    ids = sorted({f"{_normal(t['path'])}::{t['function']}" for t in testes})
    with tempfile.TemporaryDirectory(prefix="sentry-base-") as pasta:
        destino = Path(pasta)
        base = extrair_base(destino)
        if base is None:
            return None
        for rel in arquivos_de_teste:
            origem = root / rel
            if origem.is_file():
                (destino / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(origem, destino / rel)
        relatorio = destino / ".sentry-base-junit.xml"
        pythonpath = os.pathsep.join(p for p in (str(destino / "src"), str(destino), os.environ.get("PYTHONPATH", "")) if p)
        try:
            subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--junitxml", str(relatorio), *ids],
                           cwd=destino, env={**_suite_env(), "PYTHONPATH": pythonpath}, capture_output=True, timeout=timeout)
        except (OSError, subprocess.TimeoutExpired):
            return {"base": base, "estados": {(t["path"], t["function"]): None for t in testes}}
        return {"base": base, "estados": _estados(relatorio, testes)}


def julgar(por_caso: dict[str, list[dict]], estados: dict, nomes: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    """(provados, ja passavam, nao verificados), pelos nomes dos casos."""
    provados, ja_passavam, duvida = [], [], []
    for caso, testes in sorted(por_caso.items()):
        situacao = [estados.get((t["path"], t["function"])) for t in testes]
        nome = nomes.get(caso, caso)
        if "falhou" in situacao:
            provados.append(nome)
        elif situacao and all(s in ("passou", "pulou") for s in situacao):
            ja_passavam.append(nome)
        else:
            duvida.append(nome)
    return provados, ja_passavam, duvida


# --- de quem é a culpa de cada teste que falha ------------------------------------------------------------------

_ID_SIMPLES = re.compile(r"^(?P<arquivo>[^:\[\]]+\.py)::(?P<funcao>[A-Za-z_]\w*)$")
_LIMITE_DE_FALHAS = 50


def ids_de_falhas(saida: str) -> list[str]:
    """Os nomes dos testes que a saída do pytest deu como falhos."""
    return _failing_tests({"output": saida})


def conferir_falhas(root: Path, extrair_base, ids: list[str], timeout: int = 180) -> dict | None:
    """Roda os testes que falharam contra a base, só com os testes da própria base. `extrair_base(destino)` devolve a base ou None.

    Estado de cada id: `falhou` (já falhava), `passou`, `novo` (o teste não existia na base), ou None (sem como saber).
    """
    simples = {i: _ID_SIMPLES.match(_normal(i)) for i in ids[:_LIMITE_DE_FALHAS]}
    with tempfile.TemporaryDirectory(prefix="sentry-base-") as pasta:
        destino = Path(pasta)
        base = extrair_base(destino)
        if base is None:
            return None
        estados: dict[str, str | None] = {}
        a_rodar = []
        for identificador, achado in simples.items():
            if achado is None:
                continue
            arquivo = destino / achado["arquivo"]
            try:
                existe = arquivo.is_file() and achado["funcao"] in _funcoes(arquivo.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError):
                existe = False
            if existe:
                a_rodar.append({"id": identificador, "path": achado["arquivo"], "function": achado["funcao"]})
            else:
                estados[identificador] = "novo"
        if a_rodar:
            relatorio = destino / ".sentry-base-junit.xml"
            pythonpath = os.pathsep.join(p for p in (str(destino / "src"), str(destino), os.environ.get("PYTHONPATH", "")) if p)
            comando = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--junitxml", str(relatorio),
                       *sorted({f"{t['path']}::{t['function']}" for t in a_rodar})]
            try:
                subprocess.run(comando, cwd=destino, env={**_suite_env(), "PYTHONPATH": pythonpath}, capture_output=True, timeout=timeout)
                lidos = _estados(relatorio, a_rodar)
            except (OSError, subprocess.TimeoutExpired):
                lidos = {}
            for teste in a_rodar:
                estados[teste["id"]] = lidos.get((teste["path"], teste["function"]))
        return {"base": base, "estados": estados}


def classificar_falhas(ids: list[str], estados: dict[str, str | None]) -> tuple[list[str], list[str], list[str]]:
    """(já falhavam antes, quebrados por esta mudança, não verificados)."""
    antigos, quebrados, duvida = [], [], []
    for identificador in ids:
        estado = estados.get(identificador)
        if estado == "falhou":
            antigos.append(identificador)
        elif estado in ("passou", "novo"):
            quebrados.append(identificador)
        else:
            duvida.append(identificador)
    return antigos, quebrados, duvida
