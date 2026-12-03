# Teste parametrizado só conta como pulado se todos pularam

## Prompt

Um teste parametrizado roda várias vezes. Se só uma rodada é pulada e as outras rodam e passam, o teste foi executado. O Sentry contava o teste inteiro como pulado e acusava `scenario-test-not-run`, que bloqueia. Passa a contar como pulado só quando todas as rodadas foram puladas.

## Caso: parametrizado com uma rodada pulada e as outras passando conta como rodado

- **Requisito:** só contar um teste parametrizado como pulado quando todas as rodadas foram puladas
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um teste parametrizado em que uma rodada é pulada e as outras passam
- **Quando:** a análise roda com os testes
- **Então:** o caso conta como coberto e nenhum achado diz que o teste não rodou

## Caso: parametrizado com todas as rodadas puladas conta como pulado

- **Requisito:** só contar um teste parametrizado como pulado quando todas as rodadas foram puladas
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um teste parametrizado em que todas as rodadas são puladas
- **Quando:** a análise roda com os testes
- **Então:** o caso consta como não executado e o achado diz que o teste não rodou
- **Comportamento:** preservado

## Caso: parametrizado com uma rodada pulada e outra falhando nao conta como pulado

- **Requisito:** só contar um teste parametrizado como pulado quando todas as rodadas foram puladas
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um teste parametrizado com uma rodada pulada e outra que falha
- **Quando:** a leitura do relatório do pytest
- **Então:** o teste não consta como pulado
