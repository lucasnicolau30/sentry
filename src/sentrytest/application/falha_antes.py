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
            intervalo = _intervalo_js(texto, teste) if teste.get("kind") == "js" else _funcoes(texto).get(teste["function"])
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


# --- o mesmo para Vitest ---------------------------------------------------------------------------------------

RELATORIO_BASE = ".sentry-base-junit.xml"


def usa_vitest(comando: str) -> bool:
    return "vitest" in (comando or "").lower()


def ligar_node_modules(root: Path, destino: Path) -> list[str]:
    """Liga cada `node_modules` do projeto (ate tres niveis, fora de outro node_modules) ao mesmo caminho da base.

    Atalho, nao copia: o Vitest da base usa as dependencias ja instaladas. Junction no Windows, link simbolico no resto.
    """
    ligados: list[str] = []
    for caminho in sorted(root.glob("node_modules")) + sorted(root.glob("*/node_modules")) + sorted(root.glob("*/*/node_modules")):
        rel = caminho.relative_to(root)
        if "node_modules" in rel.parts[:-1] or not caminho.is_dir():
            continue
        alvo = destino / rel
        if alvo.exists():
            continue
        alvo.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(caminho, alvo, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                continue
            r = subprocess.run(["cmd", "/c", "mklink", "/J", str(alvo), str(caminho)], capture_output=True)
            if r.returncode != 0:
                continue
        ligados.append(rel.as_posix())
    return ligados


_IMPORT_PERDIDO = (re.compile(r"""Failed to resolve import ["']([^"']+)["']"""),
                   re.compile(r"""Cannot find module ["']([^"']+)["']"""))


def _falha_de_import_do_teste(erros: list[str], texto: str) -> bool:
    """O arquivo nao carregou porque importa algo que a base nao tem, e o import e' do proprio teste.

    Qualquer outro erro de carga (arquivo de setup da configuracao, dependencia, configuracao) e' problema do
    ambiente da base: nao prova a mudanca, e afirmar o contrario aprovaria uma mudanca sem prova nenhuma.
    """
    for erro in erros:
        for padrao in _IMPORT_PERDIDO:
            for achado in padrao.findall(erro):
                if f"'{achado}'" in texto or f'"{achado}"' in texto:
                    return True
    return False


def _estados_vitest(relatorio: Path, testes: list[dict], textos: dict[str, str] | None = None) -> dict[tuple[str, str], str | None]:
    """Resultado de cada teste no JUnit do Vitest (`name` e' `grupo > titulo`); None quando nao da para saber."""
    textos = textos or {}
    try:
        raiz = ET.parse(relatorio).getroot()
    except (ET.ParseError, OSError):
        return {(t["path"], t["function"]): None for t in testes}
    casos = list(raiz.iter("testcase"))
    estados: dict[tuple[str, str], str | None] = {}
    for teste in testes:
        arquivo = _normal(teste["path"])
        do_arquivo = [c for c in casos if _normal(c.get("classname") or "") == arquivo]
        achados = [c for c in do_arquivo if (c.get("name") or "") == teste["function"]
                   or (c.get("name") or "").endswith(" > " + teste["function"])]
        com_erro = lambda lista: any(c.find("failure") is not None or c.find("error") is not None for c in lista)
        if achados and com_erro(achados):
            estados[(teste["path"], teste["function"])] = "falhou"
        elif achados and all(c.find("skipped") is not None for c in achados):
            estados[(teste["path"], teste["function"])] = "pulou"
        elif achados:
            estados[(teste["path"], teste["function"])] = "passou"
        else:
            # nem rodou: so' e' falha se o arquivo importa algo que a base nao tem; erro de ambiente ou nenhum erro, e' duvida
            erros = [(e.get("message") or "") + " " + (e.text or "")
                     for c in do_arquivo for e in (c.find("failure"), c.find("error")) if e is not None]
            estados[(teste["path"], teste["function"])] = "falhou" if _falha_de_import_do_teste(erros, textos.get(arquivo, "")) else None
    return estados


def _executar(comando: list[str], cwd: Path, env: dict, timeout: int) -> None:
    subprocess.run(comando, cwd=cwd, env=env, capture_output=True, timeout=timeout, shell=(os.name == "nt"))


def conferir_vitest(root: Path, extrair_base, por_caso: dict[str, list[dict]], arquivos_de_teste: list[str],
                    comando: str, timeout: int = 300, executar=_executar) -> dict | None:
    """Roda os arquivos de teste tocados contra a base, com o node_modules do projeto ligado, e le o JUnit."""
    testes = [t for ts in por_caso.values() for t in ts]
    arquivos = sorted({_normal(t["path"]) for t in testes})
    with tempfile.TemporaryDirectory(prefix="sentry-base-") as pasta:
        # caminho longo: o Vite nao reconhece o nome curto (LUCAS~1.FER) que o Windows devolve para a pasta temporaria
        destino = Path(pasta).resolve()
        base = extrair_base(destino)
        if base is None:
            return None
        for rel in arquivos_de_teste:
            origem = root / rel
            if origem.is_file():
                (destino / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(origem, destino / rel)
        ligar_node_modules(root, destino)
        relatorio = destino / RELATORIO_BASE
        executavel = ["npx", "--no-install", "vitest", "run", *arquivos, "--reporter=junit", f"--outputFile={RELATORIO_BASE}"]
        try:
            executar(executavel, destino, _suite_env(), timeout)
        except (OSError, subprocess.TimeoutExpired, TimeoutError):
            return {"base": base, "estados": {(t["path"], t["function"]): None for t in testes}}
        textos = {}
        for rel in arquivos:
            try:
                textos[rel] = (root / rel).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                pass
        return {"base": base, "estados": _estados_vitest(relatorio, testes, textos)}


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
