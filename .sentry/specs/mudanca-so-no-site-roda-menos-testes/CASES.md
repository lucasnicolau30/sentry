# Mudança só no site roda menos testes

## Prompt

vamos arrumar essa demora: mudanca so no site nao precisa rodar a suite de python inteira

## Caso: mudanca so no site roda so os testes de python que leem o site

- **Requisito:** reduzir a demora sem esconder o que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** o projeto declara quais testes leem o site e só o site mudou
- **Quando:** a análise roda com testes
- **Então:** só esses testes de Python rodam, a cobertura global não é informada e a mudança comprovada é aprovada

## Caso: sem a lista declarada a suite inteira continua rodando

- **Requisito:** reduzir a demora sem esconder o que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um projeto sem a lista
- **Quando:** só o site muda
- **Então:** a suíte inteira roda, como antes

## Caso: lista que nao encontra arquivo nenhum roda a suite inteira

- **Requisito:** reduzir a demora sem esconder o que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma lista que não casa com nenhum arquivo
- **Quando:** só o site muda
- **Então:** a suíte inteira roda

## Caso: mudanca com python roda a suite inteira mesmo com a lista

- **Requisito:** reduzir a demora sem esconder o que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** mudaram o site e um arquivo Python
- **Quando:** a análise roda
- **Então:** a suíte inteira roda

## Caso: falha num teste que le o site reprova

- **Requisito:** reduzir a demora sem esconder o que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** a mudança quebra um teste que lê o site
- **Quando:** a análise roda
- **Então:** o veredito é reprovado

## Caso: o relatorio diz que a suite de python rodou em parte

- **Requisito:** reduzir a demora sem esconder o que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma execução parcial
- **Quando:** o relatório é gravado
- **Então:** ele diz que só os testes que leem o site rodaram e que o restante não rodou

## Caso: execucao parcial nao e reaproveitada como completa

- **Requisito:** reduzir a demora sem esconder o que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** uma execução parcial registrada
- **Quando:** outra análise procura uma execução completa para reaproveitar
- **Então:** a parcial não serve
