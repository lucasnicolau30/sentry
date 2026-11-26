# Moldura única dos terminais

## Prompt

usa esse layout de terminal para todos os terminais. quero que o nome ao inves de ser so sentry la seja: ../.sentry/ em branco
qquero as bolinhas colocridas como eram
eu nao queria ele centralizado.. queria mais proximo as 3 bolinhas

## Caso: terminais da home usam a nova moldura com o nome da pasta

- **Requisito:** o layout do print nos terminais da home, com o nome ../.sentry/ em branco
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a home numa tela grande
- **Quando:** a página carrega
- **Então:** os terminais têm a moldura nova, as bolinhas coloridas e, logo ao lado delas, o nome ../.sentry/ em branco

## Caso: todos os terminais da documentação usam a nova moldura

- **Requisito:** o mesmo layout em todos os terminais
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** cada aba da documentação
- **Quando:** a página carrega
- **Então:** todo terminal tem a moldura nova, o nome em branco, e nenhum se chama só "sentry"
