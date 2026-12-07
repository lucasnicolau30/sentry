# Falha prévia também no Vitest

## Prompt

A prova de falha prévia (o teste novo tem de falhar com o código de antes da mudança) só existia para pytest; no Vitest o caso ficava "não verificado" e um teste que já passava antes aprovava a mudança sem provar nada. Para teste de Vitest (ts, tsx, js) cujo caso a mudança escreveu ou alterou, o Sentry roda o arquivo de teste contra a base num diretório temporário, com o node_modules do projeto ligado, e lê o resultado pelo JUnit: falhou na base prova, passou na base reprova com test-passed-before, e o que não dá para rodar fica não verificado.

## Caso: o marcador de um teste de Vitest aponta para o teste que ele precede

- **Requisito:** achar o teste de Vitest de cada caso
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um arquivo .test.tsx com `// cenario:` acima de um `it('título', ...)`
- **Quando:** a rastreabilidade lê o arquivo
- **Então:** o caso fica ligado ao teste, com o título e a linha do marcador

## Caso: teste de Vitest alterado pela mudança entra na conferência

- **Requisito:** conferir só o teste que a mudança escreveu ou alterou
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um arquivo de teste com dois `it` em que só as linhas do segundo mudaram
- **Quando:** os testes tocados são calculados
- **Então:** só o caso do segundo teste entra, e o do primeiro fica de fora

## Caso: teste de Vitest que falha na base prova a mudança

- **Requisito:** o teste novo tem de falhar com o código de antes
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um teste de Vitest tocado que falha quando roda contra a base
- **Quando:** a falha prévia é conferida
- **Então:** o caso consta como provado

## Caso: teste de Vitest que passa na base não prova nada

- **Requisito:** o teste novo tem de falhar com o código de antes
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um teste de Vitest tocado que passa quando roda contra a base
- **Quando:** a falha prévia é conferida
- **Então:** o caso consta entre os que já passavam antes

## Caso: arquivo de teste que importa algo que a base não tem conta como falha

- **Requisito:** o teste novo tem de falhar com o código de antes
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um arquivo de teste que importa um módulo que a base não tem, e o relatório da base só traz o erro de import do arquivo
- **Quando:** a falha prévia é conferida
- **Então:** o caso consta como provado

## Caso: erro ao carregar que não vem dos imports do teste fica não verificado

- **Requisito:** erro de ambiente não é prova
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um arquivo de teste que não carrega na base por outro motivo, como um arquivo de setup da configuração que a base não tem
- **Quando:** a falha prévia é conferida
- **Então:** o caso consta como não verificado, e não como provado

## Caso: sem relatório legível a prova fica não verificada

- **Requisito:** o que não dá para conferir consta como não verificado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** a execução do Vitest na base que não gera o relatório, ou que passa do tempo
- **Quando:** a falha prévia é conferida
- **Então:** o caso consta como não verificado, e não como provado nem como reprovado

## Caso: o node_modules do projeto é ligado à base sem ser copiado

- **Requisito:** rodar o Vitest na base sem instalar nada
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um projeto com `node_modules` na raiz e em `apps/web`
- **Quando:** a base é preparada para o Vitest
- **Então:** cada `node_modules` aparece na base como atalho para o do projeto, e os arquivos não são copiados

## Caso: só o Vitest é conferido, outro runner continua não verificado

- **Requisito:** o que não dá para conferir consta como não verificado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um projeto cujo comando de teste não usa o Vitest
- **Quando:** a falha prévia é decidida
- **Então:** o teste em JavaScript consta como não verificado, como antes
- **Comportamento:** preservado

## Caso: arquivo de teste ilegível não derruba a conferência

- **Requisito:** o que não dá para conferir consta como não verificado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um arquivo de teste que o Sentry não consegue ler e cujo relatório da base traz um erro de carga
- **Quando:** a falha prévia é conferida
- **Então:** a conferência termina e o caso consta como não verificado
- **Comportamento:** preservado
