"""A prova de falha prévia para os executores além do pytest: Vitest, Jest, Playwright, Maven e Gradle (JUnit).

Cada executor roda só os testes tocados contra a base, numa pasta temporária, e grava o resultado num arquivo
que o Sentry lê. O que o executor devolve por teste é "falhou", "passou", "pulou" ou None (dúvida).
Falha de ambiente (app fora do ar, navegador ausente, erro de compilação, arquivo que não carrega por outro
motivo) é dúvida, nunca prova: afirmar o contrário aprovaria uma mudança sem prova nenhuma.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from ..adapters.local_tools import _suite_env

RELATORIO_XML = ".sentry-base-junit.xml"
RELATORIO_JSON = ".sentry-base-resultado.json"
EXECUTORES = ("vitest", "jest", "playwright", "maven", "gradle")


def _normal(caminho: str) -> str:
    return caminho.replace("\\", "/")


def comando_efetivo(root: Path, comando: str) -> str:
    """`npm test` / `yarn test` / `pnpm run test:unit` viram o script do `package.json` que eles chamam."""
    achado = re.match(r"^\s*(?:npm|yarn|pnpm)(?:\s+run)?\s+([\w:.-]+)", comando or "")
    if not achado:
        return comando or ""
    try:
        scripts = json.loads((root / "package.json").read_text(encoding="utf-8")).get("scripts", {})
    except (OSError, ValueError, UnicodeDecodeError):
        return comando or ""
    return str(scripts.get(achado.group(1), comando))


def detectar_executor(comando: str) -> str | None:
    """O executor de teste que o comando chama, ou None se o Sentry não sabe rodar esse na base."""
    texto = (comando or "").lower()
    if "playwright" in texto:
        return "playwright"
    if "vitest" in texto:
        return "vitest"
    if re.search(r"(?<![\w-])jest(?![\w-])", texto):
        return "jest"
    if re.search(r"(?<![\w-])(?:mvn|mvnw)(?![\w-])", texto):
        return "maven"
    if "gradle" in texto:
        return "gradle"
    return None


def executor_do_teste(root: Path, teste: dict, comandos: list[str]) -> str | None:
    """Qual executor roda este teste: o que o comando declarado chama; entre Playwright e outro, o que o arquivo importa."""
    detectados = [detectar_executor(comando_efetivo(root, c)) for c in comandos if c]
    detectados = [d for d in detectados if d]
    if teste.get("kind") == "java":
        return next((d for d in detectados if d in ("maven", "gradle")), None)
    try:
        texto = (root / teste["path"]).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        texto = ""
    if "playwright" in detectados and "@playwright/test" in texto:
        return "playwright"
    return next((d for d in detectados if d in ("vitest", "jest")), None) or (
        "playwright" if "playwright" in detectados and "vitest" not in detectados and "jest" not in detectados else None)


# --- leitura do resultado de cada executor -----------------------------------------------------------------------

_IMPORT_PERDIDO = (re.compile(r"""Failed to resolve import ["']([^"']+)["']"""),
                   re.compile(r"""Cannot find module ["']([^"']+)["']"""))


def falha_de_import_do_teste(erros: list[str], texto: str) -> bool:
    """O arquivo não carregou porque importa algo que a base não tem, e o import é do próprio teste."""
    for erro in erros:
        for padrao in _IMPORT_PERDIDO:
            for achado in padrao.findall(erro):
                if f"'{achado}'" in texto or f'"{achado}"' in texto:
                    return True
    return False


def _sem_resposta(testes: list[dict]) -> dict[tuple[str, str], str | None]:
    return {(t["path"], t["function"]): None for t in testes}


def estados_vitest(relatorio: Path, testes: list[dict], textos: dict[str, str] | None = None) -> dict[tuple[str, str], str | None]:
    """Resultado de cada teste no JUnit do Vitest (`name` é `grupo > titulo`); None quando não dá para saber."""
    textos = textos or {}
    try:
        raiz = ET.parse(relatorio).getroot()
    except (ET.ParseError, OSError):
        return _sem_resposta(testes)
    casos = list(raiz.iter("testcase"))
    estados: dict[tuple[str, str], str | None] = {}
    for teste in testes:
        arquivo = _normal(teste["path"])
        do_arquivo = [c for c in casos if _normal(c.get("classname") or "") == arquivo]
        achados = [c for c in do_arquivo if (c.get("name") or "") == teste["function"]
                   or (c.get("name") or "").endswith(" > " + teste["function"])]
        com_erro = lambda lista: any(c.find("failure") is not None or c.find("error") is not None for c in lista)
        chave = (teste["path"], teste["function"])
        if achados and com_erro(achados):
            estados[chave] = "falhou"
        elif achados and all(c.find("skipped") is not None for c in achados):
            estados[chave] = "pulou"
        elif achados:
            estados[chave] = "passou"
        else:
            erros = [(e.get("message") or "") + " " + (e.text or "")
                     for c in do_arquivo for e in (c.find("failure"), c.find("error")) if e is not None]
            estados[chave] = "falhou" if falha_de_import_do_teste(erros, textos.get(arquivo, "")) else None
    return estados


def estados_jest(relatorio: Path, testes: list[dict], textos: dict[str, str] | None = None) -> dict[tuple[str, str], str | None]:
    """Resultado de cada teste no `--json` do Jest."""
    textos = textos or {}
    try:
        dados = json.loads(relatorio.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return _sem_resposta(testes)
    suites = dados.get("testResults") or []
    estados: dict[tuple[str, str], str | None] = {}
    for teste in testes:
        arquivo = _normal(teste["path"])
        chave = (teste["path"], teste["function"])
        da_suite = [s for s in suites if _normal(s.get("name") or "").endswith(arquivo)]
        achados = [a for s in da_suite for a in (s.get("assertionResults") or [])
                   if a.get("title") == teste["function"] or a.get("fullName") == teste["function"]
                   or (a.get("fullName") or "").endswith(" " + teste["function"])]
        if any(a.get("status") == "failed" for a in achados):
            estados[chave] = "falhou"
        elif achados and all(a.get("status") in ("pending", "skipped", "todo", "disabled") for a in achados):
            estados[chave] = "pulou"
        elif achados:
            estados[chave] = "passou"
        else:
            erros = [s.get("message") or "" for s in da_suite if s.get("status") == "failed"]
            estados[chave] = "falhou" if falha_de_import_do_teste(erros, textos.get(arquivo, "")) else None
    return estados


def _specs_do_playwright(suites: list) -> list[dict]:
    achados = []
    for suite in suites or []:
        achados += suite.get("specs") or []
        achados += _specs_do_playwright(suite.get("suites") or [])
    return achados


_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_ASSERCAO = re.compile(r"^(?:Error: )?expect(?:\.\w+)?\(")


def _falha_de_asserção(resultado: dict) -> bool:
    """A falha é de um `expect(...)`: olha só a primeira linha da mensagem, porque o trecho de código que o Playwright
    anexa depois (com o `expect` de linhas vizinhas) faria uma falha de ambiente parecer asserção."""
    mensagens = [(resultado.get("error") or {}).get("message") or ""]
    mensagens += [(e or {}).get("message") or "" for e in resultado.get("errors") or []]
    primeiras = [_ANSI.sub("", m).strip().split("\n")[0] for m in mensagens if m.strip()]
    return bool(primeiras) and all(_ASSERCAO.match(linha) for linha in primeiras)


def estados_playwright(relatorio: Path, testes: list[dict], textos: dict[str, str] | None = None) -> dict[tuple[str, str], str | None]:
    """Resultado de cada teste no `--reporter=json` do Playwright. Só a falha de um `expect(...)` vale como prova."""
    try:
        dados = json.loads(relatorio.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return _sem_resposta(testes)
    if dados.get("errors"):         # configuração, webServer que não subiu, navegador ausente: nada do que rodou vale
        return _sem_resposta(testes)
    specs = _specs_do_playwright(dados.get("suites") or [])
    estados: dict[tuple[str, str], str | None] = {}
    for teste in testes:
        chave = (teste["path"], teste["function"])
        achados = [s for s in specs if s.get("title") == teste["function"]
                   and _normal(teste["path"]).endswith(_normal(s.get("file") or "")) ]
        resultados = [r for s in achados for t in s.get("tests") or [] for r in t.get("results") or []]
        reprovados = [r for r in resultados if r.get("status") in ("failed", "timedOut")]
        if reprovados:
            estados[chave] = "falhou" if all(_falha_de_asserção(r) for r in reprovados) else None
        elif resultados and all(r.get("status") == "skipped" for r in resultados):
            estados[chave] = "pulou"
        elif resultados and all(r.get("status") == "passed" for r in resultados):
            estados[chave] = "passou"
        else:
            estados[chave] = None
    return estados


def estados_junit_java(pasta: Path, relatorios: list[str], testes: list[dict]) -> dict[tuple[str, str], str | None]:
    """Resultado de cada método nos XML do Surefire (Maven) ou do Gradle. Sem relatório, é dúvida (erro de compilação, por exemplo)."""
    casos = []
    for padrao in relatorios:
        for arquivo in sorted(pasta.glob(padrao)):
            try:
                casos += list(ET.parse(arquivo).getroot().iter("testcase"))
            except (ET.ParseError, OSError):
                continue
    if not casos:
        return _sem_resposta(testes)
    def da_classe(caso, classe: str) -> bool:
        return (caso.get("classname") or "").split(".")[-1] == classe

    def do_metodo(caso, metodo: str) -> bool:
        nome = caso.get("name") or ""
        return nome == metodo or nome.startswith((metodo + "(", metodo + "["))

    achados_de: dict[tuple[str, str], list] = {}
    for teste in testes:
        classe, metodo = Path(teste["path"]).stem, teste["function"]
        achados_de[(teste["path"], metodo)] = [c for c in casos if da_classe(c, classe) and do_metodo(c, metodo)]
    # O Gradle nomeia o teste parametrizado só `[1] valor`, sem o método. Como a rodada filtrou os métodos pedidos, esses
    # casos são do único método da classe que ficou sem par; com dois ou mais sem par, não dá para saber de quem são.
    for classe in {Path(t["path"]).stem for t in testes}:
        sem_par = [(t["path"], t["function"]) for t in testes if Path(t["path"]).stem == classe and not achados_de[(t["path"], t["function"])]]
        sobras = [c for c in casos if da_classe(c, classe) and (c.get("name") or "").startswith("[")
                  and not any(c in achados for achados in achados_de.values())]
        if len(sem_par) == 1 and sobras:
            achados_de[sem_par[0]] = sobras
    estados: dict[tuple[str, str], str | None] = {}
    for chave, achados in achados_de.items():
        if any(c.find("failure") is not None or c.find("error") is not None for c in achados):
            estados[chave] = "falhou"
        elif achados and all(c.find("skipped") is not None for c in achados):
            estados[chave] = "pulou"
        elif achados:
            estados[chave] = "passou"
        else:
            estados[chave] = None
    return estados


# --- rodar na base -------------------------------------------------------------------------------------------------

def ligar_node_modules(root: Path, destino: Path) -> list[str]:
    """Liga cada `node_modules` do projeto (até três níveis, fora de outro node_modules) ao mesmo caminho da base.

    Atalho, não cópia: o executor da base usa as dependências já instaladas. Junction no Windows, link simbólico no resto.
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


def executar(comando: list[str], cwd: Path, env: dict, timeout: int) -> None:
    subprocess.run(comando, cwd=cwd, env=env, capture_output=True, timeout=timeout, shell=(os.name == "nt"))


def _por_classe(testes: list[dict]) -> dict[str, list[str]]:
    classes: dict[str, list[str]] = {}
    for t in testes:
        classes.setdefault(Path(t["path"]).stem, []).append(t["function"])
    return classes


def _comando(executor: str, destino: Path, arquivos: list[str], testes: list[dict]) -> tuple[list[str], dict]:
    if executor == "vitest":
        return ["npx", "--no-install", "vitest", "run", *arquivos, "--reporter=junit", f"--outputFile={RELATORIO_XML}"], {}
    if executor == "jest":
        return ["npx", "--no-install", "jest", "--runTestsByPath", *arquivos, "--json", f"--outputFile={RELATORIO_JSON}"], {}
    if executor == "playwright":
        return (["npx", "--no-install", "playwright", "test", *arquivos, "--reporter=json"],
                {"PLAYWRIGHT_JSON_OUTPUT_NAME": str(destino / RELATORIO_JSON)})
    classes = _por_classe(testes)
    if executor == "maven":
        # `metodo*`: o JUnit 4 parametrizado se chama `metodo[0]`, `metodo[1]`, e o filtro `metodo` não casa com nenhum deles
        alvo = ",".join(f"{c}#{'+'.join(sorted({m + '*' for m in ms}))}" for c, ms in sorted(classes.items()))
        wrapper = "mvnw.cmd" if os.name == "nt" and (destino / "mvnw.cmd").is_file() else "./mvnw"
        return ([wrapper if (destino / "mvnw").is_file() or (destino / "mvnw.cmd").is_file() else "mvn",
                 "-q", "-B", "test", f"-Dtest={alvo}", "-DfailIfNoTests=false", "-Dsurefire.failIfNoSpecifiedTests=false"], {})
    filtros = [arg for c, ms in sorted(classes.items()) for m in sorted(set(ms)) for arg in ("--tests", f"{c}.{m}*")]
    wrapper = "gradlew.bat" if os.name == "nt" and (destino / "gradlew.bat").is_file() else "./gradlew"
    return ([wrapper if (destino / "gradlew").is_file() or (destino / "gradlew.bat").is_file() else "gradle",
             "test", *filtros], {})


def conferir_runner(root: Path, extrair_base, por_caso: dict[str, list[dict]], arquivos_de_teste: list[str],
                    executor: str, timeout: int = 300, rodar=executar) -> dict | None:
    """Roda os testes tocados contra a base com o `executor` e lê o resultado de cada um."""
    testes = [t for ts in por_caso.values() for t in ts]
    arquivos = sorted({_normal(t["path"]) for t in testes})
    with tempfile.TemporaryDirectory(prefix="sentry-base-") as pasta:
        # caminho longo: o Vite não reconhece o nome curto (LUCAS~1.FER) que o Windows devolve para a pasta temporária
        destino = Path(pasta).resolve()
        base = extrair_base(destino)
        if base is None:
            return None
        for rel in arquivos_de_teste:
            origem = root / rel
            if origem.is_file():
                (destino / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(origem, destino / rel)
        if executor in ("vitest", "jest", "playwright"):
            ligar_node_modules(root, destino)
        executavel, extra = _comando(executor, destino, arquivos, testes)
        try:
            rodar(executavel, destino, {**_suite_env(), **extra}, timeout)
        except (OSError, subprocess.TimeoutExpired, TimeoutError):
            return {"base": base, "estados": _sem_resposta(testes)}
        textos = {}
        for rel in arquivos:
            try:
                textos[_normal(rel)] = (root / rel).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                pass
        if executor == "vitest":
            estados = estados_vitest(destino / RELATORIO_XML, testes, textos)
        elif executor == "jest":
            estados = estados_jest(destino / RELATORIO_JSON, testes, textos)
        elif executor == "playwright":
            estados = estados_playwright(destino / RELATORIO_JSON, testes, textos)
        elif executor == "maven":
            estados = estados_junit_java(destino, ["**/target/surefire-reports/TEST-*.xml"], testes)
        else:
            estados = estados_junit_java(destino, ["**/build/test-results/test/TEST-*.xml"], testes)
        return {"base": base, "estados": estados}


# --- Python: falha de ambiente, Python do projeto e Django (manage.py test) -------------------------------------

_MODULO_PERDIDO = re.compile(r"""No module named ['"]([\w.]+)['"]""")
_IMPORT_DE = re.compile(r"""cannot import name ['"]\w+['"] from ['"]([\w.]+)['"]""")
_DJANGO_SEM_CONFIG = re.compile(r"ImproperlyConfigured|Apps aren't loaded yet|settings are not configured|Requested setting")


def modulo_do_projeto(nome: str, raiz: Path) -> bool:
    """O módulo (ou pacote) é do próprio projeto, e não de uma biblioteca de fora."""
    topo = nome.split(".")[0]
    return any((raiz / base / f"{topo}.py").is_file() or (raiz / base / topo).is_dir() for base in ("", "src"))


def import_de_fora(texto: str, raiz: Path) -> bool:
    """O texto da falha diz que falta um módulo que não é do projeto (biblioteca não instalada neste Python)."""
    return any(achado and not modulo_do_projeto(achado.group(1), raiz)
               for achado in (_MODULO_PERDIDO.search(texto), _IMPORT_DE.search(texto)))


def falha_de_ambiente_python(texto: str, raiz: Path | None) -> bool:
    """A falha vem do ambiente (biblioteca ausente, Django sem configuração), não do que o teste confere."""
    if raiz is None:
        return False
    return bool(_DJANGO_SEM_CONFIG.search(texto)) or import_de_fora(texto, raiz)


def python_do_projeto(root: Path) -> str:
    """O Python do ambiente virtual do projeto (`.venv` ou `venv`); sem ele, o que roda o Sentry."""
    for pasta in (".venv", "venv"):
        for rel in ("Scripts/python.exe", "bin/python"):
            candidato = root / pasta / rel
            if candidato.is_file():
                return str(candidato)
    return sys.executable


def _dotado(caminho: str) -> str:
    return _normal(caminho)[:-3].replace("/", ".") if caminho.endswith(".py") else _normal(caminho).replace("/", ".")


_CABECALHO_DJANGO = re.compile(r"^(FAIL|ERROR): ([\w.]+) \(([\w.]+)\)", re.M)
_PASSOU_DJANGO = re.compile(r"^([\w.]+) \(([\w.]+)\)(?:\n[^\n]*)? \.\.\. ok$", re.M)


def _sem_metodo(rotulo: str, metodo: str) -> str:
    return rotulo[: -len(metodo) - 1] if rotulo.endswith("." + metodo) else rotulo


def estados_django(saida: str, testes: list[dict], raiz: Path, prefixo: str = "") -> dict[tuple[str, str], str | None]:
    """Resultado de cada teste na saída do `manage.py test -v 2`. FAIL é asserção; ERROR só vale se o import é do projeto."""
    blocos = {}
    for bloco in re.split(r"^={50,}$", saida, flags=re.M):
        achado = _CABECALHO_DJANGO.match(bloco.lstrip())
        if achado:
            blocos[(achado.group(1), achado.group(2), _sem_metodo(achado.group(3), achado.group(2)))] = bloco
    passou = {(m.group(1), _sem_metodo(m.group(2), m.group(1))) for m in _PASSOU_DJANGO.finditer(saida)}
    estados: dict[tuple[str, str], str | None] = {}
    for teste in testes:
        modulo = prefixo + _dotado(teste["path"])
        classe = f"{modulo}.{teste.get('classe')}"
        metodo = teste["function"]
        chave = (teste["path"], metodo)
        if ("FAIL", metodo, classe) in blocos:
            estados[chave] = "falhou"
        elif ("ERROR", metodo, classe) in blocos:
            estados[chave] = "falhou" if _import_do_projeto(blocos[("ERROR", metodo, classe)], raiz) else None
        elif ("ERROR", modulo.rsplit(".", 1)[-1], "unittest.loader._FailedTest") in blocos:
            falhou_o_arquivo = blocos[("ERROR", modulo.rsplit(".", 1)[-1], "unittest.loader._FailedTest")]
            estados[chave] = "falhou" if _import_do_projeto(falhou_o_arquivo, raiz) else None
        elif (metodo, classe) in passou:
            estados[chave] = "passou"
        else:
            estados[chave] = None
    return estados


def _import_do_projeto(texto: str, raiz: Path) -> bool:
    """O erro é um import que falha por algo do projeto (o módulo novo que a base não tem), não de biblioteca de fora."""
    return bool(_MODULO_PERDIDO.search(texto) or _IMPORT_DE.search(texto)) and not import_de_fora(texto, raiz)


def _pasta_do_manage(destino: Path, caminho: str) -> Path | None:
    """A pasta mais próxima do teste, subindo, que tem o `manage.py`."""
    atual = (destino / caminho).parent
    while True:
        if (atual / "manage.py").is_file():
            return atual
        if atual == destino or atual.parent == atual:
            return None
        atual = atual.parent


def conferir_django(root: Path, extrair_base, por_caso: dict[str, list[dict]], arquivos_de_teste: list[str],
                    timeout: int = 300) -> dict | None:
    """Roda os testes de classe tocados com `manage.py test` contra a base e lê o que o unittest imprime."""
    testes = [t for ts in por_caso.values() for t in ts]
    with tempfile.TemporaryDirectory(prefix="sentry-base-") as pasta:
        destino = Path(pasta).resolve()
        base = extrair_base(destino)
        if base is None:
            return None
        for rel in arquivos_de_teste:
            origem = root / rel
            if origem.is_file():
                (destino / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(origem, destino / rel)
        python = python_do_projeto(root)
        estados: dict[tuple[str, str], str | None] = {(t["path"], t["function"]): None for t in testes}
        por_pasta: dict[Path, list[dict]] = {}
        for teste in testes:
            achada = _pasta_do_manage(destino, teste["path"])
            if achada is not None:
                por_pasta.setdefault(achada, []).append(teste)
        for achada, deste in por_pasta.items():
            prefixo_rel = achada.relative_to(destino).as_posix()
            corte = "" if prefixo_rel == "." else prefixo_rel + "/"
            locais = [{**t, "path": _normal(t["path"])[len(corte):]} for t in deste]
            rotulos = sorted({f"{_dotado(t['path'])}.{t['classe']}.{t['function']}" for t in locais})
            try:
                feito = subprocess.run([python, "manage.py", "test", "--noinput", "-v", "2", *rotulos], cwd=achada, env=_suite_env(),
                                       capture_output=True, text=True, errors="replace", timeout=timeout)
            except (OSError, subprocess.TimeoutExpired):
                continue
            lidos = estados_django(feito.stdout + "\n" + feito.stderr, locais, root)
            for original, local in zip(deste, locais):
                estados[(original["path"], original["function"])] = lidos[(local["path"], local["function"])]
        return {"base": base, "estados": estados}
