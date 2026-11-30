"""O `sentry archive` por rota leva o próprio script de captura: funciona em qualquer projeto com o Playwright do Node."""
from __future__ import annotations

import json
import tomllib
from pathlib import Path

import pytest

from sentrytest.application import archive

RAIZ = Path(__file__).resolve().parent.parent


def projeto_node(raiz: Path, pasta: str = ".") -> Path:
    destino = raiz / pasta
    (destino / "node_modules" / "@playwright" / "test").mkdir(parents=True)
    return destino.resolve()


def capturar(raiz: Path):
    return archive.capture_routes(raiz, ["/"], login=None, destino=raiz / "saida",
                                  base_url="http://localhost:5173", gravar_video=False)


def node_falso(monkeypatch) -> dict:
    visto = {}

    class Resultado:
        returncode, stdout, stderr = 0, json.dumps({"rotas": [], "erro": None}), ""

    def rodar(comando, *, cwd, **_):
        script = Path(comando[1])
        visto.update(cwd=Path(cwd).resolve(), script=script, conteudo=script.read_text(encoding="utf-8"))
        return Resultado()

    monkeypatch.setattr(archive.subprocess, "run", rodar)
    return visto


# cenario: captura usa o script do pacote num projeto comum
@pytest.mark.parametrize("pasta", [".", "frontend"])
def test_captura_usa_o_script_do_pacote_num_projeto_comum(tmp_path, monkeypatch, pasta):
    node = projeto_node(tmp_path, pasta)
    visto = node_falso(monkeypatch)
    capturar(tmp_path)
    assert visto["cwd"] == node
    # roda de dentro do node_modules do projeto: é de lá que o Node acha o `@playwright/test`
    assert visto["script"].resolve().is_relative_to(node / "node_modules")
    assert visto["conteudo"] == archive.CAPTURE_SCRIPT.read_text(encoding="utf-8")
    assert not (tmp_path / "frontend" / "scripts").exists()


# cenario: sem o playwright do node o erro diz o que instalar
def test_sem_o_playwright_do_node_o_erro_diz_o_que_instalar(tmp_path, monkeypatch):
    monkeypatch.setattr(archive.subprocess, "run", lambda *a, **k: pytest.fail("não deveria chamar o node"))
    with pytest.raises(ValueError) as erro:
        capturar(tmp_path)
    assert "npm i -D @playwright/test" in str(erro.value) and "npx playwright install chromium" in str(erro.value)


# cenario: o script de captura vai dentro do pacote
def test_o_script_de_captura_vai_dentro_do_pacote():
    dados = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))
    assert "assets/*.mjs" in dados["tool"]["setuptools"]["package-data"]["sentrytest"]
    assert archive.CAPTURE_SCRIPT.is_file()
    assert archive.CAPTURE_SCRIPT.resolve().is_relative_to(RAIZ / "src" / "sentrytest")
