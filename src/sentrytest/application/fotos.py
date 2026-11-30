"""`sentry manual --photo`: a foto da tela de cada passo do roteiro, para o manual do usuário.

O Sentry refaz o roteiro do `training` no Playwright (mesmas ações, mesma regra de senha: o valor vem do
ambiente ou do `.env`, nunca do roteiro, e nunca aparece numa mensagem) e fotografa a tela depois de cada passo
em `.sentry/manual/fotos/<modulo>/passo-<n>.png`, em 1920x1080. Sem agente e sem gastar token.

Junto das fotos fica a assinatura do roteiro com que foram tiradas: se o endereço ou alguma ação mudar,
elas deixam de valer. Uma mudança só na tela do app não é percebida sem fotografar de novo.
"""
import hashlib
import json
import re
import shutil
from pathlib import Path

from . import training

PASTA_DAS_FOTOS = Path(".sentry") / "manual" / "fotos"

ASSINATURA = "roteiro.sha256"

ESPERA_DEPOIS_DO_PASSO_MS = 700


def pasta_das_fotos(root: Path, modulo: str) -> Path:
    return root / PASTA_DAS_FOTOS / training.validar_modulo(modulo)


def assinatura(roteiro: dict) -> str:
    """O que decide a tela de cada foto: o endereço e as ações, na ordem. Título e fala não mudam a tela.
    Vem do roteiro como está no disco, com `${VAR}` sem resolver: nenhum segredo entra na conta."""
    essencial = [roteiro["base"], [passo["acao"] for passo in roteiro["passos"]]]
    return hashlib.sha256(json.dumps(essencial, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def gravar_assinatura(pasta: Path, roteiro: dict) -> None:
    (pasta / ASSINATURA).write_text(assinatura(roteiro), encoding="utf-8")


def sao_do_roteiro(root: Path, modulo: str, roteiro: dict) -> bool:
    """As fotos salvas foram tiradas com este roteiro? Sem assinatura não há como saber, então não."""
    try:
        gravada = (pasta_das_fotos(root, modulo) / ASSINATURA).read_text(encoding="utf-8").strip()
    except OSError:
        return False
    return gravada == assinatura(roteiro)


def fotos_existentes(root: Path, modulo: str) -> dict[int, Path]:
    """As fotos já tiradas do módulo, pelo número do passo."""
    pasta = pasta_das_fotos(root, modulo)
    achadas = {}
    for arquivo in pasta.glob("passo-*.png") if pasta.is_dir() else []:
        achado = re.fullmatch(r"passo-(\d+)\.png", arquivo.name)
        if achado:
            achadas[int(achado.group(1))] = arquivo
    return dict(sorted(achadas.items()))


def _proteger_do_git(root: Path) -> None:
    """A pasta das fotos se ignora sozinha, mesmo sem `sentry init`: a tela pode mostrar dados do app. Quem escreveu
    `!.sentry/manual/fotos/` no .gitignore quer versioná-las."""
    raiz = root / ".gitignore"
    linhas = raiz.read_text(encoding="utf-8").splitlines() if raiz.is_file() else []
    proprio = root / PASTA_DAS_FOTOS / ".gitignore"
    if f"!{PASTA_DAS_FOTOS.as_posix()}/" not in linhas and not proprio.exists():
        proprio.write_text("*\n", encoding="utf-8")


def fotografar(root: Path, modulo: str, *, timeout_ms: int = training.TEMPO_DO_SELETOR_MS, ambiente=None,
               app_ok=None) -> list[Path]:
    """Refaz os passos e devolve as fotos, uma por passo. Recusa antes de abrir o navegador: roteiro inválido,
    variável de senha ausente e app fora do ar. As fotos antigas só saem depois que as novas deram certo."""
    roteiro = training.carregar_roteiro(root, modulo)
    gravavel, segredos = training.resolver_valores(root, roteiro, ambiente)
    (app_ok or training.app_responde)(roteiro["base"])
    if training.sync_playwright is None:
        raise ValueError(f"falta o Playwright do Python; instale com: {training.INSTALAR_PLAYWRIGHT}")
    destino = pasta_das_fotos(root, modulo)
    novas = destino.with_name(destino.name + ".novas")
    shutil.rmtree(novas, ignore_errors=True)
    novas.mkdir(parents=True)
    base = gravavel["base"]
    try:
        with training.sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            try:
                contexto = navegador.new_context(ignore_https_errors=True, viewport=training.VIEWPORT)
                pagina = contexto.new_page()
                pagina.goto(base, wait_until="networkidle")
                for n, passo in enumerate(gravavel["passos"], start=1):
                    training._executar_passo(pagina, n, passo, base, timeout_ms)
                    pagina.wait_for_timeout(ESPERA_DEPOIS_DO_PASSO_MS)
                    pagina.screenshot(path=str(novas / f"passo-{n}.png"))
            finally:
                navegador.close()
    except training.PlaywrightError as erro:
        shutil.rmtree(novas, ignore_errors=True)
        raise ValueError(training.ocultar(f"as fotos falharam: {training._traduzir_erro(erro, base)}", segredos)) from None
    except ValueError as erro:
        shutil.rmtree(novas, ignore_errors=True)
        raise ValueError(training.ocultar(str(erro), segredos)) from None
    gravar_assinatura(novas, roteiro)
    shutil.rmtree(destino, ignore_errors=True)
    novas.rename(destino)
    _proteger_do_git(root)
    return list(fotos_existentes(root, modulo).values())
