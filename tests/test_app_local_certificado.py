"""O app local com certificado autoassinado conta como no ar e abre no Playwright."""
import re
import ssl
from pathlib import Path

from sentrytest.application import training


# cenario: checagem do app aceita https com certificado autoassinado
def test_checagem_do_app_nao_verifica_o_certificado(monkeypatch):
    recebido = {}

    class Resposta:
        def close(self):
            pass

    def urlopen_falso(url, timeout=None, context=None):
        recebido.update(url=url, context=context)
        return Resposta()

    monkeypatch.setattr(training.urllib.request, "urlopen", urlopen_falso)
    training.app_responde("https://localhost:3002")
    assert recebido["url"] == "https://localhost:3002"
    assert recebido["context"].verify_mode == ssl.CERT_NONE
    assert recebido["context"].check_hostname is False


# cenario: todo contexto do playwright ignora erro de certificado
def test_todo_contexto_do_playwright_ignora_erro_de_certificado():
    pasta = Path(training.__file__).parent
    chamadas = [(arquivo.name, trecho) for arquivo in pasta.glob("*.py")
                for trecho in re.findall(r"new_context\([^)]*\)", arquivo.read_text(encoding="utf-8"))]
    assert len(chamadas) >= 4
    assert all("ignore_https_errors=True" in trecho for _, trecho in chamadas), chamadas
