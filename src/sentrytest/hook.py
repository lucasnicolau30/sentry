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
# Gate local, não remoto: o veredito completo do Sentry antes de o commit existir. `review` encadeia check + run
# (com testes) + relatório e devolve o código de saída do veredito: 0 aprovado, 1 ressalva, 2 reprovado,
# 3 inconclusivo ou erro de infraestrutura. Só reprovado e inconclusivo (código maior que 1) derrubam o commit;
# "não foi possível medir" é falha, não aprovação silenciosa. Ressalva não trava quem está no meio de uma tarefa.
# Sem nenhum CASES.md, `--spec all` sairia inconclusivo (código 3) e bloquearia todo commit: sem spec, só a parte que não depende dela.
spec=""
if [ -n "$(find .sentry/specs -name CASES.md 2>/dev/null | head -n 1)" ]; then spec="--spec all"; fi
if [ -z "$spec" ]; then
    echo "Sem CASES.md: conferindo só testes e cobertura. Crie uma spec com sentry new para conferir casos."
fi
# O relatório leva o nome da branch (a barra vira hífen). Sem branch (HEAD solto), não há nome para guardar.
branch=$(git symbolic-ref --short -q HEAD)
task=$(printf '%s' "$branch" | tr -cs 'A-Za-z0-9._-' '-')
if [ -z "$task" ]; then task="sem-branch"; fi
relatorio=".sentry/reports/latest-$task.md"
# Relatório que o dev já colocou no stage (por exemplo, só da spec da task) vale mais que o do hook.
no_stage=""
if [ -n "$branch" ] && git diff --cached --name-only | grep -qxF "$relatorio"; then no_stage=1; fi
sentry review $spec --task="$task"
status=$?
if [ -n "$no_stage" ]; then git checkout -q -- "$relatorio"; fi
if [ "$status" -gt 1 ]; then
    echo ""
    echo "sentry review reprovou ou ficou inconclusivo (código $status) -- commit bloqueado."
    echo "Rode \\`sentry report\\` para ver os achados, ou \\`git commit --no-verify\\` para pular o gate."
    exit 1
fi
# Commit liberado: o relatório da task sobe com ele, se o dev ainda não o colocou no stage.
if [ -n "$branch" ] && [ -z "$no_stage" ] && [ -f "$relatorio" ]; then git add "$relatorio"; fi
exit 0
"""

_O_QUE_A_CI_DA = (
    "# O que o Sentry precisa da CI. Em outro serviço, monte a pipeline com estes quatro itens:\n"
    "#   1. o histórico completo do Git, para comparar com a base (fetch-depth: 0);\n"
    "#   2. a base: a branch de destino no pull request, ou o commit anterior no push (--base);\n"
    "#   3. o nome da branch, que dá o nome ao relatório da task (--task);\n"
    "#   4. as dependências do projeto, porque o Sentry roda a suíte (passo de instalação abaixo).\n")

_BASE_SH = (
    "          # Pull request: compara com a branch de destino. Push: compara com o commit anterior.\n"
    '          if [ -n "$BASE_PR" ]; then base="--base origin/$BASE_PR"\n'
    "          elif git rev-parse -q --verify HEAD~1 >/dev/null; then base=\"--base HEAD~1\"\n"
    '          else base=""; fi\n')

_SPEC_SH = (
    "          # Sem nenhum CASES.md, `--spec all` sairia inconclusivo e bloquearia tudo.\n"
    '          spec=""\n'
    '          if [ -n "$(find .sentry/specs -name CASES.md 2>/dev/null | head -n 1)" ]; then spec="--spec all"; fi\n'
    '          if [ -z "$spec" ]; then echo "Sem CASES.md: conferindo só testes e cobertura. Crie uma spec com sentry new para conferir casos."; fi\n')


AVISO_SEM_DEPENDENCIAS = (
    "      # TODO: o Sentry não achou requirements.txt, pyproject.toml, package.json, pom.xml nem build.gradle na raiz.\n"
    "      # Escreva aqui o passo que instala as dependências do projeto (por exemplo, npm ci ou pip install -r requirements.txt).\n"
    "      # Sem este passo, a suíte falha na CI por falta de dependências.\n")


def _passos_de_dependencias(root: Path) -> str:
    """Os passos que instalam o que o projeto declara; sem nenhum arquivo conhecido, só o aviso para preencher."""
    def tem(*nomes: str) -> bool:
        return any((root / nome).is_file() for nome in nomes)

    passos = []
    if tem("package.json"):
        passos.append('      - uses: actions/setup-node@v4\n        with:\n          node-version: "20"\n')
        passos.append("      - run: npm ci\n" if tem("package-lock.json") else "      - run: npm install\n")
    if tem("pom.xml", "build.gradle", "build.gradle.kts"):
        passos.append('      - uses: actions/setup-java@v4\n        with:\n          distribution: temurin\n'
                      '          java-version: "17"\n')
    if tem("requirements.txt"):
        passos.append("      - run: pip install -r requirements.txt\n")
    if tem("pyproject.toml"):
        passos.append("      - run: pip install -e .\n")
    if not passos:
        return AVISO_SEM_DEPENDENCIAS
    return "".join(passos)


def modelo_de_ci(root: Path) -> str:
    """O workflow do GitHub, escrito conforme os arquivos do projeto."""
    return (
        "# Gate remoto do Sentry. O hook de commit é local e não vai no clone; este fluxo cobre o resto.\n"
        + _O_QUE_A_CI_DA +
        "name: Sentry\n"
        "on:\n  pull_request:\n  push:\n    branches: [main]\n"
        "jobs:\n  sentry:\n    runs-on: ubuntu-latest\n    steps:\n"
        "      - uses: actions/checkout@v4\n        with:\n          fetch-depth: 0\n"
        '      - uses: actions/setup-python@v5\n        with:\n          python-version: "3.12"\n'
        "      - run: pip install sentry-test\n"
        + _passos_de_dependencias(root)
        + "      - name: Sentry review\n        shell: bash\n"
        "        env:\n          # Valores do GitHub. Em outro serviço, troque pelas variáveis dele.\n"
        "          BASE_PR: ${{ github.base_ref }}\n          TASK: ${{ github.head_ref || github.ref_name }}\n"
        "        run: |\n"
        + _BASE_SH + _SPEC_SH
        + "          sentry review $spec $base --task=$TASK && status=0 || status=$?\n"
        '          if [ "$status" -gt 1 ]; then\n'
        '            echo "sentry review reprovou ou ficou inconclusivo (código $status)"\n'
        "            exit 1\n          fi\n")


SERVICOS_DE_CI = ("github", "azure")
ARQUIVO_DO_CI = {"github": ".github/workflows/sentry.yml", "azure": "azure-pipelines.yml"}


def _menos_dois(texto: str) -> str:
    """Tira dois espaços do começo de cada linha: o mesmo script, um nível de recuo acima."""
    return "".join(linha[2:] for linha in texto.splitlines(keepends=True))


_AZURE_AVISO = (
    "  # TODO: o Sentry não achou requirements.txt, pyproject.toml, package.json, pom.xml nem build.gradle na raiz.\n"
    "  # Escreva aqui o passo que instala as dependências do projeto (por exemplo, npm ci ou pip install -r requirements.txt).\n"
    "  # Sem este passo, a suíte falha na CI por falta de dependências.\n")


def _passos_azure(root: Path) -> str:
    """Os passos de instalação do Azure Pipelines, pelos mesmos arquivos que o modelo do GitHub lê."""
    def tem(*nomes: str) -> bool:
        return any((root / nome).is_file() for nome in nomes)

    passos = []
    if tem("package.json"):
        passos.append('  - task: NodeTool@0\n    inputs:\n      versionSpec: "20.x"\n')
        passos.append("  - script: npm ci\n" if tem("package-lock.json") else "  - script: npm install\n")
    if tem("pom.xml", "build.gradle", "build.gradle.kts"):
        passos.append('  - task: JavaToolInstaller@0\n    inputs:\n      versionSpec: "17"\n'
                      "      jdkArchitectureOption: x64\n      jdkSourceOption: PreInstalled\n")
    if tem("requirements.txt"):
        passos.append("  - script: pip install -r requirements.txt\n")
    if tem("pyproject.toml"):
        passos.append("  - script: pip install -e .\n")
    return "".join(passos) if passos else _AZURE_AVISO


def tem_dependencias(root: Path) -> bool:
    """Se o projeto tem algum arquivo de dependências que o modelo de CI sabe instalar."""
    return any((root / nome).is_file() for nome in
               ("requirements.txt", "pyproject.toml", "package.json", "pom.xml", "build.gradle", "build.gradle.kts"))


def modelo_de_ci_azure(root: Path) -> str:
    """O pipeline do Azure, escrito conforme os arquivos do projeto."""
    return (
        "# Gate remoto do Sentry para o Azure Pipelines. O hook de commit é local e não vai no clone; este pipeline cobre o resto.\n"
        + _O_QUE_A_CI_DA +
        "# No Azure Repos, o pull request só dispara este pipeline se houver uma validação de build na branch\n"
        "# (Repos > Branches > Branch policies > Build validation).\n"
        "trigger:\n  branches:\n    include: [main]\n"
        'pr:\n  branches:\n    include: ["*"]\n'
        "pool:\n  vmImage: ubuntu-latest\n"
        "steps:\n"
        "  - checkout: self\n    fetchDepth: 0\n"
        '  - task: UsePythonVersion@0\n    inputs:\n      versionSpec: "3.12"\n'
        "  - script: pip install sentry-test\n    displayName: Instalar o Sentry\n"
        + _passos_azure(root)
        + "  - script: |\n"
        "        # Valores do Azure Pipelines (System.PullRequest.TargetBranch e SourceBranch).\n"
        "        # Só existem no pull request; confira o nome das variáveis no seu serviço.\n"
        '        BASE_PR="${SYSTEM_PULLREQUEST_TARGETBRANCH#refs/heads/}"\n'
        '        TASK="${SYSTEM_PULLREQUEST_SOURCEBRANCH:-$BUILD_SOURCEBRANCH}"\n'
        + _menos_dois(_BASE_SH) + _menos_dois(_SPEC_SH)
        + "        sentry review $spec $base --task=$TASK && status=0 || status=$?\n"
        '        if [ "$status" -gt 1 ]; then\n'
        '          echo "sentry review reprovou ou ficou inconclusivo (código $status)"\n'
        "          exit 1\n        fi\n"
        "    displayName: Sentry review\n")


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


def instalar(root: Path, *, force: bool = False, ci: bool | str | None = False) -> ResultadoHook:
    servico = "github" if ci is True else ci
    if ci and servico not in SERVICOS_DE_CI:
        return ResultadoHook(3, f"serviço de CI desconhecido: {servico}. Use um destes: {', '.join(SERVICOS_DE_CI)}.")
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
        fluxo = root / ARQUIVO_DO_CI[servico]
        if fluxo.exists():
            mensagem += f" {fluxo.relative_to(root).as_posix()} já existe e não foi alterado."
        else:
            fluxo.parent.mkdir(parents=True, exist_ok=True)
            fluxo.write_text(modelo_de_ci_azure(root) if servico == "azure" else modelo_de_ci(root), encoding="utf-8", newline="\n")
            mensagem += f" Modelo de CI criado em {fluxo.relative_to(root).as_posix()}."
            if not tem_dependencias(root):
                mensagem += (" Atenção: o Sentry não achou requirements.txt, pyproject.toml, package.json, pom.xml nem build.gradle na raiz. "
                             f"Abra {fluxo.relative_to(root).as_posix()} e escreva o passo que instala as dependências do projeto.")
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
