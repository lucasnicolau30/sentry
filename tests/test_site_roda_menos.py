"""Mudança só no site não precisa da suíte Python inteira: bastam os testes declarados que leem o site."""
from pathlib import Path

from sentrytest.application.analyze import analyze
from sentrytest.application.reuse import last_executed_run

from test_mudanca_so_no_site import _escrever, _git, _mudar_o_site, _projeto, _relatorio

# O teste que não lê o site deixa um rastro quando roda.
OUTRO = "from pathlib import Path\n\ndef test_outro():\n    Path('rodou_o_outro.txt').write_text('sim')\n"
LE_O_SITE = ("from pathlib import Path\n\ndef test_site():\n"
             "    assert 'Seta' in Path('frontend/src/Seta.tsx').read_text()\n")


def _montar(tmp_path: Path, monkeypatch, lista: str | None = '["tests/test_site_*.py"]') -> Path:
    root = _projeto(tmp_path, monkeypatch)
    _escrever(root, "tests/test_outro.py", OUTRO)
    _escrever(root, "tests/test_site_texto.py", LE_O_SITE)
    if lista is not None:
        toml = (root / "sentry.toml").read_text(encoding="utf-8")
        (root / "sentry.toml").write_text(toml.replace('cwd = "frontend"\n', f'cwd = "frontend"\nsite_tests = {lista}\n'),
                                          encoding="utf-8")
    with (root / ".gitignore").open("a", encoding="utf-8") as arquivo:
        arquivo.write("rodou_o_outro.txt\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "testes")
    return root


def _rodou_o_outro(root: Path) -> bool:
    return (root / "rodou_o_outro.txt").exists()


# cenario: mudanca so no site roda so os testes de python que leem o site
def test_roda_so_os_declarados(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    _mudar_o_site(root)
    run = analyze(root, "all", True)
    assert not _rodou_o_outro(root)
    assert run.configuration["test_execution"]["passed"] == 1
    assert run.configuration["partial_suite"] == {"files": ["tests/test_site_texto.py"]}
    assert run.configuration["coverage"]["global_percent"] is None
    assert run.verdict.status.value == "aprovado"


# cenario: sem a lista declarada a suite inteira continua rodando
def test_sem_lista_roda_tudo(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch, lista=None)
    _mudar_o_site(root)
    run = analyze(root, "all", True)
    assert _rodou_o_outro(root)
    assert "partial_suite" not in run.configuration


# cenario: lista que nao encontra arquivo nenhum roda a suite inteira
def test_lista_vazia_roda_tudo(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch, lista='["tests/nao_existe_*.py"]')
    _mudar_o_site(root)
    analyze(root, "all", True)
    assert _rodou_o_outro(root)


# cenario: mudanca com python roda a suite inteira mesmo com a lista
def test_com_python_roda_tudo(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    _mudar_o_site(root)
    _escrever(root, "loja.py", "def total():\n    return 1\n")
    run = analyze(root, "all", True)
    assert _rodou_o_outro(root)
    assert "partial_suite" not in run.configuration


# cenario: falha num teste que le o site reprova
def test_falha_no_teste_do_site_reprova(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    _mudar_o_site(root)
    _escrever(root, "frontend/src/Seta.tsx", "export const Outra = 2;\n")
    assert analyze(root, "all", True).verdict.status.value == "reprovado"


# cenario: o relatorio diz que a suite de python rodou em parte
def test_relatorio_avisa_a_suite_parcial(tmp_path: Path, monkeypatch, capsys):
    root = _montar(tmp_path, monkeypatch)
    _mudar_o_site(root)
    texto = _relatorio(root, capsys)
    assert "só os testes de Python que leem o site" in texto
    assert "o restante não rodou" in texto


# cenario: execucao parcial nao e reaproveitada como completa
def test_parcial_nao_vira_cache(tmp_path: Path, monkeypatch):
    root = _montar(tmp_path, monkeypatch)
    _mudar_o_site(root)
    primeira = analyze(root, "all", True)
    segunda = analyze(root, "all", True)
    assert not segunda.configuration["from_cache"]
    payload = {"data": {"id": primeira.id, "configuration": primeira.configuration}}
    assert last_executed_run([payload]) is None
