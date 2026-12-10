"""`sentry hook install|remove`: o gate local de commit sem montar o arquivo à mão."""
import subprocess
from pathlib import Path

import pytest

from sentrytest.cli import main


def _repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path


def _hook(repo: Path) -> Path:
    return repo / ".git" / "hooks" / "pre-commit"


# cenario: hook install cria o pre-commit que chama o review e bloqueia reprovado e inconclusivo
def test_hook_install_cria_o_pre_commit_que_chama_o_review(tmp_path, monkeypatch, capsys):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    assert main(["hook", "install"]) == 0
    texto = _hook(repo).read_text(encoding="utf-8")
    assert texto.startswith("#!/bin/sh")
    assert 'spec="--spec all"' in texto and "sentry review $spec" in texto
    assert '-gt 1' in texto and "exit 1" in texto
    assert "instalado" in capsys.readouterr().out


# cenario: instalar de novo não duplica nada
def test_instalar_de_novo_nao_duplica_nada(tmp_path, monkeypatch, capsys):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    main(["hook", "install"])
    primeiro = _hook(repo).read_text(encoding="utf-8")
    capsys.readouterr()
    assert main(["hook", "install"]) == 0
    assert _hook(repo).read_text(encoding="utf-8") == primeiro
    assert primeiro.count("sentry review $spec") == 1
    assert "já estava instalado" in capsys.readouterr().out


# cenario: hook de outra pessoa não é sobrescrito
def test_hook_de_outra_pessoa_nao_e_sobrescrito(tmp_path, monkeypatch, capsys):
    repo = _repo(tmp_path)
    _hook(repo).write_text("#!/bin/sh\necho meu hook\n", encoding="utf-8")
    monkeypatch.chdir(repo)
    assert main(["hook", "install"]) == 3
    assert _hook(repo).read_text(encoding="utf-8") == "#!/bin/sh\necho meu hook\n"
    saida = capsys.readouterr()
    assert "--force" in saida.out + saida.err


# cenario: com force o hook de outra pessoa é guardado antes de ser trocado
def test_com_force_o_hook_de_outra_pessoa_e_guardado(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    _hook(repo).write_text("#!/bin/sh\necho meu hook\n", encoding="utf-8")
    monkeypatch.chdir(repo)
    assert main(["hook", "install", "--force"]) == 0
    guardado = repo / ".git" / "hooks" / "pre-commit.antes-do-sentry"
    assert guardado.read_text(encoding="utf-8") == "#!/bin/sh\necho meu hook\n"
    assert "sentry review $spec" in _hook(repo).read_text(encoding="utf-8")


# cenario: fora de um repositório Git o comando explica
def test_fora_de_um_repositorio_git_o_comando_explica(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    assert main(["hook", "install"]) == 3
    saida = capsys.readouterr()
    assert "repositório Git" in saida.out + saida.err
    assert not (tmp_path / ".git").exists()


# cenario: hook remove apaga só o hook do Sentry
def test_hook_remove_apaga_so_o_hook_do_sentry(tmp_path, monkeypatch, capsys):
    meu = _repo(tmp_path / "meu")
    alheio = _repo(tmp_path / "alheio")
    monkeypatch.chdir(meu)
    main(["hook", "install"])
    assert main(["hook", "remove"]) == 0
    assert not _hook(meu).exists()
    _hook(alheio).write_text("#!/bin/sh\necho outro\n", encoding="utf-8")
    monkeypatch.chdir(alheio)
    capsys.readouterr()
    assert main(["hook", "remove"]) == 0
    assert _hook(alheio).read_text(encoding="utf-8") == "#!/bin/sh\necho outro\n"
    assert "não é do Sentry" in capsys.readouterr().out


# cenario: o hook respeita a pasta de hooks configurada no Git
def test_o_hook_respeita_a_pasta_de_hooks_configurada_no_git(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    subprocess.run(["git", "-C", str(repo), "config", "core.hooksPath", ".githooks"], check=True)
    monkeypatch.chdir(repo)
    assert main(["hook", "install"]) == 0
    assert (repo / ".githooks" / "pre-commit").exists()
    assert not _hook(repo).exists()


# cenario: hook install com ci cria o modelo de workflow sem sobrescrever
def test_hook_install_com_ci_cria_o_workflow_sem_sobrescrever(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    assert main(["hook", "install", "--ci"]) == 0
    fluxo = repo / ".github" / "workflows" / "sentry.yml"
    texto = fluxo.read_text(encoding="utf-8")
    assert "sentry review $spec $base" in texto and "-gt 1" in texto
    fluxo.write_text("# do usuario\n", encoding="utf-8")
    assert main(["hook", "install", "--ci"]) == 0
    assert fluxo.read_text(encoding="utf-8") == "# do usuario\n"


@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_o_script_do_hook_e_um_shell_valido(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    main(["hook", "install"])
    assert subprocess.run(["sh", "-n", str(_hook(repo))]).returncode == 0


# cenario: sem o git instalado o comando explica em vez de quebrar
def test_sem_o_git_instalado_o_comando_explica(tmp_path, monkeypatch, capsys):
    from sentrytest import hook

    def sem_git(*args, **kwargs):
        raise FileNotFoundError("git")

    monkeypatch.setattr(hook.subprocess, "run", sem_git)
    monkeypatch.chdir(tmp_path)
    assert main(["hook", "install"]) == 3
    assert "repositório Git" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


# cenario: pre-commit ilegível conta como hook de outra pessoa
def test_pre_commit_ilegivel_conta_como_hook_de_outra_pessoa(tmp_path, monkeypatch):
    from sentrytest import hook

    repo = _repo(tmp_path)
    _hook(repo).write_text("#!/bin/sh\necho meu hook\n", encoding="utf-8")
    original = Path.read_text

    def le(self, *args, **kwargs):
        if self.name == "pre-commit":
            raise PermissionError("sem acesso")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", le)
    monkeypatch.chdir(repo)
    assert hook._e_do_sentry(_hook(repo)) is False
    assert main(["hook", "install"]) == 3
    monkeypatch.undo()
    assert _hook(repo).read_text(encoding="utf-8") == "#!/bin/sh\necho meu hook\n"


def _bloco_do_review(texto: str) -> str:
    """O trecho `run: |` do passo do review, sem o recuo do YAML, como o GitHub o entregaria ao bash."""
    corpo = texto.split("- name: Sentry review")[1].split("run: |\n")[1].split("\n      - name:")[0]
    return "\n".join(linha[10:] for linha in corpo.splitlines()) + "\n"


def _modelo(tmp_path: Path, *arquivos: str) -> str:
    from sentrytest.hook import modelo_de_ci
    for nome in arquivos:
        (tmp_path / nome).write_text("x", encoding="utf-8")
    return modelo_de_ci(tmp_path)


# cenario: o modelo compara o pull request com a branch de destino
def test_o_modelo_compara_o_pull_request_com_a_branch_de_destino(tmp_path):
    texto = _modelo(tmp_path)
    assert "BASE_PR: ${{ github.base_ref }}" in texto
    assert 'base="--base origin/$BASE_PR"' in texto
    assert 'base="--base HEAD~1"' in texto
    assert "fetch-depth: 0" in texto


# cenario: o modelo instala as dependências que o projeto tem
@pytest.mark.parametrize("arquivos, esperado", [
    (("requirements.txt",), ["pip install -r requirements.txt"]),
    (("pyproject.toml",), ["pip install -e ."]),
    (("package.json", "package-lock.json"), ["actions/setup-node@v4", "run: npm ci"]),
    (("package.json",), ["actions/setup-node@v4", "run: npm install"]),
    (("pom.xml",), ["actions/setup-java@v4"]),
    (("build.gradle.kts",), ["actions/setup-java@v4"]),
    (("requirements.txt", "package.json", "package-lock.json"), ["pip install -r requirements.txt", "npm ci"]),
])
def test_o_modelo_instala_as_dependencias_que_o_projeto_tem(tmp_path, arquivos, esperado):
    texto = _modelo(tmp_path, *arquivos)
    for trecho in esperado:
        assert trecho in texto
    assert "TODO" not in texto


def test_o_modelo_e_um_yaml_valido_em_todas_as_combinacoes(tmp_path):
    yaml = pytest.importorskip("yaml")
    texto = _modelo(tmp_path, "requirements.txt", "package.json", "pom.xml")
    passos = yaml.safe_load(texto)["jobs"]["sentry"]["steps"]
    assert "Sentry review" in [passo.get("name") for passo in passos]


# cenario: projeto sem arquivo de dependências mantém o aviso
def test_projeto_sem_arquivo_de_dependencias_mantem_o_aviso(tmp_path):
    texto = _modelo(tmp_path)
    assert "TODO: o Sentry não achou" in texto and "a suíte falha na CI" in texto
    assert "uses: actions/setup-node" not in texto and "uses: actions/setup-java" not in texto and "- run: pip install -r" not in texto


def _sentry_falso(tmp_path: Path) -> dict:
    """Um `sentry` que só registra os argumentos, para ver o que o script chama sem rodar a análise."""
    pasta = tmp_path / "bin"
    pasta.mkdir(exist_ok=True)
    falso = pasta / "sentry"
    falso.write_text('#!/bin/sh\necho "$@" > "$SENTRY_ARGS"\nexit 0\n', encoding="utf-8", newline="\n")
    falso.chmod(0o755)
    import os
    return {**os.environ, "PATH": f"{pasta}{os.pathsep}{os.environ['PATH']}", "SENTRY_ARGS": str(tmp_path / "args.txt")}


def _rodar(script: Path, repo: Path, tmp_path: Path, **extra) -> str:
    env = {**_sentry_falso(tmp_path), **extra}
    assert subprocess.run(["sh", str(script)], cwd=repo, env=env).returncode == 0
    return (tmp_path / "args.txt").read_text(encoding="utf-8").strip()


def _com_spec(repo: Path) -> None:
    pasta = repo / ".sentry" / "specs" / "x"
    pasta.mkdir(parents=True)
    (pasta / "CASES.md").write_text("# x\n", encoding="utf-8")


# cenario: sem CASES.md o modelo e o hook não usam spec
@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_sem_cases_md_o_hook_e_o_modelo_nao_usam_spec(tmp_path, monkeypatch):
    repo = _repo(tmp_path / "repo")
    monkeypatch.chdir(repo)
    main(["hook", "install", "--ci"])
    assert _rodar(_hook(repo), repo, tmp_path) == f"review --task={_branch(repo)}"
    bloco = tmp_path / "ci.sh"
    bloco.write_text(_bloco_do_review((repo / ".github" / "workflows" / "sentry.yml").read_text(encoding="utf-8")),
                     encoding="utf-8", newline="\n")
    saida = _rodar(bloco, repo, tmp_path, BASE_PR="", TASK="redesign-tela")
    assert "--spec" not in saida


# cenario: com CASES.md o modelo e o hook usam spec all
@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_com_cases_md_o_hook_e_o_modelo_usam_spec_all(tmp_path, monkeypatch):
    repo = _repo(tmp_path / "repo")
    _com_spec(repo)
    monkeypatch.chdir(repo)
    main(["hook", "install", "--ci"])
    assert _rodar(_hook(repo), repo, tmp_path) == f"review --spec all --task={_branch(repo)}"
    bloco = tmp_path / "ci.sh"
    bloco.write_text(_bloco_do_review((repo / ".github" / "workflows" / "sentry.yml").read_text(encoding="utf-8")),
                     encoding="utf-8", newline="\n")
    assert _rodar(bloco, repo, tmp_path, BASE_PR="main", TASK="redesign-tela") == (
        "review --spec all --base origin/main --task=redesign-tela")


@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_o_script_do_modelo_escolhe_a_base_do_pull_request_ou_o_commit_anterior(tmp_path, monkeypatch):
    repo = _repo(tmp_path / "repo")
    for args in (("config", "user.email", "t@t"), ("config", "user.name", "t")):
        subprocess.run(["git", *args], cwd=repo, check=True)
    for n in (1, 2):
        (repo / f"a{n}.txt").write_text("x", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
        subprocess.run(["git", "commit", "-qm", f"c{n}"], cwd=repo, check=True)
    monkeypatch.chdir(repo)
    main(["hook", "install", "--ci"])
    bloco = tmp_path / "ci.sh"
    bloco.write_text(_bloco_do_review((repo / ".github" / "workflows" / "sentry.yml").read_text(encoding="utf-8")),
                     encoding="utf-8", newline="\n")
    assert "--base origin/main" in _rodar(bloco, repo, tmp_path, BASE_PR="main")
    assert "--base HEAD~1" in _rodar(bloco, repo, tmp_path, BASE_PR="")


# cenario: o comando avisa na tela quando não acha arquivo de dependências
def test_o_comando_avisa_na_tela_quando_nao_acha_arquivo_de_dependencias(tmp_path, monkeypatch, capsys):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    assert main(["hook", "install", "--ci"]) == 0
    saida = capsys.readouterr().out
    assert "o Sentry não achou requirements.txt" in saida and "sentry.yml" in saida


def test_o_comando_nao_avisa_quando_acha_arquivo_de_dependencias(tmp_path, monkeypatch, capsys):
    repo = _repo(tmp_path)
    (repo / "requirements.txt").write_text("pytest\n", encoding="utf-8")
    monkeypatch.chdir(repo)
    assert main(["hook", "install", "--ci"]) == 0
    assert "não achei" not in capsys.readouterr().out


# cenario: o hook e o modelo avisam na tela quando não há spec
@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
@pytest.mark.parametrize("com_spec", [False, True])
def test_o_hook_e_o_modelo_avisam_na_tela_quando_nao_ha_spec(tmp_path, monkeypatch, com_spec):
    repo = _repo(tmp_path / "repo")
    if com_spec:
        _com_spec(repo)
    monkeypatch.chdir(repo)
    main(["hook", "install", "--ci"])
    bloco = tmp_path / "ci.sh"
    bloco.write_text(_bloco_do_review((repo / ".github" / "workflows" / "sentry.yml").read_text(encoding="utf-8")),
                     encoding="utf-8", newline="\n")
    env = {**_sentry_falso(tmp_path), "BASE_PR": ""}
    for script in (_hook(repo), bloco):
        saida = subprocess.run(["sh", str(script)], cwd=repo, env=env, capture_output=True, text=True,
                               encoding="utf-8").stdout
        assert ("Sem CASES.md: conferindo só testes e cobertura" in saida) is (not com_spec)
        assert "Crie uma spec com sentry new" in saida or com_spec


def _bloco_azure(texto: str) -> str:
    """O script do passo do review no pipeline do Azure, sem o recuo do YAML, como o agente o entregaria ao bash."""
    corpo = texto.split("  - script: |\n")[-1].split("    displayName: Sentry review")[0]
    return "\n".join(linha[8:] for linha in corpo.splitlines()) + "\n"


def _azure(repo: Path) -> Path:
    return repo / "azure-pipelines.yml"


# cenario: --ci azure cria o pipeline sem sobrescrever
def test_ci_azure_cria_o_pipeline_sem_sobrescrever(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    assert main(["hook", "install", "--ci", "azure"]) == 0
    texto = _azure(repo).read_text(encoding="utf-8")
    assert "UsePythonVersion@0" in texto and "pip install sentry-test" in texto and "sentry review $spec $base" in texto
    assert not (repo / ".github").exists()
    _azure(repo).write_text("# do usuario\n", encoding="utf-8")
    assert main(["hook", "install", "--ci", "azure"]) == 0
    assert _azure(repo).read_text(encoding="utf-8") == "# do usuario\n"


# cenario: --ci sem valor continua criando o do GitHub
def test_ci_sem_valor_continua_criando_o_do_github(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    assert main(["hook", "install", "--ci"]) == 0
    assert (repo / ".github" / "workflows" / "sentry.yml").is_file()
    assert not _azure(repo).exists()
    outro = _repo(tmp_path / "outro")
    monkeypatch.chdir(outro)
    assert main(["hook", "install", "--ci", "github"]) == 0
    assert (outro / ".github" / "workflows" / "sentry.yml").is_file()
    assert not _azure(outro).exists()


# cenario: o pipeline do Azure compara o pull request com a branch de destino
def test_o_pipeline_do_azure_compara_o_pull_request_com_a_branch_de_destino(tmp_path):
    from sentrytest.hook import modelo_de_ci_azure
    texto = modelo_de_ci_azure(tmp_path)
    assert "fetchDepth: 0" in texto
    assert 'BASE_PR="${SYSTEM_PULLREQUEST_TARGETBRANCH#refs/heads/}"' in texto
    assert 'base="--base origin/$BASE_PR"' in texto and 'base="--base HEAD~1"' in texto


# cenario: o pipeline do Azure instala as dependências que o projeto tem
@pytest.mark.parametrize("arquivos, esperado", [
    (("requirements.txt",), ["script: pip install -r requirements.txt"]),
    (("pyproject.toml",), ["script: pip install -e ."]),
    (("package.json", "package-lock.json"), ["NodeTool@0", "script: npm ci"]),
    (("package.json",), ["NodeTool@0", "script: npm install"]),
    (("pom.xml",), ["JavaToolInstaller@0"]),
    (("build.gradle",), ["JavaToolInstaller@0"]),
])
def test_o_pipeline_do_azure_instala_as_dependencias_que_o_projeto_tem(tmp_path, arquivos, esperado):
    from sentrytest.hook import modelo_de_ci_azure
    for nome in arquivos:
        (tmp_path / nome).write_text("x", encoding="utf-8")
    texto = modelo_de_ci_azure(tmp_path)
    for trecho in esperado:
        assert trecho in texto
    assert "TODO" not in texto


def test_o_pipeline_do_azure_sem_arquivo_de_dependencias_mantem_o_aviso(tmp_path):
    from sentrytest.hook import modelo_de_ci_azure
    texto = modelo_de_ci_azure(tmp_path)
    assert "TODO: o Sentry não achou" in texto and "task: NodeTool" not in texto and "script: pip install -r" not in texto


def test_o_pipeline_do_azure_e_um_yaml_valido(tmp_path):
    yaml = pytest.importorskip("yaml")
    from sentrytest.hook import modelo_de_ci_azure
    for nome in ("requirements.txt", "package.json", "pom.xml"):
        (tmp_path / nome).write_text("x", encoding="utf-8")
    passos = yaml.safe_load(modelo_de_ci_azure(tmp_path))["steps"]
    review = next(passo for passo in passos if passo.get("displayName") == "Sentry review")
    assert "sentry review" in review["script"]


# cenario: o pipeline do Azure só usa spec quando existe CASES.md
@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
@pytest.mark.parametrize("com_spec", [False, True])
def test_o_pipeline_do_azure_so_usa_spec_quando_existe_cases_md(tmp_path, monkeypatch, com_spec):
    repo = _repo(tmp_path / "repo")
    if com_spec:
        _com_spec(repo)
    monkeypatch.chdir(repo)
    main(["hook", "install", "--ci", "azure"])
    bloco = tmp_path / "azure.sh"
    bloco.write_text(_bloco_azure(_azure(repo).read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    env = {**_sentry_falso(tmp_path), "SYSTEM_PULLREQUEST_TARGETBRANCH": "refs/heads/main",
           "SYSTEM_PULLREQUEST_SOURCEBRANCH": "refs/heads/feature/login"}
    saida = subprocess.run(["sh", str(bloco)], cwd=repo, env=env, capture_output=True, text=True, encoding="utf-8")
    assert saida.returncode == 0
    argumentos = (tmp_path / "args.txt").read_text(encoding="utf-8").strip()
    task = "--task=refs/heads/feature/login"
    assert argumentos == (f"review --spec all --base origin/main {task}" if com_spec else f"review --base origin/main {task}")
    assert ("Sem CASES.md: conferindo só testes e cobertura" in saida.stdout) is (not com_spec)


# cenario: serviço desconhecido é recusado
def test_servico_de_ci_desconhecido_e_recusado(tmp_path, monkeypatch, capsys):
    from sentrytest.hook import instalar
    repo = _repo(tmp_path)
    monkeypatch.chdir(repo)
    resultado = instalar(repo, ci="gitlab")
    assert resultado.codigo == 3 and "github, azure" in resultado.mensagem
    assert not _hook(repo).exists() and not _azure(repo).exists() and not (repo / ".github").exists()
    assert main(["hook", "install", "--ci", "gitlab"]) == 3
    saida = capsys.readouterr()
    assert "github, azure" in saida.out + saida.err


def _branch(repo: Path) -> str:
    return subprocess.run(["git", "symbolic-ref", "--short", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()


def _repo_na_branch(tmp_path: Path, monkeypatch, branch: str = "feature/login") -> Path:
    repo = _repo(tmp_path / "repo")
    subprocess.run(["git", "symbolic-ref", "HEAD", f"refs/heads/{branch}"], cwd=repo, check=True)
    monkeypatch.chdir(repo)
    main(["hook", "install"])
    return repo


def _sentry_que_grava(tmp_path: Path) -> dict:
    """Um `sentry` que grava o relatório da task, como o review grava, e devolve o código pedido em SENTRY_CODIGO."""
    pasta = tmp_path / "bin"
    pasta.mkdir(exist_ok=True)
    falso = pasta / "sentry"
    falso.write_text(
        '#!/bin/sh\n'
        'for a in "$@"; do case "$a" in --task=*) task="${a#--task=}";; esac; done\n'
        'mkdir -p .sentry/reports\n'
        'echo geral > ".sentry/reports/latest-$task.md"\n'
        'echo "$@" > "$SENTRY_ARGS"\n'
        'exit ${SENTRY_CODIGO:-0}\n', encoding="utf-8", newline="\n")
    falso.chmod(0o755)
    import os
    return {**os.environ, "PATH": f"{pasta}{os.pathsep}{os.environ['PATH']}", "SENTRY_ARGS": str(tmp_path / "args.txt")}


def _rodar_o_hook(repo: Path, tmp_path: Path, codigo: int = 0) -> subprocess.CompletedProcess:
    env = {**_sentry_que_grava(tmp_path), "SENTRY_CODIGO": str(codigo)}
    return subprocess.run(["sh", str(_hook(repo))], cwd=repo, env=env, capture_output=True, text=True, encoding="utf-8")


def _no_stage(repo: Path) -> list[str]:
    return subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=repo, capture_output=True, text=True).stdout.split()


# cenario: o hook roda o review com o nome da branch
@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_o_hook_roda_o_review_com_o_nome_da_branch(tmp_path, monkeypatch):
    repo = _repo_na_branch(tmp_path, monkeypatch)
    _com_spec(repo)
    assert _rodar(_hook(repo), repo, tmp_path) == "review --spec all --task=feature-login"


# cenario: o hook adiciona ao commit o relatório que o dev não colocou no stage
@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_o_hook_adiciona_ao_commit_o_relatorio_que_o_dev_nao_colocou_no_stage(tmp_path, monkeypatch):
    repo = _repo_na_branch(tmp_path, monkeypatch)
    assert _rodar_o_hook(repo, tmp_path).returncode == 0
    assert _no_stage(repo) == [".sentry/reports/latest-feature-login.md"]


# cenario: o hook não mexe no relatório que o dev já colocou no stage
@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_o_hook_nao_mexe_no_relatorio_que_o_dev_ja_colocou_no_stage(tmp_path, monkeypatch):
    repo = _repo_na_branch(tmp_path, monkeypatch)
    arquivo = repo / ".sentry" / "reports" / "latest-feature-login.md"
    arquivo.parent.mkdir(parents=True)
    arquivo.write_text("do dev\n", encoding="utf-8", newline="\n")
    subprocess.run(["git", "add", str(arquivo)], cwd=repo, check=True)
    assert _rodar_o_hook(repo, tmp_path).returncode == 0
    assert (tmp_path / "args.txt").read_text(encoding="utf-8").strip() == "review --task=feature-login"
    assert arquivo.read_text(encoding="utf-8") == "do dev\n"
    guardado = subprocess.run(["git", "show", ":.sentry/reports/latest-feature-login.md"], cwd=repo,
                              capture_output=True, text=True).stdout
    assert guardado == "do dev\n"


# cenario: o hook não adiciona nada quando bloqueia ou não há branch
@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_o_hook_nao_adiciona_nada_quando_bloqueia(tmp_path, monkeypatch):
    repo = _repo_na_branch(tmp_path, monkeypatch)
    assert _rodar_o_hook(repo, tmp_path, codigo=2).returncode == 1
    assert (tmp_path / "args.txt").read_text(encoding="utf-8").strip() == "review --task=feature-login"
    assert _no_stage(repo) == []


@pytest.mark.skipif(__import__("shutil").which("sh") is None, reason="sem sh")
def test_o_hook_nao_adiciona_nada_sem_branch(tmp_path, monkeypatch):
    repo = _repo_na_branch(tmp_path, monkeypatch)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "--no-verify", "--allow-empty", "-qm", "x"],
                   cwd=repo, check=True)
    subprocess.run(["git", "checkout", "-q", "--detach"], cwd=repo, check=True)
    assert _rodar_o_hook(repo, tmp_path).returncode == 0
    assert _no_stage(repo) == []
    assert (tmp_path / "args.txt").read_text(encoding="utf-8").strip() == "review --task=sem-branch"


# cenario: o modelo de CI do GitHub passa a task e não guarda o relatório
def test_o_modelo_de_ci_do_github_passa_a_task_e_nao_guarda_o_relatorio(tmp_path):
    yaml = pytest.importorskip("yaml")
    texto = _modelo(tmp_path)
    passos = yaml.safe_load(texto)["jobs"]["sentry"]["steps"]
    review = next(p for p in passos if p.get("name") == "Sentry review")
    assert review["env"]["TASK"] == "${{ github.head_ref || github.ref_name }}"
    assert "--task=$TASK" in review["run"]
    assert "upload-artifact" not in texto and "GITHUB_STEP_SUMMARY" not in texto
    assert [p.get("name") for p in passos][-1] == "Sentry review"


# cenario: o pipeline do Azure passa a task e não guarda o relatório
def test_o_pipeline_do_azure_passa_a_task_e_nao_guarda_o_relatorio(tmp_path):
    yaml = pytest.importorskip("yaml")
    from sentrytest.hook import modelo_de_ci_azure
    texto = modelo_de_ci_azure(tmp_path)
    passos = yaml.safe_load(texto)["steps"]
    review = next(p for p in passos if p.get("displayName") == "Sentry review")
    assert 'TASK="${SYSTEM_PULLREQUEST_SOURCEBRANCH:-$BUILD_SOURCEBRANCH}"' in review["script"]
    assert "--task=$TASK" in review["script"]
    assert "publish" not in texto and "uploadsummary" not in texto
    assert passos[-1]["displayName"] == "Sentry review"


def _os_dois_modelos(tmp_path):
    from sentrytest.hook import modelo_de_ci, modelo_de_ci_azure
    (tmp_path / "requirements.txt").write_text("pytest\n", encoding="utf-8")
    return modelo_de_ci(tmp_path), modelo_de_ci_azure(tmp_path)


# cenario: o modelo do GitHub lista o que a CI precisa dar
# cenario: o modelo do Azure lista o que a CI precisa dar
def test_os_modelos_listam_no_topo_o_que_a_ci_precisa_dar(tmp_path):
    for texto in _os_dois_modelos(tmp_path):
        topo = texto.split("name:")[0].split("trigger:")[0]
        assert "monte a pipeline com estes quatro itens" in topo
        assert "o histórico completo do Git" in topo
        assert "(--base)" in topo and "(--task)" in topo
        assert "as dependências do projeto" in topo


# cenario: os valores do serviço vêm marcados
def test_os_valores_do_servico_vem_marcados(tmp_path):
    github, azure = _os_dois_modelos(tmp_path)
    assert "# Valores do GitHub. Em outro serviço, troque pelas variáveis dele." in github
    assert "# Valores do Azure Pipelines" in azure
    assert "confira o nome das variáveis no seu serviço" in azure


# cenario: os modelos continuam comparando com a base e passando a task
def test_os_modelos_com_o_aviso_continuam_validos_e_com_base_e_task(tmp_path):
    import yaml
    github, azure = _os_dois_modelos(tmp_path)
    yaml.safe_load(github)
    yaml.safe_load(azure)
    for texto in (github, azure):
        assert 'base="--base origin/$BASE_PR"' in texto and 'base="--base HEAD~1"' in texto
        assert "--task=$TASK" in texto

