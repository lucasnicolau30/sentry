"""O que decide o veredito vem primeiro; a matriz de casos cobertos e as classes não aplicáveis vão para o fim."""
import subprocess
from pathlib import Path

from sentrytest import cli
from sentrytest.application.reporting import markdown_report

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos


def _caso(identificador: str, status: str) -> dict:
    return {"id": identificador, "layer": "backend", "status": status, "expected_result": "faz algo",
            "priority": "alta", "test_type": "unitário", "related_test": "tests/test_x.py"}


def _payload(**extra) -> dict:
    dados = {"id": "run-1", "project": "demo", "verdict": {"status": "aprovado"}, "findings": [],
             "test_cases": [_caso("TC-01-caso-coberto", "coberto"), _caso("TC-02-caso-pulado", "não executado")],
             "configuration": {"git_change": {"files": ["src/app.py"]}, "cases": {"total": 2, "by_status": {"coberto": 1, "não executado": 1}},
                               "justified_classes": ["email/espacos — o formulário faz trim"]}}
    dados.update(extra)
    return {"data": dados}


def _projeto(tmp_path: Path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True, capture_output=True)
    cli.main(["init"])
    pasta = tmp_path / ".sentry/specs/demo"
    pasta.mkdir(parents=True)
    (pasta / "CASES.md").write_text(
        "# Demo\n\n## Prompt\n\nDemo\n\n## Caso: um caso\n\n- **Requisito:** x\n- **Camada:** backend\n- **Tipo:** unitário\n"
        "- **Prioridade:** alta\n- **Dado:** x\n- **Quando:** x\n- **Então:** x\n", encoding="utf-8")
    return tmp_path


# cenario: relatorio lista primeiro so os casos que pedem atencao
def test_relatorio_lista_primeiro_so_os_casos_que_pedem_atencao():
    texto = markdown_report(_payload())
    inicio = texto.index("## Casos que pedem atenção")
    fim = texto.index("## ", inicio + 5)
    secao = texto[inicio:fim]
    assert "caso pulado" in secao and "caso coberto" not in secao
    assert inicio < texto.index("## Evidência")


# cenario: casos cobertos e classes nao aplicaveis ficam no fim
def test_cobertos_e_classes_ficam_no_fim():
    texto = markdown_report(_payload())
    assert texto.index("## Evidência") < texto.index("## Matriz de casos") < texto.index("## Classes não aplicáveis")
    assert texto.index("caso coberto") > texto.index("## Matriz de casos")


# cenario: o relatorio conta os casos no contexto
def test_contexto_conta_os_casos():
    texto = markdown_report(_payload())
    contexto = texto[texto.index("## Contexto"):texto.index("## Contexto") + 600]
    assert "- Casos: 2 (coberto=1, não executado=1)" in contexto


# cenario: review mostra o resumo e o caminho do relatorio
def test_review_mostra_o_resumo_e_o_caminho(tmp_path: Path, monkeypatch, capsys):
    _projeto(tmp_path, monkeypatch)
    capsys.readouterr()
    cli.main(["review", "--task", "t", "--no-tests"])
    saida = capsys.readouterr().out
    assert "# Sentry Report" in saida and "Relatório completo:" in saida and "latest-" in saida
    assert "## Matriz de casos" not in saida and "## Classes não aplicáveis" not in saida


# cenario: sentry report continua mostrando o relatorio inteiro
def test_report_continua_mostrando_tudo(tmp_path: Path, monkeypatch, capsys):
    _projeto(tmp_path, monkeypatch)
    cli.main(["review", "--task", "t", "--no-tests"])
    capsys.readouterr()
    cli.main(["report"])
    assert "## Matriz de casos" in capsys.readouterr().out


# cenario: erros de infraestrutura continuam visiveis no resumo
def test_resumo_mantem_os_erros_de_infraestrutura(capsys):
    payload = _payload(infrastructure_errors=[{"stage": "testes", "cause": "pytest", "message": "pytest sumiu", "retryable": True}])
    cli._print_pretty(payload, markdown_report(payload), relatorio=".sentry/reports/latest-x.md")
    saida = capsys.readouterr().out
    assert "pytest sumiu" in saida and "Relatório completo: .sentry/reports/latest-x.md" in saida


# cenario: check do review resume avisos e classes nao aplicaveis
def test_review_resume_as_classes_nao_aplicaveis(tmp_path: Path, monkeypatch, capsys):
    raiz = _projeto(tmp_path, monkeypatch)
    dispensas = "".join(f"- **campo{i}/vazio**: nao se aplica {i}\n" for i in range(7))
    arquivo = raiz / ".sentry/specs/demo/CASES.md"
    arquivo.write_text(arquivo.read_text(encoding="utf-8") + f"\n## Classes não aplicáveis\n\n{dispensas}", encoding="utf-8")
    capsys.readouterr()
    cli.main(["review", "--task", "t", "--no-tests"])
    saida = capsys.readouterr().out
    assert "7 classe(s) não aplicável(is)" in saida
    assert saida.count("[classe nao aplicavel]") == 0


# cenario: check sozinho continua listando cada classe
def test_check_sozinho_lista_cada_classe(tmp_path: Path, monkeypatch, capsys):
    raiz = _projeto(tmp_path, monkeypatch)
    dispensas = "".join(f"- **campo{i}/vazio**: nao se aplica {i}\n" for i in range(7))
    arquivo = raiz / ".sentry/specs/demo/CASES.md"
    arquivo.write_text(arquivo.read_text(encoding="utf-8") + f"\n## Classes não aplicáveis\n\n{dispensas}", encoding="utf-8")
    capsys.readouterr()
    cli.main(["check", "demo"])
    assert capsys.readouterr().out.count("[classe nao aplicavel]") == 7


# cenario: o check de todas as specs nao lista todos os nomes
def test_check_all_com_muitas_specs_mostra_so_a_quantidade(tmp_path: Path, monkeypatch, capsys):
    raiz = _projeto(tmp_path, monkeypatch)
    base = (raiz / ".sentry/specs/demo/CASES.md").read_text(encoding="utf-8")
    for nome in ("a", "b", "c"):
        (raiz / f".sentry/specs/{nome}").mkdir()
        (raiz / f".sentry/specs/{nome}/CASES.md").write_text(base.replace("um caso", f"caso {nome}"), encoding="utf-8")
    capsys.readouterr()
    cli.main(["check", "all"])
    saida = capsys.readouterr().out
    assert "all (4 specs)" in saida and "all (a, b" not in saida


# cenario: muitas limitacoes viram uma contagem no resumo
def test_muitas_limitacoes_viram_contagem(capsys):
    payload = _payload()
    payload["data"]["configuration"]["impact"] = {"limitations": [f"limite {i}" for i in range(6)]}
    cli._print_pretty(payload, markdown_report(payload), relatorio=".sentry/reports/latest-x.md")
    saida = capsys.readouterr().out
    assert "6 limitação(ões) registrada(s)" in saida and "limite 3" not in saida


# cenario: poucas limitacoes continuam no resumo
def test_poucas_limitacoes_continuam_no_resumo(capsys):
    payload = _payload()
    payload["data"]["configuration"]["impact"] = {"limitations": ["so este"]}
    cli._print_pretty(payload, markdown_report(payload), relatorio=".sentry/reports/latest-x.md")
    assert "so este" in capsys.readouterr().out
