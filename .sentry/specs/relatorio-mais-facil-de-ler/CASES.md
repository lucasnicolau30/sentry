# Relatório mais fácil de ler

## Prompt

O relatório e a saída do `sentry review` mostravam mais de mil linhas, e o que decide o veredito cabia em 30. O relatório passa a trazer primeiro o veredito, os achados, o contexto e os casos que pedem atenção; a matriz de casos cobertos e as classes não aplicáveis vão para o fim do mesmo arquivo. O `review` imprime só o topo e o caminho do arquivo; o `report` continua mostrando tudo. A checagem do `review` resume as listas longas.

## Caso: relatorio lista primeiro so os casos que pedem atencao

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma análise com casos cobertos e casos não executados
- **Quando:** o relatório é gerado
- **Então:** uma seção `Casos que pedem atenção` vem antes da evidência e lista só os que não estão cobertos

## Caso: casos cobertos e classes nao aplicaveis ficam no fim

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma análise com casos cobertos e classes não aplicáveis
- **Quando:** o relatório é gerado
- **Então:** a matriz de casos e as classes não aplicáveis vêm depois da evidência

## Caso: o relatorio conta os casos no contexto

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma análise com casos cobertos e não executados
- **Quando:** o relatório é gerado
- **Então:** o contexto traz uma linha com o total de casos e a contagem por status

## Caso: review mostra o resumo e o caminho do relatorio

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma análise que gerou o relatório
- **Quando:** o `sentry review` termina
- **Então:** o terminal mostra o topo do relatório e o caminho do arquivo completo, sem a matriz de casos

## Caso: sentry report continua mostrando o relatorio inteiro

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um relatório já gerado
- **Quando:** o `sentry report` roda
- **Então:** o terminal mostra o relatório completo, com a matriz de casos
- **Comportamento:** preservado

## Caso: erros de infraestrutura continuam visiveis no resumo

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma análise com erro de infraestrutura
- **Quando:** o `sentry review` termina
- **Então:** o resumo do terminal mostra os erros de infraestrutura
- **Comportamento:** preservado

## Caso: check do review resume avisos e classes nao aplicaveis

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma spec com mais de cinco classes não aplicáveis
- **Quando:** o `sentry review` roda a checagem
- **Então:** a saída traz uma linha com a contagem em vez de uma linha por classe

## Caso: check sozinho continua listando cada classe

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma spec com classes não aplicáveis
- **Quando:** o `sentry check` roda sozinho
- **Então:** cada classe aparece em uma linha
- **Comportamento:** preservado

## Caso: o check de todas as specs nao lista todos os nomes

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** mais de três specs
- **Quando:** o `sentry check all` roda
- **Então:** o rótulo mostra só a quantidade de specs

## Caso: muitas limitacoes viram uma contagem no resumo

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um relatório com mais de cinco limitações
- **Quando:** o `sentry review` termina
- **Então:** o resumo do terminal traz a contagem das limitações e não cada uma

## Caso: poucas limitacoes continuam no resumo

- **Requisito:** o que decide o veredito aparece primeiro e o resto vai para o fim
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um relatório com até cinco limitações, como uma spec inválida que a mudança não tocou
- **Quando:** o `sentry review` termina
- **Então:** o resumo do terminal mostra cada limitação
- **Comportamento:** preservado
