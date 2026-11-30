# Suíte em paralelo com a mesma cobertura

## Prompt

vamos arrumar essa demora: rodar os testes de python em paralelo sem mudar a cobertura medida

## Caso: a suite em paralelo leva a cobertura de todos os processos ao relatorio

- **Requisito:** reduzir a demora sem mudar o que é medido
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um comando de teste com pytest -n
- **Quando:** a suíte roda
- **Então:** as linhas executadas por qualquer processo aparecem no relatório

## Caso: dados que sobraram de outra execucao paralela nao entram na medicao

- **Requisito:** reduzir a demora sem mudar o que é medido
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um arquivo de cobertura que sobrou de outra rodada
- **Quando:** a suíte roda
- **Então:** ele é descartado antes da execução

## Caso: sem paralelo nada muda na medicao

- **Requisito:** reduzir a demora sem mudar o que é medido
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um comando de teste sem -n
- **Quando:** a suíte roda
- **Então:** a medição é a de antes e outros arquivos não são apagados
