"""Os prompts do `promo` e do `training`, em templates `.md` com override no projeto.

Nenhum teste aciona agente: o que importa é o texto que seria entregue a ele. Os prompts de hoje
estão escritos aqui por extenso, como eram no código antes dos templates: a mudança não pode alterá-los.
"""
import json
import re
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import brand, prompts, training

PROMPT_PROMO_PT = (Path(__file__).parent.parent / "src" / "sentrytest" / "prompts" / "promo.pt.md").read_text(
    encoding="utf-8").replace("{{insumo}}{{brand}}{{estilo}}", "").rstrip("\n")
PROMPT_PROMO_EN = (Path(__file__).parent.parent / "src" / "sentrytest" / "prompts" / "promo.en.md").read_text(
    encoding="utf-8").replace("{{insumo}}{{brand}}{{estilo}}", "").rstrip("\n")

ROTEIRO = {"base": "http://127.0.0.1:8100", "titulo": "Como criar uma conta", "passos": [
    {"titulo": "Abrir", "fala": "Abra a página inicial.", "acao": {"ir": "/"}},
    {"titulo": "Clicar", "fala": "Clique em Criar conta.", "acao": {"clicar": "#criar"}}]}


def gravacao_em(tmp_path: Path) -> dict:
    return {"webm": str(tmp_path / "projeto" / ".sentry" / "video" / "training-x" / "gravacao.webm"), "duracao": 12.34,
            "passos": [{"n": 1, "titulo": "Abrir", "fala": "Abra a página inicial.", "inicio": 1.5, "fim": 4.25},
                       {"n": 2, "titulo": "Clicar", "fala": "Clique em Criar conta.", "inicio": 4.25, "fim": 9.0}]}


def prompt_antigo_do_training(roteiro: dict, gravacao: dict, idioma: str, root: Path, saida: Path) -> str:
    """O `montar_prompt` de antes dos templates, palavra por palavra."""
    webm = Path(gravacao["webm"])
    try:
        webm = webm.relative_to(root)
    except ValueError:
        pass
    passos = [{"n": p["n"], "titulo": p["titulo"], "fala": p["fala"],
               "inicio_s": round(p["inicio"], 2), "fim_s": round(p["fim"], 2)}
              for p in gravacao["passos"]]
    return (f"/brag Monte o vídeo de TREINAMENTO \"{roteiro['titulo']}\" a partir da gravação de tela "
            f"já pronta em {webm.as_posix()} ({gravacao['duracao']:.1f} s, 1920x1080). Use essa "
            "gravação como filmagem principal: não grave de novo nem altere o app. "
            "Formato padrão do Sentry, igual em todo projeto (só a identidade muda): vídeo final de 1920x1080 "
            "sem abertura nem encerramento, com a duração da gravação e no máximo 5 s a mais. Ponha as legendas "
            "numa faixa própria de 120 px na parte de baixo, com a cor de fundo e a cor de texto da identidade e "
            "a fonte do corpo, e reduza a gravação, centralizada, para caber nos 960 px de cima (1707x960), para "
            "as legendas não taparem a tela. Uma legenda por passo, de até duas linhas, nos tempos abaixo (em "
            "segundos a partir do início da gravação; 'fala' é o texto da legenda). "
            f"Idioma de todo texto do vídeo: {training.IDIOMA_NO_PROMPT[idioma]}; traduza as falas se preciso. "
            f"Salve o .mp4 final exatamente em {saida.as_posix()}.\n\nPassos:\n"
            + json.dumps(passos, ensure_ascii=False, indent=2))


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


@pytest.fixture
def projeto(tmp_path: Path, monkeypatch) -> Path:
    raiz = tmp_path / "projeto"
    (raiz / ".sentry" / "specs" / "spec-minima").mkdir(parents=True)
    (raiz / ".sentry" / "specs" / "spec-minima" / "CASES.md").write_text(SPEC, encoding="utf-8")
    monkeypatch.chdir(raiz)
    return raiz


def escrever(raiz: Path, relativo: str, texto: str) -> Path:
    caminho = raiz / relativo
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto, encoding="utf-8")
    return caminho


def sem_estilo(prompt: str) -> str:
    """O prompt sem o bloco de estilo do texto: o que sobra é o texto de antes dos templates."""
    return re.sub(r"\n\n(?:Estilo do texto|Text style) \(.*?(?=\n\nPassos:|\Z)", "", prompt, flags=re.S)


def promo(raiz: Path, idioma: str = "pt") -> str:
    return prompts.montar(raiz, f"promo.{idioma}", {}, idioma)


def prompt_do_training(raiz: Path, tmp_path: Path) -> str:
    return training.montar_prompt(ROTEIRO, gravacao_em(tmp_path), "pt", raiz, Path("brag-output/training-x-pt.mp4"))


# cenario: o prompt do promo em portugues sai identico ao de hoje sem brand.md nem promo.md
def test_o_prompt_do_promo_em_portugues_sai_identico_ao_de_hoje_sem_brand_md_nem_promo_md(projeto):
    assert sem_estilo(promo(projeto)) == PROMPT_PROMO_PT


# cenario: o prompt do promo em ingles sai identico ao de hoje
def test_o_prompt_do_promo_em_ingles_sai_identico_ao_de_hoje(projeto):
    assert sem_estilo(promo(projeto, "en")) == PROMPT_PROMO_EN


# cenario: o prompt do training sai identico ao de hoje sem brand.md
def test_o_prompt_do_training_sai_identico_ao_de_hoje_sem_brand_md(projeto, tmp_path):
    esperado = prompt_antigo_do_training(ROTEIRO, gravacao_em(tmp_path), "pt", projeto, Path("brag-output/training-x-pt.mp4"))
    assert sem_estilo(prompt_do_training(projeto, tmp_path)) == esperado


# cenario: o template do projeto sobrescreve o do pacote
def test_o_template_do_projeto_sobrescreve_o_do_pacote(projeto):
    escrever(projeto, ".sentry/prompts/promo.pt.md", "/brag Faça um vídeo curto, sem música.{{brand}}\n")
    assert promo(projeto) == "/brag Faça um vídeo curto, sem música."


# cenario: o override de um idioma nao afeta o outro
def test_o_override_de_um_idioma_nao_afeta_o_outro(projeto):
    escrever(projeto, ".sentry/prompts/promo.pt.md", "só em português\n")
    assert promo(projeto, "pt") == "só em português"
    assert sem_estilo(promo(projeto, "en")) == PROMPT_PROMO_EN


# cenario: chaves que nao sao variaveis ficam como estao
def test_chaves_que_nao_sao_variaveis_ficam_como_estao(projeto):
    escrever(projeto, ".sentry/prompts/promo.pt.md", 'Use {"cor": 1}, { } e {{ }} como estão. {{brand}}\n')
    assert promo(projeto) == 'Use {"cor": 1}, { } e {{ }} como estão. '


# cenario: o check recusa variavel desconhecida no template do projeto
def test_o_check_recusa_variavel_desconhecida_no_template_do_projeto(projeto, capsys):
    escrever(projeto, ".sentry/prompts/promo.pt.md", "linha um\nMarca: {{marca}}\n")
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    assert ".sentry/prompts/promo.pt.md:2" in saida and "{{marca}}" in saida
    assert "{{brand}}" in saida and "{{insumo}}" in saida


# cenario: o check recusa template do training sem uma variavel obrigatoria
def test_o_check_recusa_template_do_training_sem_uma_variavel_obrigatoria(projeto, capsys):
    texto = prompts.texto_do_pacote("training").replace("{{passos}}", "")
    escrever(projeto, ".sentry/prompts/training.md", texto)
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    assert ".sentry/prompts/training.md" in saida and "falta a variável obrigatória {{passos}}" in saida


# cenario: o check recusa arquivo de template com nome desconhecido
def test_o_check_recusa_arquivo_de_template_com_nome_desconhecido(projeto, capsys):
    escrever(projeto, ".sentry/prompts/slides-antigo.md", "qualquer coisa\n")
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    assert ".sentry/prompts/slides-antigo.md" in saida
    assert "promo.pt.md" in saida and "training.md" in saida


# cenario: o check aceita os templates ejetados sem alteracao
def test_o_check_aceita_os_templates_ejetados_sem_alteracao(projeto, capsys):
    assert cli.main(["prompts", "eject", "promo"]) == cli.EXIT_OK
    assert cli.main(["prompts", "eject", "training"]) == cli.EXIT_OK
    capsys.readouterr()
    assert cli.main(["check", "spec-minima"]) == 0
    assert prompts.validar_templates_do_projeto(projeto) == []


# cenario: eject copia os templates do tipo para o projeto
def test_eject_copia_os_templates_do_tipo_para_o_projeto(projeto, capsys):
    assert cli.main(["prompts", "eject", "promo"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    for nome in ("promo.pt", "promo.en"):
        copia = projeto / ".sentry" / "prompts" / f"{nome}.md"
        assert copia.read_text(encoding="utf-8").rstrip("\n") == prompts.texto_do_pacote(nome)
        assert f".sentry/prompts/{nome}.md" in saida
    assert not (projeto / ".sentry" / "prompts" / "training.md").exists()


# cenario: eject do training copia o template unico
def test_eject_do_training_copia_o_template_unico(projeto):
    assert cli.main(["prompts", "eject", "training"]) == cli.EXIT_OK
    copia = projeto / ".sentry" / "prompts" / "training.md"
    assert copia.read_text(encoding="utf-8").rstrip("\n") == prompts.texto_do_pacote("training")
    assert sorted(p.name for p in copia.parent.iterdir()) == ["training.md"]


# cenario: eject nao sobrescreve um template ja existente
def test_eject_nao_sobrescreve_um_template_ja_existente(projeto, capsys):
    editado = escrever(projeto, ".sentry/prompts/promo.pt.md", "meu prompt, editado à mão\n")
    assert cli.main(["prompts", "eject", "promo"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "já existe" in saida and ".sentry/prompts/promo.pt.md" in saida and "apague" in saida
    assert editado.read_text(encoding="utf-8") == "meu prompt, editado à mão\n"
    assert not (projeto / ".sentry" / "prompts" / "promo.en.md").exists()


# cenario: eject de tipo desconhecido e recusado
def test_eject_de_tipo_desconhecido_e_recusado(projeto, capsys):
    assert cli.main(["prompts", "eject", "video"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "promo" in saida and "training" in saida
    assert not (projeto / ".sentry" / "prompts").exists()


# cenario: os tokens preenchidos do brand.md entram no prompt do promo
def test_os_tokens_preenchidos_do_brand_md_entram_no_prompt_do_promo(projeto):
    escrever(projeto, ".sentry/brand.md", "---\nnome: Loja Verde\ncor_acento: #15803d\nfonte_corpo: Geist\ncor_fundo:\n---\n")
    prompt = promo(projeto)
    assert prompt.startswith(PROMPT_PROMO_PT + "\n\nIdentidade visual do projeto")
    assert "- nome: Loja Verde" in prompt and "- cor_acento: #15803d" in prompt and "- fonte_corpo: Geist" in prompt
    assert "não invente cor nem fonte" in prompt
    assert "cor_fundo" not in prompt


# cenario: a prosa do brand.md entra no prompt sem os comentarios
def test_a_prosa_do_brand_md_entra_no_prompt_sem_os_comentarios(projeto):
    escrever(projeto, ".sentry/brand.md", "---\nnome: Loja\n---\n\n<!-- nota interna -->\nTom seco, sem enfeite.\n")
    prompt = promo(projeto)
    assert "Direção:\nTom seco, sem enfeite." in prompt
    assert "nota interna" not in prompt


# cenario: o bloco de identidade do promo em ingles sai em ingles
def test_o_bloco_de_identidade_do_promo_em_ingles_sai_em_ingles(projeto):
    escrever(projeto, ".sentry/brand.md", "---\ncor_acento: #15803d\n---\n")
    prompt = promo(projeto, "en")
    assert prompt.startswith(PROMPT_PROMO_EN + "\n\nProject identity")
    assert "- cor_acento: #15803d" in prompt
    assert "Identidade visual" not in prompt


# cenario: o esqueleto vazio do brand.md nao muda o prompt
def test_o_esqueleto_vazio_do_brand_md_nao_muda_o_prompt(projeto):
    escrever(projeto, ".sentry/brand.md", brand.esqueleto())
    assert sem_estilo(promo(projeto)) == PROMPT_PROMO_PT
    assert sem_estilo(promo(projeto, "en")) == PROMPT_PROMO_EN


# cenario: o training tambem recebe o bloco de identidade
def test_o_training_tambem_recebe_o_bloco_de_identidade(projeto, tmp_path):
    escrever(projeto, ".sentry/brand.md", "---\ncor_acento: #15803d\nfonte_titulo: Fraunces\n---\n")
    prompt = prompt_do_training(projeto, tmp_path)
    sem_identidade = prompt_antigo_do_training(ROTEIRO, gravacao_em(tmp_path), "pt", projeto, Path("brag-output/training-x-pt.mp4"))
    antes, depois = sem_identidade.split("\n\nPassos:\n")
    assert prompt.startswith(antes + "\n\nIdentidade visual do projeto")
    assert "- cor_acento: #15803d" in prompt and "- fonte_titulo: Fraunces" in prompt
    assert prompt.endswith("\n\nPassos:\n" + depois)


# cenario: o briefing do promo.md entra no prompt do promo
def test_o_briefing_do_promo_md_entra_no_prompt_do_promo(projeto):
    escrever(projeto, ".sentry/promo.md", "Mensagem-chave: testar é medir.\nPúblico: devs juniores.\n")
    prompt = promo(projeto)
    assert prompt.startswith(PROMPT_PROMO_PT + "\n\nBriefing do projeto (.sentry/promo.md):\n")
    assert "Mensagem-chave: testar é medir." in prompt and "Público: devs juniores." in prompt


# cenario: promo.md vazio ou so com comentarios nao muda o prompt
def test_promo_md_vazio_ou_so_com_comentarios_nao_muda_o_prompt(projeto):
    escrever(projeto, ".sentry/promo.md", "<!-- escreva a mensagem-chave aqui -->\n\n  \n")
    assert sem_estilo(promo(projeto)) == PROMPT_PROMO_PT


# cenario: o promo.md nao entra no prompt do training
def test_o_promo_md_nao_entra_no_prompt_do_training(projeto, tmp_path):
    escrever(projeto, ".sentry/promo.md", "Mensagem-chave: testar é medir.\n")
    assert "testar é medir" not in prompt_do_training(projeto, tmp_path)
    assert sem_estilo(prompt_do_training(projeto, tmp_path)) == prompt_antigo_do_training(
        ROTEIRO, gravacao_em(tmp_path), "pt", projeto, Path("brag-output/training-x-pt.mp4"))


def test_template_do_projeto_invalido_recusa_a_montagem_do_prompt(projeto):
    """Sem cenário próprio: quem monta o prompt fora do `check` também não recebe um template quebrado."""
    escrever(projeto, ".sentry/prompts/promo.pt.md", "{{marca}}\n")
    with pytest.raises(ValueError, match="variável desconhecida"):
        promo(projeto)


def test_checar_recusa_brand_e_template_invalidos_antes_de_gastar_o_agente(projeto):
    """Sem cenário próprio: é o que `promo` e `training` chamam antes de qualquer coisa."""
    escrever(projeto, ".sentry/prompts/training.md", "sem variáveis\n")
    with pytest.raises(ValueError, match="falta a variável obrigatória"):
        prompts.checar(projeto, "training")
    prompts.checar(projeto, "promo")  # o template do promo continua o do pacote
