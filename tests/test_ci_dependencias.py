"""O ci.yml instala o que a suíte importa."""
from __future__ import annotations

from pathlib import Path

CI = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "ci.yml"


# cenario: os dois passos de instalacao da CI trazem o pyyaml
def test_os_dois_passos_de_instalacao_da_ci_trazem_o_pyyaml():
    linhas = [l.split() for l in CI.read_text(encoding="utf-8").splitlines() if "pip install pytest" in l]
    assert len(linhas) == 2
    assert all("pyyaml" in linha for linha in linhas)
