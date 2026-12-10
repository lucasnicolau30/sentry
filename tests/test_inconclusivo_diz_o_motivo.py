"""O inconclusivo diz o motivo e só aparece quando falta evidência de verdade."""
import subprocess
from pathlib import Path

from sentrytest import cli
from sentrytest.application.analyze import analyze
from sentrytest.application.reporting import markdown_report

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

LOJA = "def total():\n    return 1\n"
TESTE = f"from loja import total\n\n{M}o total existe\ndef test_total():\n    assert total() == 1\n"


def _git(root: Path, *args: str):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _projeto(tmp_path: Path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    cli.main(["init"])
    (tmp_path / "loja.py").write_text(LOJA, encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_loja.py").write_text(TESTE, encoding="utf-8")
    spec = tmp_path / ".sentry/specs/base"
    spec.mkdir(parents=True)
    (spec / "CASES.md").write_text(
        "# Base\n\n## Prompt\n\nBase\n\n## Caso: o total existe\n\n- **Requisito:** x\n- **Camada:** backend\n- **Tipo:** unitário\n"
        "- **Prioridade:** alta\n- **Dado:** x\n- **Quando:** x\n- **Então:** x\n", encoding="utf-8")
    with (tmp_path / ".gitignore").open("a", encoding="utf-8") as arquivo:
        arquivo.write("\n__pycache__/\n.pytest_cache/\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    return tmp_path


def _payload_inconclusivo() -> dict:
    return {"data": {"id": "run-1", "project": "demo", "findings": [],
                     "verdict": {"status": "inconclusivo", "justification": "os testes não rodaram nesta análise"}}}


# cenario: mudanca so de comentario com testes passando e aprovada
def test_mudanca_so_de_comentario_com_testes_passando_e_aprovada(tmp_path: Path, monkeypatch):
    raiz = _projeto(tmp_path, monkeypatch)
    (raiz / "loja.py").write_text(LOJA + "\n# so um comentario\n", encoding="utf-8")
    assert analyze(raiz, "all", True).verdict.status.value == "aprovado"


# cenario: sem testes o veredito continua inconclusivo e diz por que
def test_sem_testes_continua_inconclusivo_e_diz_por_que(tmp_path: Path, monkeypatch):
    raiz = _projeto(tmp_path, monkeypatch)
    (raiz / "loja.py").write_text(LOJA + "\n# so um comentario\n", encoding="utf-8")
    veredito = analyze(raiz, "all", False).verdict
    assert veredito.status.value == "inconclusivo"
    assert "testes não rodaram" in veredito.justification


# cenario: diff vazio continua inconclusivo
def test_diff_vazio_continua_inconclusivo(tmp_path: Path, monkeypatch):
    raiz = _projeto(tmp_path, monkeypatch)
    # No primeiro commit tudo e' novo e e' medido; a arvore limpa so' fica sem mudanca do segundo em diante.
    _git(raiz, "commit", "-q", "--allow-empty", "-m", "segundo")
    veredito = analyze(raiz, "all", True).verdict
    assert veredito.status.value == "inconclusivo"
    assert "nenhuma mudança" in veredito.justification


# cenario: o relatorio mostra o motivo do inconclusivo
def test_relatorio_mostra_o_motivo():
    linha = next(l for l in markdown_report(_payload_inconclusivo()).splitlines() if l.startswith("- Veredito:"))
    assert "Motivo: os testes não rodaram nesta análise" in linha


# cenario: o terminal mostra o motivo do inconclusivo
def test_terminal_mostra_o_motivo():
    assert cli._motivos_do_veredito(_payload_inconclusivo()) == ["  - Motivo: os testes não rodaram nesta análise."]


# cenario: history diz variacao em vez de numero solto
def test_history_diz_variacao(tmp_path: Path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    rodadas = [{"data": {"id": "a", "timestamp": "2026-12-02T10:00:00+00:00"}}, {"data": {"id": "b", "timestamp": "2026-12-02T11:00:00+00:00"}}]
    monkeypatch.setattr(cli, "load_runs", lambda raiz: rodadas)
    monkeypatch.setattr(cli, "compare", lambda a, b: {
        "comparable": True, "coverage": {"global_percent_delta": 0, "changed_percent_delta": 0},
        "tests": {"passed_delta": 0, "failed_delta": 0, "skipped_delta": 0, "not_run_delta": 0},
        "new": [], "resolved": [], "persistent": [], "verdict": {"from": "aprovado", "to": "aprovado"}})
    cli.main(["history"])
    saida = capsys.readouterr().out
    assert "Variação da cobertura global: sem mudança" in saida
    assert "passaram sem mudança" in saida
    assert "Cobertura global: 0" not in saida


# --- aprovado, nada a medir ---------------------------------------------------------------------------------------

MOTIVO_NADA_A_MEDIR = "nada a medir: a mudança não tem linha de código a medir (só comentário, texto ou configuração) e os testes passaram"


def _payload_aprovado(justificativa: str) -> dict:
    return {"data": {"id": "run-2", "project": "demo", "findings": [], "verdict": {"status": "aprovado", "justification": justificativa}}}


# cenario: aprovado sem linha a medir diz nada a medir
def test_aprovado_sem_linha_a_medir_diz_nada_a_medir(tmp_path: Path, monkeypatch):
    raiz = _projeto(tmp_path, monkeypatch)
    (raiz / "loja.py").write_text(LOJA + "\n# so um comentario\n", encoding="utf-8")
    veredito = analyze(raiz, "all", True).verdict
    assert veredito.status.value == "aprovado" and veredito.justification.startswith("nada a medir")


# cenario: o relatorio e o terminal mostram nada a medir
def test_relatorio_e_terminal_mostram_nada_a_medir():
    payload = _payload_aprovado(MOTIVO_NADA_A_MEDIR)
    linha = next(l for l in markdown_report(payload).splitlines() if l.startswith("- Veredito:"))
    assert "Motivo: nada a medir" in linha
    assert cli._motivos_do_veredito(payload) == [f"  - Motivo: {MOTIVO_NADA_A_MEDIR}."]


# cenario: aprovado normal nao traz motivo
def test_aprovado_normal_nao_traz_motivo(tmp_path: Path, monkeypatch):
    raiz = _projeto(tmp_path, monkeypatch)
    (raiz / "loja.py").write_text("def total():\n    return 1\n\n\ndef outra():\n    return 2\n", encoding="utf-8")
    (raiz / "tests/test_loja.py").write_text(TESTE + "\n\ndef test_outra():\n    from loja import outra\n    assert outra() == 2\n", encoding="utf-8")
    veredito = analyze(raiz, "all", True).verdict
    assert veredito.status.value == "aprovado" and not veredito.justification.startswith("nada a medir")
    payload = _payload_aprovado("Veredito calculado pelas regras determinísticas aplicadas.")
    assert "Motivo" not in markdown_report(payload) and cli._motivos_do_veredito(payload) == []
