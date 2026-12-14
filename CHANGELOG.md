# Changelog

## 2.4.0 (2026-12-14)

- `sentry review` exige `--task`: ela dá o nome ao relatório. Sem ela, o comando termina com código 2, não grava nada e sugere o nome da branch (a barra vira hífen). `run`, `status`, `watch` e `archive` não mudam.
- Relatório de cada task sobe no push: o `review` grava `.sentry/reports/latest-NOME.md` e o `sentry init` deixa esse arquivo no Git. Rodar a mesma task de novo troca o arquivo dela, e o `git log` guarda as versões antigas. O `latest.md` local, os `.json` e o banco continuam só na máquina.
- `--spec a,b` no `review`: uma task pode ter várias specs. A lista não muda o nome do relatório, que vem de `--task`.
- Hook de commit: usa o nome da branch em `--task` e adiciona o relatório da task ao commit. Se o relatório já está no stage, não mexe nele. Se o review reprova, o commit é bloqueado e nada é adicionado.
- CI: passa o nome da branch em `--task` e não guarda o relatório, no modelo do GitHub e no do Azure. Os nomes das variáveis do Azure (`SYSTEM_PULLREQUEST_SOURCEBRANCH`, `BUILD_SOURCEBRANCH`) vêm de documentação, e não de uma execução.
- Análises não rodam mais o `sentry init`: `run`, `review`, `status` e `watch` criam só o banco e as pastas de resultado. Antes, uma análise podia alterar o `.gitignore` e apagar sem aviso a skill ou o `AGENT-SENTRY.md` que você editou. Se estiverem diferentes da versão instalada, elas avisam e não alteram nada.
- `sentry init`: mantém a skill e o guia que você editou e anota o que gravou em `.sentry/generated.json`. Versione esse arquivo junto com o guia.
- Nome exato do caso: o marcador `# cenario:` (ou `// cenario:` em JS e TS) precisa trazer o nome do caso, igual ao do `CASES.md`.
- `test-passed-before` (crítica): o teste de um caso novo precisa falhar contra o código de antes da mudança. A prova roda numa pasta temporária, contra a base. Falha de ambiente fica "não verificado". Para um teste que cobre código que já existia, escreva `Comportamento: preservado` no caso.
- Prova de falha prévia em mais executores: além do pytest e do Vitest, o Sentry confere Jest, Playwright e JUnit 4 e 5 (Maven e Gradle) contra a base. O Playwright só conta como prova a falha de um `expect(...)`. No JUnit, um projeto que não compila na base fica "não verificado".
- Django e Python com classe: o teste de classe (`unittest`, `TestCase`) agora é conferido. Com `manage.py test` como comando de teste, ele roda por esse comando, e só falha de asserção (`FAIL`) vale. Biblioteca que falta no Python que roda o Sentry deixou de contar como prova.
- JUnit parametrizado: o filtro do Maven e do Gradle usa `metodo*`. Antes, o teste de `@RunWith(Parameterized.class)` (`metodo[0]`) rodava zero testes.
- Cobertura do que mudou: num relatório lcov, a linha com um ramo que nenhum teste percorreu conta como não executada.
- Cache da execução: rodar o `sentry review` de novo sem mudar nada não esquece mais o teste que falha. Antes, Reprovado voltava como Aprovado com ressalvas, e o hook deixava o commit passar. O cache da cobertura também guarda a cobertura declarada.
- Primeiro commit medido: ele é comparado com a árvore vazia do Git, e todo arquivo conta como novo. Antes, o Sentry dizia "não há nenhuma mudança a analisar", o hook bloqueava o primeiro commit e a CI ficava vermelha no primeiro push. Do segundo commit em diante, nada muda.
- Origem das falhas: para cada teste que falha, o relatório diz se já falhava antes da mudança ou se ela o quebrou.
- Mudança sem nada a medir: só texto, por exemplo, sai aprovada com o motivo "nada a medir". Teste parametrizado só conta como pulado se todas as rodadas foram puladas.
- Rótulo de interface: o relatório só escreve "e2e" quando o caso rodou na suíte de navegador. Teste de componente (jsdom) aparece como "sem navegador".
- `sentry hook install [--force] [--ci]`: instala um `pre-commit` que roda `sentry review --spec all --task NOME-DA-BRANCH` e bloqueia o commit reprovado ou inconclusivo. `sentry hook remove` desfaz. Um hook que não é do Sentry nunca é sobrescrito sem `--force`.
- `sentry hook install --ci azure`: gera o `azure-pipelines.yml`. `--ci` sem valor continua gerando o do GitHub. O pipeline não foi testado no Azure de verdade, só o texto e o script dele.
- Modelo de CI completo: no pull request ele compara com a branch de destino (`--base origin/BRANCH`); num push, com o commit anterior. Instala as dependências conforme `requirements.txt`, `pyproject.toml`, `package.json`, `pom.xml` e `build.gradle`. O topo lista o que qualquer CI precisa dar ao Sentry: o histórico completo do Git, a base, o nome da branch e as dependências. O hook e o modelo só usam `--spec all` quando existe um `CASES.md`.
- Placeholders em maiúscula: a ajuda, as mensagens, os modelos do `init`, o `README.md` e o site usam `NOME`, `MODULO`, `TIPO`, `IDIOMA` (em inglês, `NAME`, `MODULE`, `TYPE`, `LANGUAGE`), sem `<>`.
- `sentry archive` por rota: fotografa o conteúdo que depende da rolagem (contador, passos, seção presa à tela) já completo. O Sentry pede ao navegador "reduzir movimento" e rola até o fim antes do print.
- `README.md` do módulo arquivado: a linha do commit avisa quando os prints saíram com alterações ainda não commitadas. A opção `legendas` em `[modules.NOME]` diz o que cada rota é e ganha a coluna "O que é". Rodar a mesma versão de novo avisa que ela será substituída.
- `sentry manual`: uma seção cita outra com `[texto](#modulo)`, que vira um link no PDF. Link para um módulo que não existe para o comando com erro.
- Manual em dois idiomas: as seções ficam em `.sentry/manual/secoes/pt/` e as traduções em `.sentry/manual/secoes/en/`. `sentry manual --lang en` usa a tradução de cada seção e, se faltar uma, a em português. Quem tinha seções direto em `secoes/` não precisa fazer nada: o Sentry as move para `secoes/pt/` na primeira vez.
- `sentry manual --photo`: a pasta das fotos fica fora do Git mesmo sem o `init`, salvo se o `.gitignore` tiver `!.sentry/manual/fotos/`.
- `sentry new` repetido com o mesmo nome e um pedido novo acrescenta `Mudança de pedido` ao `PROMPT.md`, sem apagar o primeiro.
- Relatório mais curto: abre com o veredito e o motivo, e a matriz de casos vai para o fim.
- Cobertura ausente: o Sentry diz a causa e o que fazer quando falta o arquivo de cobertura.
- `sentry check` sai com código 1 quando falta uma classe de equivalência.
- Para receber configurações novas, como linhas do `.gitignore`, rode `sentry init`: uma análise não faz mais isso. Em projeto que já usava o Sentry, uma skill ou um guia diferente da versão nova é mantido, mesmo que você nunca tenha editado. Para atualizar, guarde o que quiser manter, apague o arquivo e rode `sentry init`.
