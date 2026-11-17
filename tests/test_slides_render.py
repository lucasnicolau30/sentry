"""`sentry slides --render`: o agente monta o HTML e o Sentry exporta o PDF.

O agente é simulado: o que importa é o que o Sentry decide antes e depois dele (pré-requisitos, o
prompt, onde o HTML cai). Só os testes da exportação do PDF abrem uma página local no Playwright, e
são pulados onde ele não está instalado. Nenhum teste gasta token.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import prompts, slides, slides_render, training

ROTEIRO = {"base": "http://127.0.0.1:8100", "titulo": "Como criar uma conta", "passos": [
    {"titulo": "Abrir o cadastro", "fala": "Esta é a tela de cadastro.", "acao": {"ir": "/cadastro"}},
    {"titulo": "Salvar", "fala": "Clique em Salvar.", "acao": {"clicar": "#salvar"}}]}

TOKENS = ("nome: Loja Verde", "cor_fundo: #000000", "cor_texto: #ffffff", "cor_acento: #39ff14",
          "fonte_titulo: Geist", "fonte_corpo: Arial")

SPEC = """# Spec mínima

## Prompt

p

## Campos

- **coisa**: coisa — qualquer valor

## Caso: caso valido

- **Requisito:** r
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** coisa/valido
- **Dado:** d
- **Quando:** q
- **Então:** e
- **Entrada:** `coisa = a`

## Classes não aplicáveis
"""

NAVEGADOR_INSTALADO = training.navegador_instalado


def escrever(raiz: Path, relativo: str, texto: str) -> Path:
    caminho = raiz / relativo
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto, encoding="utf-8", newline="\n")
    return caminho


def brand(raiz: Path, *tokens: str) -> None:
    escrever(raiz, ".sentry/brand.md", "---\n" + "\n".join(tokens) + "\n---\n")


@pytest.fixture
def ambiente(tmp_path: Path, monkeypatch) -> dict:
    """Projeto com roteiro e brand completo, a skill instalada e um agente que grava o HTML pedido."""
    home = tmp_path / "home"
    (home / ".claude" / "skills" / "frontend-slides").mkdir(parents=True)
    (home / ".claude" / "skills" / "frontend-slides" / "SKILL.md").write_text("---\nname: frontend-slides\n---\n", encoding="utf-8")
    projeto = tmp_path / "projeto"
    escrever(projeto, ".sentry/specs/spec-minima/CASES.md", SPEC)
    escrever(projeto, ".sentry/training/cadastro.json", json.dumps(ROTEIRO))
    brand(projeto, *TOKENS)
    chamadas, exportacoes = [], []
    comportamento = {"grava_html": True, "codigo": 0, "tempo_esgotado": False}

    def run(comando, **kwargs):
        chamadas.append(comando)
        if comportamento["tempo_esgotado"]:
            return (_ for _ in ()).throw(subprocess.TimeoutExpired(comando, 1))  # levanta sem um `raise` solto no teste
        if comportamento["grava_html"]:
            escrever(projeto, ".sentry/slides/cadastro-pt.html", '<section class="slide">Capa</section>')
        return subprocess.CompletedProcess(comando, comportamento["codigo"], stdout="resposta do agente",
                                           stderr="falhou feio" if comportamento["codigo"] else "")

    def exportar(html, pdf):
        exportacoes.append((html, pdf))
        pdf.write_bytes(b"%PDF-1.4 falso")
        return pdf

    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    monkeypatch.setattr(slides_render.shutil, "which", lambda nome: f"/bin/{nome}")
    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(training, "garantir_playwright", lambda **kwargs: None)
    monkeypatch.setattr(slides_render, "exportar_pdf", exportar)
    # A medida do HTML é simulada (o HTML do teste é um texto qualquer): (slides, largura, altura). O deck do
    # `cadastro` tem a capa, 2 passos e o fechamento, 4 slides.
    medidas = {"valor": (4, 1920, 1080)}
    monkeypatch.setattr(slides_render, "medir_html", lambda html: medidas["valor"])
    monkeypatch.chdir(projeto)
    return {"projeto": projeto, "home": home, "chamadas": chamadas, "exportacoes": exportacoes, "agente": comportamento,
            "medidas": medidas}


def slides_dir(ambiente) -> Path:
    return ambiente["projeto"] / ".sentry" / "slides"


def deck_pronto(raiz: Path) -> str:
    slides.sincronizar(raiz, "cadastro", "pt")
    return (raiz / ".sentry" / "slides" / "cadastro.md").read_text(encoding="utf-8")


# cenario: o prompt de slides traz o titulo o idioma o destino e os slides sem comentarios
def test_o_prompt_de_slides_traz_o_titulo_o_idioma_o_destino_e_os_slides_sem_comentarios(ambiente):
    projeto = ambiente["projeto"]
    texto = deck_pronto(projeto)
    prompt = slides_render.montar_prompt(projeto, "cadastro", "pt", texto, Path(".sentry/slides/cadastro-pt.html"))
    assert '"Como criar uma conta"' in prompt and "português do Brasil" in prompt
    assert "exatamente em .sentry/slides/cadastro-pt.html" in prompt
    resto = prompt.split("\n\nSlides:\n")[1]
    assert resto.startswith("# Como criar uma conta") and "1. Abrir o cadastro\n   Esta é a tela de cadastro." in resto
    assert "<!--" not in resto and "modulo: cadastro" not in resto and "---" not in resto


# cenario: o prompt de slides nao pede previews de estilo nem permite cor fora do brand
def test_o_prompt_de_slides_nao_pede_previews_de_estilo_nem_permite_cor_fora_do_brand(ambiente):
    prompt = slides_render.montar_prompt(ambiente["projeto"], "cadastro", "pt", deck_pronto(ambiente["projeto"]),
                                         Path(".sentry/slides/cadastro-pt.html"))
    assert prompt.startswith("/frontend-slides ")
    assert "definida em .sentry/brand.md" in prompt
    assert "não mostre prévias, não proponha estilos nem presets e não use cor ou fonte fora dos valores abaixo" in prompt
    assert '<section class="slide">' in prompt and "1920x1080" in prompt and "HTML único" in prompt


# cenario: o prompt de slides leva os tokens do brand e o bloco de estilo do texto
def test_o_prompt_de_slides_leva_os_tokens_do_brand_e_o_bloco_de_estilo_do_texto(ambiente):
    brand(ambiente["projeto"], *TOKENS, "limite_palavras: 15")
    prompt = slides_render.montar_prompt(ambiente["projeto"], "cadastro", "pt", deck_pronto(ambiente["projeto"]),
                                         Path(".sentry/slides/cadastro-pt.html"))
    for linha in ("- cor_fundo: #000000", "- cor_texto: #ffffff", "- cor_acento: #39ff14", "- fonte_titulo: Geist", "- fonte_corpo: Arial"):
        assert linha in prompt
    assert "Modo procedimento: comece pelo verbo no imperativo, uma ação por frase, até 15 palavras por frase" in prompt


# cenario: o template slides do projeto sobrescreve o do pacote e o eject o copia
def test_o_template_slides_do_projeto_sobrescreve_o_do_pacote_e_o_eject_o_copia(ambiente, capsys):
    projeto = ambiente["projeto"]
    assert cli.main(["prompts", "eject", "slides"]) == cli.EXIT_OK
    copia = projeto / ".sentry" / "prompts" / "slides.md"
    assert copia.read_text(encoding="utf-8").rstrip("\n") == prompts.texto_do_pacote("slides")
    capsys.readouterr()
    assert cli.main(["check", "spec-minima"]) == 0
    copia.write_text("/frontend-slides Só {{titulo}}, em {{idioma}}, para {{saida}}. {{deck}}\n", encoding="utf-8")
    prompt = slides_render.montar_prompt(projeto, "cadastro", "pt", deck_pronto(projeto), Path("x.html"))
    assert prompt.startswith('/frontend-slides Só Como criar uma conta, em português do Brasil (PT-BR), para x.html. # Como criar')


# cenario: o check recusa template de slides sem uma variavel obrigatoria
def test_o_check_recusa_template_de_slides_sem_uma_variavel_obrigatoria(ambiente, capsys):
    escrever(ambiente["projeto"], ".sentry/prompts/slides.md", "/frontend-slides {{titulo}} {{idioma}} {{saida}}\n")
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    assert ".sentry/prompts/slides.md" in saida and "falta a variável obrigatória {{deck}}" in saida


# cenario: render monta o esqueleto aciona o agente e grava o html e o pdf
def test_render_monta_o_esqueleto_aciona_o_agente_e_grava_o_html_e_o_pdf(ambiente, capsys):
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    assert len(ambiente["chamadas"]) == 1
    for nome in ("cadastro.md", "cadastro-pt.html", "cadastro-pt.pdf"):
        assert (slides_dir(ambiente) / nome).is_file()
        assert f".sentry/slides/{nome}" in saida
    assert "Como criar uma conta" in ambiente["chamadas"][0][2]
    assert ambiente["exportacoes"][0][0].name == "cadastro-pt.html"


# cenario: o agente padrao e o claude com as ferramentas liberadas e o declarado em video agente vale
def test_o_agente_padrao_e_o_claude_com_as_ferramentas_liberadas_e_o_declarado_em_video_agente_vale(ambiente):
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_OK
    padrao = ambiente["chamadas"][0]
    assert padrao[0] == "/bin/claude" and padrao[1] == "-p" and "--allowedTools" in padrao
    assert padrao[2].startswith("/frontend-slides ")
    escrever(ambiente["projeto"], "sentry.toml", '[video]\nagente = ["meu-agente", "--rodar", "{prompt}"]\n')
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_OK
    declarado = ambiente["chamadas"][1]
    assert declarado[0] == "/bin/meu-agente" and declarado[1] == "--rodar"
    assert declarado[2].startswith("Use a skill frontend-slides. Monte os slides em HTML")


# cenario: brand sem os cinco tokens recusa o render antes de acionar o agente
def test_brand_sem_os_cinco_tokens_recusa_o_render_antes_de_acionar_o_agente(ambiente, capsys):
    brand(ambiente["projeto"], "cor_acento: #39ff14")
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    for token in ("cor_fundo", "cor_texto", "fonte_titulo", "fonte_corpo"):
        assert token in saida
    assert ambiente["chamadas"] == [] and not slides_dir(ambiente).exists()


# cenario: brand invalido recusa o render antes de acionar o agente
def test_brand_invalido_recusa_o_render_antes_de_acionar_o_agente(ambiente, capsys):
    brand(ambiente["projeto"], *TOKENS, "cor_acento: verde")
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert ".sentry/brand.md" in saida and "cor_acento" in saida
    assert ambiente["chamadas"] == []


# cenario: deck invalido recusa o render antes de acionar o agente
def test_deck_invalido_recusa_o_render_antes_de_acionar_o_agente(ambiente, capsys):
    escrever(ambiente["projeto"], ".sentry/slides/cadastro.md", "---\nmodulo: cadastro\n---\n# Titulo\n\n:::passos\n1. Um passo\n   Faça isto.\n")
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert ".sentry/slides/cadastro.md" in saida and "não foi fechado" in saida
    assert ambiente["chamadas"] == []


# cenario: sem o agente no PATH o render para com mensagem clara
def test_sem_o_agente_no_path_o_render_para_com_mensagem_clara(ambiente, monkeypatch, capsys):
    monkeypatch.setattr(slides_render.shutil, "which", lambda nome: None)
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "falta o agente" in saida and "claude" in saida and "[video] agente" in saida
    assert ambiente["chamadas"] == []


# cenario: sem a skill frontend-slides o render para com a instrucao
def test_sem_a_skill_frontend_slides_o_render_para_com_a_instrucao(ambiente, capsys):
    (ambiente["home"] / ".claude" / "skills" / "frontend-slides" / "SKILL.md").unlink()
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "falta a skill frontend-slides" in saida and ".claude/skills/frontend-slides" in saida
    assert ambiente["chamadas"] == []


# cenario: com agente declarado a skill nao e procurada
def test_com_agente_declarado_a_skill_nao_e_procurada(ambiente):
    (ambiente["home"] / ".claude" / "skills" / "frontend-slides" / "SKILL.md").unlink()
    escrever(ambiente["projeto"], "sentry.toml", '[video]\nagente = ["meu-agente", "{prompt}"]\n')
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_OK
    assert len(ambiente["chamadas"]) == 1


# cenario: agente que termina com erro para o render com o detalhe
def test_agente_que_termina_com_erro_para_o_render_com_o_detalhe(ambiente, capsys):
    ambiente["agente"]["codigo"] = 1
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "terminou com código 1" in saida and "falhou feio" in saida
    assert not (slides_dir(ambiente) / "cadastro-pt.pdf").exists()


# cenario: agente que nao grava o html para o render com o que ele respondeu
def test_agente_que_nao_grava_o_html_para_o_render_com_o_que_ele_respondeu(ambiente, capsys):
    ambiente["agente"]["grava_html"] = False
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "não deixou o HTML" in saida and "resposta do agente" in saida
    assert not (slides_dir(ambiente) / "cadastro-pt.pdf").exists() and ambiente["exportacoes"] == []


# cenario: html antigo e apagado antes de acionar o agente
def test_html_antigo_e_apagado_antes_de_acionar_o_agente(ambiente, capsys):
    escrever(ambiente["projeto"], ".sentry/slides/cadastro-pt.html", '<section class="slide">de ontem</section>')
    ambiente["agente"]["grava_html"] = False
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    assert "não deixou o HTML" in capsys.readouterr().out
    assert ambiente["exportacoes"] == []


# cenario: agente que passa do tempo maximo para o render
def test_agente_que_passa_do_tempo_maximo_para_o_render(ambiente, capsys):
    ambiente["agente"]["tempo_esgotado"] = True
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    assert "passou de 30 min sem terminar" in capsys.readouterr().out
    assert ambiente["exportacoes"] == []


PAGINA_COM_SLIDES = ('<!doctype html><style>body{margin:0}.slide{display:none;position:absolute;inset:0;font:200px sans-serif}'
                     '.slide.active{display:block}.s1{background:#c00}.s2{background:#0c0}.s3{background:#00c}</style>'
                     '<section class="slide s1 active">Um</section><section class="slide s2">Dois</section>'
                     '<section class="slide s3">Tres</section>')


def navegador_ou_pula():
    if training.sync_playwright is None or not NAVEGADOR_INSTALADO():
        pytest.skip("o Playwright e o Chromium não estão instalados")


# cenario: o pdf tem uma pagina por slide na ordem e em 16 por 9
def test_o_pdf_tem_uma_pagina_por_slide_na_ordem_e_em_16_por_9(tmp_path):
    navegador_ou_pula()
    pypdf = pytest.importorskip("pypdf")
    html = escrever(tmp_path, "slides.html", PAGINA_COM_SLIDES)
    pdf = slides_render.exportar_pdf(html, tmp_path / "slides.pdf")
    leitor = pypdf.PdfReader(str(pdf))
    assert len(leitor.pages) == 3
    for pagina in leitor.pages:
        assert float(pagina.mediabox.width) / float(pagina.mediabox.height) == pytest.approx(16 / 9, rel=1e-3)
    imagens = [hashlib.sha256(pagina.images[0].data).hexdigest() for pagina in leitor.pages]
    assert len(set(imagens)) == 3  # cada página é um slide diferente, na ordem do HTML


# cenario: html sem nenhum slide recusa a exportacao
def test_html_sem_nenhum_slide_recusa_a_exportacao(tmp_path):
    navegador_ou_pula()
    html = escrever(tmp_path, "vazio.html", "<!doctype html><body><div>nada de slide aqui</div></body>")
    with pytest.raises(ValueError, match='nenhum slide.*class="slide"'):
        slides_render.exportar_pdf(html, tmp_path / "vazio.pdf")
    assert not (tmp_path / "vazio.pdf").exists()


# cenario: falha do navegador na exportacao vira erro claro
def test_falha_do_navegador_na_exportacao_vira_erro_claro(tmp_path, monkeypatch):
    class NavegadorQuebrado:
        def __enter__(self):
            raise training.PlaywrightError("Executable doesn't exist at C:/chromium")

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(training, "sync_playwright", lambda: NavegadorQuebrado())
    html = escrever(tmp_path, "slides.html", PAGINA_COM_SLIDES)
    with pytest.raises(ValueError, match="a exportação do PDF falhou.*playwright install chromium"):
        slides_render.exportar_pdf(html, tmp_path / "slides.pdf")
    assert not (tmp_path / "slides.pdf").exists()


# cenario: sem a flag render o comando continua so na fase 1
def test_sem_a_flag_render_o_comando_continua_so_na_fase_1(ambiente):
    assert cli.main(["slides", "cadastro"]) == cli.EXIT_OK
    assert ambiente["chamadas"] == [] and ambiente["exportacoes"] == []
    assert [p.name for p in slides_dir(ambiente).iterdir()] == ["cadastro.md"]


# cenario: template dos slides fixa o layout por tipo e o logo na capa e no fecho
def test_template_dos_slides_fixa_o_layout_por_tipo_e_o_logo_na_capa_e_no_fecho(ambiente):
    projeto = ambiente["projeto"]
    prompt = slides_render.montar_prompt(projeto, "cadastro", "pt", deck_pronto(projeto),
                                         Path(".sentry/slides/cadastro-pt.html"))
    for trecho in ("a capa leva o logo do projeto, o título grande e o subtítulo",
                   "número do passo grande na cor de acento", "o fechamento leva a frase final, o próximo passo e o logo",
                   "1920x1080", "definida em .sentry/brand.md", "exatamente em .sentry/slides/cadastro-pt.html"):
        assert trecho in prompt


# cenario: slides grava o PDF quando o HTML esta no padrao
def test_slides_grava_o_pdf_quando_o_html_esta_no_padrao(ambiente):
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_OK
    assert (slides_dir(ambiente) / "cadastro-pt.pdf").is_file()


def reprovado(ambiente, capsys, medida):
    ambiente["medidas"]["valor"] = medida
    assert cli.main(["slides", "cadastro", "--render"]) == cli.EXIT_INFRA
    assert not (slides_dir(ambiente) / "cadastro-pt.pdf").exists()
    return capsys.readouterr().out


# cenario: slides conta tambem os slides extras escritos a mao
def test_slides_conta_tambem_os_slides_extras_escritos_a_mao(ambiente, capsys):
    slides.sincronizar(ambiente["projeto"], "cadastro", "pt")
    deck = slides_dir(ambiente) / "cadastro.md"
    deck.write_text(deck.read_text(encoding="utf-8").replace("## Fechamento", "## Extra\n\nTexto.\n\n## Fechamento"),
                    encoding="utf-8")
    saida = reprovado(ambiente, capsys, (4, 1920, 1080))
    assert "4 slide(s) no HTML" in saida and "o deck tem 5" in saida


# cenario: slides recusa HTML com slides a menos sem gerar o PDF
def test_slides_recusa_html_com_slides_a_menos_sem_gerar_o_pdf(ambiente, capsys):
    saida = reprovado(ambiente, capsys, (3, 1920, 1080))
    assert "3 slide(s) no HTML" in saida and "o deck tem 4" in saida


# cenario: slides recusa HTML com slides a mais sem gerar o PDF
def test_slides_recusa_html_com_slides_a_mais_sem_gerar_o_pdf(ambiente, capsys):
    saida = reprovado(ambiente, capsys, (6, 1920, 1080))
    assert "6 slide(s) no HTML" in saida and "o deck tem 4" in saida


# cenario: slides recusa HTML com palco fora de 1920x1080 sem gerar o PDF
def test_slides_recusa_html_com_palco_fora_de_1920x1080_sem_gerar_o_pdf(ambiente, capsys):
    saida = reprovado(ambiente, capsys, (4, 1280, 720))
    assert "1280x720" in saida and "1920x1080" in saida


# cenario: html reprovado nao deixa PDF de rodada anterior
def test_html_reprovado_nao_deixa_pdf_de_rodada_anterior(ambiente, capsys):
    slides_dir(ambiente).mkdir(parents=True, exist_ok=True)
    (slides_dir(ambiente) / "cadastro-pt.pdf").write_bytes(b"%PDF antigo")
    reprovado(ambiente, capsys, (4, 1280, 720))


# cenario: conferencia dos slides vale tambem para template sobrescrito pelo projeto
def test_conferencia_dos_slides_vale_tambem_para_template_sobrescrito_pelo_projeto(ambiente, capsys):
    pasta = ambiente["projeto"] / ".sentry" / "prompts"
    pasta.mkdir(parents=True)
    (pasta / "slides.md").write_text("/frontend-slides Monte {{titulo}} em {{idioma}}, salve em {{saida}}.\n\n{{deck}}\n",
                                     encoding="utf-8")
    saida = reprovado(ambiente, capsys, (1, 1920, 1080))
    assert "1 slide(s) no HTML" in saida


def test_conferir_html_aceita_o_que_esta_no_padrao_e_diz_o_que_esta_fora():
    slides_render.conferir_html(4, 1920, 1080, esperados=4)
    with pytest.raises(ValueError, match="0 slide"):
        slides_render.conferir_html(0, 0, 0, esperados=4)


def test_o_deck_conta_os_passos_e_os_slides_extras():
    deck = slides.ler_deck("---\nmodulo: m\n---\n# T\n\n:::passos\n1. A\n   corpo\n2. B\n   corpo\n:::\n\n## Extra\n\n## Fim\n")
    assert (deck.passos, deck.slides_esperados) == (2, 5)


def test_medir_html_le_o_numero_de_slides_e_o_palco_com_a_janela_em_1920x1080(tmp_path):
    navegador_ou_pula()
    html = escrever(tmp_path, "slides.html", PAGINA_COM_SLIDES)
    assert slides_render.medir_html(html) == (3, 1920, 1080)
    assert slides_render.medir_html(escrever(tmp_path, "vazio.html", "<p>sem slides</p>")) == (0, 0, 0)


def test_falha_do_navegador_na_conferencia_vira_erro_claro(tmp_path, monkeypatch):
    class NavegadorQuebrado:
        def __enter__(self):
            raise training.PlaywrightError("Executable doesn't exist at C:/chromium")

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(training, "sync_playwright", lambda: NavegadorQuebrado())
    html = escrever(tmp_path, "slides.html", PAGINA_COM_SLIDES)
    with pytest.raises(ValueError, match="a conferência do HTML falhou.*playwright install chromium"):
        slides_render.medir_html(html)


def test_medir_html_sem_o_pacote_playwright_diz_como_instalar(tmp_path, monkeypatch):
    monkeypatch.setattr(training, "sync_playwright", None)
    with pytest.raises(ValueError, match="pip install playwright"):
        slides_render.medir_html(escrever(tmp_path, "slides.html", PAGINA_COM_SLIDES))
