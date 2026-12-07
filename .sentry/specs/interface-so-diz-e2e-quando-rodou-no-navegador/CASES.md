# Interface só diz e2e quando rodou no navegador

## Prompt

A dimensão interface e fluxo de usuário do relatório chamava de evidência de execução e2e todo caso de camada frontend, mesmo quando o teste rodava em jsdom, sem navegador (visto no HealthLink: 14 testes de jsdom viraram evidência e2e). Só pode dizer e2e o caso que rodou na suíte de navegador declarada em [e2e]; os outros são ditos teste de componente, sem navegador.

## Caso: caso de interface coberto sem navegador não é chamado de e2e

- **Requisito:** não chamar de e2e o teste que rodou sem navegador
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** casos de camada frontend cobertos por testes que não rodaram na suíte de navegador
- **Quando:** a dimensão interface e fluxo de usuário é calculada
- **Então:** a evidência diz "cobertos por teste de componente, sem navegador" e não cita e2e

## Caso: caso de interface coberto na suíte de navegador continua e2e

- **Requisito:** não chamar de e2e o teste que rodou sem navegador
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** casos de camada frontend cobertos por testes que rodaram na suíte de navegador
- **Quando:** a dimensão interface e fluxo de usuário é calculada
- **Então:** a evidência continua dizendo "com evidência de execução e2e"
- **Comportamento:** preservado

## Caso: interface com os dois tipos de teste diz quantos são de cada

- **Requisito:** não chamar de e2e o teste que rodou sem navegador
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** casos de camada frontend, uns cobertos na suíte de navegador e outros sem navegador
- **Quando:** a dimensão interface e fluxo de usuário é calculada
- **Então:** a evidência diz quantos casos têm evidência de navegador (e2e) e quantos foram cobertos por teste de componente

## Caso: o caso que rodou na suíte de navegador leva a evidência de navegador

- **Requisito:** não chamar de e2e o teste que rodou sem navegador
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um caso de interface cujo teste aparece no resultado da suíte de navegador
- **Quando:** os casos do relatório são montados
- **Então:** o caso leva uma evidência de fonte "navegador", e o caso de teste sem navegador não leva
