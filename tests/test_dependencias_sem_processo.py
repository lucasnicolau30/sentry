"""O init abria o pytest e o coverage só para saber se estavam instalados: segundos a cada execução."""
import importlib
import subprocess

from sentrytest import init_project


# cenario: a conferencia de dependencias nao abre outro processo
def test_nao_abre_processo(tmp_path, monkeypatch):
    def proibido(*args, **kwargs):
        raise AssertionError(f"abriu um processo: {args}")
    monkeypatch.setattr(subprocess, "run", proibido)
    monkeypatch.setattr(subprocess, "Popen", proibido)
    deps = init_project.check_dependencies(tmp_path)
    assert all(deps[nome]["installed"] and deps[nome]["version"] for nome in ("pytest", "coverage"))


# cenario: dependencia que nao carrega aparece como ausente
def test_pacote_quebrado_aparece_ausente(tmp_path, monkeypatch):
    original = importlib.import_module

    def quebrado(nome, *args, **kwargs):
        if nome == "coverage":
            raise RuntimeError("instalação quebrada")
        return original(nome, *args, **kwargs)
    monkeypatch.setattr(importlib, "import_module", quebrado)
    deps = init_project.check_dependencies(tmp_path)
    assert deps["coverage"] == {"installed": False, "version": None}
    assert deps["pytest"]["installed"]
