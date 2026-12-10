"""A prova de falha prévia para Python com classe de teste (unittest, Django) e para falha de ambiente."""
import subprocess
import sys
from pathlib import Path

from sentrytest.application import falha_antes
from sentrytest.application.falha_antes import _metodo_de_classe, conferir
from sentrytest.application import falha_antes_runners
from sentrytest.application.falha_antes_runners import (
    conferir_django, estados_django, falha_de_ambiente_python, modulo_do_projeto, python_do_projeto)

# Trecho da saída real de `manage.py test -v 2` (Django 6, Python 3.12), com os caminhos tirados.
SAIDA_DJANGO = """Found 4 test(s).
test_novo (unittest.loader._FailedTest.test_novo) ... ERROR
test_dobra (shop.test_cls.DobroTest.test_dobra) ... FAIL
test_ja_passava (shop.test_cls.DobroTest.test_ja_passava) ... ok
test_erro_de_outro_tipo (shop.test_cls.DobroTest.test_erro_de_outro_tipo) ... ERROR

======================================================================
ERROR: test_novo (unittest.loader._FailedTest.test_novo)
----------------------------------------------------------------------
ImportError: Failed to import test module: test_novo
Traceback (most recent call last):
ModuleNotFoundError: No module named 'shop.novo'


======================================================================
ERROR: test_erro_de_outro_tipo (shop.test_cls.DobroTest.test_erro_de_outro_tipo)
----------------------------------------------------------------------
Traceback (most recent call last):
AttributeError: module 'shop.calc' has no attribute 'nao_existe_na_base'

======================================================================
FAIL: test_dobra (shop.test_cls.DobroTest.test_dobra)
----------------------------------------------------------------------
Traceback (most recent call last):
AssertionError: 6 != 10

----------------------------------------------------------------------
Ran 4 tests in 0.003s
"""


def alvo(path: str, funcao: str, classe: str | None = None) -> dict:
    return {"path": path, "function": funcao, "kind": "py", "line": 1, **({"classe": classe} if classe else {})}


def escrever(root: Path, rel: str, texto: str) -> None:
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text(texto, encoding="utf-8")


# cenario: Django lê a saída do manage.py test
def test_django_falha_de_asserção_vale_como_prova(tmp_path):
    (tmp_path / "shop").mkdir()
    estados = estados_django(SAIDA_DJANGO, [alvo("shop/test_cls.py", "test_dobra", "DobroTest")], tmp_path)
    assert estados[("shop/test_cls.py", "test_dobra")] == "falhou"


def test_django_teste_que_ja_passava_fica_como_passou(tmp_path):
    estados = estados_django(SAIDA_DJANGO, [alvo("shop/test_cls.py", "test_ja_passava", "DobroTest")], tmp_path)
    assert estados[("shop/test_cls.py", "test_ja_passava")] == "passou"


def test_django_erro_de_outro_tipo_nao_vale_como_prova(tmp_path):
    estados = estados_django(SAIDA_DJANGO, [alvo("shop/test_cls.py", "test_erro_de_outro_tipo", "DobroTest")], tmp_path)
    assert estados[("shop/test_cls.py", "test_erro_de_outro_tipo")] is None


def test_django_arquivo_que_importa_modulo_novo_do_projeto_vale_como_prova(tmp_path):
    (tmp_path / "shop").mkdir()
    estados = estados_django(SAIDA_DJANGO, [alvo("shop/test_novo.py", "test_triplo", "TriploTest")], tmp_path)
    assert estados[("shop/test_novo.py", "test_triplo")] == "falhou"


def test_django_arquivo_que_importa_biblioteca_ausente_nao_vale_como_prova(tmp_path):
    saida = SAIDA_DJANGO.replace("No module named 'shop.novo'", "No module named 'requests'")
    (tmp_path / "shop").mkdir()
    estados = estados_django(saida, [alvo("shop/test_novo.py", "test_triplo", "TriploTest")], tmp_path)
    assert estados[("shop/test_novo.py", "test_triplo")] is None


def test_django_teste_que_nem_apareceu_na_saida_fica_sem_veredito(tmp_path):
    estados = estados_django(SAIDA_DJANGO, [alvo("shop/test_cls.py", "test_outro", "DobroTest")], tmp_path)
    assert estados[("shop/test_cls.py", "test_outro")] is None


# cenario: falha de ambiente nunca vale como prova no Python
def test_biblioteca_ausente_e_falha_de_ambiente_mas_modulo_do_projeto_nao(tmp_path):
    (tmp_path / "shop").mkdir()
    assert falha_de_ambiente_python("ModuleNotFoundError: No module named 'django'", tmp_path)
    assert not falha_de_ambiente_python("ModuleNotFoundError: No module named 'shop.novo'", tmp_path)
    assert falha_de_ambiente_python("ImportError: cannot import name 'x' from 'django.db' (unknown location)", tmp_path)
    assert not falha_de_ambiente_python("ImportError: cannot import name 'dobro' from 'shop.calc' (C:/x/calc.py)", tmp_path)


def test_django_sem_configuracao_e_falha_de_ambiente(tmp_path):
    assert falha_de_ambiente_python("django.core.exceptions.ImproperlyConfigured: Requested setting INSTALLED_APPS", tmp_path)
    assert falha_de_ambiente_python("RuntimeError: Apps aren't loaded yet.", tmp_path)


def test_sem_pasta_do_projeto_nada_e_ambiente(tmp_path):
    assert not falha_de_ambiente_python("ModuleNotFoundError: No module named 'django'", None)


def test_modulo_do_projeto_olha_a_raiz_e_o_src(tmp_path):
    (tmp_path / "src" / "pacote").mkdir(parents=True)
    escrever(tmp_path, "solto.py", "")
    assert modulo_do_projeto("pacote.x", tmp_path) and modulo_do_projeto("solto", tmp_path)
    assert not modulo_do_projeto("django", tmp_path)


def test_python_do_projeto_usa_o_venv_quando_existe(tmp_path):
    assert python_do_projeto(tmp_path) == sys.executable
    exe = tmp_path / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    exe.parent.mkdir(parents=True)
    exe.write_text("", encoding="utf-8")
    assert python_do_projeto(tmp_path) == str(exe)


# cenario: o método de classe é achado
def test_metodo_de_classe_acha_a_classe_pela_linha_do_marcador():
    texto = "class A:\n    def test_m(self):\n        pass\n\n\nclass B:\n    def test_m(self):\n        pass\n"
    assert _metodo_de_classe(texto, {"function": "test_m", "line": 1}) == ("A", (2, 3))
    assert _metodo_de_classe(texto, {"function": "test_m", "line": 4}) == ("B", (7, 8))
    assert _metodo_de_classe(texto, {"function": "test_nada", "line": 1}) == (None, None)
    assert _metodo_de_classe("def x(:\n", {"function": "test_m", "line": 1}) == (None, None)


def test_testes_tocados_marca_a_classe_do_metodo(tmp_path):
    escrever(tmp_path, "tests/test_a.py", "class T:\n    def test_m(self):\n        assert False\n")
    marcados = {"caso": [{"path": "tests/test_a.py", "function": "test_m", "kind": "py", "line": 1}]}
    por_caso, inverificaveis = falha_antes.testes_tocados(tmp_path, marcados, {"tests/test_a.py": (3,)}, set())
    assert por_caso["caso"][0]["classe"] == "T" and not inverificaveis


# cenario: o pytest roda cada arquivo e separa a falha de regra da de ambiente
def _base(arquivos: dict[str, str]):
    def extrair(destino: Path) -> str:
        for rel, texto in arquivos.items():
            escrever(destino, rel, texto)
        return "HEAD"
    return extrair


def test_pytest_real_classe_unittest_e_arquivo_com_import_novo(tmp_path):
    """Um pytest de verdade: cada arquivo é conferido sozinho e um que não carrega não derruba os outros."""
    escrever(tmp_path, "calc.py", "def dobro(a):\n    return a * 2\n\ndef total():\n    return 1\n")
    escrever(tmp_path, "novo.py", "def triplo(a):\n    return a * 3\n")
    teste_classe = ("import unittest\nimport calc\n\n\nclass T(unittest.TestCase):\n"
                    "    def test_dobra(self):\n        self.assertEqual(calc.dobro(5), 10)\n\n"
                    "    def test_total(self):\n        self.assertEqual(calc.total(), 1)\n")
    escrever(tmp_path, "tests/test_classe.py", teste_classe)
    escrever(tmp_path, "tests/test_novo.py", "from novo import triplo\n\n\ndef test_triplo():\n    assert triplo(2) == 6\n")
    escrever(tmp_path, "tests/test_lib.py", "import biblioteca_que_nao_existe\n\n\ndef test_lib():\n    assert biblioteca_que_nao_existe\n")
    base = {"calc.py": "def dobro(a):\n    return a + 1\n\ndef total():\n    return 1\n"}   # a base tinha o bug, sem novo.py
    por_caso = {"c1": [alvo("tests/test_classe.py", "test_dobra", "T")], "c2": [alvo("tests/test_classe.py", "test_total", "T")],
                "c3": [alvo("tests/test_novo.py", "test_triplo")], "c4": [alvo("tests/test_lib.py", "test_lib")]}
    feito = conferir(tmp_path, _base(base), por_caso, ["tests/test_classe.py", "tests/test_novo.py", "tests/test_lib.py"])
    estados = {chave[1]: estado for chave, estado in feito["estados"].items()}
    assert estados == {"test_dobra": "falhou", "test_total": "passou", "test_triplo": "falhou", "test_lib": None}


def test_arquivo_que_nao_carrega_por_falta_de_biblioteca_nao_marca_o_de_outro_arquivo(tmp_path):
    escrever(tmp_path, "tests/test_ok.py", "def test_ok():\n    assert True\n")
    escrever(tmp_path, "tests/test_lib.py", "import biblioteca_que_nao_existe\n\n\ndef test_lib():\n    assert 1\n")
    por_caso = {"a": [alvo("tests/test_ok.py", "test_ok")], "b": [alvo("tests/test_lib.py", "test_lib")]}
    feito = conferir(tmp_path, _base({}), por_caso, ["tests/test_ok.py", "tests/test_lib.py"])
    assert {k[1]: v for k, v in feito["estados"].items()} == {"test_ok": "passou", "test_lib": None}


def test_pytest_que_estoura_o_tempo_deixa_o_arquivo_sem_veredito(tmp_path, monkeypatch):
    def estoura(*args, **kwargs):
        raise subprocess.TimeoutExpired("pytest", 1)
    monkeypatch.setattr(falha_antes.subprocess, "run", estoura)
    feito = conferir(tmp_path, _base({}), {"c": [alvo("tests/test_a.py", "test_a")]}, [])
    assert feito["estados"] == {("tests/test_a.py", "test_a"): None}


# cenario: o manage.py test roda os testes de classe contra a base
def _django_de_mentira(monkeypatch, saida: str = SAIDA_DJANGO, estoura: bool = False) -> list:
    chamadas = []

    def roda(comando, **kwargs):
        chamadas.append((comando, kwargs["cwd"]))
        if estoura:
            raise subprocess.TimeoutExpired("manage.py", 1)
        return subprocess.CompletedProcess(comando, 1, stdout=saida, stderr="")

    monkeypatch.setattr(falha_antes_runners.subprocess, "run", roda)
    return chamadas


def test_manage_py_test_roda_o_rotulo_de_cada_teste_e_le_a_saida(tmp_path, monkeypatch):
    chamadas = _django_de_mentira(monkeypatch)
    testes = [alvo("shop/test_cls.py", "test_dobra", "DobroTest"), alvo("shop/test_cls.py", "test_ja_passava", "DobroTest")]
    feito = conferir_django(tmp_path, _base({"manage.py": "", "shop/test_cls.py": ""}), {"c": testes}, [])
    assert {k[1]: v for k, v in feito["estados"].items()} == {"test_dobra": "falhou", "test_ja_passava": "passou"}
    comando, cwd = chamadas[0]
    assert comando[1:6] == ["manage.py", "test", "--noinput", "-v", "2"]
    assert comando[6:] == ["shop.test_cls.DobroTest.test_dobra", "shop.test_cls.DobroTest.test_ja_passava"]


def test_manage_py_numa_subpasta_vira_a_raiz_dos_rotulos(tmp_path, monkeypatch):
    chamadas = _django_de_mentira(monkeypatch)
    feito = conferir_django(tmp_path, _base({"backend/manage.py": "", "backend/shop/test_cls.py": ""}),
                            {"c": [alvo("backend/shop/test_cls.py", "test_dobra", "DobroTest")]}, [])
    assert feito["estados"] == {("backend/shop/test_cls.py", "test_dobra"): "falhou"}
    assert chamadas[0][0][6:] == ["shop.test_cls.DobroTest.test_dobra"] and chamadas[0][1].name == "backend"


def test_sem_manage_py_na_base_o_teste_fica_sem_veredito(tmp_path, monkeypatch):
    chamadas = _django_de_mentira(monkeypatch)
    feito = conferir_django(tmp_path, _base({"shop/test_cls.py": ""}), {"c": [alvo("shop/test_cls.py", "test_dobra", "DobroTest")]}, [])
    assert feito["estados"] == {("shop/test_cls.py", "test_dobra"): None} and chamadas == []


def test_manage_py_test_que_estoura_o_tempo_deixa_o_teste_sem_veredito(tmp_path, monkeypatch):
    _django_de_mentira(monkeypatch, estoura=True)
    feito = conferir_django(tmp_path, _base({"manage.py": "", "shop/test_cls.py": ""}),
                            {"c": [alvo("shop/test_cls.py", "test_dobra", "DobroTest")]}, [])
    assert feito["estados"] == {("shop/test_cls.py", "test_dobra"): None}


def test_django_sem_base_nao_confere_nada(tmp_path):
    assert conferir_django(tmp_path, lambda destino: None, {"c": [alvo("shop/test_cls.py", "test_dobra", "DobroTest")]}, []) is None


def test_django_copia_o_arquivo_de_teste_novo_para_a_base(tmp_path, monkeypatch):
    escrever(tmp_path, "shop/test_cls.py", "novo")
    chamadas = _django_de_mentira(monkeypatch)
    lido = []
    original = falha_antes_runners.estados_django

    def espia(saida, testes, raiz, prefixo=""):
        lido.append(sorted(p.name for p in (chamadas[0][1] / "shop").iterdir()))
        return original(saida, testes, raiz, prefixo)

    monkeypatch.setattr(falha_antes_runners, "estados_django", espia)
    conferir_django(tmp_path, _base({"manage.py": ""}), {"c": [alvo("shop/test_cls.py", "test_dobra", "DobroTest")]}, ["shop/test_cls.py"])
    assert lido == [["test_cls.py"]]
