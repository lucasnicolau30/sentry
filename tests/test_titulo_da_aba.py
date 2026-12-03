"""A aba do navegador mostra só o nome do produto."""
import re
from pathlib import Path

M = "# " + "cenario: "  # montado em partes: o extrator não pode ler os marcadores destes exemplos

INDEX = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


# cenario: titulo da aba e so o nome
def test_titulo_da_aba_e_so_o_nome():
    titulo = re.search(r"<title>(.*?)</title>", INDEX.read_text(encoding="utf-8"), re.DOTALL)
    assert titulo and titulo.group(1).strip() == "Sentry"
