# Caso sem teste ou com teste que não rodou barra a aprovação

## Prompt

caso declarado sem teste, ou com teste que nao rodou ou foi pulado, impede a aprovacao e o commit. excecao: o navegador pulado de proposito quando a mudanca nao afeta o site, que nao bloqueia

## Caso: caso sem teste reprova a analise

- **Requisito:** só aprovar caso cujo teste rodou e passou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um caso declarado sem nenhum teste ligado a ele
- **Quando:** a análise roda
- **Então:** o veredito é reprovado e o achado cita o caso

## Caso: teste de python pulado nao conta como coberto e reprova

- **Requisito:** só aprovar caso cujo teste rodou e passou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** o teste do caso está marcado para ser pulado
- **Quando:** a análise roda
- **Então:** o caso aparece como não executado e o veredito é reprovado

## Caso: teste de navegador pulado reprova

- **Requisito:** só aprovar caso cujo teste rodou e passou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** o teste de navegador do caso foi pulado pelo Playwright
- **Quando:** a análise roda
- **Então:** o caso aparece como não executado e o veredito é reprovado

## Caso: teste pulado de proposito nao bloqueia

- **Requisito:** só aprovar caso cujo teste rodou e passou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** a mudança não afeta o site e o navegador, ou parte dos testes de Python, não rodou de propósito
- **Quando:** a análise roda
- **Então:** os casos desses testes aparecem como não executados e o veredito não é reprovado por isso

## Caso: sem executar os testes nada e barrado por teste que nao rodou

- **Requisito:** só aprovar caso cujo teste rodou e passou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** a análise instantânea, sem rodar a suíte
- **Quando:** a análise roda
- **Então:** o caso sem teste ainda é apontado, mas teste que não rodou não bloqueia

## Caso: o relatorio diz qual caso ficou sem prova

- **Requisito:** só aprovar caso cujo teste rodou e passou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um caso sem teste e outro com teste pulado
- **Quando:** a análise roda
- **Então:** o relatório cita cada caso e o motivo

## Caso: o projeto pode afrouxar a regra pela politica de severidades

- **Requisito:** só aprovar caso cujo teste rodou e passou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** o sentry.toml declara outra severidade para o achado
- **Quando:** a análise roda
- **Então:** o veredito segue a política declarada
