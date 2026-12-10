"""O estilo de texto: o que o `sentry check` avisa e o bloco `{{estilo}}` dos prompts.

Tudo é aviso: nenhum texto fora do padrão reprova o `check`. Nenhum teste aciona agente nem navegador.
"""
import json
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import estilo, prompts
from sentrytest.application.brand import erros_do_brand, ler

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


def roteiro(raiz: Path, nome: str, *falas: str) -> Path:
    caminho = raiz / ".sentry" / "training" / f"{nome}.json"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps({"base": "http://127.0.0.1:8100", "titulo": nome, "passos": [
        {"titulo": f"Passo {n}", "fala": fala, "acao": {"ir": "/"}} for n, fala in enumerate(falas, start=1)]}), encoding="utf-8")
    return caminho


def secao(raiz: Path, nome: str, texto: str) -> Path:
    caminho = raiz / ".sentry" / "manual" / "secoes" / "pt" / f"{nome}.md"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto, encoding="utf-8")
    return caminho


def brand(raiz: Path, *tokens: str) -> None:
    caminho = raiz / ".sentry" / "brand.md"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text("---\n" + "\n".join(tokens) + "\n---\n", encoding="utf-8")


def avisos(raiz: Path) -> list[str]:
    return estilo.avisos_do_projeto(raiz)


def frase_de(palavras: int) -> str:
    return " ".join(["palavra"] * palavras) + "."


# cenario: palavra banida numa fala gera aviso com o arquivo e o passo
def test_palavra_banida_numa_fala_gera_aviso_com_o_arquivo_e_o_passo(projeto):
    roteiro(projeto, "cadastro", "Abra a página inicial.", "Uma ferramenta robusta para criar contas.")
    achados = avisos(projeto)
    assert len(achados) == 1
    assert ".sentry/training/cadastro.json (passo 2)" in achados[0] and "robusta" in achados[0]


# cenario: a busca ignora maiusculas e acentos
def test_a_busca_ignora_maiusculas_e_acentos(projeto):
    roteiro(projeto, "cadastro", "Um sistema ROBUSTO.", "Algo Revolucionario.")
    achados = avisos(projeto)
    assert any("robusto" in a for a in achados) and any("revolucionário" in a for a in achados)


# cenario: palavra banida so vale inteira
def test_palavra_banida_so_vale_inteira(projeto):
    roteiro(projeto, "cadastro", "A robustez do cadastro.")
    assert avisos(projeto) == []


# cenario: frase banida gera aviso
def test_frase_banida_gera_aviso(projeto):
    roteiro(projeto, "cadastro", "Vale ressaltar que o cadastro é rápido.")
    assert any("vale ressaltar" in a for a in avisos(projeto))


# cenario: o padrao nao e X e Y gera aviso
def test_o_padrao_nao_e_x_e_y_gera_aviso(projeto):
    roteiro(projeto, "cadastro", "Não é um teste, é uma garantia.")
    assert any('padrão "não é X, é Y"' in a for a in avisos(projeto))


# cenario: o padrao nao se trata de X mas de Y gera aviso
def test_o_padrao_nao_se_trata_de_x_mas_de_y_gera_aviso(projeto):
    roteiro(projeto, "cadastro", "Não se trata de velocidade, mas de confiança.")
    assert any('padrão "não é X, é Y"' in a for a in avisos(projeto))


# cenario: gerundismo gera aviso
def test_gerundismo_gera_aviso(projeto):
    roteiro(projeto, "cadastro", "Vou estar enviando o formulário.")
    assert any("gerundismo" in a for a in avisos(projeto))


# cenario: frase acima do limite padrao de 20 palavras gera aviso com a contagem
def test_frase_acima_do_limite_padrao_de_20_palavras_gera_aviso_com_a_contagem(projeto):
    roteiro(projeto, "cadastro", frase_de(25))
    achados = avisos(projeto)
    assert len(achados) == 1 and "25 palavras" in achados[0] and "o limite é 20" in achados[0]


# cenario: frase de exatamente 20 palavras passa
def test_frase_de_exatamente_20_palavras_passa(projeto):
    roteiro(projeto, "cadastro", frase_de(20))
    assert avisos(projeto) == []


# cenario: o limite_palavras do brand.md vale no lugar do 20
def test_o_limite_palavras_do_brand_md_vale_no_lugar_do_20(projeto):
    brand(projeto, "limite_palavras: 10")
    roteiro(projeto, "cadastro", frase_de(14))
    achados = avisos(projeto)
    assert len(achados) == 1 and "14 palavras" in achados[0] and "o limite é 10" in achados[0]


# cenario: duas acoes na mesma frase geram aviso
def test_duas_acoes_na_mesma_frase_geram_aviso(projeto):
    roteiro(projeto, "cadastro", "Clique em Salvar e digite o seu nome.")
    achados = avisos(projeto)
    assert len(achados) == 1 and "mais de uma ação" in achados[0]
    assert "clique" in achados[0] and "digite" in achados[0]


# cenario: uma acao por frase passa
def test_uma_acao_por_frase_passa(projeto):
    roteiro(projeto, "cadastro", "Clique em Salvar. Digite o seu nome.")
    assert avisos(projeto) == []


# cenario: mais de um travessao no mesmo paragrafo gera aviso
def test_mais_de_um_travessao_no_mesmo_paragrafo_gera_aviso(projeto):
    roteiro(projeto, "cadastro", "Abra a página — a inicial — do site.", "Abra a página — a inicial.")
    achados = avisos(projeto)
    assert len(achados) == 1 and "(passo 1)" in achados[0] and "2 travessões" in achados[0]


# cenario: termo de evitar do brand.md gera aviso
def test_termo_de_evitar_do_brand_md_gera_aviso(projeto):
    brand(projeto, "evitar: seção, área")
    roteiro(projeto, "cadastro", "Abra a área de cadastro.")
    achados = avisos(projeto)
    assert len(achados) == 1 and "área" in achados[0] and "evitar" in achados[0]


# cenario: o token evitar aceita lista separada por virgula
def test_o_token_evitar_aceita_lista_separada_por_virgula():
    assert ler("---\nevitar: seção,  área , bloco\n---\n").evitar == ["seção", "área", "bloco"]


# cenario: o token evitar com item vazio e erro do brand
def test_o_token_evitar_com_item_vazio_e_erro_do_brand():
    erros = erros_do_brand(ler("---\nevitar: seção, , bloco\n---\n"))
    assert len(erros) == 1 and "evitar" in erros[0] and "item vazio" in erros[0]


# cenario: texto limpo nao gera aviso
def test_texto_limpo_nao_gera_aviso(projeto):
    roteiro(projeto, "cadastro", "Abra a página inicial.", "Clique em Criar conta.")
    assert avisos(projeto) == []


# cenario: todas as falas dos roteiros sao verificadas
def test_todas_as_falas_dos_roteiros_sao_verificadas(projeto):
    roteiro(projeto, "cadastro", "Um cadastro robusto.")
    roteiro(projeto, "login", "Um acesso poderoso.")
    achados = avisos(projeto)
    assert len(achados) == 2
    assert any("cadastro.json" in a for a in achados) and any("login.json" in a for a in achados)


# cenario: o texto escrito a mao das secoes do manual e verificado com arquivo e linha
def test_o_texto_escrito_a_mao_das_secoes_do_manual_e_verificado_com_arquivo_e_linha(projeto):
    secao(projeto, "cadastro", "---\nmodulo: cadastro\nordem: 1\n---\n# Cadastro\n\nEste módulo explica o cadastro.\n\n"
                               "Um cadastro poderoso para todos.\n")
    achados = avisos(projeto)
    assert len(achados) == 1
    assert ".sentry/manual/secoes/pt/cadastro.md:9" in achados[0] and "poderoso" in achados[0]


# cenario: a secao ignora o bloco de passos os comentarios e o front matter
def test_a_secao_ignora_o_bloco_de_passos_os_comentarios_e_o_front_matter(projeto):
    secao(projeto, "cadastro", "---\nmodulo: robusto\nordem: 1\n---\n# Cadastro\n\n<!-- um texto robusto -->\n"
                               "<!--\npoderoso em duas linhas\n-->\n\n:::passos\n1. Um passo robusto\n   Uma fala poderosa.\n:::\n\n"
                               "Texto limpo.\n")
    assert avisos(projeto) == []


# cenario: as regras de procedimento nao valem para o paragrafo da secao
def test_as_regras_de_procedimento_nao_valem_para_o_paragrafo_da_secao(projeto):
    secao(projeto, "cadastro", "# Cadastro\n\nClique em Salvar e digite o nome, " + frase_de(30) + "\n")
    assert avisos(projeto) == []


# cenario: projeto com idioma en no brand nao tem o texto verificado
def test_projeto_com_idioma_en_no_brand_nao_tem_o_texto_verificado(projeto):
    brand(projeto, "idioma: en")
    roteiro(projeto, "cadastro", "Um cadastro robusto.")
    assert avisos(projeto) == []


# cenario: o check mostra os avisos de texto e continua com codigo 0
def test_o_check_mostra_os_avisos_de_texto_e_continua_com_codigo_0(projeto, capsys):
    roteiro(projeto, "cadastro", "Uma ferramenta robusta.")
    assert cli.main(["check", "spec-minima"]) == 0
    saida = capsys.readouterr().out
    assert "aviso de texto" in saida and ".sentry/training/cadastro.json (passo 1)" in saida and "robusta" in saida


# cenario: o check sem avisos de texto nao imprime a secao de avisos
def test_o_check_sem_avisos_de_texto_nao_imprime_a_secao_de_avisos(projeto, capsys):
    roteiro(projeto, "cadastro", "Abra a página inicial.", "Clique em Criar conta.")
    assert cli.main(["check", "spec-minima"]) == 0
    assert "aviso de texto" not in capsys.readouterr().out


def promo(raiz: Path, idioma: str = "pt") -> str:
    return prompts.montar(raiz, f"promo.{idioma}", {}, idioma)


# cenario: o prompt do promo traz o bloco de estilo sem as regras de procedimento
def test_o_prompt_do_promo_traz_o_bloco_de_estilo_sem_as_regras_de_procedimento(projeto):
    prompt = promo(projeto)
    assert "\n\nEstilo do texto" in prompt
    assert "Sem texto genérico de IA" in prompt and "serviria igual em outro produto" in prompt
    assert "Modo procedimento" not in prompt and "palavras por frase" not in prompt


# cenario: o prompt do training traz o modo procedimento com o limite do brand
def test_o_prompt_do_training_traz_o_modo_procedimento_com_o_limite_do_brand(projeto):
    brand(projeto, "limite_palavras: 15")
    prompt = prompts.montar(projeto, "training", {"titulo": "T", "gravacao": "g.webm", "duracao": "1.0",
                                                   "idioma": "português", "saida": "s.mp4", "passos": "[]"})
    assert "Modo procedimento: comece pelo verbo no imperativo, uma ação por frase, até 15 palavras por frase" in prompt
    assert prompt.index("Estilo do texto") < prompt.index("\n\nPassos:")
    assert prompt.endswith("\n\nPassos:\n[]")


# cenario: o bloco de estilo do promo em ingles sai em ingles
def test_o_bloco_de_estilo_do_promo_em_ingles_sai_em_ingles(projeto):
    prompt = promo(projeto, "en")
    assert "\n\nText style (applies to all copy you write):" in prompt
    assert "robust" in prompt and "robusto" not in prompt and "Estilo" not in prompt


# cenario: os termos de evitar do brand entram no bloco de estilo
def test_os_termos_de_evitar_do_brand_entram_no_bloco_de_estilo(projeto):
    brand(projeto, "evitar: seção, área")
    prompt = prompts.montar(projeto, "training", {"titulo": "T", "gravacao": "g.webm", "duracao": "1.0",
                                                   "idioma": "português", "saida": "s.mp4", "passos": "[]"})
    assert "O projeto também evita: seção, área." in prompt


# cenario: template do projeto sem a variavel estilo nao recebe o bloco
def test_template_do_projeto_sem_a_variavel_estilo_nao_recebe_o_bloco(projeto, capsys):
    pasta = projeto / ".sentry" / "prompts"
    pasta.mkdir(parents=True)
    (pasta / "promo.pt.md").write_text("/brag Faça um vídeo curto.{{brand}}\n", encoding="utf-8")
    assert promo(projeto) == "/brag Faça um vídeo curto."
    assert cli.main(["check", "spec-minima"]) == 0
    assert "falta a variável" not in capsys.readouterr().out
