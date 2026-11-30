"""`sentry manual --photo`: a foto da tela de cada passo, no cartão do passo do PDF."""
import json
import re
import ssl
import urllib.error
from pathlib import Path

import pytest

from sentrytest import cli
from sentrytest.application import fotos, manual, training
from sentrytest.application.manual import Identidade

pypdf = pytest.importorskip("pypdf")
PIL = pytest.importorskip("PIL.Image")

VERDE = (21, 128, 61)
ROTEIRO = {"base": "http://localhost:9", "titulo": "Uso", "passos": [
    {"titulo": "Entrar", "fala": "Faça login.", "manual": False, "acao": {"ir": "/"}},
    {"titulo": "Abrir", "fala": "Abra a tela.", "acao": {"clicar": "#a"}},
    {"titulo": "Salvar", "fala": "Clique em salvar.", "acao": {"clicar": "#s"}},
]}


def projeto(tmp_path: Path, roteiro=ROTEIRO) -> Path:
    pasta = tmp_path / ".sentry" / "training"
    pasta.mkdir(parents=True)
    (pasta / "uso.json").write_text(json.dumps(roteiro), encoding="utf-8")
    return tmp_path


def tirar_fotos(raiz: Path, quantas: int) -> None:
    pasta = fotos.pasta_das_fotos(raiz, "uso")
    pasta.mkdir(parents=True)
    for n in range(1, quantas + 1):
        PIL.new("RGB", (1920, 1080), (30 * n, 80, 120)).save(pasta / f"passo-{n}.png")
    fotos.gravar_assinatura(pasta, training.carregar_roteiro(raiz, "uso"))


def gerar(raiz: Path, **extra) -> Path:
    return manual.gerar_manual(raiz, "uso", "pt", ler_identidade_fn=lambda roteiro: Identidade(nome="Loja", cor=VERDE),
                               **extra).pdf


def gerar_com_fotos(raiz: Path) -> Path:
    return gerar(raiz, tirar_fotos=True, fotografar_fn=lambda root, modulo: None)


def imagens_do_pdf(caminho: Path) -> int:
    return sum(len(pagina.images) for pagina in pypdf.PdfReader(str(caminho)).pages)


@pytest.fixture(autouse=True)
def sem_navegador(monkeypatch):
    monkeypatch.setattr(training, "sync_playwright", object())
    monkeypatch.setattr(training, "navegador_instalado", lambda **kwargs: True)
    monkeypatch.setattr(training, "app_responde", lambda base, timeout=5: None)


def playwright_falso(fotografadas=None):
    class Pagina:
        def goto(self, *a, **k): pass
        def wait_for_timeout(self, *_): pass
        def screenshot(self, path): Path(path).write_bytes(b"png")

    class Contexto:
        def new_page(self): return Pagina()

    class Navegador:
        def new_context(self, **k): return Contexto()
        def close(self): pass

    class Playwright:
        class chromium:
            @staticmethod
            def launch(): return Navegador()

    class Gerenciador:
        def __enter__(self): return Playwright()
        def __exit__(self, *a): return False

    return lambda: Gerenciador()


# cenario: manual fotografa cada passo do roteiro
def test_manual_com_fotos_tira_uma_foto_por_passo(tmp_path, monkeypatch):
    raiz = projeto(tmp_path)
    monkeypatch.setattr(training, "sync_playwright", playwright_falso())
    monkeypatch.setattr(training, "_executar_passo", lambda *a, **k: None)
    monkeypatch.setattr(training, "app_responde", lambda base, timeout=5: None)
    fotos.fotografar(raiz, "uso", app_ok=lambda base: None)
    assert [f.name for f in fotos.fotos_existentes(raiz, "uso").values()] == ["passo-1.png", "passo-2.png", "passo-3.png"]
    assert fotos.pasta_das_fotos(raiz, "uso") == raiz / ".sentry" / "manual" / "fotos" / "uso"


def test_gerar_manual_com_a_flag_fotografa_so_o_modulo_pedido(tmp_path):
    raiz = projeto(tmp_path)
    chamadas = []

    def falso(root, modulo):
        chamadas.append(modulo)
        tirar_fotos(root, 3)

    gerar(raiz, tirar_fotos=True, fotografar_fn=falso)
    assert chamadas == ["uso"]


# cenario: foto aparece no cartão do passo do PDF
def test_pdf_mostra_uma_foto_por_passo_do_manual(tmp_path):
    raiz = projeto(tmp_path, {**ROTEIRO, "passos": [{**p, "manual": True} for p in ROTEIRO["passos"]]})
    tirar_fotos(raiz, 3)
    assert imagens_do_pdf(gerar_com_fotos(raiz)) == 3


# cenario: passo marcado manual false não leva foto
def test_passo_manual_false_nao_leva_foto(tmp_path):
    raiz = projeto(tmp_path)
    tirar_fotos(raiz, 3)
    assert imagens_do_pdf(gerar_com_fotos(raiz)) == 2


# cenario: sem fotos o manual continua só texto
def test_sem_fotos_o_manual_continua_so_texto(tmp_path):
    raiz = projeto(tmp_path)
    assert imagens_do_pdf(gerar(raiz)) == 0


# cenario: fotos de um roteiro que mudou são ignoradas
def test_fotos_de_outro_roteiro_sao_ignoradas(tmp_path):
    raiz = projeto(tmp_path)
    tirar_fotos(raiz, 1)
    assert imagens_do_pdf(gerar_com_fotos(raiz)) == 0


# cenario: senha do roteiro não vaza no erro das fotos
def test_erro_das_fotos_mascara_a_senha(tmp_path, monkeypatch):
    raiz = projeto(tmp_path, {**ROTEIRO, "passos": [
        {"titulo": "Senha", "fala": "Digite.", "acao": {"digitar": "#s", "valor": "${SENHA_X}"}}]})

    class Gerenciador:
        def __enter__(self): raise ValueError("falhou ao digitar s3gr3d0 no campo")
        def __exit__(self, *a): return False

    monkeypatch.setattr(training, "sync_playwright", lambda: Gerenciador())
    with pytest.raises(ValueError) as erro:
        fotos.fotografar(raiz, "uso", ambiente={"SENHA_X": "s3gr3d0"}, app_ok=lambda base: None)
    assert "s3gr3d0" not in str(erro.value) and training.MASCARA_DO_SEGREDO in str(erro.value)


def test_falha_do_playwright_vira_erro_claro_e_nao_deixa_pasta_temporaria(tmp_path, monkeypatch):
    raiz = projeto(tmp_path)

    class Gerenciador:
        def __enter__(self): raise training.PlaywrightError("o campo sumiu")
        def __exit__(self, *a): return False

    monkeypatch.setattr(training, "sync_playwright", lambda: Gerenciador())
    with pytest.raises(ValueError, match="as fotos falharam"):
        fotos.fotografar(raiz, "uso", app_ok=lambda base: None)
    assert not fotos.pasta_das_fotos(raiz, "uso").with_name("uso.novas").exists()


def test_fotografar_sem_playwright_diz_como_instalar(tmp_path, monkeypatch):
    raiz = projeto(tmp_path)
    monkeypatch.setattr(training, "sync_playwright", None)
    with pytest.raises(ValueError, match="falta o Playwright"):
        fotos.fotografar(raiz, "uso", app_ok=lambda base: None)


def test_cli_manual_aceita_a_flag_fotos():
    assert cli.build_parser().parse_args(["manual", "uso", "--photo"]).photo is True


# cenario: sem photo o pdf nao leva foto mesmo com fotos salvas
def test_sem_photo_o_pdf_nao_leva_foto_mesmo_com_fotos_salvas(tmp_path):
    raiz = projeto(tmp_path)
    tirar_fotos(raiz, 3)
    assert imagens_do_pdf(gerar(raiz)) == 0


# cenario: sem photo as fotos salvas continuam no disco
def test_sem_photo_as_fotos_salvas_continuam_no_disco(tmp_path):
    raiz = projeto(tmp_path)
    tirar_fotos(raiz, 3)
    gerar(raiz)
    assert sorted(fotos.fotos_existentes(raiz, "uso")) == [1, 2, 3]


# cenario: sem photo o manual nao abre navegador nem consulta o app
def test_sem_photo_o_manual_nao_abre_navegador_nem_consulta_o_app(tmp_path, monkeypatch):
    raiz = projeto(tmp_path)

    def proibido(*a, **k):
        pytest.fail("sem --photo não pode haver navegador nem consulta ao app")

    monkeypatch.setattr(training, "sync_playwright", None)
    for nome in ("garantir_playwright", "app_responde"):
        monkeypatch.setattr(training, nome, proibido)
    monkeypatch.setattr(manual, "ler_identidade", proibido)
    monkeypatch.setattr(fotos, "fotografar", proibido)
    assert manual.gerar_manual(raiz, "uso", "pt").pdf.is_file()


# cenario: sem photo e sem brand a identidade e a padrao com aviso
def test_sem_photo_e_sem_brand_a_identidade_e_a_padrao_com_aviso(tmp_path, monkeypatch, capsys):
    raiz = projeto(tmp_path)
    (raiz / "sentry.toml").write_text(f'[project]{chr(10)}name = "loja-do-ze"{chr(10)}', encoding="utf-8")
    monkeypatch.chdir(raiz)
    identidade = manual.identidade_do_projeto(raiz, ROTEIRO, ler_app=False)
    assert (identidade.nome, identidade.cor, identidade.logo) == ("loja-do-ze", manual.COR_PADRAO, None)
    assert cli.main(["manual", "uso"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    assert "brand.md" in saida and "nome" in saida and "cor_acento" in saida and "logo" in saida


# cenario: com photo as fotos entram no pdf
def test_com_photo_as_fotos_entram_no_pdf(tmp_path):
    raiz = projeto(tmp_path)
    chamadas = []

    def fotografa(root, modulo):
        chamadas.append(modulo)
        tirar_fotos(root, 3)

    assert imagens_do_pdf(gerar(raiz, tirar_fotos=True, fotografar_fn=fotografa)) == 2
    assert chamadas == ["uso"]


def com_passos(raiz: Path, passos: list, base: str = ROTEIRO["base"]) -> None:
    dados = {**ROTEIRO, "base": base, "passos": passos}
    (raiz / ".sentry" / "training" / "uso.json").write_text(json.dumps(dados), encoding="utf-8")


class RespostaFalsa:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self, *_): return b"\x89PNG\r\n\x1a\n-logo"


def servidor_autoassinado(url, timeout=None, context=None):
    """Como um servidor de certificado autoassinado: só responde a quem não verifica o certificado."""
    if context is None or context.verify_mode != ssl.CERT_NONE:
        raise urllib.error.URLError("certificate verify failed: self-signed certificate")
    return RespostaFalsa()


# cenario: logo do app com certificado autoassinado e baixado
def test_logo_do_app_com_certificado_autoassinado_e_baixado(monkeypatch):
    monkeypatch.setattr(manual.urllib.request, "urlopen", servidor_autoassinado)

    class Pagina:
        def evaluate(self, _):
            return {"nome": "Loja", "cor": [1, 2, 3], "logo": "https://localhost:3002/favicon.png"}

    assert manual._identidade(Pagina(), "https://localhost:3002").logo.startswith(b"\x89PNG")


# cenario: logo de outro endereco continua com o certificado verificado
def test_logo_de_outro_endereco_continua_com_o_certificado_verificado(monkeypatch):
    monkeypatch.setattr(manual.urllib.request, "urlopen", servidor_autoassinado)
    assert manual._baixar_logo("https://outro.exemplo/logo.png", "https://localhost:3002") is None
    assert manual._baixar_logo("https://outro.exemplo/logo.png") is None


# cenario: foto de acao trocada e descartada com a mesma quantidade de passos
@pytest.mark.parametrize("mudanca", ["acao", "ordem", "base"])
def test_foto_de_acao_trocada_e_descartada_com_a_mesma_quantidade_de_passos(tmp_path, mudanca):
    raiz = projeto(tmp_path)
    tirar_fotos(raiz, 3)
    passos = [dict(p) for p in ROTEIRO["passos"]]
    if mudanca == "acao":
        passos[1]["acao"] = {"clicar": "#outro"}
    if mudanca == "ordem":
        passos[1], passos[2] = passos[2], passos[1]
    com_passos(raiz, passos, "http://localhost:10" if mudanca == "base" else ROTEIRO["base"])
    assert manual.fotos_dos_passos(raiz, "uso") == []
    assert imagens_do_pdf(gerar_com_fotos(raiz)) == 0


# cenario: mudar so o texto do passo mantem a foto
def test_mudar_so_o_texto_do_passo_mantem_a_foto(tmp_path):
    raiz = projeto(tmp_path)
    tirar_fotos(raiz, 3)
    com_passos(raiz, [{**p, "titulo": "Outro título", "fala": "Outra fala."} for p in ROTEIRO["passos"]])
    assert imagens_do_pdf(gerar_com_fotos(raiz)) == 2  # o passo 1 é "manual": false


# cenario: foto sem assinatura e descartada
def test_foto_sem_assinatura_e_descartada(tmp_path):
    raiz = projeto(tmp_path)
    tirar_fotos(raiz, 3)
    (fotos.pasta_das_fotos(raiz, "uso") / fotos.ASSINATURA).unlink()
    assert manual.fotos_dos_passos(raiz, "uso") == []


# cenario: fotografar grava a assinatura sem o valor das variaveis
def test_fotografar_grava_a_assinatura_sem_o_valor_das_variaveis(tmp_path, monkeypatch):
    raiz = projeto(tmp_path, {**ROTEIRO, "passos": [
        {"titulo": "Senha", "fala": "Digite.", "acao": {"digitar": "#s", "valor": "${SENHA_X}"}}]})
    monkeypatch.setattr(training, "sync_playwright", playwright_falso())
    monkeypatch.setattr(training, "_executar_passo", lambda *a, **k: None)
    gravadas = []
    for senha in ("primeira-senha", "segunda-senha"):
        fotos.fotografar(raiz, "uso", ambiente={"SENHA_X": senha}, app_ok=lambda base: None)
        gravadas.append((fotos.pasta_das_fotos(raiz, "uso") / fotos.ASSINATURA).read_text(encoding="utf-8"))
    assert gravadas[0] == gravadas[1] and "senha" not in gravadas[0]
    assert len(manual.fotos_dos_passos(raiz, "uso")) == 1


# cenario: comando avisa as fotos reaproveitadas e as descartadas
def test_comando_avisa_as_fotos_reaproveitadas_e_as_descartadas(tmp_path, monkeypatch, capsys):
    raiz = projeto(tmp_path)
    for modulo in ("valido", "velho"):
        (raiz / ".sentry" / "training" / f"{modulo}.json").write_text(json.dumps(ROTEIRO), encoding="utf-8")
        manual.manual_md.sincronizar(raiz, modulo)
        pasta = fotos.pasta_das_fotos(raiz, modulo)
        pasta.mkdir(parents=True)
        for n in (1, 2, 3):
            PIL.new("RGB", (1920, 1080)).save(pasta / f"passo-{n}.png")
        fotos.gravar_assinatura(pasta, ROTEIRO)
    (fotos.pasta_das_fotos(raiz, "velho") / fotos.ASSINATURA).write_text("outra", encoding="utf-8")
    monkeypatch.chdir(raiz)
    monkeypatch.setattr(fotos, "fotografar", lambda root, modulo: tirar_fotos(root, 3))
    monkeypatch.setattr(manual, "ler_identidade", lambda roteiro: Identidade(nome="Loja", cor=VERDE))
    assert cli.main(["manual", "uso", "--photo"]) == cli.EXIT_OK
    saida = capsys.readouterr().out
    reaproveitadas, descartadas = [next(l for l in saida.splitlines() if marca in l) for marca in ("reaproveitadas", "ficaram fora")]
    assert "valido" in reaproveitadas and re.search(r"\d\d/\d\d/\d{4}", reaproveitadas) and "velho" not in reaproveitadas
    assert "velho" in descartadas and "sentry manual velho --photo" in descartadas

