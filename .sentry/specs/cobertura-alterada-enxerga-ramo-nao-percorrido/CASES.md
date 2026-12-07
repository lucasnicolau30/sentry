# Cobertura alterada enxerga ramo não percorrido

## Prompt

A cobertura alterada vinha por linha: num arquivo com linhas gigantes (o App.tsx do HealthLink, com o JSX do painel inteiro na linha 940) a linha conta como executada mesmo quando o clique do botão nunca roda, e a cobertura alterada marcava 100%. O lcov traz os ramos (BRDA). Linha executada com algum ramo nunca percorrido passa a contar como não executada na cobertura alterada, nos caminhos de erro e nas lacunas. A cobertura global e a por arquivo continuam por linha.

## Caso: linha executada com ramo nunca percorrido não conta como executada

- **Requisito:** cobertura alterada que enxerga ramo não percorrido
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um lcov em que a linha 2 tem DA com execuções e um BRDA com 0 execuções
- **Quando:** o relatório lcov é lido
- **Então:** a linha 2 não consta entre as linhas executadas, e as linhas sem ramo perdido continuam executadas

## Caso: ramo nunca avaliado, marcado com traço, também conta como não percorrido

- **Requisito:** cobertura alterada que enxerga ramo não percorrido
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um lcov em que um BRDA traz `-` no lugar do número de execuções
- **Quando:** o relatório lcov é lido
- **Então:** a linha desse ramo não consta entre as linhas executadas

## Caso: a cobertura alterada cai quando a linha alterada tem ramo não percorrido

- **Requisito:** cobertura alterada que enxerga ramo não percorrido
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma mudança que altera a linha 2 e a linha 3, a linha 2 com ramo não percorrido
- **Quando:** a cobertura alterada é calculada
- **Então:** a cobertura alterada é 50%, e não 100%

## Caso: a cobertura global e a por arquivo continuam por linha

- **Requisito:** a cobertura global e a por arquivo não mudam
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o mesmo lcov, com a linha 2 executada e com ramo perdido
- **Quando:** o relatório lcov é lido
- **Então:** a cobertura do arquivo e a global contam a linha 2 como executada
- **Comportamento:** preservado

## Caso: lcov sem ramos continua lido como antes

- **Requisito:** a cobertura global e a por arquivo não mudam
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um lcov só com DA, sem nenhum BRDA
- **Quando:** o relatório lcov é lido
- **Então:** as linhas executadas são as mesmas de antes
- **Comportamento:** preservado
