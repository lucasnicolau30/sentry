# Notas das versões

## Não publicado

### Mudou: a ajuda, as mensagens e os modelos usam o mesmo placeholder, em MAIÚSCULA

A ajuda do comando, as mensagens de erro, os modelos que o `init` grava (a skill `sentry-cases` e o `AGENT-SENTRY.md`), o `README.md` e a página de docs do site misturavam `<slug>`, `<nome>`, `<task>`, `nome` e `A,B,C` para dizer "aqui vai um valor seu".

- **Agora:** o valor que o usuário informa vem em maiúscula, sem `<>`: `sentry new NOME`, `--spec NOME`, `--specs NOME,NOME`, `sentry archive MODULO`, `sentry prompts eject TIPO`, `latest-NOME.md`. Em inglês, `NAME`, `MODULE`, `TYPE`, `LANGUAGE`.
- **Exemplos:** os nomes de exemplo ficam num conjunto só (specs `cadastro` e `login`, task `redesign-tela`, módulo `pagamento`, branch `feature/login`).
- **Quem já usa:** nada muda no comportamento. Um projeto que já tem `AGENT-SENTRY.md` ou a skill `sentry-cases` instalados ganha o texto novo no próximo `sentry init`, se não tiver editado os arquivos.

### Corrigido: o `sentry archive` por rota fotografa o conteúdo que depende da rolagem já completo

Contador, passos e provas que avançam com a rolagem saíam no estado do começo da página (✗ e 0%, por exemplo), e uma seção presa à tela (`position: sticky` com a altura da janela, dentro de uma faixa mais alta) saía com o título e um bloco preto do tamanho da faixa.

- **Agora:** o Sentry pede ao navegador "reduzir movimento" (o app mostra o estado de repouso e o print sai igual em desktop e mobile, com o personagem da home no topo) e rola até o fim da página antes do print, em desktop e em mobile. Numa seção presa, ele recolhe a faixa para a altura de uma tela, e o print fica mais curto que a página real. O `README.md` do módulo avisa.
- **Não muda:** menu lateral preso. Página que cabe numa tela não rola.

### Mudou: o `README.md` do módulo arquivado por rota diz de que código saíram os prints

- **Alterações pendentes:** a linha do commit avisa quando os prints saíram com alterações ainda não commitadas (fora de `.sentry/`).
- **`legendas`:** em `[modules.<nome>]`, `legendas = { "/erro" = "Erro 500" }` diz o que cada rota é, e a tabela ganha a coluna "O que é". Legenda para rota que `rotas` não declara é recusada.
- **Versão que já existe:** rodar a mesma versão de novo avisa "a versão 1.0.0 do módulo home já existe e será substituída" antes de trocar a pasta. A troca continua igual.

### Mudou: os modelos de CI dizem o que o serviço precisa dar

Os modelos de `sentry hook install --ci` (GitHub Actions) e `--ci azure` (Azure Pipelines) não mudam no que executam. O topo de cada um agora lista o que qualquer CI precisa dar ao Sentry, e os valores que dependem do serviço vêm marcados.

- **Quatro itens no topo:** o histórico completo do Git, a base (`--base`), o nome da branch (`--task`) e as dependências do projeto.
- **Valores do serviço marcados:** `BASE_PR` e `TASK` vêm como "Valores do GitHub", e as variáveis do Azure como "confira o nome das variáveis no seu serviço".
- **Outro serviço:** o Sentry não gera o modelo, mas o comando é o mesmo: `sentry review --spec all --base <base> --task <branch>`.

### Corrigido: o primeiro commit do repositório é medido

No primeiro commit não há commit anterior, e o Sentry dizia "não há nenhuma mudança a analisar" (veredito inconclusivo, código 3). O hook bloqueava o primeiro commit e a CI ficava vermelha no primeiro push.

- **O primeiro commit é comparado com a árvore vazia do Git.** Todo arquivo conta como novo. Vale num repositório sem nenhum commit (o hook) e num commit raiz com a árvore limpa (a CI), quando não há `--base`.
- **O diff, a prova de falha prévia e os arquivos intocados usam a mesma base.** Antes, cada um calculava a sua.
- **Repositório sem commit não vira mais "não é um repositório Git".** O erro falso saiu, e uma `--base` que não existe mostra o erro certo.
- **Do segundo commit em diante, nada muda.** A árvore limpa, sem `--base`, continua sem mudança a analisar.

### Mudou: `sentry review` exige `--task`, e o relatório de cada task sobe no push

Quem roda `sentry review` em script ou CI precisa passar `--task <nome>`.

- **`--task` é obrigatória no `sentry review`.** Ela dá o nome ao relatório. Sem ela, o comando termina com código 2, não grava nada e sugere o nome da branch (a barra vira hífen). `run`, `status`, `watch` e `archive` não mudam.
- **O relatório de cada task sobe no push.** O `review` grava `.sentry/reports/latest-<task>.md`, e o `sentry init` deixa esse arquivo no Git. Rodar a mesma task de novo troca o arquivo dela, o `git log` guarda as versões antigas, e o review de uma task não apaga o das outras. O relatório local (`latest.md`, de `run`, `status`, `watch` e `archive`), os `.json` e o banco continuam só na máquina. Projetos que já tinham o `init` ganham as linhas novas do `.gitignore` na próxima vez que rodarem o `sentry init`.
- **`--spec a,b` no review.** Uma task pode ter várias specs. A lista não muda o nome do relatório, que vem de `--task`.
- **O hook de commit usa o nome da branch em `--task` e adiciona o relatório da task ao commit.** Se o relatório já está no stage, o hook não mexe nele. Se o review reprova, o commit é bloqueado e nada é adicionado. Sem branch (HEAD solto), nada é adicionado.
- **A CI passa o nome da branch em `--task` e não guarda o relatório.** Vale para o modelo do GitHub e para o do Azure. Os nomes das variáveis do Azure (`SYSTEM_PULLREQUEST_SOURCEBRANCH`, `BUILD_SOURCEBRANCH`) vêm de documentação lembrada, e não de uma execução.

### Mudou: o Sentry reprova mais, e diz o motivo

Estas regras agora barram o commit. Quem já usa o Sentry pode ver um veredito que antes passava.

- **O teste de cada caso é achado pelo nome exato.** O marcador `# cenario:` (ou `// cenario:` em JS e TS) precisa trazer o nome do caso, igual ao do `CASES.md`.
- **`test-passed-before` (crítica).** O teste de um caso novo precisa falhar contra o código de antes da mudança. A prova roda numa pasta temporária, contra a base. Falha de ambiente fica "não verificado". Para um teste que cobre código que já existia, escreva `Comportamento: preservado` no caso.
- **Cobertura do que mudou.** Num relatório lcov, a linha com um ramo que nenhum teste percorreu conta como não executada.
- **Prova de falha prévia para mais executores.** Além do pytest e do Vitest, o Sentry confere Jest, Playwright e JUnit 4 e 5 (Maven e Gradle) contra a base.
- **Prova de falha prévia no Django e no Python com classe.** O teste de classe (`unittest`, `TestCase`) agora é conferido; antes ficava "não verificado". Com `manage.py test` como comando de teste, ele roda por esse comando e só falha de asserção (`FAIL`) vale. O pytest roda cada arquivo de teste sozinho e usa o `.venv` ou o `venv` do projeto. Biblioteca que falta no Python que roda o Sentry deixou de contar como prova: antes, um teste que falhava só porque o Django não estava instalado aparecia como "falhou na base". Um arquivo que não carregava marcava os testes de outros arquivos como prova; isso acabou.
- **JUnit parametrizado.** O JUnit 4 (`@RunWith(Parameterized.class)`) chama o teste de `metodo[0]`; o filtro do Maven e do Gradle agora usa `metodo*`, e antes rodava zero testes. O Playwright só conta como prova a falha de um `expect(...)`: app fora do ar ou navegador ausente ficam "não verificado". No JUnit, um projeto que não compila na base também fica "não verificado". Outros executores continuam "não verificado".
- **`sentry hook install --ci azure`:** gera o `azure-pipelines.yml`, com a mesma base do pull request, a mesma instalação das dependências e o mesmo `--spec all` só quando existe `CASES.md`. `--ci` sem valor continua gerando o do GitHub. Não foi testado no Azure de verdade, só o texto do pipeline e o script dele. No Azure Repos, o pull request só dispara o pipeline com uma validação de build na branch.
- **O modelo de CI do `sentry hook install --ci` ficou completo.** No pull request ele compara com a branch de destino (`--base origin/<branch>`); num push, com o commit anterior. Antes, sem `--base`, o Sentry via 0 arquivos alterados. Também instala as dependências conforme os arquivos do projeto (`requirements.txt`, `pyproject.toml`, `package.json`, `pom.xml`, `build.gradle`). O hook de commit e o modelo só usam `--spec all` quando existe um `CASES.md`; sem ele, `--spec all` saía com código 3 e bloqueava todo commit.
- **O cache não esquece mais o teste que falha.** Rodar o `sentry review` de novo sem mudar nada voltava do cache sem o achado `test-failing`: Reprovado virava Aprovado com ressalvas, e o hook de commit (que só bloqueia com código maior que 1) deixava o commit passar. O cache não guardava o status da execução. Agora guarda, e a execução guardada antes da correção tem o status refeito pela contagem de testes.
- **Rótulo de interface.** O Sentry só escreve "e2e" quando o caso rodou na suíte de navegador. Teste de componente (jsdom) aparece como "sem navegador".
- **Origem das falhas.** Para cada teste que falha, o relatório diz se já falhava antes da mudança ou se ela o quebrou.
- **Mudança sem nada a medir** (só texto, por exemplo) sai aprovada, com o motivo "nada a medir".

### Novo

- **`sentry hook install [--force] [--ci]`:** instala um `pre-commit` que roda `sentry review --spec all --task <branch>` e bloqueia o commit quando o veredito é reprovado ou inconclusivo. `--ci` grava também um modelo de workflow do GitHub. `sentry hook remove` desfaz. Um hook que não é do Sentry nunca é sobrescrito sem `--force`.
- **`sentry manual`:** uma seção cita outra com `[texto](#modulo)`, que vira um link no PDF. Link para um módulo que não existe para o comando com erro.
- **Manual em dois idiomas.** As seções ficam em `.sentry/manual/secoes/pt/` e as traduções em `.sentry/manual/secoes/en/`. `sentry manual --lang en` usa a tradução de cada seção e, se faltar uma, a em português. Quem já tinha seções direto em `secoes/` não precisa fazer nada: o Sentry as move para `secoes/pt/` na primeira vez que roda.
- **`sentry new` repetido com o mesmo nome** e um pedido novo acrescenta `Mudança de pedido` ao `PROMPT.md`, sem apagar o primeiro.
- **Relatório mais curto.** Abre com o veredito e o motivo, e a matriz de casos vai para o fim. O relatório de cada task, `.sentry/reports/latest-<task>.md`, sobe no push; o `latest.md` local fica fora do Git.
- **Cobertura ausente.** O Sentry diz a causa e o que fazer quando falta o arquivo de cobertura.
- **`sentry check`** sai com código `1` quando falta uma classe de equivalência.

### Corrigido

- O cache da cobertura perdia a cópia da cobertura declarada guardada com a execução.
- Teste parametrizado só conta como pulado se todas as rodadas foram puladas.

### Mudou: as análises não rodam mais o `sentry init`

Antes, `run`, `review`, `status` e `watch` rodavam o `sentry init` por dentro. Uma análise podia alterar o `.gitignore`
e **apagar sem aviso o que você tinha escrito** na skill ou no `AGENT-SENTRY.md`.

- **Análises:** criam só o banco e as pastas de resultado. Se a skill ou o guia estiverem diferentes da versão
  instalada, elas avisam e não alteram nada.
- **`sentry init`:** mantém a skill e o guia que você editou. Ele anota o que gravou em `.sentry/generated.json`.
  Versione esse arquivo junto com o guia.
- **`sentry manual --photo`:** a pasta das fotos fica fora do Git mesmo sem o `init`, salvo se o `.gitignore` tiver
  `!.sentry/manual/fotos/`.

### O que você precisa fazer

- **Para receber configurações novas**, como linhas do `.gitignore`, rode `sentry init`. Uma análise não faz mais isso.
- **Em projeto que já usava o Sentry**, ainda não há registro do que foi gravado. Por isso, uma skill ou um guia
  diferente da versão nova é mantido, mesmo que você nunca tenha editado. Para atualizar: guarde o que quiser manter,
  apague o arquivo e rode `sentry init`.
