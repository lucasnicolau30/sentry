"""`sentry slides`: o esqueleto do deck de um módulo, em Markdown, a partir do roteiro. Só texto, sem agente.

A validação do `check` (o deck e os tokens do brand que o render exige) é testada aqui também: é o que impede
um deck sem identidade de chegar à fase do agente.
"""
import json
from pathlib import Path

import pytest

from sentrytest import cli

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

ROTEIRO = {"base": "http://127.0.0.1:8100", "titulo": "Como criar uma conta", "passos": [
    {"titulo": "Abrir o cadastro", "fala": "Esta é a tela de cadastro.", "acao": {"ir": "/cadastro"}},
    {"titulo": "Informar o nome", "fala": "Digite o seu nome.", "acao": {"digitar": "#nome", "valor": "Ana"}},
    {"titulo": "Salvar", "fala": "Clique em Salvar.", "acao": {"clicar": "#salvar"}}]}

TOKENS_OBRIGATORIOS = ("cor_fundo: #000000", "cor_texto: #ffffff", "cor_acento: #39ff14",
                       "fonte_titulo: Geist", "fonte_corpo: Arial")


@pytest.fixture
def projeto(tmp_path: Path, monkeypatch) -> Path:
    raiz = tmp_path / "projeto"
    (raiz / ".sentry" / "specs" / "spec-minima").mkdir(parents=True)
    (raiz / ".sentry" / "specs" / "spec-minima" / "CASES.md").write_text(SPEC, encoding="utf-8")
    roteiro(raiz, "cadastro", ROTEIRO)
    monkeypatch.chdir(raiz)
    return raiz


def roteiro(raiz: Path, modulo: str, dados: dict) -> None:
    pasta = raiz / ".sentry" / "training"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / f"{modulo}.json").write_text(json.dumps(dados), encoding="utf-8")


def brand(raiz: Path, *tokens: str) -> None:
    caminho = raiz / ".sentry" / "brand.md"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text("---\n" + "\n".join(tokens) + "\n---\n", encoding="utf-8")


def deck(raiz: Path, nome: str, texto: str) -> Path:
    caminho = raiz / ".sentry" / "slides" / f"{nome}.md"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto, encoding="utf-8", newline="\n")
    return caminho


def slides_de(raiz: Path, modulo: str = "cadastro") -> Path:
    return raiz / ".sentry" / "slides" / f"{modulo}.md"


def texto_de(raiz: Path, modulo: str = "cadastro") -> str:
    return slides_de(raiz, modulo).read_text(encoding="utf-8")


# cenario: slides cria o esqueleto com a capa, os passos e o fechamento
def test_slides_cria_o_esqueleto_com_a_capa_os_passos_e_o_fechamento(projeto, capsys):
    assert cli.main(["slides", "cadastro"]) == cli.EXIT_OK
    texto = texto_de(projeto)
    assert texto.startswith("---\nmodulo: cadastro\n---\n# Como criar uma conta\n")
    assert ":::passos\n1. Abrir o cadastro\n   Esta é a tela de cadastro.\n2. Informar o nome" in texto
    assert "3. Salvar\n   Clique em Salvar.\n:::" in texto
    assert "## Fechamento\n\n<!-- Escreva aqui o fechamento" in texto
    assert ".sentry/slides/cadastro.md" in capsys.readouterr().out


# cenario: a ordem do esqueleto e capa, passos e fechamento
def test_a_ordem_do_esqueleto_e_capa_passos_e_fechamento(projeto):
    cli.main(["slides", "cadastro"])
    texto = texto_de(projeto)
    assert texto.index("# Como criar uma conta") < texto.index(":::passos") < texto.index("## Fechamento")


# cenario: os passos sao os mesmos do manual e pulam os marcados com manual false
def test_os_passos_sao_os_mesmos_do_manual_e_pulam_os_marcados_com_manual_false(projeto):
    dados = json.loads(json.dumps(ROTEIRO))
    dados["passos"].insert(0, {"titulo": "Entrar no sistema", "fala": "Entre com o seu usuário.",
                               "acao": {"ir": "/login"}, "manual": False})
    roteiro(projeto, "cadastro", dados)
    assert cli.main(["slides", "cadastro"]) == cli.EXIT_OK
    texto = texto_de(projeto)
    assert "Entrar no sistema" not in texto
    assert ":::passos\n1. Abrir o cadastro" in texto


# cenario: com --lang en os rotulos do esqueleto saem em ingles
def test_com_lang_en_os_rotulos_do_esqueleto_saem_em_ingles(projeto):
    assert cli.main(["slides", "cadastro", "--lang", "en"]) == cli.EXIT_OK
    texto = texto_de(projeto)
    assert "## Closing" in texto and "Write the closing here" in texto and "Cover: write the subtitle" in texto
    assert "Fechamento" not in texto
    assert "Esta é a tela de cadastro." in texto


# cenario: rodar de novo reescreve so o bloco de passos
def test_rodar_de_novo_reescreve_so_o_bloco_de_passos(projeto):
    cli.main(["slides", "cadastro"])
    editado = (texto_de(projeto)
               .replace("<!-- Capa: escreva aqui o subtítulo, uma frase. -->", "Um guia curto para o primeiro acesso.")
               .replace("<!-- Escreva aqui o fechamento: o que a pessoa leva e o próximo passo. -->", "Agora é com você.")
               .replace("# Como criar uma conta\n", "# Como criar uma conta\n"))
    editado = editado.replace(":::passos", "## Antes de começar\n\nTenha o e-mail à mão.\n\n:::passos")
    slides_de(projeto).write_text(editado, encoding="utf-8", newline="\n")
    dados = json.loads(json.dumps(ROTEIRO))
    dados["passos"][1]["fala"] = "Digite o seu nome completo."
    roteiro(projeto, "cadastro", dados)
    assert cli.main(["slides", "cadastro"]) == cli.EXIT_OK
    novo = texto_de(projeto)
    assert "Digite o seu nome completo." in novo and "Digite o seu nome.\n" not in novo
    assert "Um guia curto para o primeiro acesso." in novo and "Agora é com você." in novo
    assert "## Antes de começar\n\nTenha o e-mail à mão." in novo
    assert novo.replace("Digite o seu nome completo.", "Digite o seu nome.") == editado


# cenario: rodar de novo sem mudanca no roteiro nao altera o arquivo
def test_rodar_de_novo_sem_mudanca_no_roteiro_nao_altera_o_arquivo(projeto):
    cli.main(["slides", "cadastro"])
    antes = slides_de(projeto).read_bytes()
    assert cli.main(["slides", "cadastro"]) == cli.EXIT_OK
    assert slides_de(projeto).read_bytes() == antes


# cenario: o que o dev editou dentro do bloco de passos e substituido
def test_o_que_o_dev_editou_dentro_do_bloco_de_passos_e_substituido(projeto):
    cli.main(["slides", "cadastro"])
    slides_de(projeto).write_text(texto_de(projeto).replace("Digite o seu nome.", "Escreva o nome."), encoding="utf-8", newline="\n")
    cli.main(["slides", "cadastro"])
    novo = texto_de(projeto)
    assert "Digite o seu nome." in novo and "Escreva o nome." not in novo


# cenario: modulo sem roteiro e recusado e nada e criado
def test_modulo_sem_roteiro_e_recusado_e_nada_e_criado(projeto, capsys):
    assert cli.main(["slides", "inexistente"]) == cli.EXIT_INFRA
    assert "roteiro não encontrado" in capsys.readouterr().out
    assert not (projeto / ".sentry" / "slides").exists()


# cenario: slides recusa modulo com separador de caminho
def test_modulo_com_separador_de_caminho_e_recusado(projeto, capsys):
    (projeto / "segredo.json").write_text(json.dumps(ROTEIRO), encoding="utf-8")
    assert cli.main(["slides", "../../segredo"]) == cli.EXIT_INFRA
    assert "inválido" in capsys.readouterr().out
    assert not (projeto / ".sentry" / "slides").exists()


# cenario: slides recusa idioma desconhecido
def test_idioma_desconhecido_e_recusado(projeto, capsys):
    assert cli.main(["slides", "cadastro", "--lang", "es"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "pt" in saida and "en" in saida
    assert not (projeto / ".sentry" / "slides").exists()


# cenario: slides sem brand completo cria o arquivo e avisa o que falta para o render
def test_slides_sem_brand_completo_cria_o_arquivo_e_avisa_o_que_falta_para_o_render(projeto, capsys):
    assert cli.main(["slides", "cadastro"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    assert slides_de(projeto).is_file()
    for token in ("cor_fundo", "cor_texto", "cor_acento", "fonte_titulo", "fonte_corpo"):
        assert token in saida


# cenario: slides com brand completo nao avisa de token faltando
def test_slides_com_brand_completo_nao_avisa_de_token_faltando(projeto, capsys):
    brand(projeto, *TOKENS_OBRIGATORIOS)
    assert cli.main(["slides", "cadastro"]) == cli.EXIT_OK
    assert "faltam" not in capsys.readouterr().out


# cenario: o check valida o bloco do topo dos slides
def test_o_check_valida_o_bloco_do_topo_dos_slides(projeto, capsys):
    brand(projeto, *TOKENS_OBRIGATORIOS)
    deck(projeto, "x", "---\nnome: x\n---\n# Titulo\n")
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    assert ".sentry/slides/x.md" in saida and "modulo" in saida


# cenario: o check recusa slides sem o titulo da capa
def test_o_check_recusa_slides_sem_o_titulo_da_capa(projeto, capsys):
    brand(projeto, *TOKENS_OBRIGATORIOS)
    deck(projeto, "x", "---\nmodulo: x\n---\n\nSó um parágrafo.\n")
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    assert ".sentry/slides/x.md" in saida and 'falta o título da capa' in saida


# cenario: o check recusa titulo de slide vazio com a linha
def test_o_check_recusa_titulo_de_slide_vazio_com_a_linha(projeto, capsys):
    brand(projeto, *TOKENS_OBRIGATORIOS)
    deck(projeto, "x", "---\nmodulo: x\n---\n# Titulo\n\nSubtitulo.\n\n:::passos\n1. Um passo\n   Faça isto.\n:::\n## \n")
    assert cli.main(["check", "spec-minima"]) == 1
    assert ".sentry/slides/x.md:12" in capsys.readouterr().out


# cenario: o check recusa bloco de passos aberto e nunca fechado
def test_o_check_recusa_bloco_de_passos_aberto_e_nunca_fechado(projeto, capsys):
    brand(projeto, *TOKENS_OBRIGATORIOS)
    deck(projeto, "x", "---\nmodulo: x\n---\n# Titulo\n\n:::passos\n1. Um passo\n   Faça isto.\n")
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    assert ".sentry/slides/x.md" in saida and "não foi fechado" in saida


# cenario: o check recusa slides declarados com brand sem os tokens obrigatorios
def test_o_check_recusa_slides_declarados_com_brand_sem_os_tokens_obrigatorios(projeto, capsys):
    cli.main(["slides", "cadastro"])
    brand(projeto, "cor_acento: #39ff14")
    capsys.readouterr()
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    for token in ("cor_fundo", "cor_texto", "fonte_titulo", "fonte_corpo"):
        assert token in saida
    assert "cor_acento," not in saida and "tokens obrigatórios" in saida


# cenario: o check recusa slides declarados sem brand.md nenhum
def test_o_check_recusa_slides_declarados_sem_brand_md_nenhum(projeto, capsys):
    cli.main(["slides", "cadastro"])
    capsys.readouterr()
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    for token in ("cor_fundo", "cor_texto", "cor_acento", "fonte_titulo", "fonte_corpo"):
        assert token in saida


# cenario: o check aceita slides validos com o brand completo
def test_o_check_aceita_slides_validos_com_o_brand_completo(projeto, capsys):
    brand(projeto, *TOKENS_OBRIGATORIOS)
    cli.main(["slides", "cadastro"])
    capsys.readouterr()
    assert cli.main(["check", "spec-minima"]) == 0
    assert "erro" not in capsys.readouterr().out.lower().replace("estrutura", "")


# cenario: sem slides declarados o brand incompleto nao e erro
def test_sem_slides_declarados_o_brand_incompleto_nao_e_erro(projeto, capsys):
    brand(projeto, "nome: Loja")
    assert cli.main(["check", "spec-minima"]) == 0
    assert "tokens obrigatórios" not in capsys.readouterr().out


# cenario: o texto escrito a mao dos slides passa pelo estilo de texto
def test_o_texto_escrito_a_mao_dos_slides_passa_pelo_estilo_de_texto(projeto, capsys):
    brand(projeto, *TOKENS_OBRIGATORIOS)
    deck(projeto, "x", "---\nmodulo: x\n---\n# Titulo\n\nUma capa poderosa para todos.\n\n:::passos\n1. Passo\n   Uma fala robusta.\n:::\n")
    assert cli.main(["check", "spec-minima"]) == 0
    saida = capsys.readouterr().out
    assert "aviso de texto" in saida and ".sentry/slides/x.md:6" in saida and "poderosa" in saida
    assert "robusta" not in saida
