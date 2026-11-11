"""O cursor do `training` e o `manual` leem a identidade do `brand.md`.

O navegador é trocado por leituras prontas; só o teste da cor declarada pelo app abre uma página
local no Playwright, e é pulado onde ele não está instalado. Nenhum teste aciona agente.
"""
import json
import struct
import threading
import zlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import brand, manual, training
from sentrytest.application.manual import AVISOS, Identidade, tom_claro

ROOT = Path(__file__).resolve().parent.parent
NAVEGADOR_INSTALADO = training.navegador_instalado
VERDE = (21, 128, 61)

ROTEIRO = {"base": "http://127.0.0.1:8100", "titulo": "Como criar uma conta", "passos": [
    {"titulo": "Abrir o cadastro", "fala": "Esta é a tela de cadastro.", "acao": {"ir": "/cadastro"}},
    {"titulo": "Salvar", "fala": "Clique em Salvar.", "acao": {"clicar": "#salvar"}}]}


def png_minimo() -> bytes:
    def trecho(tipo: bytes, dados: bytes) -> bytes:
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados))

    return (b"\x89PNG\r\n\x1a\n" + trecho(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + trecho(b"IDAT", zlib.compress(b"\x00" + bytes(VERDE))) + trecho(b"IEND", b""))


def escrever_brand(root: Path, *tokens: str) -> Path:
    caminho = root / ".sentry" / "brand.md"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text("---\n" + "\n".join(tokens) + "\n---\n", encoding="utf-8")
    return caminho


@pytest.fixture
def projeto(tmp_path: Path, monkeypatch) -> Path:
    raiz = tmp_path / "projeto"
    (raiz / ".sentry" / "training").mkdir(parents=True)
    (raiz / ".sentry" / "training" / "cadastro.json").write_text(json.dumps(ROTEIRO), encoding="utf-8")
    monkeypatch.chdir(raiz)
    return raiz


@pytest.fixture
def ambiente(projeto: Path, monkeypatch) -> dict:
    """O manual com o app simulado: registra cada leitura do app e a identidade com que o PDF é montado."""
    leituras, consultas, identidades = [], [], []

    def ler_identidade(roteiro):
        leituras.append(roteiro["base"])
        return Identidade(nome="Loja Verde", cor=VERDE, logo=png_minimo())

    monkeypatch.setattr(training, "sync_playwright", object())
    monkeypatch.setattr(training, "app_responde", lambda base, timeout=5: consultas.append(base))
    monkeypatch.setattr(manual, "ler_identidade", ler_identidade)
    conteudo_real = manual.conteudo

    def espia(secoes, idioma, identidade, *args, **kwargs):
        identidades.append(identidade)
        return conteudo_real(secoes, idioma, identidade, *args, **kwargs)

    monkeypatch.setattr(manual, "conteudo", espia)
    return {"projeto": projeto, "leituras": leituras, "consultas": consultas, "identidades": identidades}


def manual_pdf(ambiente) -> Path:
    return ambiente["projeto"] / ".sentry" / "manual" / "manual-pt.pdf"


# cenario: o cursor usa a cor_acento do brand.md no cursor e na onda do clique
def test_o_cursor_usa_a_cor_acento_do_brand_md_no_cursor_e_na_onda_do_clique(projeto):
    escrever_brand(projeto, "cor_acento: #15803d")
    script = training.cursor_js(training.cor_do_cursor(projeto))
    assert 'fill="#15803d"' in script and "border:3px solid #15803d" in script
    assert "#39ff14" not in script


# cenario: sem brand.md a cor do cursor e a que o app declara
def test_sem_brand_md_a_cor_do_cursor_e_a_que_o_app_declara(projeto):
    assert training.cor_do_cursor(projeto, lambda: "#0a66c2") == "#0a66c2"


# cenario: sem brand.md nem cor no app o cursor e branco
def test_sem_brand_md_nem_cor_no_app_o_cursor_e_branco(projeto):
    assert training.cor_do_cursor(projeto, lambda: None) == "#ffffff"
    assert training.cor_do_cursor(projeto) == "#ffffff"


# cenario: falha ao ler a cor do app nao derruba a gravacao
def test_falha_ao_ler_a_cor_do_app_nao_derruba_a_gravacao(projeto):
    assert training.cor_do_cursor(projeto, lambda: {}["cor"]) == "#ffffff"


# cenario: com cor_acento no brand o app nao e lido so para achar a cor
def test_com_cor_acento_no_brand_o_app_nao_e_lido_so_para_achar_a_cor(projeto):
    escrever_brand(projeto, "cor_acento: #15803d")
    leituras = []
    assert training.cor_do_cursor(projeto, lambda: leituras.append("lido") or "#0a66c2") == "#15803d"
    assert leituras == []


# cenario: o contorno do cursor e escuro sobre cor clara e claro sobre cor escura
def test_o_contorno_do_cursor_e_escuro_sobre_cor_clara_e_claro_sobre_cor_escura(projeto):
    for clara in ("#39ff14", "#ffffff"):
        assert training.contorno_do_cursor(clara) == training.CONTORNO_ESCURO
    for escura in ("#15803d", "#000000"):
        assert training.contorno_do_cursor(escura) == training.CONTORNO_CLARO
    assert 'stroke="#0b0b0b"' in training.cursor_js("#39ff14")
    assert 'stroke="#ffffff"' in training.cursor_js("#000000")


# cenario: a cor do cursor aceita hex de 3 digitos
def test_a_cor_do_cursor_aceita_hex_de_3_digitos(projeto):
    escrever_brand(projeto, "cor_acento: #0A0")
    assert 'fill="#00aa00"' in training.cursor_js(training.cor_do_cursor(projeto))


# cenario: nenhuma cor fixa sobra no codigo do cursor
def test_nenhuma_cor_fixa_sobra_no_codigo_do_cursor():
    script = training.cursor_js("#123456")
    assert "#39ff14" not in script and "#021002" not in script
    assert "__COR__" not in script and "__CONTORNO__" not in script
    assert script.count("#123456") == 2


# cenario: o nome do brand.md vence o do app no manual
def test_o_nome_do_brand_md_vence_o_do_app_no_manual(ambiente):
    escrever_brand(ambiente["projeto"], "nome: Loja do Brand")
    assert cli.main(["manual", "cadastro"]) == cli.EXIT_OK
    assert ambiente["identidades"][0].nome == "Loja do Brand"
    assert manual_pdf(ambiente).is_file()


# cenario: a cor_acento do brand.md vence a cor do app no manual
def test_a_cor_acento_do_brand_md_vence_a_cor_do_app_no_manual(ambiente):
    escrever_brand(ambiente["projeto"], "cor_acento: #b45309")
    assert cli.main(["manual", "cadastro"]) == cli.EXIT_OK
    assert ambiente["identidades"][0].cor == (180, 83, 9)
    assert ambiente["leituras"] == [ROTEIRO["base"]]  # sem o nome no brand, o app ainda e lido


# cenario: com nome e cor_acento no brand o manual nao le o app
def test_com_nome_e_cor_acento_no_brand_o_manual_nao_le_o_app(ambiente, monkeypatch):
    monkeypatch.setattr(training, "sync_playwright", None)  # nem o Playwright e exigido
    escrever_brand(ambiente["projeto"], "nome: Loja do Brand", "cor_acento: #b45309")
    assert cli.main(["manual", "cadastro"]) == cli.EXIT_OK
    assert ambiente["leituras"] == [] and ambiente["consultas"] == []
    assert manual_pdf(ambiente).is_file()


# cenario: brand.md so com o nome completa o resto pela leitura do app
def test_brand_md_so_com_o_nome_completa_o_resto_pela_leitura_do_app(ambiente):
    escrever_brand(ambiente["projeto"], "nome: Loja do Brand")
    assert cli.main(["manual", "cadastro"]) == cli.EXIT_OK
    identidade = ambiente["identidades"][0]
    assert identidade.nome == "Loja do Brand"
    assert identidade.cor == VERDE and identidade.logo == png_minimo()


# cenario: sem brand.md o manual usa a identidade do app como antes
def test_sem_brand_md_o_manual_usa_a_identidade_do_app_como_antes(ambiente):
    assert cli.main(["manual", "cadastro"]) == cli.EXIT_OK
    identidade = ambiente["identidades"][0]
    assert (identidade.nome, identidade.cor, identidade.logo) == ("Loja Verde", VERDE, png_minimo())
    assert ambiente["leituras"] == [ROTEIRO["base"]] and ambiente["consultas"] == [ROTEIRO["base"]]
    assert identidade.avisos == AVISOS


class ServidorDeLogo(BaseHTTPRequestHandler):
    def do_GET(self):
        corpo = png_minimo() if self.path == "/logo.png" else b""
        self.send_response(200 if corpo else 404)
        self.send_header("Content-Type", "image/png")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


@pytest.fixture
def servidor_de_logo():
    http = HTTPServer(("127.0.0.1", 0), ServidorDeLogo)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{http.server_port}"
    http.shutdown()
    http.server_close()


# cenario: o logo do brand.md como endereco http e baixado
def test_o_logo_do_brand_md_como_endereco_http_e_baixado(projeto, servidor_de_logo):
    escrever_brand(projeto, "nome: Loja", "cor_acento: #15803d", f"logo: {servidor_de_logo}/logo.png")
    assert manual.identidade_do_projeto(projeto, ROTEIRO).logo == png_minimo()


# cenario: o logo do brand.md como caminho do projeto e lido do disco
def test_o_logo_do_brand_md_como_caminho_do_projeto_e_lido_do_disco(projeto):
    (projeto / "assets").mkdir()
    (projeto / "assets" / "logo.png").write_bytes(png_minimo())
    escrever_brand(projeto, "nome: Loja", "cor_acento: #15803d", "logo: assets/logo.png")
    assert manual.identidade_do_projeto(projeto, ROTEIRO).logo == png_minimo()


# cenario: logo inexistente ou em outro formato fica sem logo e sem erro
def test_logo_inexistente_ou_em_outro_formato_fica_sem_logo_e_sem_erro(projeto):
    (projeto / "assets").mkdir()
    (projeto / "assets" / "icone.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'/>", encoding="utf-8")
    for logo in ("assets/nao-existe.png", "assets/icone.svg"):
        escrever_brand(projeto, "nome: Loja", "cor_acento: #15803d", f"logo: {logo}")
        assert manual.identidade_do_projeto(projeto, ROTEIRO).logo is None


# cenario: as cores de aviso do brand.md mudam os avisos do manual
def test_as_cores_de_aviso_do_brand_md_mudam_os_avisos_do_manual():
    avisos = manual._avisos_do_brand({"cor_sucesso": "#0a66c2"})
    assert avisos["sucesso"] == {"cor": (10, 102, 194), "fundo": tom_claro((10, 102, 194), 0.1)}
    assert avisos["info"] == AVISOS["info"] and avisos["atencao"] == AVISOS["atencao"]


# cenario: sem cores de aviso no brand os avisos mantem as cores fixas
def test_sem_cores_de_aviso_no_brand_os_avisos_mantem_as_cores_fixas(projeto):
    escrever_brand(projeto, "nome: Loja", "cor_acento: #15803d")
    assert manual.identidade_do_projeto(projeto, ROTEIRO).avisos == AVISOS
    assert manual._avisos_do_brand({}) == AVISOS


# cenario: brand.md invalido recusa o manual antes de ler o app
def test_brand_md_invalido_recusa_o_manual_antes_de_ler_o_app(ambiente, capsys):
    escrever_brand(ambiente["projeto"], "cor_acento: verde")
    assert cli.main(["manual", "cadastro"]) == cli.EXIT_INFRA
    saida = capsys.readouterr().out
    assert ".sentry/brand.md" in saida and "cor_acento" in saida
    assert ambiente["leituras"] == [] and ambiente["consultas"] == []
    assert not manual_pdf(ambiente).exists()
    assert not (ambiente["projeto"] / ".sentry" / "manual" / "secoes").exists()


# cenario: as fontes do brand.md nao mudam o PDF nem geram erro
def test_as_fontes_do_brand_md_nao_mudam_o_pdf_nem_geram_erro(ambiente):
    escrever_brand(ambiente["projeto"], "nome: Loja", "cor_acento: #15803d", "fonte_titulo: Geist", "fonte_corpo: Fraunces")
    assert cli.main(["manual", "cadastro"]) == cli.EXIT_OK
    assert manual_pdf(ambiente).read_bytes().startswith(b"%PDF")
    assert b"Fraunces" not in manual_pdf(ambiente).read_bytes()


# cenario: o brand.md do repositorio e valido e tem os cinco tokens dos slides
def test_o_brand_md_do_repositorio_e_valido_e_tem_os_cinco_tokens_dos_slides():
    assert brand.validar_brand(ROOT) == []
    atual = brand.carregar(ROOT)
    assert brand.tokens_ausentes_para_slides(atual) == []
    assert (ROOT / atual.tokens["logo"]).is_file()


PAGINA = ('<!doctype html><title>Tema</title><meta name="theme-color" content="#0a66c2">'
          '<body>oi</body>')


class PaginaDeTema(BaseHTTPRequestHandler):
    def do_GET(self):
        corpo = PAGINA.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


def test_a_cor_que_o_app_declara_e_lida_de_uma_pagina_de_verdade():
    """Sem cenário próprio: confere o JS de leitura numa página real, que os demais testes trocam por uma cor pronta."""
    if training.sync_playwright is None or not NAVEGADOR_INSTALADO():
        pytest.skip("o Playwright e o Chromium não estão instalados")
    http = HTTPServer(("127.0.0.1", 0), PaginaDeTema)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    try:
        with training.sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            try:
                assert training._cor_que_o_app_declara(navegador, f"http://127.0.0.1:{http.server_port}") == "#0a66c2"
            finally:
                navegador.close()
    finally:
        http.shutdown()
        http.server_close()
