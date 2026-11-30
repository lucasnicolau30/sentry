"""Um caso só conta como coberto quando o marcador tem o nome exato dele."""
from pathlib import Path

from sentrytest import cli
from sentrytest.application.traceability import build_traceability
from sentrytest.ports.inputs import SpecScenario

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos


def _ligar(tmp_path: Path, arquivos: dict[str, str], *casos: str, linhas=None):
    (tmp_path / "tests").mkdir(exist_ok=True)
    for nome, texto in arquivos.items():
        (tmp_path / "tests" / nome).write_text(texto, encoding="utf-8")
    resultado = build_traceability(tuple(SpecScenario(c, "", "", "") for c in casos), tmp_path,
                                   changed_test_lines=linhas or {})
    return resultado, {item["name"]: item for item in resultado["scenarios"]}


# cenario: o marcador com o nome do caso cobre mesmo sem acento e em maiusculas
def test_marcador_exato_sem_acento(tmp_path: Path):
    _, casos = _ligar(tmp_path, {"test_a.py": M + "REJEITA E-MAIL SEM DOMINIO\ndef test_x():\n    pass\n"},
                      "rejeita e-mail sem domínio")
    assert casos["rejeita e-mail sem domínio"]["tests"] == [str(Path("tests/test_a.py"))]


# cenario: nome contido no nome de outro caso nao cobre
def test_nome_pela_metade(tmp_path: Path):
    resultado, casos = _ligar(tmp_path, {"test_a.py": M + "os cards orbitam\ndef test_x():\n    pass\n"},
                              "os cards orbitam", "no tablet os cards orbitam")
    assert casos["os cards orbitam"]["covered"]
    assert not casos["no tablet os cards orbitam"]["covered"]
    assert resultado["scenarios_without_tests"] == ["no tablet os cards orbitam"]


# cenario: nome de funcao parecido sem marcador nao cobre
def test_nome_de_funcao(tmp_path: Path):
    _, casos = _ligar(tmp_path, {"test_b.py": "def test_email():\n    pass\n"}, "rejeita email sem dominio")
    assert casos["rejeita email sem dominio"]["tests"] == []


# cenario: caso com marcador exato lista so os arquivos marcados
def test_sem_arquivo_a_mais(tmp_path: Path):
    _, casos = _ligar(tmp_path, {"test_a.py": M + "rejeita email sem dominio\ndef test_x():\n    pass\n",
                                 "test_b.py": "def test_email():\n    pass\n"}, "rejeita email sem dominio")
    assert casos["rejeita email sem dominio"]["tests"] == [str(Path("tests/test_a.py"))]


# cenario: o relatorio aponta o teste parecido sem contar como coberto
def test_relatorio_aponta_o_parecido(tmp_path: Path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    cli.main(["init"])
    cli.main(["new", "cadastro", "--prompt", "cadastro"])
    (tmp_path / ".sentry/specs/cadastro/CASES.md").write_text(
        "# Cadastro\n\n## Prompt\n\ncadastro\n\n## Caso: rejeita email sem dominio\n\n- **Requisito:** x\n"
        "- **Camada:** backend\n- **Tipo:** unitário\n- **Prioridade:** alta\n- **Dado:** x\n- **Quando:** x\n"
        "- **Então:** x\n", encoding="utf-8")
    (tmp_path / "tests").mkdir(exist_ok=True)
    (tmp_path / "tests/test_cadastro.py").write_text("def test_email():\n    pass\n", encoding="utf-8")
    capsys.readouterr()
    cli.main(["run", "--spec", "cadastro"])
    relatorio = max((tmp_path / ".sentry/reports").glob("*.md"), key=lambda p: p.stat().st_mtime).read_text(encoding="utf-8")
    achado = next(linha for linha in relatorio.splitlines() if "scenario-without-test" in linha)
    assert "test_cadastro.py" in achado
    assert M + "rejeita email sem dominio" in achado
    assert "Cenários sem teste: 1" in relatorio


# cenario: marcador com o nome pela metade escrito na mudanca e orfao
def test_marcador_pela_metade_e_orfao(tmp_path: Path):
    resultado, _ = _ligar(tmp_path, {"test_a.py": M + "os cards orbitam\ndef test_x():\n    pass\n"},
                          "no tablet os cards orbitam", linhas={str(Path("tests/test_a.py")): (1,)})
    assert [m["marker"] for m in resultado["orphan_markers"]] == ["os cards orbitam"]
