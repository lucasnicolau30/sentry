"""O primeiro commit de um repositório não tem commit anterior: é comparado com a árvore vazia."""
import subprocess
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.adapters.local_tools import ARVORE_VAZIA, LocalGitAdapter


def _git(raiz: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=raiz, capture_output=True, text=True, check=True)


def _repo(raiz: Path) -> Path:
    _git(raiz, "init", "-q")
    _git(raiz, "config", "user.email", "t@example.invalid")
    _git(raiz, "config", "user.name", "T")
    return raiz


def _commitar(raiz: Path, nome: str, texto: str = "x = 1\n") -> None:
    (raiz / nome).write_text(texto, encoding="utf-8")
    _git(raiz, "add", nome)
    _git(raiz, "commit", "-q", "-m", f"adiciona {nome}")


# cenario: repositório sem commit conta os arquivos como novos
def test_repositorio_sem_commit_conta_os_arquivos_como_novos(tmp_path):
    _repo(tmp_path)
    (tmp_path / "no_stage.py").write_text("a = 1\n", encoding="utf-8")
    _git(tmp_path, "add", "no_stage.py")
    (tmp_path / "solto.py").write_text("b = 2\n", encoding="utf-8")
    mudanca = LocalGitAdapter(tmp_path).change()
    assert mudanca.error is None
    assert mudanca.revision is None
    assert mudanca.statuses == {"no_stage.py": "A", "solto.py": "A"}
    assert mudanca.reference == ARVORE_VAZIA


# cenario: commit raiz com a árvore limpa conta tudo como novo
def test_commit_raiz_com_a_arvore_limpa_conta_tudo_como_novo(tmp_path):
    _repo(tmp_path)
    _commitar(tmp_path, "modulo.py")
    mudanca = LocalGitAdapter(tmp_path).change()
    assert mudanca.files == ("modulo.py",)
    assert mudanca.statuses == {"modulo.py": "A"}
    assert mudanca.reference == ARVORE_VAZIA


# cenario: commit raiz com edição não commitada mede só a edição
def test_commit_raiz_com_edicao_nao_commitada_mede_so_a_edicao(tmp_path):
    _repo(tmp_path)
    _commitar(tmp_path, "modulo.py")
    _commitar(tmp_path, "outro.py")
    _git(tmp_path, "reset", "-q", "--soft", "HEAD~1")
    _git(tmp_path, "reset", "-q")
    _git(tmp_path, "update-ref", "-d", "HEAD")
    _git(tmp_path, "add", "modulo.py")
    _git(tmp_path, "commit", "-q", "-m", "raiz")
    (tmp_path / "modulo.py").write_text("x = 2\n", encoding="utf-8")
    mudanca = LocalGitAdapter(tmp_path).change()
    assert mudanca.statuses["modulo.py"] == "M"
    assert mudanca.reference == "HEAD"


# cenario: do segundo commit em diante a árvore limpa continua sem mudança
def test_do_segundo_commit_em_diante_a_arvore_limpa_continua_sem_mudanca(tmp_path):
    _repo(tmp_path)
    _commitar(tmp_path, "um.py")
    _commitar(tmp_path, "dois.py")
    mudanca = LocalGitAdapter(tmp_path).change()
    assert mudanca.files == ()
    assert mudanca.error is None
    assert mudanca.reference == "HEAD"


# cenario: fora de um repositório continua com erro
def test_fora_de_um_repositorio_continua_com_erro(tmp_path):
    mudanca = LocalGitAdapter(tmp_path).change()
    assert mudanca.error == "diretorio nao e um repositorio Git"


# cenario: --base que não existe continua com erro
def test_base_que_nao_existe_continua_com_erro(tmp_path):
    _repo(tmp_path)
    (tmp_path / "a.py").write_text("a = 1\n", encoding="utf-8")
    _git(tmp_path, "add", "a.py")
    mudanca = LocalGitAdapter(tmp_path).change("nao-existe")
    assert mudanca.error == "referencia Git invalida: nao-existe"


# cenario: a prova de falha prévia do primeiro commit parte de uma pasta vazia
def test_a_prova_de_falha_previa_do_primeiro_commit_parte_de_uma_pasta_vazia(tmp_path):
    _repo(tmp_path)
    (tmp_path / "modulo.py").write_text("x = 1\n", encoding="utf-8")
    _git(tmp_path, "add", "modulo.py")
    destino = tmp_path.parent / (tmp_path.name + "-base")
    destino.mkdir()
    base = LocalGitAdapter(tmp_path).extrair_base(None, destino)
    assert base == ARVORE_VAZIA
    assert list(destino.iterdir()) == []


# cenario: no primeiro commit nenhum arquivo é intocado
def test_no_primeiro_commit_nenhum_arquivo_e_intocado(tmp_path):
    _repo(tmp_path)
    _commitar(tmp_path, "modulo.py")
    assert LocalGitAdapter(tmp_path).intocados(None, ".") == set()


# cenario: o review no primeiro commit mede de verdade
def test_o_review_no_primeiro_commit_mede_de_verdade(tmp_path, monkeypatch, capsys):
    _repo(tmp_path)
    (tmp_path / "modulo.py").write_text("def dobro(n):\n    return n * 2\n", encoding="utf-8")
    (tmp_path / "test_modulo.py").write_text(
        "from modulo import dobro\n\n\ndef test_dobro():\n    assert dobro(2) == 4\n", encoding="utf-8")
    _git(tmp_path, "add", ".")
    monkeypatch.chdir(tmp_path)
    cli.main(["review", "--task", "primeiro"])
    saida = capsys.readouterr().out
    assert "não há nenhuma mudança a analisar" not in saida
    relatorio = (tmp_path / ".sentry" / "reports" / "latest-primeiro.md").read_text(encoding="utf-8")
    assert "modulo.py" in relatorio
    assert "não há nenhuma mudança a analisar" not in relatorio
