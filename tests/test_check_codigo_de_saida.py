"""O check diz com o código de saída quando falta classe, e separa os avisos que vêm de outros arquivos."""
import json
from pathlib import Path

from sentrytest import cli

TITULO = "Avisos do projeto (de outros arquivos, não desta spec):"

CAMPO = "## Campos\n\n- **email**: email — o endereço do usuário\n\n"


def _caso(nome: str, classe: str) -> str:
    return (f"## Caso: {nome}\n\n- **Requisito:** cadastrar\n- **Camada:** backend\n- **Tipo:** unitário\n- **Prioridade:** alta\n"
            f"- **Classe:** email/{classe}\n- **Dado:** x\n- **Quando:** x\n- **Então:** x\n")


def _projeto(tmp_path: Path, monkeypatch, classes: list[str]) -> Path:
    monkeypatch.chdir(tmp_path)
    cli.main(["init"])
    pasta = tmp_path / ".sentry/specs/demo"
    pasta.mkdir(parents=True)
    casos = "\n".join(_caso(f"caso {c}", c) for c in classes)
    (pasta / "CASES.md").write_text(f"# Demo\n\n## Prompt\n\nDemo\n\n{CAMPO}{casos}", encoding="utf-8")
    return tmp_path


COMPLETAS = ["vazio", "valido", "sem-arroba", "sem-dominio", "espacos"]


def _roteiro_com_aviso(raiz: Path):
    pasta = raiz / ".sentry/training"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "cadastro.json").write_text(json.dumps({"base": "http://127.0.0.1:8100", "titulo": "cadastro", "passos": [
        {"titulo": "Passo 1", "fala": "Uma ferramenta robusta.", "acao": {"ir": "/"}}]}), encoding="utf-8")


# cenario: classe ausente faz o check sair com codigo 1
def test_classe_ausente_faz_o_check_sair_com_codigo_1(tmp_path: Path, monkeypatch, capsys):
    _projeto(tmp_path, monkeypatch, ["valido", "vazio"])
    assert cli.main(["check", "demo"]) == 1
    assert "classe ausente: email/sem-arroba" in capsys.readouterr().out


# cenario: matriz completa continua saindo com codigo 0
def test_matriz_completa_continua_saindo_com_codigo_0(tmp_path: Path, monkeypatch, capsys):
    _projeto(tmp_path, monkeypatch, COMPLETAS)
    assert cli.main(["check", "demo"]) == 0
    assert "Estrutura valida" in capsys.readouterr().out


# cenario: avisos do projeto vem sob um titulo que diz que nao sao da spec
def test_avisos_do_projeto_vem_sob_um_titulo(tmp_path: Path, monkeypatch, capsys):
    raiz = _projeto(tmp_path, monkeypatch, COMPLETAS)
    _roteiro_com_aviso(raiz)
    capsys.readouterr()
    cli.main(["check", "demo"])
    saida = capsys.readouterr().out
    assert TITULO in saida
    assert saida.index(TITULO) < saida.index("aviso de texto")


# cenario: sem avisos do projeto nao aparece o titulo
def test_sem_avisos_do_projeto_nao_aparece_o_titulo(tmp_path: Path, monkeypatch, capsys):
    _projeto(tmp_path, monkeypatch, COMPLETAS)
    capsys.readouterr()
    cli.main(["check", "demo"])
    assert TITULO not in capsys.readouterr().out
