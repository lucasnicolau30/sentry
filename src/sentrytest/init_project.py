"""Inicialização idempotente de um projeto Sentry."""
from __future__ import annotations

import sqlite3
import importlib
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version as _package_version
from pathlib import Path

from .adapters.toml_config import load_config
from .application.brand import ARQUIVO as BRAND_FILE, esqueleto as brand_skeleton
from .skills import (ONDE_DECLARAR_PASTAS, install_agent_guide, install_skills,
                     pastas_de_skills_declaradas, validar_pastas_de_skills)

def default_config(project_name: str) -> str:
    """Configuracao inicial ja com o nome real do projeto. Um placeholder fixo
    faria todo relatorio de quem nao editasse o arquivo sair com o mesmo nome."""
    return (f'[project]\nname = "{project_name}"\n\n'
            '[specs]\npath = ".sentry/specs"\n\n'
            '[test]\ncommand = "pytest"\n\n'
            '[analysis]\nrun_tests_by_default = false\ntimeout_seconds = 300\n')

# As unicas linhas que o `init` escreve no .gitignore do projeto. Nomeadas aqui
# porque quem monta o diff precisa delas: uma alteracao composta so por estas
# linhas e' do Sentry, e nao mudanca do usuario a revisar.
# reports/* fica fora exceto o relatorio da task (latest-<task>.md), que sobe no push
# para o time rastrear o resultado de cada task. Git nao reinclui
# arquivo dentro de diretorio excluido, por isso o padrao e ".../*" (conteudo)
# em vez de ".../" (o diretorio inteiro) antes da negacao.
#
# `.sentry/specs/` saiu daqui: spec e' intencao declarada, nao evidencia gerada --
# a mesma frase que o README ja usava enquanto o init a ignorava. Nao versionada,
# ela so existia na maquina de quem a escreveu: um checkout limpo nao encontrava
# matriz de casos, e a analise saia inconclusiva por falta de spec em vez de medir.
# `.sentry/storage/` nao aparece aqui de proposito -- midia arquivada e' a
# evidencia versionada do modulo, e' o motivo de ela existir.
# `brag-output/` e' a pasta de trabalho do brag (composicao, planos, legendas e
# videos soltos): sem esta linha ela aparecia como "nao rastreada" no projeto do
# dev. O Sentry leva o conteudo dela para `.sentry/video/` depois de cada `promo` e
# `training`; quem precisar versionar os videos escreve `!.sentry/video/` no
# .gitignore e o init respeita.
# Os roteiros do `training` e as secoes do manual sao escritos a mao e servem a quem os escreveu:
# ficam so na maquina. Quem quiser versiona-los escreve `!.sentry/training/` ou
# `!.sentry/manual/secoes/` e o init respeita, como com os videos.
# Cada bloco vai para o .gitignore com o comentario que o explica, separado dos demais por uma
# linha em branco; um bloco que ja esta la, todo ou em parte, so recebe as linhas que faltam.
# `latest-*.md` volta ao Git para o relatorio da task; o `latest.md` de run/status/watch/archive nao casa
# (falta o hifen), e' local e continua ignorado. A ordem importa: a ultima regra que casa vence.
GITIGNORE_BLOCKS = (
    ('# Estado local do Sentry: banco, execucoes, relatorio local e planos de teste '
     '(o relatorio de cada task, .sentry/reports/latest-<task>.md, sobe no push)',
     ('.sentry/sentry.db', '.sentry/reports/*',
      '!.sentry/reports/latest-*.md',
      '.sentry/runs/', '.sentry/test-plans/')),
    ('# Videos do promo e do training, e a pasta de trabalho do brag',
     ('.sentry/video/', 'brag-output/')),
    ('# Roteiros do training e secoes do manual: escritos a mao, nao precisam ir ao Git '
     '(para versionar, escreva !.sentry/training/ ou !.sentry/manual/secoes/)',
     ('.sentry/training/', '.sentry/manual/secoes/')),
    ('# Identidade do projeto, brand.md e a pasta brand: fica so na maquina (para versionar, escreva !.sentry/brand.md ou !.sentry/brand/)',
     ('.sentry/brand.md', '.sentry/brand/')),
    ('# Fotos de tela do manual --photo: podem mostrar dados do app (para versionar, escreva !.sentry/manual/fotos/)',
     ('.sentry/manual/fotos/',)),
)
GITIGNORE_ENTRIES = tuple(entry for _, entries in GITIGNORE_BLOCKS for entry in entries)
GITIGNORE_COMMENTS = frozenset(comment for comment, _ in GITIGNORE_BLOCKS)
# Removidas do .gitignore na proxima inicializacao. A comparacao e' por linha
# inteira: `.sentry/specs/rascunhos/`, escrita pelo usuario, nao casa com
# `.sentry/specs/` e permanece onde esta. `.sentry/media/` era o pool intermediario
# de evidencia e2e, que deixou de existir: o `archive` le a pasta de saida do
# Playwright direto.
OBSOLETE_GITIGNORE_ENTRIES = frozenset({'.sentry/reports/', '.sentry/specs/', '.sentry/media/'})

# Cada versao lista os comandos DDL que faltam para chegar nela, a partir da
# anterior. Todos IF NOT EXISTS: aplicar de novo num banco ja migrado nao falha,
# e um banco criado do zero passa por todas as versoes em sequencia.
CURRENT_SCHEMA_VERSION = 1
MIGRATIONS: dict[int, tuple[str, ...]] = {
    1: ("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, payload TEXT NOT NULL)",),
}

def migrate(connection: sqlite3.Connection) -> None:
    """Le a versao gravada no banco e aplica, em ordem, as migracoes que faltam
    ate CURRENT_SCHEMA_VERSION. Sem isto, um banco criado por uma versao antiga
    do Sentry ficaria com tabelas faltando quando o schema mudasse."""
    connection.execute('CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)')
    row = connection.execute('SELECT version FROM schema_version').fetchone()
    version = row[0] if row else 0
    for target in range(version + 1, CURRENT_SCHEMA_VERSION + 1):
        for statement in MIGRATIONS[target]:
            connection.execute(statement)
        if row is None:
            connection.execute('INSERT INTO schema_version(version) VALUES (?)', (target,))
            row = (target,)
        else:
            connection.execute('UPDATE schema_version SET version = ?', (target,))

def _pastas_de_skills(root: Path, pedidas: list[str] | None) -> tuple[list[str] | None, bool]:
    """As pastas da skill e se a escolha pedida pela flag ainda precisa ir para o `sentry.toml`.

    Resolvido antes de gravar qualquer coisa: pasta insegura ou conflito recusam o `init` inteiro."""
    config=load_config(root)
    declaradas=validar_pastas_de_skills(pastas_de_skills_declaradas(config))
    pedidas=validar_pastas_de_skills(pedidas)
    if pedidas is None:
        return declaradas, False
    if declaradas is not None:
        if pedidas != declaradas:
            raise ValueError(f"o sentry.toml já declara {ONDE_DECLARAR_PASTAS} = {declaradas}; "
                             "edite essa linha em vez de usar --skills-dir")
        return declaradas, False
    if 'init' in config:
        raise ValueError(f"o sentry.toml já tem uma seção [init]; acrescente skills_dirs = {pedidas} "
                         "nela em vez de usar --skills-dir")
    return pedidas, True

def _declarar_pastas_de_skills(config: Path, pastas: list[str]) -> None:
    texto=config.read_text(encoding='utf-8')
    lista=', '.join('"'+pasta+'"' for pasta in pastas)
    config.write_text(texto+('' if texto.endswith('\n') or not texto else '\n')+f'\n[init]\nskills_dirs = [{lista}]\n', encoding='utf-8')

def prepare_state(root: Path) -> list[str]:
    """Só o que a análise precisa para guardar o próprio resultado: as pastas em `.sentry/` e o banco.
    Não toca em nenhum arquivo do projeto; configurar o projeto é do `initialize_project`."""
    created=[]
    sentry=root/'.sentry'
    for name in ('reports','runs','test-plans','specs'):
        path=sentry/name
        if not path.exists(): path.mkdir(parents=True); created.append(str(path.relative_to(root)))
    sentry.mkdir(exist_ok=True)
    db=sentry/'sentry.db'
    db_existed = db.exists()
    with sqlite3.connect(db) as connection:
        migrate(connection)
    if not db_existed: created.append(str(db.relative_to(root)))
    return created

# Num projeto que nunca rodou o `init`, o estado local se protege sozinho, de dentro de `.sentry/`: a
# analise nao mexe no .gitignore da raiz. O arquivo ignora a si mesmo, para nao aparecer no diff.
LOCAL_STATE_GITIGNORE = ('.gitignore', 'sentry.db', 'runs/', 'test-plans/', 'reports/*', '!reports/latest-*.md')

def protect_local_state(root: Path) -> None:
    raiz=root/'.gitignore'
    linhas=raiz.read_text(encoding='utf-8').splitlines() if raiz.exists() else []
    local=root/'.sentry'/'.gitignore'
    if '.sentry/sentry.db' in linhas or '!.sentry/sentry.db' in linhas or local.exists():
        return
    local.write_text('\n'.join(LOCAL_STATE_GITIGNORE)+'\n',encoding='utf-8')

def initialize_project(root: Path, skills_dirs: list[str] | None = None, preserved: list | None = None) -> list[str]:
    """Configura o projeto. `preserved` recebe os arquivos de agente que ficaram como estavam por terem edição."""
    pastas, declarar = _pastas_de_skills(root, skills_dirs)
    created=prepare_state(root)
    sentry=root/'.sentry'
    # A identidade do projeto e' escrita a mao: o init so' cria o esqueleto e nunca toca num
    # brand.md que ja existe. Ele vai para o .gitignore (GITIGNORE_BLOCKS).
    brand=root/BRAND_FILE
    if not brand.exists(): brand.write_text(brand_skeleton(), encoding='utf-8'); created.append(str(brand.relative_to(root)))
    config=root/'sentry.toml'
    if not config.exists(): config.write_text(default_config(root.resolve().name), encoding='utf-8'); created.append('sentry.toml')
    if declarar:
        _declarar_pastas_de_skills(config, pastas)
        if 'sentry.toml' not in created: created.append('sentry.toml')
    gitignore=root/'.gitignore'
    existing=gitignore.read_text(encoding='utf-8').splitlines() if gitignore.exists() else []
    filtered=[line for line in existing if line not in OBSOLETE_GITIGNORE_ENTRIES]
    # Quem versiona a pasta de proposito (ex.: os videos de apresentacao do proprio Sentry)
    # escreve a negacao (`!.sentry/video/`): o init respeita a escolha em vez de
    # ignorar de novo uma pasta que o dev quer no Git.
    lines=list(filtered)
    for comment, entries in GITIGNORE_BLOCKS:
        missing=[entry for entry in entries if entry not in filtered and f'!{entry}' not in filtered]
        if not missing: continue
        if lines and lines[-1].strip(): lines.append('')
        if len(missing)==len(entries) and comment not in lines: lines.append(comment)
        lines.extend(missing)
    if lines!=existing:
        gitignore.write_text('\n'.join(lines)+'\n',encoding='utf-8'); created.append('.gitignore')
    created += install_skills(root, pastas, preserved)
    created += install_agent_guide(root, preserved)
    return created

def _module_available(module: str) -> bool:
    """O modulo carrega neste Python? Importar aqui mesmo responde o mesmo que abrir `python -m <modulo>
    --version`, sem gastar segundos num processo novo a cada `init`."""
    try:
        importlib.import_module(module)
    except Exception:  # instalacao quebrada conta como ausente, o que quer que ela levante
        return False
    return True

def _installed_version(module: str) -> str | None:
    """A versao instalada, ou None se o pacote nao resolve por
    importlib.metadata -- so' e' chamada depois que `_module_available` ja
    confirmou que o modulo carrega, entao None aqui seria uma divergencia
    real (nome do pacote diferente do modulo), nao o caminho comum."""
    try:
        return _package_version(module)
    except PackageNotFoundError:
        return None

def check_dependencies(root: Path) -> dict[str, dict]:
    return {name: {'installed': (ok := _module_available(name)), 'version': _installed_version(name) if ok else None}
            for name in ('pytest', 'coverage')}

def install_dependencies(names: list[str]) -> list[tuple[str,bool,str]]:
    """Instala no ambiente Python atual. Só é chamada com pedido explícito do usuário,
    porque alterar o ambiente de quem roda a ferramenta nunca pode ser efeito colateral."""
    results = []
    for name in names:
        outcome = subprocess.run([sys.executable, '-m', 'pip', 'install', name],
                                 capture_output=True, text=True, encoding='utf-8', errors='replace')
        error = '' if outcome.returncode == 0 else (outcome.stderr or outcome.stdout).strip().splitlines()[-1:]
        results.append((name, outcome.returncode == 0, error[0] if error else ''))
    return results
