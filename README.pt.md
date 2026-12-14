# Sentry

Leia em: Português | [English](README.md)

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)
[![PyPI](https://img.shields.io/pypi/v/sentry-test.svg?style=flat&label=PyPI&color=3775A9&logo=pypi&logoColor=white)](https://pypi.org/project/sentry-test/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat)](LICENSE)

Seu agente de IA diz que testou. O Sentry confere se é verdade: roda os testes, mede o que a mudança cobriu e dá um veredito que você pode auditar.

**Site e documentação:** [sentry-test.dev](https://sentry-test.dev/)

> Não confundir com o [Sentry da getsentry](https://sentry.io) (monitoramento de erros). Este projeto é distribuído como `sentry-test`.

## O que você ganha

- **Sabe se a mudança foi testada de verdade.** O agente declara os casos de teste esperados. Cada caso precisa de um teste real que rodou. Caso sem teste, teste pulado e teste que falha reprovam a mudança.
- **Teste que prova a mudança.** O teste de um caso novo tem de falhar sem o código novo. Se já passava antes, ele não prova nada, e o Sentry reprova. A conferência existe para pytest (com `pytest-django`), `manage.py test` do Django, Vitest, Jest, Playwright e JUnit 4 e 5 (Maven e Gradle). Veja [A prova de falha prévia](#a-prova-de-falha-prévia).
- **Cobertura do que mudou.** O Sentry mede as linhas que o diff alterou, não a média do projeto. Um `raise` que nenhum teste executou aparece como lacuna.
- **O que quebrou e o que já falhava.** O relatório separa as falhas antigas das que a mudança causou.
- **Commit que não sai sem prova.** O `sentry hook install` bloqueia o commit quando a análise reprova ou fica inconclusiva.
- **Um veredito que se repete.** Nenhum modelo de IA decide. O mesmo código com os mesmos testes dá o mesmo veredito, e o relatório mostra de onde veio cada número.
- **Tudo na sua máquina.** Sem telemetria e sem envio de código.
- **Funciona com a sua suíte.** Qualquer executor que exporte JUnit XML serve: pytest, Jest, Vitest, `go test`, JUnit, `dotnet test`, RSpec, PHPUnit.

Como é o resultado, num projeto de demonstração:

```text
Análise 6a2da41e-45af-41a7-927b-671ee7f6eb24: ✗ Reprovado
  - [crítica] Há testes falhando na execução (já falhava antes desta mudança: 1; quebrados por esta mudança: 4; não verificados: 0).
    falhou: tests/test_antigo.py::test_antigo
    falhou: tests/test_cadastro.py::test_vazio
```

## Como funciona

O agente declara a intenção. O Sentry mede a realidade.

- **O agente de IA** escreve o `CASES.md` (requisito, camada, tipo, prioridade, entrada, resultado esperado) e os testes. Ele nunca escreve o status.
- **O Sentry** decide o status, o teste associado, a evidência e o veredito.

O Sentry nunca chama um modelo para chegar ao veredito. Isso torna o veredito auditável e reproduzível. O Markdown é a fonte da intenção: o Sentry lê e valida o `CASES.md` e o `PROMPT.md`, e nunca os escreve.

Os comandos de vídeo opcionais (`promo` e `training --agent`) são a exceção: entregam o trabalho ao agente, que gasta tokens, e nunca mexem no veredito. Por padrão o `training` desenha as legendas sozinho, com o `ffmpeg`, e não gasta token. O `slides --render` funciona do mesmo jeito.

## Instalação

Use uma venv. Ela isola as dependências do Sentry das do resto da máquina.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install sentry-test
```

Requer Python 3.11 ou mais novo. Confira com `sentry --version`. Se faltar `pytest` ou `coverage`, o `init` avisa. Para instalar junto, use `sentry init --install`.

## Primeiros passos

```bash
cd seu-projeto
sentry init
```

O `init` cria:

- `.sentry/` (specs, execuções, relatórios e banco), o `sentry.toml` e as entradas do `.gitignore`.
- **Skill `sentry-cases`** (`SKILL.md`), gravada nas pastas de `[init] skills_dirs` no `sentry.toml` (`.claude/skills/` por padrão). `--skills-dir` escolhe outra. O agente que lê skills dessa pasta a carrega sozinho.
- **`AGENT-SENTRY.md`** na raiz: o mesmo fluxo em Markdown puro, para qualquer agente.

Para Cursor, Windsurf, Codex ou opencode, aponte o agente para o `AGENT-SENTRY.md` no arquivo de regras que ele já usa, como `.cursor/rules` ou `AGENTS.md`:

```markdown
Para escrever ou revisar casos de teste, siga AGENT-SENTRY.md.
```

O `init` é idempotente: não apaga histórico, não sobrescreve configuração e não duplica nada. A skill e o guia que você editou ficam como estão. Para pegar a versão nova, guarde o que quiser, apague o arquivo e rode o `init` de novo. As análises (`run`, `review`, `status` e `watch`) não rodam o `init`: criam só o banco e as pastas de resultado e avisam se a skill ou o guia estiverem diferentes. Regras novas de uma versão nova chegam quando você roda `sentry init`.

## O fluxo de uma mudança

1. `sentry new "cadastro de cliente"` cria `.sentry/specs/cadastro-de-cliente/` com o `PROMPT.md` (o pedido) e o `CASES.md` em branco.
2. O agente, pela skill `sentry-cases`, pergunta o que estiver ambíguo e preenche o `CASES.md`.
3. `sentry check cadastro-de-cliente` confere a estrutura e as classes de equivalência: os tipos de entrada que a matriz precisa cobrir, como um e-mail sem `@`.
4. O agente liga cada caso a um teste real com o marcador `# cenario: <nome exato do caso>`.
5. `sentry watch` reavalia a cada arquivo salvo. Ele só executa os testes quando o arquivo salvo é um teste.
6. `sentry context --json` entrega as lacunas ao agente, que trabalha sobre elas em vez de reler o código.
7. `sentry review` faz o `check`, o `run` e o relatório num comando só.
8. `sentry hook install` faz o passo 7 rodar a cada commit.
9. `sentry status` mede a aplicação inteira de tempos em tempos. `sentry report` e `sentry history` mostram o resultado e comparam execuções.

Todo passo também funciona sem agente.

## Comandos

Código de saída `0` em sucesso. A tabela de códigos está mais abaixo.

| Comando | O que faz |
| --- | --- |
| `sentry init [--install] [--skills-dir PASTA] [--app-url URL]` | Prepara o repositório: `.sentry/`, `sentry.toml`, `.gitignore`, o guia do agente, a skill e o `.sentry/brand.md`. `--install` instala o que falta. `--skills-dir` (repetível) escolhe a pasta da skill e a registra em `[init] skills_dirs`. `--app-url URL` lê o app no ar (nome, cores, fontes, logo) e preenche só os tokens vazios do `brand.md`. |
| `sentry new NOME [--prompt "..."] [--json]` | Cria a pasta da spec. `--prompt` guarda o pedido; se o pedido mudar, repita o comando com o mesmo nome e o pedido novo: o `PROMPT.md` ganha uma seção `Mudança de pedido`, sem apagar o primeiro. `--json` emite o modelo, o vocabulário aceito e as classes cobradas, para o agente ler. |
| `sentry check [NOME\|all]` | Valida o `CASES.md`: estrutura, vocabulário e cobrança das classes de equivalência. Valida também os roteiros do `training`, o `brand.md` e os textos. |
| `sentry run [--spec NOME\|all] [--run-tests]` | Executa a análise e guarda o resultado. Sem `--run-tests`, nenhuma suíte roda e a cobertura é a da última execução completa, carimbada como tal. Com `--run-tests`, a execução é completa; se a entrada não mudou, volta do cache. `--spec` escolhe quais casos conferir e não muda quais testes rodam: a suíte roda inteira. Sem `--spec`, usa a única spec do projeto; com mais de uma, pede para escolher; sem nenhuma, segue sem spec (veja "Sem spec"). |
| `sentry review --task NOME [--spec NOME\|NOME,NOME\|all] [--base REF] [--no-tests]` | `check`, `run` e relatório num comando só, com testes por padrão. `--task` é obrigatória: dá o nome ao relatório, gravado em `.sentry/reports/latest-NOME.md`, que sobe no push. Sem ela, o review não roda e sugere o nome da branch (a barra vira hífen). `--spec` aceita uma lista (`--spec NOME,NOME`) e não muda o nome do relatório. Para um relatório só com os casos da task, rode `--spec NOME --task NOME` e dê `git add`. Funciona em repositório sem `.sentry/` e sem `sentry.toml`. |
| `sentry watch [--spec NOME] [--interval SEGUNDOS]` | Reavalia ao salvar. Roda os testes só quando o arquivo salvo é um teste. Consulta o disco a cada `0.4s`. |
| `sentry context --json` | Emite em JSON as lacunas da última análise, para o agente: linhas descobertas, caminhos de erro sem teste, testes que falham, cenários sem teste, classes ausentes e marcadores órfãos. |
| `sentry status [--json]` | Mede a aplicação inteira, não só o diff, contra todas as specs. Sempre roda a suíte completa. Aponta os arquivos com cobertura zero. |
| `sentry report` | Mostra o relatório da última execução (o do `review` fica em `.sentry/reports/latest-NOME.md`; o de `run`, `status`, `watch` e `archive` fica em `.sentry/reports/latest.md`) e avisa quando ele é de um commit que não é mais o HEAD. O relatório abre com o veredito e o motivo, e a matriz de casos fica no fim. Para cada teste que falha, diz se já falhava antes da mudança ou se ela o quebrou. Mudança sem nada a medir (só texto, por exemplo) sai aprovada, com o motivo "nada a medir". |
| `sentry history` | Lista as execuções e compara as duas últimas: cobertura, testes e achados novos, resolvidos e persistentes. |
| `sentry clear [--keep-last N] [--yes]` | Poda execuções e relatórios antigos. Sem `--yes`, só mostra o que sairia. Nunca toca em `.sentry/specs/`. |
| `sentry hook install\|remove [--force] [--ci [github\|azure]]` | Instala o hook de commit: um `pre-commit` que roda `sentry review --spec all --task NOME-DA-BRANCH` e bloqueia o commit quando o veredito é reprovado ou inconclusivo (código de saída maior que 1). A ressalva deixa passar. Nunca apaga o hook de outra pessoa: sem `--force` ele para com código 3 e explica; com `--force` guarda o antigo em `pre-commit.antes-do-sentry`. Sem nenhum `CASES.md`, roda sem `--spec`, para não bloquear por falta de spec. Com o review liberado, adiciona o relatório da task ao commit, a menos que você já o tenha colocado no stage; sem branch (HEAD solto), não adiciona nada. O hook fica em `.git/hooks/pre-commit`, que o Git não versiona, e por isso não vai no clone. `--ci` cria também `.github/workflows/sentry.yml` (GitHub Actions) e `--ci azure` cria `azure-pipelines.yml` (Azure Pipelines). É um arquivo comum do projeto: faça commit dele, e ele passa a rodar depois do push, no serviço onde o repositório fica hospedado. No Azure Repos, o pull request só dispara o pipeline se a branch tiver uma validação de build (Branch policies). Hook e CI rodam o mesmo `sentry review` (`check`, `run` e relatório), e a CI passa o nome da branch em `--task`: o modelo compara o pull request com a branch de destino (`--base origin/NOME-DA-BRANCH`) e instala as dependências do projeto (`requirements.txt`, `pyproject.toml`, `package.json`, `pom.xml`, `build.gradle`). Respeita `core.hooksPath`. |
| `sentry archive MODULO --version X.Y.Z [--specs NOME,NOME] [--image] [--video]` | Arquiva a mídia de um módulo em `.sentry/storage/MODULO-VERSAO/`, com um `README.md` que se explica sozinho. **Por specs** (`[modules] MODULO = [...]`): roda a suíte e2e e, se aprovada, arquiva; recusa veredito reprovado. **Por rota** (`[modules.MODULO] rotas = [...]`): fotografa cada rota com o Playwright, em desktop e celular. Para entrar antes de fotografar, use `login = true` e `[archive.login]`, com as credenciais só em `SENTRY_LOGIN_USUARIO` e `SENTRY_LOGIN_SENHA`. Uma rota que falha não derruba as outras: o comando sai com o código de ressalva. A primeira versão é sempre `1.0.0`, e `--specs` é declarada uma vez, nela. `--image` e `--video` valem para o modo por specs: sem nenhuma das duas, guarda prints e vídeo; com uma, só ela. Por rota, o print sai sempre e `--video` acrescenta `navegacao.webm`, a gravação da navegação. Antes do print, o Sentry reduz o movimento, rola até o fim da página e reduz uma seção presa à tela à altura de uma tela; o `README.md` do módulo avisa. `legendas = { "/erro" = "Erro 500" }` no módulo acrescenta a coluna `O que é` a essa tabela. Rodar uma versão que já existe troca a pasta dela, depois de avisar. |
| `sentry promo [--lang pt\|en]` | Gera o vídeo promocional com a skill brag, acionada pelo agente declarado em `[video] agente` no `sentry.toml` (o padrão é o Claude). Exige esse agente e o `ffmpeg`; se faltar um deles, para com erro e código diferente de zero. Grava `.sentry/video/promo-IDIOMA.mp4`, e o projeto do brag em `.sentry/video/` fica ali para você editar. `--lang en` roda de novo em inglês. Roda o agente, então gasta tokens, só quando você pede. Para mudar o vídeo, peça ao agente para alterar o script, sem rodar o comando de novo. |
| `sentry training MODULO [--lang pt\|en] [--agent]` | Grava o vídeo de treinamento de um módulo a partir do roteiro `.sentry/training/MODULO.json` (`base`, `titulo` e `passos`; cada passo tem `titulo`, `fala` e uma `acao`: `ir`, `digitar`, `clicar` ou `apontar`). O Sentry grava a tela com o Playwright e monta o vídeo com o `ffmpeg`, em 1920x1080, com uma legenda por passo, sem agente e sem gastar token. Passo com `"manual": false` fica só no vídeo. Exemplo: a fala "Clique em Entrar, no topo da página." com a ação `"acao": { "clicar": "#entrar" }`. `--agent` monta o vídeo pelo agente de `[video] agente` e gasta tokens, só quando você pede. Ele não certifica nada: só o veredito certifica. Para mudar o vídeo, peça ao agente para alterar o roteiro. Para com erro se o roteiro faltar ou for inválido, se o app em `base` não responder ou se faltar o `ffmpeg`. |
| `sentry manual [MODULO] [--photo] [--lang pt\|en]` | Mantém o manual do usuário: um PDF só, `.sentry/manual/manual-IDIOMA.pdf`, com uma seção por módulo. Não usa agente e não gasta token. `sentry manual MODULO` cria a seção a partir do roteiro do `training`, ou atualiza só os passos dela. Sem módulo, atualiza todas. As seções ficam em `.sentry/manual/secoes/pt/` (e as traduções em `secoes/en/`) e são suas: o Sentry só reescreve o bloco `:::passos`. Uma seção pode citar outra com `[texto](#modulo)`: no PDF vira um link que leva à primeira página dela. Se `modulo` não é uma seção do manual, o `sentry manual` para com erro e não gera o PDF. `--photo` refaz o roteiro no Playwright e põe a foto de cada passo no PDF; o app precisa estar no ar. Nome, cor e logo vêm do `.sentry/brand.md`. A versão na capa é `1.0`, ou a que você declarar em `[manual] versao`. `--lang en` lê as seções de `.sentry/manual/secoes/en/MODULO.md`; a que não tem tradução fica em português. Traduz também os textos fixos. |
| `sentry slides MODULO [--type ensino\|promo] [--render] [--lang pt\|en]` | Monta os slides de um módulo. Sem `--render`, grava só o esqueleto em `.sentry/slides/MODULO.md`, a partir do mesmo roteiro: a capa, um slide por passo e o fechamento. Sem agente e sem gastar token. Com `--render`, o agente monta o HTML com a identidade do `brand.md`, e o Sentry exporta o PDF (uma página por slide, 1920x1080). O `--render` gasta tokens, só quando você pede. `--type promo` monta um deck de cinco partes (capa, problema, solução, prova e chamada) a partir de `.sentry/promo.md`. |
| `sentry prompts eject TIPO` | Copia o template de prompt do `promo`, do `training` ou dos `slides` para `.sentry/prompts/`, onde você o edita. O Sentry usa o arquivo do projeto se ele existir e o do pacote se não. Nunca sobrescreve um arquivo que já existe. |

### Instantâneo e completo

O modo instantâneo não inicia nenhum teste. Ele entrega a estrutura, a rastreabilidade, o diff e a cobertura da última execução completa, sempre carimbada com a origem. Sem execução completa anterior, a cobertura sai indisponível e nenhum número é afirmado. O modo completo executa a suíte e é o do hook de commit.

Uma execução completa volta do cache só se nada que importa mudou: os arquivos do diff, os de teste e as specs. O relatório diz de qual execução veio a evidência.

## O que o Sentry confere

Treze regras, com severidade configurável por projeto.

| Regra | Severidade padrão | Dispara quando |
| --- | --- | --- |
| `test-failing` | crítica | a suíte tem teste falhando |
| `case-spec-invalid` | crítica | o `CASES.md` tem erro estrutural |
| `scenario-without-test` | crítica | um caso declarado não tem teste |
| `scenario-test-not-run` | crítica | o teste de um caso declarado não rodou ou foi pulado |
| `test-passed-before` | crítica | o teste de um caso novo ou alterado já passava antes da mudança. O Sentry roda o teste contra a base; falha de ambiente fica "não verificado". Detalhes em [A prova de falha prévia](#a-prova-de-falha-prévia) |
| `changed-code-uncovered` | alta | a cobertura do código alterado é zero |
| `error-path-without-test` | alta | um `raise` ou `throw` em linha alterada que nenhum teste executou |
| `missing-equivalence-class` | alta | uma classe exigida pelo catálogo não tem caso |
| `coverage-below-threshold` | alta | a cobertura do código alterado está abaixo do limiar declarado |
| `requirement-without-scenario` | média | um requisito não tem cenário |
| `orphan-scenario-marker` | média | um marcador `# cenario:` aponta para um caso que não existe |
| `coverage-missing` | média | não foi possível calcular a cobertura do código alterado |
| `global-coverage-below-threshold` | média | a cobertura global está abaixo do limiar declarado |

### A prova de falha prévia

Um teste novo só prova alguma coisa se falhar sem o código novo. Imagine que você corrigiu um bug e escreveu o teste. Se ele passa mesmo com o bug, não checa nada.

Por isso o Sentry volta o código para a **base** (o código como estava antes da sua mudança), mantém só o teste novo e roda numa pasta temporária. Se o teste falha, vale como prova. Se passa, o Sentry reprova (`test-passed-before`, crítica).

Nem toda falha vale como prova:

- **Falha de regra:** o teste esperava 10 e recebeu 6. Vale.
- **Falha de ambiente:** o teste não carregou, uma biblioteca falta, o app está fora do ar. Não vale, porque o teste nem chegou a checar a regra. Fica "não verificado".

| Linguagem | Executor | O que vale como prova |
| --- | --- | --- |
| Python | pytest, `pytest-django` | falha de asserção, ou o teste importa algo do projeto que a base não tem. Roda com o `.venv` ou o `venv` do projeto; sem ele, com o Python que roda o Sentry, e biblioteca que falta ali conta como ambiente |
| Python (Django) | `manage.py test` | só com `manage.py test` declarado como comando de teste: os testes de classe (`TestCase`) rodam por ele. Vale `FAIL` (asserção) e import de módulo do próprio projeto; qualquer outro `ERROR` fica "não verificado" |
| JavaScript e TypeScript | Vitest, Jest, Playwright | arquivo que não carrega por causa do import do próprio teste (Vitest e Jest); no Playwright, só falha de `expect(...)` (app fora do ar ou navegador ausente não valem). Roda com o `node_modules` do projeto |
| Java | JUnit 4 e 5, com Maven ou Gradle | falha de asserção. Projeto que não compila na base fica "não verificado" |

Com outro executor (um script solto, `node --test`, Go, .NET), o teste fica "não verificado". O Sentry não bloqueia por isso e também não finge que provou.

Dois limites: arquivo de teste novo que ainda não está no índice do `git` (fora Python) não é examinado; e JUnit 5 parametrizado com Gradle só é lido quando é o único método parametrizado da classe sem par.

Sem limiar declarado, o Sentry não inventa um mínimo. Quem define "quanto basta" é o projeto, e o relatório registra o número aplicado. Num relatório lcov, a linha com um ramo que nenhum teste percorreu conta como não executada na cobertura do que mudou.

### Sem spec

Sem nenhum `CASES.md`, o Sentry não tem casos para conferir. Ele avisa "Nenhuma spec declarada: medindo só o que não depende dela" e mede, a partir da suíte do projeto:

- **Testes que falham.** Um teste falhando reprova o veredito.
- **Cobertura do que você mudou.** O Sentry pega as linhas alteradas no git e vê quantas a suíte executou. Só vira achado se for 0% ou se o projeto declarar um mínimo em `[policy.thresholds]`. Sem mínimo, uma mudança com 40% de cobertura aparece no relatório e passa.
- **Caminhos de erro sem teste.** Um `raise` ou `throw` nas linhas alteradas que nenhum teste executou vira achado de severidade alta.
- **Cobertura global**, como número no relatório.

Fica de fora tudo o que depende da lista de casos: caso sem teste, teste que não rodou, prova de falha prévia e classes de equivalência. Para conferir isso, crie uma spec com `sentry new`.

Exemplo: você mudou 10 linhas num projeto sem `CASES.md`. A suíte executou 7 delas, então a cobertura da mudança é 70%: o número aparece no relatório e a mudança passa. Se uma das 10 linhas é um `raise` que nenhum teste executou, aparece um achado de severidade alta. Se um teste falhou, o veredito é reprovado.

### Mudança sem nada a medir

Quando a mudança não tem linha de código para medir (só comentário, só texto ou só configuração), o Sentry não cobra cobertura:

- **Com os testes rodando e passando:** aprovado, com o motivo "nada a medir". Teste falhando reprova, como sempre, e um caso da spec sem teste continua sendo achado.
- **Sem rodar os testes** (`run` sem `--run-tests`, ou `review --no-tests`): inconclusivo, porque sem cobertura lida não há como aprovar.
- **Sem mudança nenhuma** (diff vazio): inconclusivo, com o motivo "não há nenhuma mudança a analisar".

Quem decide o que é linha de código a medir é a cobertura: lida, ela faz um `.py` só com comentário sair como "nada a medir". Sem ela, o Sentry usa a extensão do arquivo: `.py`, `.js`, `.jsx`, `.ts`, `.tsx`, `.java`, `.kt`, `.kts`, `.cs`, `.go`, `.rs` e `.php` contam como código; `.md`, `.json` e as demais, não.

### Códigos de saída

Quatro estados, para separar "código mal testado" de "ambiente quebrado":

| Código | Significado |
| --- | --- |
| `0` | aprovado |
| `1` | aprovado com ressalvas |
| `2` | reprovado |
| `3` | inconclusivo ou erro de infraestrutura |

Erro de infraestrutura nunca produz veredito aprovado. Uma suíte que não conseguiu rodar é diferente de uma suíte que reprovou. O `sentry check` tem códigos próprios: `0` estrutura válida, `1` erros estruturais, `2` não foi possível resolver a spec.

### Dimensões de cobertura

Cada dimensão reporta `coberta`, `parcial`, `não coberta` ou `não aplicável`, com a evidência.

| Dimensão | De onde vem a evidência |
| --- | --- |
| requisitos e regras de negócio | cenários da spec com teste associado |
| APIs, persistência, transações e integrações | casos de tipo `contrato` ou `integração` e camada `integração` |
| exceções, resiliência e recuperação | caminhos de erro alterados que algum teste executou |
| segurança e autorização | campos de tipo `rota` com todas as classes de acesso cobertas |
| interface e fluxo de usuário | casos de camada `frontend` que rodaram na suíte de navegador |

`não aplicável` é diferente de `não coberta`: um projeto sem rotas não é punido na dimensão de segurança. Um caso de interface só conta como e2e se rodou no navegador. Teste de componente conta como "sem navegador".

### Catálogo de classes de equivalência

Uma tabela fixa de situações que precisam de teste, por tipo de campo. O Sentry não gera casos: ele cobra os que o agente deixou de declarar.

Tipos conhecidos: `cpf`, `cnpj`, `email`, `senha`, `data`, `telefone`, `cep`, `inteiro`, `decimal`, `texto`, `rota`, `formulario`, `navegacao`, `responsivo`, `acessibilidade`. Os quatro últimos são para casos de camada `frontend`, verificados por evidência de execução do Playwright, não por cobertura de linha.

Uma classe que não faz sentido para o campo pode ser dispensada com justificativa, em vez de virar um caso artificial:

```markdown
## Classes não aplicáveis

- **exclude/tamanho-maximo-excedido**: é parâmetro de configuração, não campo de formulário
```

A dispensa remove o achado, mas fica registrada no relatório.

## Configuração

O `sentry.toml` fica na raiz, pode ir para o Git e não guarda segredos. Tudo é opcional além do que o `init` já escreve.

```toml
[project]
name = "meu-projeto"

[specs]
path = ".sentry/specs"

[test]                    # qualquer executor que exporte JUnit XML
command = "npx jest"
junit_xml = "reports/junit.xml"   # obrigatório fora do pytest: é a única fonte de contagem

[tests]                   # onde procurar testes
paths = ["tests"]         # padrão: tests, test, spec, __tests__

[coverage]                # relatório gerado pela suíte do próprio projeto
path = "coverage/lcov.info"
format = "lcov"           # opcional: detectado pelo conteúdo quando omitido

[e2e]                     # opcional: segunda suíte para casos de camada frontend
command = "npx playwright test --reporter=junit"
junit_xml = "frontend/reports/junit.xml"
paths = ["frontend/e2e"]

[video]                   # opcional: o agente que roda o brag (padrão: Claude)
agente = ["meu-agente", "--rodar", "{prompt}"]   # `{prompt}` marca onde entra o pedido

[init]                    # opcional: onde a skill sentry-cases é gravada (padrão: .claude/skills)
skills_dirs = [".claude/skills", ".agentes/skills"]   # uma ou mais pastas; [] não grava skill

[analysis]
run_tests_by_default = false
timeout_seconds = 300
exclude = ["frontend/"]   # diretórios fora do escopo da análise

[policy.thresholds]       # sem isto, nenhum mínimo é cobrado
changed_coverage = 85
global_coverage = 90

[policy.severities]       # sobrescreve a severidade de qualquer regra
coverage-missing = "alta"

[catalog.fields]          # tipos de campo do seu domínio
matricula = ["vazio", "formato-invalido", "valida"]

[dimensions]              # eixos que não se aplicam ao projeto
disabled = []
```

O `.sentry/` guarda specs, execuções, relatórios e o banco. O relatório sobe no push: cada task tem o seu, em `.sentry/reports/latest-NOME.md`, e assim o time vê no próprio repositório o que foi testado em cada mudança e o resultado. O nome vem do `--task` do `sentry review`. Rodar a mesma task de novo troca o arquivo dela, e o `git log` guarda as versões antigas; os relatórios das outras tasks ficam onde estão. Ficam só na sua máquina o relatório local (`latest.md`, de `run`, `status`, `watch` e `archive`), os `.json`, o banco e as execuções; o `sentry history` compara as execuções locais. O veredito de um módulo, por versão, se guarda de propósito com `sentry archive`.

O histórico cresce a cada execução. Para podar:

```bash
sentry clear --keep-last 10        # mostra o que sairia
sentry clear --keep-last 10 --yes  # remove
```

As specs nunca são removidas: são intenção declarada, não evidência gerada.

### Stacks suportadas

A derivação, do pedido à matriz de casos, não depende de linguagem: o `CASES.md` é Markdown, e o catálogo raciocina sobre o tipo do dado. A verificação depende do formato que a sua suíte exporta, não da ferramenta.

| Capacidade | Suporte |
| --- | --- |
| Execução da suíte | qualquer comando que exporte **JUnit XML**: pytest, Jest, Vitest, `go test` (gotestsum), Surefire, `dotnet test`, RSpec, PHPUnit |
| Cobertura | **lcov** (nyc, c8, Jest, Vitest, simplecov), **Cobertura XML** (JaCoCo, coverlet) e **coverage.py** (JSON), detectados pelo conteúdo. No lcov, a linha com um ramo (`BRDA`) que nenhum teste percorreu não conta como executada na cobertura alterada, nos caminhos de erro e nas lacunas. Os percentuais global e por arquivo continuam por linha |
| Rastreabilidade caso e teste | `.py`, `.js`, `.jsx`, `.ts`, `.tsx`, `.go`, `.java`, `.kt`, `.cs`, `.rb`, `.php`, `.rs`. O marcador `cenario:` funciona em qualquer comentário |
| Caminhos de erro | por AST em Python; por padrão sintático (`throw`, `catch`, `panic`, `rescue`, `panic!`) nas outras linguagens |
| Análise de impacto | 12 extensões de código-fonte |

A detecção de caminho de erro fora do Python é menos precisa que a AST. O relatório registra essa diferença como limitação.

Em Python, o **pytest** é o único executor instrumentado automaticamente: o Sentry o reconhece em `pytest`, `python -m pytest` e no executável da venv, e coleta a contagem sozinho. Em Django, prefira `command = "python -m pytest"` com `pytest-django` a `manage.py test`. Qualquer outro comando, inclusive `python -m unittest`, roda exatamente como declarado, sem flag injetada. Para medi-lo, declare o `junit_xml` que a sua suíte gera. Sem ele, o veredito sai "não executado".

A camada `frontend` é verificada por uma segunda suíte, declarada em `[e2e]`. O status dos casos dela vem da evidência de execução (o cenário rodou e passou), nunca de um número de cobertura. O relatório registra isso como limitação declarada.

## Vídeos, manual e slides com a identidade do seu app

`promo`, `training`, `manual` e `slides` dividem uma identidade, para que o vídeo, o manual e os slides de um projeto pareçam o próprio app, e não o que o agente imaginou naquele dia. Para mudar o visual de todos, edite o `brand.md` e gere de novo.

O **`.sentry/brand.md`** é essa identidade. Os tokens ficam num bloco `---` no topo, uma `chave: valor` por linha. Abaixo vai a prosa sobre tom e o que evitar, que o Sentry nunca altera. O arquivo vai para o `.gitignore`: a identidade fica na sua máquina, a menos que você escreva `!.sentry/brand.md`.

| Token | O que é |
| --- | --- |
| `nome`, `logo`, `idioma` | o nome do produto, o logo (URL ou caminho do projeto, PNG ou JPEG) e o idioma padrão (`pt` ou `en`) |
| `cor_fundo`, `cor_texto`, `cor_acento` | as cores de fundo, de texto e de destaque, em `#RGB` ou `#RRGGBB` |
| `cor_info`, `cor_sucesso`, `cor_atencao` | as cores dos avisos do manual |
| `fonte_titulo`, `fonte_corpo` | as famílias tipográficas dos títulos e do corpo |
| `limite_palavras` | palavras por frase de procedimento (padrão 20) |
| `evitar` | termos que o projeto proíbe, separados por vírgula, além da lista padrão |

- O `sentry init` cria o arquivo com os tokens vazios. Com `--app-url URL`, lê o app no ar e preenche só os tokens vazios, sem sobrescrever um valor seu. Se o app não responder, não cria nada.
- O `sentry check` valida o que está preenchido (cor que não é hex, chave desconhecida e valor vazio entre aspas são erros). Os cinco tokens que os slides usam (`cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo` e `fonte_corpo`) só são exigidos quando há um deck em `.sentry/slides/`.
- O `promo`, o `slides --render` e o `training --agent` põem os tokens preenchidos no prompt do agente e recusam um `brand.md` inválido antes de acioná-lo. O manual usa `nome`, `cor_acento`, `logo` e as cores de aviso. As fontes chegam só aos prompts e aos slides: o PDF do manual mantém as fontes que o `fpdf2` embute.

**Templates de prompt.** Os prompts do `promo` (`promo.pt.md`, `promo.en.md`), do `training` e dos `slides` são templates Markdown com `{{variáveis}}`, no pacote. O `sentry prompts eject TIPO` copia um para `.sentry/prompts/`. O `sentry check` recusa variável desconhecida, variável obrigatória ausente e arquivo de nome desconhecido, com `arquivo:linha`. `{{brand}}`, `{{insumo}}` (o briefing opcional de `.sentry/promo.md`) e `{{estilo}}` são opcionais.

**Estilo de texto.** Texto genérico de IA e frases longas pioram o mesmo texto no vídeo, no manual e nos slides. O `sentry check` avisa, sem reprovar, sobre as falas dos roteiros e o texto escrito à mão: palavras de enchimento ("robusto", "vale ressaltar"), o padrão "não é X, é Y", gerundismo, mais de um travessão no mesmo parágrafo e os termos de `evitar`. Nas falas, avisa também de frase acima de `limite_palavras` e de mais de uma ação por frase. As listas são em português e ficam de fora com `idioma: en`.

### Mudar uma cena

Cada comando tem um arquivo de origem. Para mudar uma cena, mude o arquivo e gere de novo.

- **Treino:** mude o passo em `.sentry/training/MODULO.json` (título, fala ou ação) e rode `sentry training MODULO` de novo, ou peça ao agente para mudar o roteiro.
- **Slides:** edite `.sentry/slides/MODULO.md`. O `sentry slides MODULO` reescreve só o bloco de passos, a partir do roteiro, e o resto fica como você escreveu. O deck promocional (`--type promo`) o Sentry nunca reescreve depois de criado.
- **Promo:** peça ao agente para mudar o projeto do brag em `.sentry/video/`. Não rode o `sentry promo` de novo: ele refaz a composição e os textos e substitui o que você mudou à mão.
- **Manual:** edite `.sentry/manual/secoes/pt/MODULO.md`. O `sentry manual MODULO` reescreve só o bloco de passos, a partir do roteiro. Com ou sem foto, a organização da seção é sua.

### Login e senha no roteiro de treinamento

Todo processo da aplicação começa pelo login, então o login nunca é cortado nem feito fora da câmera. O motivo é a auditoria: cada vídeo mostra, desde o primeiro quadro, quem entra, como entra e o que alcança.

- Os primeiros passos de todo `.sentry/training/MODULO.json` fazem o login e levam `"manual": false`. O manual explica o acesso uma vez, na introdução da primeira seção.
- O Sentry nunca guarda nem mostra senha. O `valor` de um passo `digitar` aceita `${NOME}`, uma variável de ambiente lida só na hora de gravar: primeiro do ambiente e, se faltar, do `.env` do projeto.
- O `sentry check` recusa um valor literal num campo de senha (seletor com `password`, `passwd` ou `senha`). Só avisa quando a variável não está definida, porque um CI pode não ter o segredo.
- O `sentry training` para antes de abrir o navegador se faltar uma variável. O erro nomeia a variável e o passo, nunca um valor. Qualquer mensagem de erro mostra `***` no lugar de um segredo.
- Não clique no ícone de mostrar a senha na câmera.

## Local-first e custo

Nenhuma telemetria, nenhuma chamada externa, nenhum envio de código ou diff. Todo o histórico fica na sua máquina.

Todo relatório termina com um bloco `## Custo`: os tokens que o Sentry gastou, que são zero, porque nenhum modelo é chamado para chegar ao veredito, e o tamanho do que ele resumiu, em bytes. A conversão em tokens é uma estimativa de 4 caracteres por token, uma ordem de grandeza para dimensionar o contexto, não uma contagem exata. Os comandos de vídeo opcionais ficam fora desse bloco.

## Skills

Geradas para cada agente configurado. O `AGENT-SENTRY.md` cobre os demais.

| Workflow | O que o agente faz |
| --- | --- |
| `sentry-cases` | Recebe o pedido em texto livre, cria a spec, pergunta antes de escrever toda ambiguidade que mude um caso, preenche o `CASES.md`, liga cada caso ao teste com `# cenario:` e roda o `check` até fechar limpo. Nunca escreve status. |

## Desenvolvimento

```bash
python -m pip install -e .
python -m pytest
```

O Sentry se analisa: `sentry run --spec all --run-tests` na raiz do repositório casa os casos declarados em `.sentry/specs/` com as funções de teste reais e reporta as cinco dimensões.

## Licença

MIT
