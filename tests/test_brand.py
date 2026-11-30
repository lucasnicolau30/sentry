"""`.sentry/brand.md`: a identidade do projeto, lida por todas as saídas de apresentação.

Quase tudo roda sem navegador: a leitura do app é trocada por tokens prontos. Só o teste da
leitura de verdade abre uma página local no Playwright, e é pulado onde ele não está instalado.
"""
import socket
import subprocess
import shutil
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import brand, training
from sentrytest.application.brand import (
    CHAVES, ARQUIVO, erros_do_brand, esqueleto, ler, preencher, tokens_ausentes_para_slides, validar_brand)
from sentrytest.init_project import initialize_project

NAVEGADOR_INSTALADO = training.navegador_instalado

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


def topo(*linhas: str, corpo: str = "") -> str:
    return "---\n" + "\n".join(linhas) + "\n---\n" + corpo


def todos_os_tokens() -> list[str]:
    return ["nome: Loja Verde", "logo: http://127.0.0.1/logo.png", "idioma: pt", "limite_palavras: 20", "evitar: seção, área",
            "cor_fundo: #050806", "cor_texto: #d9dedb", "cor_acento: #39ff14", "cor_info: #0e7490",
            "cor_sucesso: #15803d", "cor_atencao: #b45309", "fonte_titulo: Fraunces", "fonte_corpo: Geist"]


@pytest.fixture
def projeto(tmp_path: Path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def projeto_com_spec(projeto: Path) -> Path:
    pasta = projeto / ".sentry" / "specs" / "spec-minima"
    pasta.mkdir(parents=True)
    (pasta / "CASES.md").write_text(SPEC, encoding="utf-8")
    return projeto


def escrever_brand(root: Path, texto: str) -> Path:
    caminho = root / ARQUIVO
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(texto, encoding="utf-8")
    return caminho


def porta_fechada() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def sem_nada_criado(root: Path) -> bool:
    return not (root / ".sentry").exists() and not (root / "sentry.toml").exists()


# cenario: brand.md ausente nao e erro nem muda o check
def test_brand_ausente_nao_e_erro_nem_muda_o_check(projeto_com_spec, capsys):
    assert brand.carregar(projeto_com_spec) is None
    assert validar_brand(projeto_com_spec) == []
    assert cli.main(["check", "spec-minima"]) == 0
    assert "brand" not in capsys.readouterr().out.lower()


# cenario: brand.md valido tem os tokens lidos e a prosa preservada
def test_brand_valido_tem_os_tokens_lidos_e_a_prosa_preservada():
    lido = ler(topo("nome: Loja Verde", 'cor_acento: "#39ff14"', "fonte_corpo: Geist",
                    corpo="\nEvitar linguagem genérica de SaaS.\n"))
    assert lido.tokens == {"nome": "Loja Verde", "cor_acento": "#39ff14", "fonte_corpo": "Geist"}
    assert "Evitar linguagem genérica de SaaS." in lido.corpo
    assert erros_do_brand(lido) == []


# cenario: brand.md sem front matter e so prosa nao tem tokens nem erro
def test_brand_sem_front_matter_e_so_prosa_nao_tem_tokens_nem_erro(projeto):
    escrever_brand(projeto, "# Direção\n\nSó texto, sem tokens.\n")
    assert brand.carregar(projeto).tokens == {}
    assert validar_brand(projeto) == []


# cenario: linha do front matter sem dois pontos e erro com o numero da linha
def test_linha_do_front_matter_sem_dois_pontos_e_erro_com_o_numero_da_linha(projeto):
    escrever_brand(projeto, topo("nome: Loja", "cor_acento #39ff14"))
    erros = validar_brand(projeto)
    assert len(erros) == 1
    assert ".sentry/brand.md:3" in erros[0]
    assert "cor_acento #39ff14" in erros[0]


# cenario: front matter aberto e nunca fechado e erro
def test_front_matter_aberto_e_nunca_fechado_e_erro(projeto):
    escrever_brand(projeto, "---\nnome: Loja\ncor_acento: #39ff14\n")
    erros = validar_brand(projeto)
    assert len(erros) == 1 and "não foi fechado" in erros[0]
    with pytest.raises(ValueError):
        brand.carregar(projeto)


# cenario: cor em hex de 3 ou 6 digitos e aceita em qualquer caixa
def test_cor_em_hex_de_3_ou_6_digitos_e_aceita_em_qualquer_caixa():
    lido = ler(topo("cor_acento: #39ff14", "cor_info: #0A0", "cor_fundo: #050806", "cor_texto: #D9DEDB"))
    assert erros_do_brand(lido) == []


# cenario: cor que nao e hex e erro com o token e o valor
def test_cor_que_nao_e_hex_e_erro_com_o_token_e_o_valor():
    erros = erros_do_brand(ler(topo("cor_acento: verde", "cor_fundo: #12345")))
    assert len(erros) == 2
    assert "cor_acento" in erros[0] and "verde" in erros[0] and "#RGB ou #RRGGBB" in erros[0]
    assert "cor_fundo" in erros[1] and "#12345" in erros[1]


# cenario: cor vazia entre aspas e erro e cor sem valor e ignorada
def test_cor_vazia_entre_aspas_e_erro_e_cor_sem_valor_e_ignorada():
    erros = erros_do_brand(ler(topo("cor_texto:", 'cor_info: ""')))
    assert len(erros) == 1
    assert "cor_info" in erros[0] and "vazio" in erros[0]


# cenario: fonte preenchida e aceita e fonte vazia entre aspas e erro
def test_fonte_preenchida_e_aceita_e_fonte_vazia_entre_aspas_e_erro():
    erros = erros_do_brand(ler(topo("fonte_titulo: Geist", 'fonte_corpo: ""')))
    assert len(erros) == 1
    assert "fonte_corpo" in erros[0] and "vazio" in erros[0]


# cenario: fonte ausente nao e erro
def test_fonte_ausente_nao_e_erro():
    assert erros_do_brand(ler(topo("nome: Loja"))) == []


# cenario: chave desconhecida e erro listando as chaves aceitas
def test_chave_desconhecida_e_erro_listando_as_chaves_aceitas():
    erros = erros_do_brand(ler(topo("cor_destaque: #39ff14")))
    assert len(erros) == 1
    assert "cor_destaque" in erros[0]
    assert all(chave in erros[0] for chave in CHAVES)


# cenario: todas as chaves declaradas sao aceitas
def test_todas_as_chaves_declaradas_sao_aceitas():
    lido = ler(topo(*todos_os_tokens()))
    assert erros_do_brand(lido) == []
    assert set(lido.tokens) == set(CHAVES) and len(CHAVES) == 13


# cenario: idioma pt ou en e aceito e outro valor e erro
def test_idioma_pt_ou_en_e_aceito_e_outro_valor_e_erro():
    assert erros_do_brand(ler(topo("idioma: pt"))) == []
    assert erros_do_brand(ler(topo("idioma: en"))) == []
    erros = erros_do_brand(ler(topo("idioma: es")))
    assert len(erros) == 1 and "pt" in erros[0] and "en" in erros[0] and "es" in erros[0]


# cenario: limite de palavras ausente ou sem valor e aceito
def test_limite_de_palavras_ausente_ou_sem_valor_e_aceito():
    assert erros_do_brand(ler(topo("nome: Loja"))) == []
    assert erros_do_brand(ler(topo("limite_palavras:"))) == []


# cenario: limite de palavras que nao e numero e erro
def test_limite_de_palavras_que_nao_e_numero_e_erro():
    erros = erros_do_brand(ler(topo("limite_palavras: vinte")))
    assert len(erros) == 1 and "inteiro maior ou igual a 1" in erros[0]


# cenario: limite de palavras negativo e erro
def test_limite_de_palavras_negativo_e_erro():
    erros = erros_do_brand(ler(topo("limite_palavras: -5")))
    assert len(erros) == 1 and "inteiro maior ou igual a 1" in erros[0]


# cenario: limite de palavras zero e erro
def test_limite_de_palavras_zero_e_erro():
    erros = erros_do_brand(ler(topo("limite_palavras: 0")))
    assert len(erros) == 1 and "inteiro maior ou igual a 1" in erros[0]


# cenario: limite de palavras 20 e aceito
def test_limite_de_palavras_20_e_aceito():
    lido = ler(topo("limite_palavras: 20"))
    assert erros_do_brand(lido) == []
    assert lido.limite_palavras == 20


# cenario: os cinco tokens obrigatorios dos slides faltam quando o brand esta vazio
def test_os_cinco_tokens_obrigatorios_dos_slides_faltam_quando_o_brand_esta_vazio(projeto_com_spec, capsys):
    escrever_brand(projeto_com_spec, topo("nome: Loja", "logo: http://127.0.0.1/logo.png"))
    assert tokens_ausentes_para_slides(brand.carregar(projeto_com_spec)) == [
        "cor_fundo", "cor_texto", "cor_acento", "fonte_titulo", "fonte_corpo"]
    assert tokens_ausentes_para_slides(None) == tokens_ausentes_para_slides(ler(""))
    assert cli.main(["check", "spec-minima"]) == 0
    assert "brand.md" not in capsys.readouterr().out


# cenario: o check mostra o erro do brand.md invalido e sai com codigo 1
def test_o_check_mostra_o_erro_do_brand_md_invalido_e_sai_com_codigo_1(projeto_com_spec, capsys):
    escrever_brand(projeto_com_spec, topo("cor_acento: verde"))
    assert cli.main(["check", "spec-minima"]) == 1
    saida = capsys.readouterr().out
    assert ".sentry/brand.md" in saida and "cor_acento" in saida and "verde" in saida


# cenario: o check segue verde com um brand.md valido e so com tokens vazios
def test_o_check_segue_verde_com_um_brand_md_valido_e_so_com_tokens_vazios(projeto_com_spec, capsys):
    escrever_brand(projeto_com_spec, esqueleto())
    assert cli.main(["check", "spec-minima"]) == 0
    assert "brand.md" not in capsys.readouterr().out


# cenario: init cria o esqueleto do brand.md com os 13 tokens e comentarios
def test_init_cria_o_esqueleto_do_brand_md_com_os_13_tokens_e_comentarios(projeto):
    criados = [c.replace("\\", "/") for c in initialize_project(projeto)]
    assert ".sentry/brand.md" in criados
    texto = (projeto / ARQUIVO).read_text(encoding="utf-8")
    lido = ler(texto)
    assert [e.chave for e in lido.entradas] == list(CHAVES)
    assert lido.tokens == {}
    assert sum(1 for linha in texto.splitlines() if linha.startswith("#")) >= len(CHAVES)
    assert "cor_fundo, cor_texto, cor_acento, fonte_titulo, fonte_corpo" in texto


# cenario: init repetido nao sobrescreve o brand.md existente
def test_init_repetido_nao_sobrescreve_o_brand_md_existente(projeto, monkeypatch):
    initialize_project(projeto)
    caminho = escrever_brand(projeto, topo(*todos_os_tokens(), corpo="\n# Direção\n\nTom seco.\n"))
    antes = caminho.read_bytes()
    assert ".sentry/brand.md" not in [c.replace("\\", "/") for c in initialize_project(projeto)]
    assert caminho.read_bytes() == antes
    monkeypatch.setattr(cli, "ler_identidade_do_app", lambda url: {"nome": "Outro", "cor_acento": "#ff0000"})
    assert cli.main(["init", "--app-url", "http://127.0.0.1:5173"]) == 0
    assert caminho.read_bytes() == antes


# cenario: o gitignore escrito pelo init ignora o brand.md
def test_o_gitignore_escrito_pelo_init_ignora_o_brand_md(projeto):
    if not shutil.which("git"):
        pytest.skip("o git não está instalado")
    subprocess.run(["git", "init", "-q"], cwd=projeto, check=True)
    initialize_project(projeto)
    assert subprocess.run(["git", "check-ignore", "-q", ".sentry/brand.md"], cwd=projeto).returncode == 0
    linhas = (projeto / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert linhas[linhas.index(".sentry/brand.md") - 1].startswith("# ")  # o bloco leva comentário


# cenario: projeto ja inicializado ganha a linha do brand md sem duplicar
def test_projeto_ja_inicializado_ganha_a_linha_do_brand_md_sem_duplicar(projeto):
    initialize_project(projeto)
    gitignore = projeto / ".gitignore"
    gitignore.write_text("node_modules/\n.sentry/sentry.db\n", encoding="utf-8")
    brand_md = projeto / ".sentry" / "brand.md"
    brand_md.write_text("---\nnome: Loja\n---\n", encoding="utf-8")
    initialize_project(projeto)
    initialize_project(projeto)
    assert gitignore.read_text(encoding="utf-8").splitlines().count(".sentry/brand.md") == 1
    assert brand_md.read_text(encoding="utf-8") == "---\nnome: Loja\n---\n"


# cenario: init respeita quem versiona o brand md
def test_init_respeita_quem_versiona_o_brand_md(projeto):
    (projeto / ".gitignore").write_text("!.sentry/brand.md\n", encoding="utf-8")
    initialize_project(projeto)
    linhas = (projeto / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert ".sentry/brand.md" not in linhas and linhas.count("!.sentry/brand.md") == 1


# cenario: o gitignore escrito pelo init ignora as fotos do manual
def test_o_gitignore_escrito_pelo_init_ignora_as_fotos_do_manual(projeto):
    if not shutil.which("git"):
        pytest.skip("o git não está instalado")
    subprocess.run(["git", "init", "-q"], cwd=projeto, check=True)
    initialize_project(projeto)
    assert subprocess.run(["git", "check-ignore", "-q", ".sentry/manual/fotos/uso/passo-1.png"], cwd=projeto).returncode == 0
    gitignore = projeto / ".gitignore"
    linhas = gitignore.read_text(encoding="utf-8").splitlines()
    assert linhas[linhas.index(".sentry/manual/fotos/") - 1].startswith("# ")  # o bloco leva comentário
    gitignore.write_text("!.sentry/manual/fotos/\n", encoding="utf-8")
    initialize_project(projeto)
    assert ".sentry/manual/fotos/" not in gitignore.read_text(encoding="utf-8").splitlines()


# cenario: o gitignore escrito pelo init ignora a pasta brand
def test_o_gitignore_escrito_pelo_init_ignora_a_pasta_brand(projeto):
    if not shutil.which("git"):
        pytest.skip("o git não está instalado")
    subprocess.run(["git", "init", "-q"], cwd=projeto, check=True)
    initialize_project(projeto)
    assert subprocess.run(["git", "check-ignore", "-q", ".sentry/brand/mascote/pose.png"], cwd=projeto).returncode == 0
    gitignore = projeto / ".gitignore"
    linhas = gitignore.read_text(encoding="utf-8").splitlines()
    assert linhas[linhas.index(".sentry/brand/") - 1] == ".sentry/brand.md"  # no mesmo bloco
    gitignore.write_text("!.sentry/brand/" + chr(10), encoding="utf-8")
    initialize_project(projeto)
    assert ".sentry/brand/" not in gitignore.read_text(encoding="utf-8").splitlines()


# cenario: app-url valida preenche os tokens vazios com o que o app declara
def test_app_url_valida_preenche_os_tokens_vazios_com_o_que_o_app_declara(projeto, monkeypatch, capsys):
    lidos = {"nome": "Loja Verde", "cor_fundo": "#050806", "cor_texto": "#d9dedb", "cor_acento": "#15803d",
             "fonte_titulo": "Fraunces", "fonte_corpo": "Geist", "logo": "http://127.0.0.1:5173/logo.png"}
    chamadas = []
    monkeypatch.setattr(cli, "ler_identidade_do_app", lambda url: chamadas.append(url) or lidos)
    assert cli.main(["init", "--app-url", "http://127.0.0.1:5173"]) == 0
    assert chamadas == ["http://127.0.0.1:5173"]
    resultado = ler((projeto / ARQUIVO).read_text(encoding="utf-8"))
    assert resultado.tokens == lidos
    assert all(not resultado.tokens.get(chave) for chave in ("idioma", "limite_palavras", "cor_info", "cor_sucesso", "cor_atencao"))
    assert "nome, " in capsys.readouterr().out


# cenario: a leitura do app nunca sobrescreve um token ja escrito
def test_a_leitura_do_app_nunca_sobrescreve_um_token_ja_escrito(projeto, monkeypatch):
    initialize_project(projeto)
    caminho = escrever_brand(projeto, topo("nome:", "cor_acento: #ff0000", "fonte_corpo: Inter", "cor_fundo:"))
    monkeypatch.setattr(cli, "ler_identidade_do_app", lambda url: {
        "nome": "Loja Verde", "cor_acento": "#15803d", "fonte_corpo": "Geist", "cor_fundo": "#050806"})
    assert cli.main(["init", "--app-url", "http://127.0.0.1:5173"]) == 0
    tokens = ler(caminho.read_text(encoding="utf-8")).tokens
    assert tokens == {"cor_acento": "#ff0000", "fonte_corpo": "Inter", "nome": "Loja Verde", "cor_fundo": "#050806"}


# cenario: a leitura preserva a prosa e os comentarios do brand.md
def test_a_leitura_preserva_a_prosa_e_os_comentarios_do_brand_md():
    original = ("---\n# comentário de quem escreveu\nnome:\n# a cor\ncor_acento: #ff0000\n---\n"
                "\n# Direção\n\nTom seco, sem enfeite.\n")
    novo, preenchidas = preencher(original, {"nome": "Loja Verde", "cor_acento": "#15803d", "fonte_corpo": "Geist"})
    assert preenchidas == ["nome", "fonte_corpo"]
    assert novo == ("---\n# comentário de quem escreveu\nnome: Loja Verde\n# a cor\ncor_acento: #ff0000\n"
                    "fonte_corpo: Geist\n---\n\n# Direção\n\nTom seco, sem enfeite.\n")
    assert preencher(novo, {"nome": "Outro"}) == (novo, [])


# cenario: app-url sem http ou https e recusada antes de criar qualquer coisa
def test_app_url_sem_http_ou_https_e_recusada_antes_de_criar_qualquer_coisa(projeto, capsys):
    assert cli.main(["init", "--app-url", "localhost:5173"]) == cli.EXIT_INFRA
    assert "http://" in capsys.readouterr().out
    assert sem_nada_criado(projeto)


# cenario: app fora do ar recusa o init com mensagem clara e nada criado
def test_app_fora_do_ar_recusa_o_init_com_mensagem_clara_e_nada_criado(projeto, monkeypatch, capsys):
    monkeypatch.setattr(training, "sync_playwright", object())
    assert cli.main(["init", "--app-url", f"http://127.0.0.1:{porta_fechada()}"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "não respondeu" in saida and "suba o app" in saida
    assert sem_nada_criado(projeto)


# cenario: Playwright ausente recusa o init com a instrucao de instalar
def test_playwright_ausente_recusa_o_init_com_a_instrucao_de_instalar(projeto, monkeypatch, capsys):
    monkeypatch.setattr(training, "sync_playwright", None)
    chamadas = []
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: chamadas.append(a))
    assert cli.main(["init", "--app-url", "http://127.0.0.1:5173"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "falta o Playwright" in saida and "pip install playwright" in saida
    assert chamadas == []
    assert sem_nada_criado(projeto)


# cenario: init sem app-url nao abre navegador nem exige Playwright
def test_init_sem_app_url_nao_abre_navegador_nem_exige_playwright(projeto, monkeypatch):
    monkeypatch.setattr(training, "sync_playwright", None)
    leituras = []
    monkeypatch.setattr(cli, "ler_identidade_do_app", lambda url: leituras.append(url) or {})
    assert cli.main(["init"]) == 0
    assert leituras == []
    assert (projeto / ARQUIVO).is_file()


def test_falha_do_navegador_vira_erro_claro_e_nada_e_criado(projeto, monkeypatch, capsys):
    """Sem cenário próprio: o app respondeu, mas o navegador não conseguiu abri-lo (ou não está instalado)."""
    class NavegadorQuebrado:
        def __enter__(self):
            raise training.PlaywrightError("net::ERR_CONNECTION_REFUSED at http://127.0.0.1:5173/")

        def __exit__(self, *args):
            return False

    monkeypatch.setattr(training, "sync_playwright", lambda: NavegadorQuebrado())
    monkeypatch.setattr(training, "app_responde", lambda base, timeout=5: None)
    assert cli.main(["init", "--app-url", "http://127.0.0.1:5173"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert "a leitura falhou" in saida and "não foi possível conectar" in saida
    assert sem_nada_criado(projeto)


PAGINAS = {
    "/completa": ('<!doctype html><title>Início · Outro Nome</title><meta name="application-name" content="Loja Verde">'
                  '<meta name="theme-color" content="#15803d"><link rel="icon" href="/logo.png">'
                  '<body style="background:#050806;color:#d9dedb;font-family:Geist, sans-serif">'
                  '<h1 style="font-family:\'Fraunces\', serif">Olá</h1></body>'),
    "/generica": ('<!doctype html><title>Genérica</title><body style="font-family:system-ui, sans-serif">'
                  '<h1 style="font-family:serif">Olá</h1></body>'),
}


class PaginaDeTeste(BaseHTTPRequestHandler):
    def do_GET(self):
        corpo = PAGINAS.get(self.path, "<html><body></body></html>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


@pytest.fixture
def servidor():
    if training.sync_playwright is None or not NAVEGADOR_INSTALADO():
        pytest.skip("o Playwright e o Chromium não estão instalados")
    http = HTTPServer(("127.0.0.1", 0), PaginaDeTeste)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{http.server_port}"
    http.shutdown()
    http.server_close()


def test_a_leitura_de_uma_pagina_de_verdade_devolve_os_tokens_que_ela_declara(servidor):
    """Sem cenário próprio: confere o JS de leitura numa página real, o que os demais testes trocam por tokens prontos."""
    assert brand.ler_identidade_do_app(servidor + "/completa") == {
        "nome": "Loja Verde", "cor_acento": "#15803d", "logo": servidor + "/logo.png",
        "cor_fundo": "#050806", "cor_texto": "#d9dedb", "fonte_titulo": "Fraunces", "fonte_corpo": "Geist"}


def test_familia_generica_nao_vira_token(servidor):
    """Sem cenário próprio: `serif` e `system-ui` não são o nome de uma fonte, então o token fica vazio."""
    lidos = brand.ler_identidade_do_app(servidor + "/generica")
    assert "fonte_titulo" not in lidos and "fonte_corpo" not in lidos
    assert lidos["cor_fundo"] == "#ffffff"
