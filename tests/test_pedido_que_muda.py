"""O PROMPT.md guarda todos os pedidos de uma spec, não só o primeiro."""
from pathlib import Path

from sentrytest import cli
from sentrytest.application.cases import scaffold

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos


def _prompt(raiz: Path) -> str:
    return (raiz / ".sentry/specs/tela-de-login/PROMPT.md").read_text(encoding="utf-8")


# cenario: pedido novo e acrescentado sem apagar o primeiro
def test_pedido_novo_e_acrescentado_sem_apagar_o_primeiro(tmp_path: Path):
    scaffold(tmp_path, "Tela de Login", "so aceita CPF")
    _, criados = scaffold(tmp_path, "Tela de Login", "aceita CPF ou email")
    texto = _prompt(tmp_path)
    assert "so aceita CPF" in texto and "aceita CPF ou email" in texto
    assert "## Mudança de pedido" in texto
    assert texto.index("so aceita CPF") < texto.index("aceita CPF ou email")
    assert len(criados) == 1


# cenario: mesmo pedido repetido nao duplica
def test_mesmo_pedido_repetido_nao_duplica(tmp_path: Path):
    scaffold(tmp_path, "Tela de Login", "so aceita CPF")
    scaffold(tmp_path, "Tela de Login", "aceita CPF ou email")
    antes = _prompt(tmp_path)
    _, criados = scaffold(tmp_path, "Tela de Login", "aceita CPF ou email")
    scaffold(tmp_path, "Tela de Login", "so aceita CPF")
    assert _prompt(tmp_path) == antes and criados == []


# cenario: new sem prompt numa spec existente nao mexe
def test_new_so_com_o_nome_nao_mexe(tmp_path: Path):
    scaffold(tmp_path, "Tela de Login", "so aceita CPF")
    antes = _prompt(tmp_path)
    scaffold(tmp_path, "Tela de Login")
    assert _prompt(tmp_path) == antes


# cenario: o comando avisa que o pedido foi atualizado
def test_comando_avisa_que_o_pedido_foi_atualizado(tmp_path: Path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    cli.main(["init"])
    cli.main(["new", "Tela de Login", "--prompt", "so aceita CPF"])
    capsys.readouterr()
    cli.main(["new", "Tela de Login", "--prompt", "aceita CPF ou email"])
    saida = capsys.readouterr().out
    assert "Pedido atualizado" in saida and "PROMPT.md" in saida
    cli.main(["new", "Tela de Login"])
    assert "Pedido atualizado" not in capsys.readouterr().out
