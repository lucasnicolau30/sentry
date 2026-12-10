"""O arquivo por rota diz de que código saíram os prints, o que cada rota é e quando troca uma versão."""
import subprocess
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.adapters.local_tools import LocalGitAdapter
from sentrytest.application import archive as archive_module
from sentrytest.application.archive import render_readme_rotas, storage_path, write_archive_rotas
from sentrytest.init_project import initialize_project


def _git(raiz: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=raiz, capture_output=True, text=True, check=True)


def _repo_com_um_commit(raiz: Path) -> None:
    _git(raiz, "init", "-q")
    _git(raiz, "config", "user.email", "t@example.invalid")
    _git(raiz, "config", "user.name", "T")
    (raiz / "app.py").write_text("x = 1\n", encoding="utf-8")
    _git(raiz, "add", "app.py")
    _git(raiz, "commit", "-q", "-m", "inicio")


def _manifesto(rotas):
    return {"rotas": [{"rota": r, "slug": r.strip("/") or "raiz", "arquivos": ["desktop.png", "mobile.png"]}
                      for r in rotas], "erro": None}


def _captura_falsa(root, routes, *, login, destino, base_url, gravar_video, node_bin="node"):
    for rota in routes:
        slug = rota.strip("/") or "raiz"
        (destino / slug).mkdir(parents=True, exist_ok=True)
        (destino / slug / "desktop.png").write_bytes(b"png")
        (destino / slug / "mobile.png").write_bytes(b"png")
    return _manifesto(routes)


# cenario: o readme avisa quando os prints saíram com alterações não commitadas
@pytest.mark.parametrize("pendentes, aparece", [(True, True), (False, False), (None, False)])
def test_o_readme_avisa_quando_os_prints_sairam_com_alteracoes_nao_commitadas(pendentes, aparece):
    readme = render_readme_rotas("home", "1.0.0", _manifesto(["/"]), certificado=False,
                                 commit="6103c6d1d9cd0000", alteracoes_pendentes=pendentes)
    linha = next(l for l in readme.splitlines() if l.startswith("- Commit:"))
    assert linha.startswith("- Commit: 6103c6d1d9cd")
    assert ("alterações ainda não commitadas" in linha) is aparece


# cenario: o readme avisa quando os prints saíram com alterações não commitadas
def test_o_git_diz_se_ha_alteracao_nao_commitada_fora_do_sentry(tmp_path):
    _repo_com_um_commit(tmp_path)
    git = LocalGitAdapter(tmp_path)
    assert git.has_pending_changes() is False
    (tmp_path / ".sentry" / "storage").mkdir(parents=True)
    (tmp_path / ".sentry" / "storage" / "print.png").write_bytes(b"png")
    assert git.has_pending_changes() is False
    (tmp_path / "app.py").write_text("x = 2\n", encoding="utf-8")
    assert git.has_pending_changes() is True


# cenario: o readme avisa quando os prints saíram com alterações não commitadas
def test_fora_de_um_repositorio_git_nao_se_sabe_se_ha_alteracao(tmp_path):
    assert LocalGitAdapter(tmp_path).has_pending_changes() is None


# cenario: a legenda de cada rota aparece no readme
def test_a_legenda_de_cada_rota_aparece_no_readme(tmp_path, monkeypatch):
    monkeypatch.setattr(archive_module, "capture_routes", _captura_falsa)
    modulo = {"rotas": ["/erro", "/rota-que-nao-existe"], "legendas": {"/rota-que-nao-existe": "404: página não encontrada"}}
    destino, _ = write_archive_rotas(tmp_path, "erro", "1.0.0", modulo, {})
    readme = (destino / "README.md").read_text(encoding="utf-8")
    assert "| Rota | O que é | Desktop | Mobile |" in readme
    assert "| /rota-que-nao-existe | 404: página não encontrada | [print]" in readme
    assert "| /erro | — | [print]" in readme


# cenario: sem legendas o readme continua como antes
def test_sem_legendas_o_readme_continua_como_antes(tmp_path, monkeypatch):
    monkeypatch.setattr(archive_module, "capture_routes", _captura_falsa)
    destino, _ = write_archive_rotas(tmp_path, "home", "1.0.0", {"rotas": ["/"]}, {})
    readme = (destino / "README.md").read_text(encoding="utf-8")
    assert "| Rota | Desktop | Mobile |" in readme
    assert "O que é" not in readme


# cenario: legenda de rota que o módulo não declara é recusada
def test_legenda_de_rota_que_o_modulo_nao_declara_e_recusada(tmp_path, monkeypatch):
    chamadas = []
    monkeypatch.setattr(archive_module, "capture_routes", lambda *a, **k: chamadas.append(1))
    modulo = {"rotas": ["/erro"], "legendas": {"/errro": "Erro 500"}}
    with pytest.raises(ValueError, match="/errro"):
        write_archive_rotas(tmp_path, "erro", "1.0.0", modulo, {})
    assert chamadas == []


# cenario: legenda de rota que o módulo não declara é recusada
def test_a_legenda_deve_ser_texto(tmp_path):
    with pytest.raises(ValueError, match="legendas"):
        write_archive_rotas(tmp_path, "erro", "1.0.0", {"rotas": ["/erro"], "legendas": {"/erro": 500}}, {})


# cenario: rearquivar uma versão que já existe avisa antes de substituir
def test_rearquivar_uma_versao_que_ja_existe_avisa_antes_de_substituir(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    initialize_project(tmp_path)
    (tmp_path / "sentry.toml").write_text(
        '[project]\nname = "demo"\n\n[modules.home]\nrotas = ["/"]\n', encoding="utf-8")
    monkeypatch.setattr(archive_module, "capture_routes", _captura_falsa)

    assert cli.main(["archive", "home", "--version", "1.0.0"]) == 0
    primeira = capsys.readouterr().out
    assert "já existe" not in primeira

    assert cli.main(["archive", "home", "--version", "1.0.0"]) == 0
    segunda = capsys.readouterr().out
    assert "a versão 1.0.0 do módulo home já existe e será substituída" in segunda
    assert (storage_path(tmp_path) / "home-1.0.0" / "README.md").exists()
