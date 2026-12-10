"""O teste de um caso novo ou alterado só prova a mudança se falhava com o código de antes dela.

Para cada caso cujo teste (Python, pytest) a mudança escreveu ou alterou, o teste roda de novo contra a versão
do código anterior à mudança. Falhou lá: prova. Passou lá: não prova nada, o código antigo já fazia aquilo.
O que não dá para conferir (outro runner, falha de ambiente, base ilegível) consta como não verificado.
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
from .falha_antes_runners import (RELATORIO_XML, _IMPORT_PERDIDO as _import_perdido, conferir_runner, detectar_executor,
                                   conferir_django, estados_vitest, executar, executor_do_teste, falha_de_ambiente_python,
                                   falha_de_import_do_teste, ligar_node_modules, python_do_projeto)  # noqa: F401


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


_JS_IT = re.compile(r"""^[ \t]*(?:it|test)(?:\.(?:only|skip|concurrent))?\(\s*(['"`])((?:\\.|(?!\1).)*)\1""")


def _intervalo_js(texto: str, teste: dict) -> tuple[int, int] | None:
    """As linhas do `it('titulo', ...)` do teste: do marcador ate o fecho no mesmo recuo (1-indexado, inclusivo)."""
    linhas = texto.split("\n")
    for i in range((teste.get("line") or 1) - 1, len(linhas)):
        achada = _JS_IT.match(linhas[i])
        if achada and achada.group(2) == teste["function"]:
            recuo = len(linhas[i]) - len(linhas[i].lstrip())
            if linhas[i].rstrip().endswith(");"):
                return teste["line"], i + 1
            for k in range(i + 1, len(linhas)):
                depois = linhas[k].lstrip()
                if depois and depois[0] in "})" and len(linhas[k]) - len(depois) <= recuo:
                    return teste["line"], k + 1
            return teste["line"], len(linhas)
    return None


_JAVA_METODO = re.compile(r"^\s*(?:public\s+|protected\s+|private\s+)?(?:static\s+)?(?:final\s+)?void\s+(\w+)\s*\(")


def _intervalo_java(texto: str, teste: dict) -> tuple[int, int] | None:
    """As linhas do método de teste: do marcador até a chave que fecha o método (1-indexado, inclusivo)."""
    linhas = texto.split("\n")
    for i in range((teste.get("line") or 1) - 1, len(linhas)):
        achada = _JAVA_METODO.match(linhas[i])
        if achada and achada.group(1) == teste["function"]:
            nivel, abriu = 0, False
            for k in range(i, len(linhas)):
                for letra in linhas[k]:
                    if letra == "{":
                        nivel, abriu = nivel + 1, True
                    elif letra == "}":
                        nivel -= 1
                if abriu and nivel <= 0:
                    return teste["line"], k + 1
            return teste["line"], len(linhas)
    return None


def _metodo_de_classe(texto: str, teste: dict) -> tuple[str | None, tuple[int, int] | None]:
    """A classe e as linhas do método de teste que o marcador aponta (unittest, Django TestCase, classe do pytest)."""
    try:
        arvore = ast.parse(texto)
    except SyntaxError:
        return None, None
    achado = None
    for classe in arvore.body:
        if not isinstance(classe, ast.ClassDef):
            continue
        for no in classe.body:
            if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)) and no.name == teste["function"]:
                inicio = min([no.lineno, *(d.lineno for d in no.decorator_list)])
                if inicio >= (teste.get("line") or 1) and (achado is None or inicio < achado[1][0]):
                    achado = (classe.name, (inicio, no.end_lineno or no.lineno))
    return achado if achado else (None, None)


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
            if teste.get("kind") == "js":
                intervalo = _intervalo_js(texto, teste)
            elif teste.get("kind") == "java":
                intervalo = _intervalo_java(texto, teste)
            else:
                intervalo = _funcoes(texto).get(teste["function"])
                if intervalo is None:
                    classe, intervalo = _metodo_de_classe(texto, teste)
                    if classe:
                        teste = {**teste, "classe": classe}
            if intervalo is None:
                inverificaveis.add(caso)  # função aninhada ou método que não dá para achar: não há como rodar só ele
                continue
            inicio = min(intervalo[0], teste.get("line") or intervalo[0])
            if any(inicio <= linha <= intervalo[1] for linha in linhas):
                por_caso.setdefault(caso, []).append(teste)
    return por_caso, inverificaveis


def _mesmo_arquivo(nome_no_relatorio: str, caminho: str) -> bool:
    """O erro de coleta do pytest dá o nome do arquivo com pontos (`pacote.test_x`)."""
    dotado = _normal(caminho)[:-3].replace("/", ".") if caminho.endswith(".py") else _normal(caminho).replace("/", ".")
    nome = nome_no_relatorio.replace("/", ".").removesuffix(".py")
    return bool(nome) and (dotado == nome or dotado.endswith("." + nome) or nome.endswith("." + dotado))


def _texto_da_falha(caso) -> str:
    achado = caso.find("failure") if caso.find("failure") is not None else caso.find("error")
    return "" if achado is None else (achado.get("message") or "") + "\n" + (achado.text or "")


def _estados(relatorio: Path, testes: list[dict], projeto: Path | None = None) -> dict[tuple[str, str], str | None]:
    """Resultado de cada teste no relatório: falhou, passou, pulou; None quando não dá para saber.

    Com `projeto`, a falha de ambiente (biblioteca que falta neste Python, Django sem configuração) vira dúvida.
    """
    try:
        raiz = ET.parse(relatorio).getroot()
    except (ET.ParseError, OSError):
        return {(t["path"], t["function"]): None for t in testes}
    casos = list(raiz.iter("testcase"))
    com_falha = [c for c in casos if c.find("error") is not None or c.find("failure") is not None]
    sem_classe = [c for c in com_falha if not c.get("classname")]      # erro de coleta: o arquivo nem carregou
    estados = {}
    for teste in testes:
        modulo = Path(teste["path"]).stem
        dono = teste.get("classe") or modulo
        achados = [c for c in casos
                   if (c.get("classname") or "").rsplit(".", 1)[-1] == dono
                   and ((c.get("name") or "") == teste["function"] or (c.get("name") or "").startswith(teste["function"] + "["))]
        falhas = [c for c in achados if c.find("failure") is not None or c.find("error") is not None]
        if falhas:
            valem = [c for c in falhas if not falha_de_ambiente_python(_texto_da_falha(c), projeto)]
            estados[(teste["path"], teste["function"])] = "falhou" if valem else None
        elif achados and all(c.find("skipped") is not None for c in achados):
            estados[(teste["path"], teste["function"])] = "pulou"
        elif achados:
            estados[(teste["path"], teste["function"])] = "passou"
        else:
            # nem rodou: se o arquivo dele nem carregou porque importa algo do projeto que a base não tem, conta como falha;
            # arquivo que não carregou por falta de biblioteca neste Python, ou outro arquivo que falhou, é dúvida
            do_arquivo = [c for c in sem_classe if _mesmo_arquivo(c.get("name") or "", teste["path"])]
            valem = [c for c in do_arquivo if not falha_de_ambiente_python(_texto_da_falha(c), projeto)]
            estados[(teste["path"], teste["function"])] = "falhou" if valem else None
    return estados


def conferir(root: Path, extrair_base, por_caso: dict[str, list[dict]], arquivos_de_teste: list[str],
             timeout: int = 180) -> dict | None:
    """Roda os testes tocados contra a base. `extrair_base(destino)` devolve o nome da base ou None."""
    testes = [t for ts in por_caso.values() for t in ts]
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
        pythonpath = os.pathsep.join(p for p in (str(destino / "src"), str(destino), os.environ.get("PYTHONPATH", "")) if p)
        python = python_do_projeto(root)
        # Um pytest por arquivo de teste: quando um arquivo pedido por id não carrega, o pytest aborta a rodada inteira.
        por_arquivo: dict[str, list[dict]] = {}
        for teste in testes:
            por_arquivo.setdefault(_normal(teste["path"]), []).append(teste)
        estados: dict[tuple[str, str], str | None] = {}
        for numero, (arquivo, deste) in enumerate(sorted(por_arquivo.items())):
            relatorio = destino / f".sentry-base-junit-{numero}.xml"
            ids = sorted({f"{arquivo}::" + (f"{t['classe']}::" if t.get("classe") else "") + t["function"] for t in deste})
            try:
                subprocess.run([python, "-m", "pytest", "-p", "no:cacheprovider", "-q", "--continue-on-collection-errors",
                                "--junitxml", str(relatorio), *ids],
                               cwd=destino, env={**_suite_env(), "PYTHONPATH": pythonpath}, capture_output=True, timeout=timeout)
            except (OSError, subprocess.TimeoutExpired):
                estados.update({(t["path"], t["function"]): None for t in deste})
                continue
            estados.update(_estados(relatorio, deste, root))
        return {"base": base, "estados": estados}


# --- os outros executores (Vitest, Jest, Playwright, Maven, Gradle) ---------------------------------------------
# O trabalho está em `falha_antes_runners`; estes nomes ficam por compatibilidade.

RELATORIO_BASE = RELATORIO_XML


def usa_vitest(comando: str) -> bool:
    return "vitest" in (comando or "").lower()


_IMPORT_PERDIDO = _import_perdido
_falha_de_import_do_teste = falha_de_import_do_teste
_estados_vitest = estados_vitest
_executar = executar


def conferir_vitest(root: Path, extrair_base, por_caso: dict[str, list[dict]], arquivos_de_teste: list[str],
                    comando: str, timeout: int = 300, executar=_executar) -> dict | None:
    """Roda os arquivos de teste tocados contra a base, com o node_modules do projeto ligado, e lê o JUnit."""
    return conferir_runner(root, extrair_base, por_caso, arquivos_de_teste, "vitest", timeout, executar)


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
