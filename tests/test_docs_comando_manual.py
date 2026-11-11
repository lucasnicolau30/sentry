"""O `sentry manual` aparece no site: na referência de comandos da documentação e no card dos vídeos da landing."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENTS = ROOT / "frontend" / "src" / "components"


def _plano(texto: str) -> str:
    """O texto corrido de um trecho JSX, sem marcas nem quebras de linha."""
    return " ".join(re.sub(r"<[^>]+>|\{\" \"\}", " ", texto).split())


def _entradas_do_manual() -> list[str]:
    """As entradas `sentry manual` da página, a de português e a de inglês, como estão no arquivo."""
    pagina = (COMPONENTS / "DocsPage.tsx").read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r'command: "sentry manual .*?(?=\n\s+command:|\n\s+icon:|\n  \],|\n\];)', pagina, flags=re.S)


# cenario: a referencia de comandos traz o manual em portugues e em ingles
def test_a_referencia_de_comandos_traz_o_manual_em_portugues_e_em_ingles():
    bruto_pt, bruto_en = _entradas_do_manual()
    assert 'command: "sentry manual [<modulo>] [--lang pt|en]"' in bruto_pt      # a sintaxe, antes de tirar as marcas JSX
    assert 'command: "sentry manual [<module>] [--lang pt|en]"' in bruto_en
    pt, en = _plano(bruto_pt), _plano(bruto_en)
    assert ".sentry/manual/manual-&lt;idioma&gt;.pdf" in pt and ".sentry/manual/manual-&lt;lang&gt;.pdf" in en
    assert "sem vídeo, sem agente e sem gastar token" in pt and "Detalhes na aba Vídeos" in pt
    assert "no video, no agent and no tokens spent" in en and "Details in the Videos tab" in en


# cenario: o card dos videos da landing cita o manual em portugues e em ingles
def test_o_card_dos_videos_da_landing_cita_o_manual_em_portugues_e_em_ingles():
    grade = " ".join((COMPONENTS / "FeatureGrid.tsx").read_text(encoding="utf-8").split())
    plano = _plano(grade)
    assert 'className="text-[var(--text-h)]">sentry manual</span>' in grade       # destacado como os demais comandos
    assert "sentry manual monta o manual do usuário em PDF a partir do mesmo roteiro, sem agente e sem gastar token" in plano
    assert "sentry manual builds the user manual as a PDF from the same script, with no agent and no tokens spent" in plano
