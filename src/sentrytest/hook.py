"""Instala e remove o gate local de commit: um pre-commit que chama `sentry review`.

O arquivo é do Sentry quando traz a linha MARCA. Hook de outra pessoa nunca é apagado: sem `--force` o comando
para e explica; com `--force` o antigo fica guardado ao lado, em `pre-commit.antes-do-sentry`.
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

MARCA = "# sentry-hook: gerado por `sentry hook install`; `sentry hook remove` apaga este arquivo"
GUARDADO = "pre-commit.antes-do-sentry"

SCRIPT = f"""#!/bin/sh
{MARCA}
# Gate local, nao remoto: o veredito completo do Sentry antes de o commit existir. `review` encadeia check + run
# (com testes) + relatorio e devolve o codigo de saida do veredito: 0 aprovado, 1 ressalva, 2 reprovado,
# 3 inconclusivo ou erro de infraestrutura. So' reprovado e inconclusivo (codigo maior que 1) derrubam o commit;
# "nao consegui medir" e' falha, nao aprovacao silenciosa. Ressalva nao trava quem esta no meio de uma tarefa.
sentry review --spec all
status=$?
if [ "$status" -gt 1 ]; then
    echo ""
    echo "sentry review reprovou ou ficou inconclusivo (codigo $status) -- commit bloqueado."
    echo "Rode \\`sentry report\\` para ver os achados, ou \\`git commit --no-verify\\` para pular o gate."
    exit 1
fi
# O relatorio atual (latest-<data>.md) muda de nome a cada execucao: sem este passo o commit levaria so a remocao
# do antigo. Os relatorios por UUID continuam ignorados pelo .gitignore.
git add -A -- .sentry/reports 2>/dev/null || true
exit 0
"""

WORKFLOW = """# Gate remoto do Sentry. O hook de commit e' local e nao vai no clone; este fluxo cobre o resto.
# Antes do passo do Sentry, instale as dependencias do projeto e da suite de testes (npm ci, pip install -r ...).
name: Sentry
on:
  pull_request:
  push:
    branches: [main]
jobs:
  sentry:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install sentry-test
      # TODO: instale aqui as dependencias do projeto (npm ci, pip install -r requirements.txt...)
      - name: Sentry review
        shell: bash
        run: |
          sentry review --spec all && status=0 || status=$?
          if [ "$status" -gt 1 ]; then
            echo "sentry review reprovou ou ficou inconclusivo (codigo $status)"
            exit 1
          fi
"""


@dataclass(frozen=True)
class ResultadoHook:
    """O que o comando fez, em palavras que a CLI imprime."""
    codigo: int
    mensagem: str
    caminho: Path | None = None


def pasta_de_hooks(root: Path) -> Path | None:
    """A pasta de hooks que o Git usa nesta pasta (respeita `core.hooksPath`), ou None fora de um repositório."""
    try:
        r = subprocess.run(["git", "rev-parse", "--git-path", "hooks"], cwd=root, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0 or not r.stdout.strip():
        return None
    caminho = Path(r.stdout.strip())
    return caminho if caminho.is_absolute() else (root / caminho)


def _e_do_sentry(arquivo: Path) -> bool:
    try:
        return MARCA in arquivo.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False


def instalar(root: Path, *, force: bool = False, ci: bool = False) -> ResultadoHook:
    pasta = pasta_de_hooks(root)
    if pasta is None:
        return ResultadoHook(3, "esta pasta não é um repositório Git; rode `git init` antes de instalar o hook.")
    alvo = pasta / "pre-commit"
    if alvo.exists() and not _e_do_sentry(alvo):
        if not force:
            return ResultadoHook(3, f"já existe um pre-commit que não é do Sentry em {alvo}. "
                                    "Para guardá-lo e trocar pelo do Sentry, rode `sentry hook install --force`.", alvo)
        alvo.replace(pasta / GUARDADO)
    if alvo.exists() and alvo.read_text(encoding="utf-8") == SCRIPT:
        mensagem = f"o hook de commit já estava instalado em {alvo}."
    else:
        pasta.mkdir(parents=True, exist_ok=True)
        alvo.write_text(SCRIPT, encoding="utf-8", newline="\n")
        alvo.chmod(0o755)
        mensagem = f"hook de commit instalado em {alvo}."
    if ci:
        fluxo = root / ".github" / "workflows" / "sentry.yml"
        if fluxo.exists():
            mensagem += f" {fluxo.relative_to(root).as_posix()} já existe e não foi alterado."
        else:
            fluxo.parent.mkdir(parents=True, exist_ok=True)
            fluxo.write_text(WORKFLOW, encoding="utf-8", newline="\n")
            mensagem += f" Modelo de CI criado em {fluxo.relative_to(root).as_posix()}."
    return ResultadoHook(0, mensagem, alvo)


def remover(root: Path) -> ResultadoHook:
    pasta = pasta_de_hooks(root)
    if pasta is None:
        return ResultadoHook(3, "esta pasta não é um repositório Git.")
    alvo = pasta / "pre-commit"
    if not alvo.exists():
        return ResultadoHook(0, "não há pre-commit instalado; nada a remover.", alvo)
    if not _e_do_sentry(alvo):
        return ResultadoHook(0, f"o pre-commit em {alvo} não é do Sentry; deixei como está.", alvo)
    alvo.unlink()
    guardado = pasta / GUARDADO
    if guardado.exists():
        guardado.replace(alvo)
        return ResultadoHook(0, f"hook do Sentry removido; o pre-commit antigo voltou para {alvo}.", alvo)
    return ResultadoHook(0, f"hook do Sentry removido de {alvo}.", alvo)
