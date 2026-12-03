# Check sai com código 1 sem classe

## Prompt

O `sentry check` avisava a classe de equivalência que faltava mas saía com código 0, e o CI não percebia. Passa a sair com código 1. Os avisos de texto e de variável vêm de outros arquivos do projeto (roteiros, slides, manual) e apareciam misturados com a spec; passam a vir sob uma linha que diz isso.

## Caso: classe ausente faz o check sair com codigo 1

- **Requisito:** o check diz com o código de saída quando falta classe e separa os avisos do projeto
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma spec com um campo cujas classes de equivalência não estão todas cobertas
- **Quando:** o `sentry check` roda
- **Então:** ele avisa a classe que falta e sai com código 1

## Caso: matriz completa continua saindo com codigo 0

- **Requisito:** o check diz com o código de saída quando falta classe e separa os avisos do projeto
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma spec com todas as classes cobertas
- **Quando:** o `sentry check` roda
- **Então:** ele sai com código 0
- **Comportamento:** preservado

## Caso: avisos do projeto vem sob um titulo que diz que nao sao da spec

- **Requisito:** o check diz com o código de saída quando falta classe e separa os avisos do projeto
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um roteiro do projeto com um aviso de texto
- **Quando:** o `sentry check` roda
- **Então:** os avisos aparecem depois de uma linha que diz que são de outros arquivos e não da spec

## Caso: sem avisos do projeto nao aparece o titulo

- **Requisito:** o check diz com o código de saída quando falta classe e separa os avisos do projeto
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um projeto sem avisos de texto nem de variável
- **Quando:** o `sentry check` roda
- **Então:** a linha de título dos avisos do projeto não aparece
- **Comportamento:** preservado
