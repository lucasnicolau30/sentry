"""Skills instaladas pelo `sentry init`, na pasta que o usuário declara.

Uma skill (`SKILL.md`) serve a qualquer agente, mas cada agente lê a sua pasta: o Sentry não
decide por ele. A pasta vem de `[init] skills_dirs` no `sentry.toml` (ou da flag
`--skills-dir`) e, sem declaração, é `.claude/skills`.

O Sentry nunca chama um modelo para chegar ao veredito: a skill instrui o agente a preencher o artefato
e devolve o controle para a CLI, que valida de forma determinística.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

SENTRY_CASES = """---
name: sentry-cases
description: Deriva a matriz de casos de teste de um pedido em texto livre e grava em .sentry/specs/<slug>/CASES.md. Use quando o usuário pedir para criar, revisar ou completar casos de teste e coberturas de uma funcionalidade.
---

# sentry-cases

Transforma um pedido em texto livre numa matriz de casos de teste que o Sentry
consegue validar, rastrear e cobrar.

## Fluxo

1. Rode `sentry new "<nome da funcionalidade>" --prompt "<pedido do usuário>" --json`.
   Isso cria `.sentry/specs/<slug>/PROMPT.md` (pedido preservado) e um `CASES.md` em
   branco. Se o pedido mudar depois, rode o mesmo comando com o mesmo nome e o pedido
   novo em `--prompt`: o `PROMPT.md` ganha uma seção `Mudança de pedido` e o primeiro
   pedido fica. Ele devolve num só passo:
   - `template`: o esqueleto do `CASES.md` a preencher;
   - `layers`, `test_types`, `priorities`: os únicos valores aceitos;
   - `field_classes`: as classes de equivalência que o Sentry vai **cobrar** por tipo de campo;
   - `specDir`: onde o arquivo foi criado.

2. **Pergunte antes de escrever.** Resolva com o usuário toda ambiguidade que mude
   um caso: qual campo é obrigatório, o que acontece no erro, quem tem permissão,
   qual o comportamento esperado no limite. Não invente requisito — se algo ficar
   indefinido, registre em `## Campos` como regra declarada e diga ao usuário.

3. Preencha o `CASES.md` seguindo o template:
   - `## Campos` declara cada campo e seu **tipo**. Use os tipos de `field_classes`
     sempre que couber (`texto`, `inteiro`, `data`, `email`, `rota`...), porque é o
     tipo que faz o Sentry cobrar as classes. Tipo fora do catálogo vira limitação,
     não cobrança.
   - Um `## Caso:` por comportamento verificável, com nome curto e único.
   - `- **Classe:** <campo>/<classe>` conecta o caso à classe de equivalência que ele
     cobre. É por aqui que o Sentry sabe o que ainda falta.
   - Cubra **todas** as classes que `field_classes` lista para cada tipo declarado.

4. Rode `sentry check <slug>`. Corrija cada `[erro]` e cada `[classe ausente]`
   até a saída fechar limpa.

5. **Ligue cada caso ao teste que o exercita.** Escreva, na linha acima da função
   de teste, um comentário `# cenario: <nome exato do caso>`:

   ```python
   # cenario: rejeita slug que escapa da pasta de specs
   def test_select_spec_rejects_slug_escaping_specs_dir(tmp_path):
       ...
   ```

   Só o marcador com o nome exato do caso vincula (maiúscula e acento não
   contam). Sem ele o caso sai como `não coberto`, mesmo que o teste exista:
   o relatório aponta testes de nome parecido, mas parecido não é cobertura.

   O teste de um caso novo ou alterado precisa **falhar com o código de antes da
   mudança** e passar depois: o Sentry o roda contra a versão anterior (só pytest;
   outros runners constam como não verificados). Se ele já passava antes, não prova
   nada e a análise reprova. Em refatoração, que não muda o comportamento, declare
   `- **Comportamento:** preservado` no caso.

6. Só então rode `sentry run --spec <slug> --run-tests`.

## Limites

Você declara **intenção**: requisito, camada, tipo, prioridade, entrada, resultado
esperado. Quem decide **status**, teste associado e evidência é o Sentry, medindo o
código e a execução real. Nunca escreva status no `CASES.md` e nunca afirme que um
caso está coberto — isso é conclusão do Sentry, não sua.

Não edite nada dentro de `.sentry/reports/` ou `.sentry/runs/`: são evidências de
auditoria.
"""

SKILLS = {"sentry-cases": SENTRY_CASES}

# A skill acima só é lida pelo agente que procura skills na pasta onde foi gravada. Este
# guia fica na raiz do projeto para qualquer agente de IA que consiga rodar comandos de
# shell — sem depender do formato de skill de uma ferramenta específica.
AGENT_GUIDE = """# Sentry — guia para agentes de IA

O Sentry mede se a implementação corresponde à intenção declarada. Ele não gera
código nem testes: quem declara intenção e quem escreve código e testes é você
(o agente) ou o usuário; o Sentry só mede.

Funciona com todos os agentes de IA que consigam rodar comandos de shell.

## Divisão de responsabilidade

- Você declara intenção: escreve o `CASES.md`.
- O Sentry mede a realidade: decide status, teste associado, evidência e veredito.

Nunca escreva `status` ou `coberto` no `CASES.md` — isso é conclusão do Sentry,
não sua.

## Fluxo

1. `sentry new "<nome>" --prompt "<pedido>" --json`
   Cria `.sentry/specs/<slug>/{PROMPT.md,CASES.md}` e devolve, no mesmo comando. Se o pedido
   mudar, repita com o mesmo nome e o pedido novo: ele entra no `PROMPT.md` como `Mudança de pedido`.
   - `template`: o esqueleto do `CASES.md` a preencher;
   - `layers`, `test_types`, `priorities`: os únicos valores aceitos;
   - `field_classes`: as classes de equivalência cobradas por tipo de campo;
   - `specDir`: onde o arquivo foi criado.

2. **Pergunte antes de escrever.** Resolva com quem pediu a funcionalidade toda
   ambiguidade que mude um caso. Não invente requisito.

3. Preencha o `CASES.md`: um `## Caso:` por comportamento verificável, com
   `Requisito`, `Camada`, `Tipo`, `Prioridade`, `Dado`, `Quando`, `Então`.
   `- **Classe:** <campo>/<classe>` liga o caso a uma classe de equivalência do
   catálogo — é por aqui que o Sentry sabe o que ainda falta declarar.

4. Rode `sentry check <slug>`. Corrija cada `[erro]` e `[classe ausente]` até a
   saída fechar limpa.

5. **Ligue cada caso ao teste real.** Escreva, na linha acima da função de
   teste, um comentário `# cenario: <nome exato do caso>`:

   ```python
   # cenario: rejeita slug que escapa da pasta de specs
   def test_select_spec_rejects_slug_escaping_specs_dir(tmp_path):
       ...
   ```

   O marcador funciona em qualquer linguagem, com qualquer comentário
   (`// cenario:`, `-- cenario:`), e tolera diferença de acento. Só o nome exato vincula:
   sem ele o caso sai como `não coberto`, e um nome parecido só aparece no
   relatório como sugestão.

   O teste de um caso novo ou alterado precisa falhar com o código de antes da mudança
   e passar depois (o Sentry o roda contra a versão anterior; só pytest, o resto consta
   como não verificado). Se já passava antes, a análise reprova. Em refatoração, declare
   `- **Comportamento:** preservado` no caso.

   A extração de nomes de teste reconhece `.py`, `.js`/`.ts`, `.go`, `.java`,
   `.kt`, `.cs`, `.rb`, `.php` e `.rs`, em `tests/`, `test/`, `spec/` e
   `__tests__/`. Teste ao lado do código exige declarar `[tests] paths`.

6. Rode `sentry review --spec <slug> --task <nome>` — ele encadeia `check`, `run` com testes e o
   relatório, num comando só. `--task` é obrigatória: é o nome do relatório, gravado em
   `.sentry/reports/latest-<nome>.md` e versionado (use o nome da task ou da branch). Os passos separados (`sentry check <slug>` →
   `sentry run --spec <slug> --run-tests`) continuam valendo quando você quiser
   parar entre eles. Para analisar todas as specs de uma vez, use `--spec all`; para
   algumas, uma lista: `--spec a,b`.

   Sem spec nenhuma, `sentry review` ainda mede o que não depende dela: cobertura
   do alterado, caminhos de erro descobertos, testes falhando e testes impactados.
   As dimensões que dependem de intenção declarada saem `não aplicável` dizendo
   isso — nunca `coberta`. A spec é o teto do produto, não o piso.

7. Leia o relatório atual — `sentry report`, ou o `.sentry/reports/latest-<task>.md`
   gravado pela execução: os achados vêm primeiro, ordenados por severidade;
   evidência bruta (arquivos alterados, saída do pytest) vem depois.

## O loop

O fluxo acima acontece uma vez por funcionalidade. O que se repete dezenas de
vezes por tarefa é este loop, e ele é desenhado para que o passo mais frequente
seja o mais barato:

- **Ao pegar a tarefa** — `sentry new "<nome>" --prompt "<pedido>" --json` e você
  preenche o `CASES.md`. É o passo que custa token, e ele acontece uma vez.
- **Ao salvar** — deixe `sentry watch` rodando e não rode mais nada. Ele reavalia
  sozinho no modo instantâneo: nenhuma suíte executada, nenhum token gasto.
- **Ao salvar um teste** — o próprio watch escala para o modo completo, porque é
  executando que a mudança no teste vira evidência. Se o diff, os arquivos de
  teste e as specs não mudaram desde a última execução completa, a resposta volta
  do cache — e o relatório diz que voltou, e de quando é a evidência.
- **Quando houver lacuna** — rode `sentry context --json` e trabalhe **só sobre o
  que ele devolver**. Reler o código inteiro para descobrir o que falta é gastar
  contexto com o que o Sentry já mediu.
- **Antes de commitar** — `sentry review --task <nome>`: o veredito completo antes de o commit
  existir. É um hook local de desenvolvimento, não um portão remoto.
- **Periodicamente** — `sentry status`: a aplicação inteira, não só o diff. Todo
  arquivo de código é tratado como alterado, sempre com a suíte completa e nunca
  com o cache — é a medição autoritativa, não o loop rápido. Aponta arquivos com
  zero cobertura e marcadores órfãos em qualquer lugar do projeto, mesmo fora do
  que esta tarefa tocou.

Duas regras amarram o loop:

1. **O passo mais frequente é o mais barato.** Se avaliar ao salvar custasse a
   suíte inteira, ninguém deixaria o watch ligado — e a avaliação voltaria a ser
   cerimônia em vez de hábito.
2. **O LLM só é chamado onde a máquina não conclui.** O Sentry tria de forma
   determinística por zero token; você entra onde ele aponta lacuna, não onde ele
   já tem evidência.

### O que `sentry context --json` devolve

Um payload denso, e só do que não tem evidência:

- `summary`: veredito, número de achados e `tests_executed`;
- `uncovered_lines`: por arquivo, as faixas de linha alteradas que nenhum teste
  executou;
- `uncovered_error_paths`: `raise`/`throw` em linha alterada que nenhum teste
  executou;
- `failing_tests`: os nomes dos testes falhos, como a suíte os nomeou;
- `scenarios_without_tests`: casos declarados sem teste associado;
- `missing_equivalence_classes`: as classes que o catálogo cobra e nenhum caso
  cobre;
- `orphan_markers`: marcador `cenario:` que não corresponde a caso nenhum;
- `limitations`: o que o Sentry não pôde medir, dito em voz alta.

Toda chave sempre existe, vazia quando não há nada: chave ausente seria ambígua
entre "nada a fazer" e "o Sentry não olhou". Por isso `summary.tests_executed`
falso com `uncovered_lines` vazio significa que ninguém mediu — não que nada
ficou descoberto.

## Fora de Python

Um projeto de outra stack declara sua suíte e seu relatório de cobertura; o
Sentry executa e lê, sem depender de pytest:

```toml
[test]
command = "npx jest"
junit_xml = "reports/junit.xml"

[coverage]
path = "coverage/lcov.info"

[tests]
paths = ["src"]          # só se os testes não ficam em tests/
```

Cobertura aceita `lcov`, `cobertura` XML e o JSON do coverage.py, detectados
pelo conteúdo. Caminhos de erro são detectados por AST em Python e por padrão
sintático nas demais stacks — a diferença aparece como limitação no relatório.

## Python: prefira pytest à suíte do unittest

O Sentry embrulha o comando em `coverage run` e coleta a contagem via
`--junitxml` **quando reconhece o pytest** — nas três grafias equivalentes:
`pytest`, `python -m pytest` e o executável do venv (`.venv/bin/pytest`).

Qualquer outro comando é executado exatamente como declarado, sem instrumentação
e sem flag injetada. Isso inclui `python -m unittest`: ele roda, mas o Sentry não
tem de onde tirar contagem nem cobertura, e o veredito sai `não executado` —
ausência de evidência, não reprovação. Para medir uma suíte `unittest`, declare o
relatório que ela gera:

```toml
[test]
command = "python -m unittest discover"
junit_xml = "reports/junit.xml"   # gerado por unittest-xml-reporting, p.ex.
```

Em Django, rode a suíte por pytest em vez de `manage.py test` — é o que dá
cobertura medida sem configuração extra:

```toml
[test]
command = "python -m pytest"   # com pytest-django instalado
```

Com `DJANGO_SETTINGS_MODULE` no `pytest.ini`/`pyproject.toml`, ou inline
(`python -m pytest --ds=myproject.settings`). O `manage.py test` cai no caminho
genérico: roda, mas não mede.

## Outros comandos

- `sentry init [--install] [--skills-dir PASTA] [--app-url URL]` — prepara o projeto (uma vez só; `sentry new`
  já chama isso implicitamente). Idempotente. A skill `sentry-cases` vai para a(s) pasta(s)
  de `[init] skills_dirs` no `sentry.toml` (padrão `.claude/skills`); `--skills-dir` escolhe
  outra e a registra lá. Também cria `.sentry/brand.md` (a identidade do projeto, que o `init` põe no `.gitignore`) sem sobrescrever;
  com `--app-url`, lê o app no ar e preenche só os tokens vazios (veja "Identidade e estilo de texto"). As análises (`run`, `review`, `status` e `watch`) não rodam o `init`: criam só o banco e as pastas de resultado. Skill ou guia que foi editado fica como está (o `init` avisa; para pegar a versão nova, guarde o que quiser manter, apague o arquivo e rode de novo). O Sentry sabe o que gravou pelo `.sentry/generated.json`.
- `sentry report` — reexibe o último relatório sem rodar nada de novo.
- `sentry history` — lista execuções e compara as duas últimas: cobertura,
  testes, achados novos, resolvidos e persistentes.
- `sentry clear [--keep-last N] [--yes]` — poda execuções e relatórios antigos.
  Sem `--yes` só mostra o que sairia. Nunca toca em `.sentry/specs/`, em
  `.sentry/storage/` nem em `.sentry/video/`.
- `sentry archive <modulo> --version X.Y.Z [--specs A,B,C] [--image] [--video]` —
  dois modos, conforme o módulo é declarado em `sentry.toml`.
  - **Por specs** (`[modules] <modulo> = [...]`): executa a suíte e2e do módulo
    e, se aprovada, arquiva a mídia em `.sentry/storage/<modulo>-<versao>/` com
    um `README.md` autossuficiente. Recusa veredito reprovado. A composição do
    módulo é declarada uma única vez, com `--specs`, na versão 1.0.0, e fica
    gravada em `[modules]` do `sentry.toml`.
  - **Por rota** (`[modules.<modulo>] rotas = [...]`): fotografa cada rota
    declarada com Playwright (desktop + mobile, vídeo opcional), uma pasta por
    rota dentro de `.sentry/storage/<modulo>-<versao>/` — mesmo que o módulo
    nunca tenha sido testado. `login = true` mais `[archive.login]` (rota,
    seletor de usuário, senha e botão) faz login uma única vez antes de
    fotografar; credenciais vêm só de `SENTRY_LOGIN_USUARIO`/
    `SENTRY_LOGIN_SENHA`, nunca do `sentry.toml`. Uma lista `specs` opcional
    dentro do próprio `[modules.<modulo>]` roda a suíte e carimba veredito no
    README, igual ao modo por specs; sem ela, o README avisa que é registro
    visual, sem certificação. Uma rota que falha ao carregar (rota errada,
    dev server fora do ar) não derruba as demais — o comando sai com o código
    de ressalva (1) e o README nomeia qual rota falhou.
  - Sem `--image`/`--video`, tudo que for produzido é arquivado; pedindo uma
    das duas, só aquele tipo entra na mídia arquivada, e `--video` liga a
    gravação de vídeo do Playwright para aquela execução (os dois modos
    aceitam essas flags).
- `sentry promo [--lang pt|en]` — gera o vídeo promocional do projeto com a skill
  brag, acionada pelo agente declarado em `[video] agente` no `sentry.toml` (o padrão é o
  Claude, acionado como `claude -p "/brag ..."`). Exige esse agente e o `ffmpeg`; faltando algum,
  ou se o agente falhar ou não deixar um `.mp4` novo em `brag-output/`, para com erro claro e código 3, sem
  fallback silencioso. Grava `.sentry/video/promo-<idioma>.mp4` (movido de
  `brag-output/`, a pasta de trabalho do brag, junto com o resto da saída dele: composição e
  texto de divulgação; o `init` põe `brag-output/` no `.gitignore`). Com o agente padrão, se falta só a skill brag, o Sentry a instala (`claude plugin
  marketplace add latent-spaces/brag` e `claude plugin install brag@brag`) e segue; com agente
  declarado a skill é assunto dele: o Sentry a pede pelo nome e não instala nada.
  `--lang en` roda o brag de novo em inglês; o padrão é português. Roda o agente e gasta tokens, só quando o usuário pede. Para alterar o
  vídeo o usuário não precisa rodar o comando de novo: ele pede ao agente que mude o
  script (o projeto do brag em `.sentry/video/`) até chegar no resultado desejado.
- `sentry training <modulo> [--lang pt|en] [--agent]` — grava o vídeo de treinamento de um
  módulo. Lê o roteiro declarativo `.sentry/training/<modulo>.json` (fora do Git por padrão, o `init` o ignora):
  `base`, `titulo` e `passos`, cada passo com `titulo`, `fala` e uma `acao` que é
  dado, nunca código (`ir`, `digitar` com `valor`, `clicar` ou `apontar`); um passo pode levar
  `"manual": false` para ficar só no vídeo e fora do manual (veja `sentry manual`). Grava
  com o Playwright do Python (já no Sentry), marcando o tempo de cada passo, e o próprio Sentry monta o
  vídeo com o `ffmpeg`, sem agente e sem gastar token: 1920x1080, com a gravação reduzida em cima e, embaixo,
  uma faixa de 120 px com uma legenda por passo, sempre (a `fala` do passo, nas cores do `brand.md` e na
  `fonte_corpo` se estiver instalada; senão, Arial ou DejaVu Sans). O resultado fica em
  `.sentry/video/training-<modulo>-<idioma>.mp4`, depois de conferido com o `ffprobe` (1920x1080 e a duração
  da gravação, com até 5 s a mais). Logo depois de gravar, o Sentry mede o `.webm` e o compara com o tempo que os passos levaram; se diferirem mais de 1,5 s (as legendas ficariam fora de sincronia), avisa e grava de novo, uma vez, e se a segunda também divergir, para com erro. Para com erro claro e código 3
  se o nome do módulo for inseguro, o roteiro faltar ou for inválido, o app de
  `base` não responder, faltar o `ffmpeg`, o `ffprobe`, o filtro `drawtext` ou uma fonte, ou o vídeo sair fora do padrão (e o vídeo anterior continua). O Playwright o Sentry instala sozinho, com o mesmo Python que o
  executa (`python -m pip install playwright` e `python -m playwright install
  chromium`, cerca de 150 MB); se a instalação falhar, para e mostra os comandos
  manuais. O `sentry check` valida todos os roteiros. `--agent` monta o vídeo com a skill brag, pelo agente de
  `[video] agente` (como no `promo`), e gasta tokens, só quando o usuário pede. `--lang` só nomeia o arquivo e avisa que as legendas usam o texto do roteiro (com `--agent`, o brag
  roda de novo em inglês). Para alterar o vídeo o usuário não precisa rodar o comando de
  novo: ele pede ao agente que ajuste o roteiro (`.sentry/training/<modulo>.json`)
  até chegar no resultado desejado. O training não certifica nada: só grava e não dá
  veredito; só o veredito certifica.
- `sentry manual [<modulo>] [--lang pt|en]` — mantém o manual do usuário do projeto: um PDF só,
  `.sentry/manual/manual-<idioma>.pdf`, com uma seção por módulo, sem vídeo e sem agente (não gasta token,
  não precisa de `ffmpeg`); sem `--photo` o PDF sai sem fotos e nenhum navegador é aberto; `sentry manual <modulo> --photo` refaz o roteiro no Playwright e põe a foto
  de cada passo no cartão dele, em `.sentry/manual/fotos/<modulo>/` (o `init` põe `.sentry/manual/fotos/` no `.gitignore`). Fotos salvas só valem enquanto o endereço e as ações do roteiro
  forem os mesmos; o comando avisa quais reaproveitou e quais ficaram de fora. `sentry manual <modulo>` cria a seção do
  módulo em `.sentry/manual/secoes/pt/<modulo>.md`, com os passos do roteiro do `training`, ou, se ela já
  existe, atualiza só os passos; `sentry manual` sem módulo atualiza os passos de todas as seções.
  O Markdown é do dev: o Sentry só reescreve o bloco `:::passos` e nunca toca no resto. O `init` põe `.sentry/manual/secoes/` no `.gitignore`; para versionar as seções, escreva `!.sentry/manual/secoes/`.
  Para escrever o manual, peça ao agente que edite `.sentry/manual/secoes/pt/<modulo>.md`, que só entende:
  o bloco do topo (`modulo: nome` e `ordem: número`, que define a ordem das seções), `# Título` (um só),
  parágrafos, `## Subtítulo`, `**negrito**` (use nos nomes de botões e campos), avisos (`> [!INFO] Título`
  e o texto nas linhas seguintes, também com `>`; os tipos são `INFO`, `SUCESSO` e `ATENCAO`), cartões
  lado a lado (`:::cartoes`, cada um com `### Título` e o texto, fechado por `:::`) e o bloco
  `:::passos` (`1. Título` e a fala recuada, fechado por `:::`), que vem do roteiro: para mudar um
  passo, mude o roteiro em `.sentry/training/<modulo>.json` e rode o comando de novo. Ao montar o roteiro,
  marque com `"manual": false` os passos de preparo que se repetem em todo módulo (entrar no sistema,
  abrir o menu): o vídeo continua gravando, mas o manual os pula e recomeça a numeração; Todo roteiro começa pelo login, e o vídeo o grava (decisão do projeto, por causa da auditoria): não o tire do vídeo; só o marque com `"manual": false`. A senha nunca vai escrita no roteiro: no passo `digitar` de um campo de senha, use `"valor": "${NOME}"`, uma variável de ambiente (ou do `.env` do projeto) lida só na hora de gravar; o `sentry check` recusa senha literal e avisa se a variável não existir. se o acesso
  merece uma explicação, ela vai uma vez só, na introdução da primeira seção. Mantenha o manual enxuto:
  um passo por decisão de quem lê, e o nome do botão ou campo em `**negrito**`. Qualquer outra
  coisa vira parágrafo. Linha `<!-- ... -->` é comentário. O PDF abre com a faixa "MANUAL DO USUÁRIO" na
  cor do app, a data de geração e, com duas seções ou mais, o sumário; cada seção começa em página nova, com os passos em cartões
  (selo numerado dentro de cada um). Toda página tem cabeçalho (logo e nome do app, "Seção N")
  e rodapé ("App · Manual do usuário", a página e, da segunda em diante, "Voltar ao sumário"). Uma seção sem roteiro é só texto, escrita à mão: `sentry manual` não mexe nela e a inclui no PDF. Nome, cor e logo vêm do `.sentry/brand.md`. Sem `--photo`, o que ele não declara usa um padrão (o nome do projeto no `sentry.toml`,
  uma cor neutra e nenhum logo), o comando avisa o que faltou, e o app não precisa estar no ar. Com `--photo`, o que faltar é lido na página de `base`
  do primeiro módulo com roteiro: nome (`application-name`, `og:site_name` ou `<title>`), cor (`theme-color` ou o fundo do primeiro botão colorido)
  e logo (o ícone, só PNG ou JPEG), e o app precisa estar no ar. Para com erro claro e código 3 se o nome do módulo for inseguro, o roteiro
  faltar ou for inválido, o Markdown estiver torto (a mensagem traz `arquivo:linha`), o manual não tiver
  nenhuma seção, o idioma for desconhecido ou, com `--photo`, nenhuma seção tiver roteiro ou o app não responder. `--lang en` lê as seções de `.sentry/manual/secoes/en/<modulo>.md`; a que não tem tradução fica em português. Traduz também os textos fixos.
- `sentry prompts eject <tipo>` — copia o template de prompt do `promo` (`promo.pt.md` e `promo.en.md`) ou do `training` (`training.md`) para
  `.sentry/prompts/`, onde o projeto o edita. O Sentry usa o arquivo do projeto se ele existir e o do pacote se não, e nunca sobrescreve um
  arquivo que já existe (apague-o para ejetar de novo). Só `{{nome}}` é variável: no `promo`, `{{brand}}` e `{{insumo}}` (opcionais); no
  `training`, `{{titulo}}`, `{{gravacao}}`, `{{duracao}}`, `{{idioma}}`, `{{saida}}` e `{{passos}}` (obrigatórias) e `{{brand}}`. `{{brand}}` traz os
  tokens preenchidos e a prosa de `.sentry/brand.md`; `{{insumo}}`, o briefing de `.sentry/promo.md`. O `sentry check` recusa, com `arquivo:linha`,
  variável desconhecida, variável obrigatória ausente e arquivo de nome desconhecido em `.sentry/prompts/`. Um `brand.md` inválido recusa
  `promo` e `training` antes de acionar o agente.
- `sentry slides <modulo> [--render] [--lang pt|en]` — monta os slides de um módulo. Sem `--render` só monta o esqueleto em
  `.sentry/slides/<modulo>.md`, a partir do mesmo roteiro do `training` e do `manual`: a capa (o título do roteiro), o bloco `:::passos` (um slide por
  passo, os mesmos do manual, sem os marcados com `"manual": false`) e o fechamento. É só texto: sem agente e sem gastar token. Com o arquivo já
  existente, reescreve só o bloco `:::passos`; a capa, o fechamento e qualquer slide extra (`## Título`) são de quem escreve, e o que o dev editar
  dentro do bloco volta a ser o do roteiro. Com `--render`, entrega o esqueleto, a identidade do `.sentry/brand.md` e o template de prompt `slides` ao
  agente (o mesmo de `[video] agente`; por padrão o `claude -p` com a skill `frontend-slides`), que monta um HTML único em
  `.sentry/slides/<modulo>-<idioma>.html`, e o próprio Sentry exporta o PDF em `.sentry/slides/<modulo>-<idioma>.pdf`, uma página por slide em
  1920x1080, pelo Playwright. Os slides usam exatamente as cores e as fontes do `brand.md`: o prompt não pede prévias de estilo, presets nem cor fora
  dele. O `--render` roda o agente e gasta tokens, só quando o usuário pede, e nunca muda o veredito. Antes do agente, para com erro claro e código 3 se
  o `brand.md` for inválido ou não tiver os cinco tokens obrigatórios (`cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo`, `fonte_corpo`), se o
  template do projeto ou o deck forem inválidos, ou se faltar o agente ou a skill `frontend-slides` (só procurada no agente padrão). Depois dele, para
  se o agente sair com erro, estourar o tempo, não gravar o HTML ou gravar um HTML sem nenhum `class="slide"`. O `sentry check` valida o deck (bloco
  do topo com `modulo`, um `# Título`, `## Título` não vazio, bloco de passos fechado) e, havendo slides, recusa um `.sentry/brand.md` sem os cinco
  tokens obrigatórios; o texto escrito à mão passa pelo estilo de texto (aviso). `--lang` define os rótulos e o idioma dos slides. Os arquivos de
  `.sentry/slides/` são versionados.

## Identidade e estilo de texto

O vídeo, o manual e os slides do projeto seguem a identidade do app, que mora em `.sentry/brand.md` (fora do Git por padrão; para versionar, escreva `!.sentry/brand.md`). O `sentry init` cria o arquivo com os tokens vazios; `sentry init --app-url <url>` lê o app no ar (nome, cores, fontes, logo) e preenche só os vazios, sem sobrescrever o que o dev escreveu. O que a leitura não achar, escreva à mão no bloco `---` do topo, uma `chave: valor` por linha:

- `nome`, `logo` (URL ou caminho do projeto, PNG ou JPEG), `idioma` (`pt` ou `en`);
- `cor_fundo`, `cor_texto`, `cor_acento` (`#RGB` ou `#RRGGBB`) e `cor_info`, `cor_sucesso`, `cor_atencao` (as cores dos avisos do manual);
- `fonte_titulo`, `fonte_corpo`;
- `limite_palavras` (palavras por frase de procedimento; padrão 20) e `evitar` (termos que o projeto proíbe, separados por vírgula).

Abaixo do bloco vai a prosa de direção (tom de voz, o que evitar, glossário), que o Sentry nunca toca. O `sentry check` só valida o que está preenchido (cor que não é hex, chave desconhecida e valor vazio entre aspas são erros) e não exige token ausente; os cinco que os slides usam (`cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo`, `fonte_corpo`) só são exigidos havendo slides em `.sentry/slides/`.

O `promo` e os `slides` (e o `training --agent`) põem os tokens preenchidos e a prosa no prompt do agente e recusam um `brand.md` inválido antes de acioná-lo. As legendas do `training` usam `cor_fundo`, `cor_texto`, `cor_acento` e `fonte_corpo`, e o cursor usa `cor_acento` (sem ela, a cor que o app declara; sem ela, branco). O `manual` usa `nome`, `cor_acento`, `logo` e as cores de aviso do brand no lugar do que o app declara, e com `nome` e `cor_acento` preenchidos nem lê o app; as fontes não mudam o PDF.

Os prompts do `promo` (`promo.pt.md`, `promo.en.md`), do `training` e dos `slides` são templates Markdown com variáveis `{{nome}}`, no pacote. `sentry prompts eject <tipo>` copia um para `.sentry/prompts/`, onde o projeto o edita. O briefing opcional do promo fica em `.sentry/promo.md`.

Ao escrever falas de roteiro e o texto de seções do manual e de slides, siga o estilo de texto: voz direta, nada de enchimento ("robusto", "poderoso", "solução completa", "vale ressaltar", "não é X, é Y", gerundismo) e um termo para cada coisa. Nas falas, o modo procedimento: comece pelo verbo no imperativo, uma ação por frase, até `limite_palavras` palavras. O `sentry check` avisa (nunca reprova) sobre isso, com `arquivo (passo N)` ou `arquivo:linha`: corrija os avisos que apontarem texto genérico, frase longa ou duas ações na mesma frase. Com `idioma: en` no brand o texto não é verificado, porque as listas são em português.

## Limites

- Verifica backend (`Camada: backend | integração`) por cobertura de linha real,
  e frontend (`Camada: frontend`) por evidência de execução do Playwright — trace
  e screenshot por caso, nunca cobertura de linha, porque TypeScript não é medido
  por coverage.py/lcov/Cobertura. Declare `[e2e]` em `sentry.toml` para habilitar
  a segunda suíte.
- Sem `--run-tests` a análise roda no modo instantâneo: nenhuma suíte é
  executada, e a cobertura exibida é a da última execução completa, carimbada
  como vinda dela. Sem nenhuma execução completa anterior, a cobertura sai
  indisponível — e o veredito tende a `inconclusivo`, nunca a `aprovado` por
  ausência de evidência.
- Não edite nada dentro de `.sentry/reports/` ou `.sentry/runs/`: são evidências
  de auditoria.
"""


ONDE_DECLARAR_PASTAS = "[init] skills_dirs"
EXEMPLO_DE_PASTAS = 'skills_dirs = [".claude/skills", ".agentes/skills"]'


def pastas_de_skills_declaradas(config: dict) -> list | None:
    """O `[init] skills_dirs` do `sentry.toml`, como foi escrito; None quando não há declaração."""
    init = config.get("init")
    return init.get("skills_dirs") if isinstance(init, dict) else None


def validar_pastas_de_skills(valor) -> list[str] | None:
    """As pastas declaradas, normalizadas, ou None (vale o padrão).

    A pasta vira caminho de arquivo: absoluta, com `..` ou vazia gravaria fora do projeto
    ou em lugar nenhum, então é recusada antes de o `init` gravar qualquer coisa. A lista
    vazia é válida e quer dizer "não instalar skill".
    """
    if valor is None:
        return None
    formato = (f"{ONDE_DECLARAR_PASTAS} deve ser uma lista de pastas relativas ao projeto, sem `..`; "
               f"exemplo: {EXEMPLO_DE_PASTAS}")
    if not isinstance(valor, list) or not all(isinstance(pasta, str) for pasta in valor):
        raise ValueError(formato)
    pastas = []
    for pasta in valor:
        normal = pasta.replace("\\", "/").strip().rstrip("/")
        partes = normal.split("/")
        if (not normal or normal.startswith("/") or re.match(r"^[A-Za-z]:", normal)
                or ".." in partes or "" in partes):
            raise ValueError(f"pasta inválida em {ONDE_DECLARAR_PASTAS}: {pasta!r}; {formato}")
        pastas.append(normal)
    return list(dict.fromkeys(pastas))


# O que o Sentry gravou em cada arquivo de agente, pela impressão digital do conteúdo. É o que separa um arquivo
# só desatualizado (pode ser trocado) de um que o usuário editou (não pode). Sem registro, vale como editado.
REGISTRO_DOS_GERADOS = ".sentry/generated.json"
# JSON não tem comentário: a explicação para quem abrir o arquivo vai num campo, o primeiro.
SOBRE_O_REGISTRO = ("Arquivo do Sentry, não precisa editar. Ajuda o `sentry init` a não apagar suas alterações "
                    "na skill e no guia. Recomendado versionar no Git.")


def _digital(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _ler_registro(root: Path) -> dict:
    try:
        dados = json.loads((root / REGISTRO_DOS_GERADOS).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return dados if isinstance(dados, dict) else {}


def _gravar_gerado(root: Path, relativo: Path, conteudo: str, preservados: list | None) -> list[str]:
    """Grava um arquivo de agente sem apagar edição: cria o que falta e atualiza só o que continua igual ao
    que o Sentry gravou. O que está diferente por outro motivo fica como está e entra em `preservados`."""
    path, nome = root / relativo, relativo.as_posix()
    registro = _ler_registro(root)
    atual = path.read_text(encoding="utf-8") if path.exists() else None
    gravou = atual != conteudo
    if atual is not None and gravou and registro.get(nome) != _digital(atual):
        if preservados is not None:
            preservados.append(nome)
        return []
    if gravou:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(conteudo, encoding="utf-8")
    if registro.get(nome) != _digital(conteudo) or registro.get("_sobre") != SOBRE_O_REGISTRO:
        destino = root / REGISTRO_DOS_GERADOS
        destino.parent.mkdir(parents=True, exist_ok=True)
        registro[nome] = _digital(conteudo)
        ordenado = {"_sobre": SOBRE_O_REGISTRO, **{chave: registro[chave] for chave in sorted(registro) if chave != "_sobre"}}
        destino.write_text(json.dumps(ordenado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return [str(relativo)] if gravou else []


def _arquivos_de_agente(pastas: list[str] | None):
    for pasta in [SKILLS_DIR] if pastas is None else pastas:
        for name, content in SKILLS.items():
            yield Path(pasta) / name / "SKILL.md", content


def install_skills(root: Path, pastas: list[str] | None = None, preservados: list | None = None) -> list[str]:
    """Grava as skills em <pasta>/<nome>/SKILL.md, em cada pasta, sem apagar o que o usuário editou.

    Sem `pastas`, vale o padrão (`.claude/skills`); lista vazia não grava nada."""
    created = []
    for relativo, content in _arquivos_de_agente(pastas):
        created += _gravar_gerado(root, relativo, content, preservados)
    return created


def arquivos_de_agente_diferentes(root: Path, pastas: list[str] | None = None) -> list[str]:
    """Os arquivos de agente que existem e não são os desta versão. Só lê: é o aviso das análises."""
    esperados = [*_arquivos_de_agente(pastas), (Path(AGENT_GUIDE_FILE), AGENT_GUIDE)]
    return [relativo.as_posix() for relativo, content in esperados
            if (root / relativo).is_file() and (root / relativo).read_text(encoding="utf-8", errors="replace") != content]


AGENT_GUIDE_FILE = "AGENT-SENTRY.md"
SKILLS_DIR = ".claude/skills"


def is_sentry_skill_file(normalized: str) -> bool:
    """O `SKILL.md` de uma skill do Sentry, em qualquer pasta: a skill do usuário, na mesma
    pasta, tem outro nome e continua sendo mudança dele."""
    nomes = "|".join(re.escape(nome) for nome in SKILLS)
    return re.search(rf"(^|/)({nomes})/SKILL\.md$", normalized) is not None


def generated_artifacts() -> tuple[str, ...]:
    """Caminhos que o proprio Sentry gera e sobrescreve, para saírem do diff.

    Sem isto, a primeira analise de todo projeto novo mede os arquivos que o
    `init` acabou de criar em vez do codigo do usuario. Derivado de SKILLS para
    nao dessincronizar quando uma skill nova for adicionada.

    `sentry.toml` e `.gitignore` ficam de fora desta lista de proposito: o
    Sentry os cria, mas quem os edita depois e' o usuario.
    """
    return (AGENT_GUIDE_FILE, REGISTRO_DOS_GERADOS, *(f"{SKILLS_DIR}/{name}/" for name in SKILLS))


def install_agent_guide(root: Path, preservados: list | None = None) -> list[str]:
    """Grava o guia agnóstico de agente na raiz do projeto, com a mesma regra de install_skills."""
    return _gravar_gerado(root, Path(AGENT_GUIDE_FILE), AGENT_GUIDE, preservados)
