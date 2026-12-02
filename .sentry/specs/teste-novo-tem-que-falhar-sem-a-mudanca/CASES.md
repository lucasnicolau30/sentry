# Teste novo tem que falhar sem a mudança

## Prompt

O teste de um caso novo ou alterado precisa falhar com o código de antes da mudança e passar depois. Se passa antes, não prova a mudança. Refatoração, que não muda o comportamento, declara Comportamento: preservado no caso. Só pytest no começo; navegador fica como não verificado. Bloqueia por padrão e o projeto pode baixar a severidade.

## Caso: teste que passava antes da mudanca reprova

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um caso novo cujo teste passa também com o código de antes
- **Quando:** a análise roda
- **Então:** o veredito é reprovado e o achado cita o caso

## Caso: teste que falhava antes e passa depois prova a mudanca

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um caso novo cujo teste falha com o código de antes e passa com o atual
- **Quando:** a análise roda
- **Então:** o veredito é aprovado e o caso conta como provado

## Caso: caso com comportamento preservado nao e cobrado

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um caso que declara `Comportamento: preservado` e cujo teste passa antes
- **Quando:** a análise roda
- **Então:** o Sentry não cobra a falha prévia e aprova
- **Comportamento:** preservado

## Caso: teste que a mudanca nao tocou nao e conferido

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um caso antigo cujo teste não foi alterado
- **Quando:** a análise roda
- **Então:** o Sentry não roda o teste contra o código de antes
- **Comportamento:** preservado

## Caso: teste que nao e de pytest fica como nao verificado

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um caso novo cujo teste é de outro runner, como o navegador
- **Quando:** a análise roda
- **Então:** o caso consta como não verificado e não bloqueia

## Caso: o relatorio diz quantos casos provaram a mudanca

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma análise com casos conferidos e não verificados
- **Quando:** a análise roda
- **Então:** o relatório traz a contagem e a base usada

## Caso: sem executar os testes ou no status nada e conferido

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** a análise instantânea, ou o status do projeto inteiro
- **Quando:** a análise roda
- **Então:** a falha prévia não é conferida
- **Comportamento:** preservado

## Caso: o projeto pode baixar a severidade da falha previa

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** o sentry.toml declara outra severidade para o achado
- **Quando:** a análise roda
- **Então:** o veredito segue a política declarada

## Caso: comportamento com valor invalido e recusado pelo check

- **Requisito:** só aprovar o teste que prova a mudança
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** um caso com `Comportamento: quase`
- **Quando:** a análise roda
- **Então:** o check aponta o valor inválido
