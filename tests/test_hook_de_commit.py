"""`sentry hook install|remove`: o gate local de commit sem montar o arquivo à mão."""
import subprocess
from pathlib import Path

import pytest

from sentrytest.cli import main


def _repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path


def _hook(repo: Path) -> Path:
    return repo / ".git" / "hooks" / "pre-commit"


# cenario: hook install cria o pre-commit que chama o review e bloqueia reprovado e inconclusivo
def test_hook_install_cria_o_pre_commit_que_chama_o_review(tmp_path, monkeypatch, capsys):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    assert main(["hook", "install"]) == 0
    texto = _hook(repo).read_text(encoding="utf-8")
    assert texto.startswith("#!/bin/sh")
    assert "sentry review --spec all" in texto
    assert '-gt 1' in texto and "exit 1" in texto
    assert "instalado" in capsys.readouterr().out


# cenario: instalar de novo não duplica nada
def test_instalar_de_novo_nao_duplica_nada(tmp_path, monkeypatch, capsys):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    main(["hook", "install"])
    primeiro = _hook(repo).read_text(encoding="utf-8")
    capsys.readouterr()
    assert main(["hook", "install"]) == 0
    assert _hook(repo).read_text(encoding="utf-8") == primeiro
    assert primeiro.count("sentry review --spec all") == 1
    assert "já estava instalado" in capsys.readouterr().out


# cenario: hook de outra pessoa não é sobrescrito
def test_hook_de_outra_pessoa_nao_e_sobrescrito(tmp_path, monkeypatch, capsys):
    repo = _repo(tmp_path)
    _hook(repo).write_text("#!/bin/sh\necho meu hook\n", encoding="utf-8")
    monkeypatch.chdir(repo)
    assert main(["hook", "install"]) == 3
    assert _hook(repo).read_text(encoding="utf-8") == "#!/bin/sh\necho meu hook\n"
    saida = capsys.readouterr()
    assert "--force" in saida.out + saida.err


# cenario: com force o hook de outra pessoa é guardado antes de ser trocado
def test_com_force_o_hook_de_outra_pessoa_e_guardado(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    _hook(repo).write_text("#!/bin/sh\necho meu hook\n", encoding="utf-8")
    monkeypatch.chdir(repo)
    assert main(["hook", "install", "--force"]) == 0
    guardado = repo / ".git" / "hooks" / "pre-commit.antes-do-sentry"
    assert guardado.read_text(encoding="utf-8") == "#!/bin/sh\necho meu hook\n"
    assert "sentry review --spec all" in _hook(repo).read_text(encoding="utf-8")


# cenario: fora de um repositório Git o comando explica
def test_fora_de_um_repositorio_git_o_comando_explica(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    assert main(["hook", "install"]) == 3
    saida = capsys.readouterr()
    assert "repositório Git" in saida.out + saida.err
    assert not (tmp_path / ".git").exists()


# cenario: hook remove apaga só o hook do Sentry
def test_hook_remove_apaga_so_o_hook_do_sentry(tmp_path, monkeypatch, capsys):
    meu = _repo(tmp_path / "meu")
    alheio = _repo(tmp_path / "alheio")
    monkeypatch.chdir(meu)
    main(["hook", "install"])
    assert main(["hook", "remove"]) == 0
    assert not _hook(meu).exists()
    _hook(alheio).write_text("#!/bin/sh\necho outro\n", encoding="utf-8")
    monkeypatch.chdir(alheio)
    capsys.readouterr()
    assert main(["hook", "remove"]) == 0
    assert _hook(alheio).read_text(encoding="utf-8") == "#!/bin/sh\necho outro\n"
    assert "não é do Sentry" in capsys.readouterr().out


# cenario: o hook respeita a pasta de hooks configurada no Git
def test_o_hook_respeita_a_pasta_de_hooks_configurada_no_git(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    subprocess.run(["git", "-C", str(repo), "config", "core.hooksPath", ".githooks"], check=True)
    monkeypatch.chdir(repo)
    assert main(["hook", "install"]) == 0
    assert (repo / ".githooks" / "pre-commit").exists()
    assert not _hook(repo).exists()


# cenario: hook install com ci cria o modelo de workflow sem sobrescrever
def test_hook_install_com_ci_cria_o_workflow_sem_sobrescrever(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    assert main(["hook", "install", "--ci"]) == 0
    fluxo = repo / ".github" / "workflows" / "sentry.yml"
    texto = fluxo.read_text(encoding="utf-8")
    assert "sentry review --spec all" in texto and "-gt 1" in texto
    fluxo.write_text("# do usuario\n", encoding="utf-8")
    assert main(["hook", "install", "--ci"]) == 0
    assert fluxo.read_text(encoding="utf-8") == "# do usuario\n"


@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_o_script_do_hook_e_um_shell_valido(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    main(["hook", "install"])
    assert subprocess.run(["sh", "-n", str(_hook(repo))]).returncode == 0


# cenario: sem o git instalado o comando explica em vez de quebrar
def test_sem_o_git_instalado_o_comando_explica(tmp_path, monkeypatch, capsys):
    from sentrytest import hook

    def sem_git(*args, **kwargs):
        raise FileNotFoundError("git")

    monkeypatch.setattr(hook.subprocess, "run", sem_git)
    monkeypatch.chdir(tmp_path)
    assert main(["hook", "install"]) == 3
    assert "repositório Git" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


# cenario: pre-commit ilegível conta como hook de outra pessoa
def test_pre_commit_ilegivel_conta_como_hook_de_outra_pessoa(tmp_path, monkeypatch):
    from sentrytest import hook

    repo = _repo(tmp_path)
    _hook(repo).write_text("#!/bin/sh\necho meu hook\n", encoding="utf-8")
    original = Path.read_text

    def le(self, *args, **kwargs):
        if self.name == "pre-commit":
            raise PermissionError("sem acesso")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", le)
    monkeypatch.chdir(repo)
    assert hook._e_do_sentry(_hook(repo)) is False
    assert main(["hook", "install"]) == 3
    monkeypatch.undo()
    assert _hook(repo).read_text(encoding="utf-8") == "#!/bin/sh\necho meu hook\n"
