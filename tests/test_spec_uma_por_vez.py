"""`--spec` repetido era aceito e só o último valia, sem aviso."""
import pytest

from sentrytest import cli


def _recusa(argv, capsys):
    with pytest.raises(SystemExit) as saida:
        cli.main(argv)
    assert saida.value.code != 0
    texto = capsys.readouterr()
    return texto.out + texto.err


# cenario: spec repetida no run e recusada com aviso
def test_run_recusa_spec_repetida(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    texto = _recusa(["run", "--spec", "a", "--spec", "b"], capsys)
    assert "só pode uma spec por vez" in texto
    assert "--spec all" in texto
    assert not (tmp_path / ".sentry").exists()


# cenario: spec repetida no review e no watch tambem e recusada
@pytest.mark.parametrize("comando", ["review", "watch"])
def test_review_e_watch_recusam(comando, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    esperado = "--spec NOME,NOME" if comando == "review" else "só pode uma spec por vez"
    assert esperado in _recusa([comando, "--spec", "a", "--spec=b"], capsys)


# cenario: uma spec so continua aceita
@pytest.mark.parametrize("comando", ["run", "review", "watch"])
def test_uma_spec_continua_aceita(comando):
    assert cli.build_parser().parse_args([comando, "--spec", "a"]).spec == "a"
