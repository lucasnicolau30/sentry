# Init confere as dependências sem abrir outro programa

## Prompt

vamos arrumar essa demora: o init abre o pytest e o coverage so para saber se estao instalados

## Caso: a conferencia de dependencias nao abre outro processo

- **Requisito:** reduzir a demora sem perder a conferência
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o pytest e o coverage instalados
- **Quando:** as dependências são conferidas
- **Então:** os dois aparecem como instalados, com versão, sem abrir nenhum processo

## Caso: dependencia que nao carrega aparece como ausente

- **Requisito:** reduzir a demora sem perder a conferência
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um pacote que falha ao ser carregado
- **Quando:** as dependências são conferidas
- **Então:** ele aparece como ausente, sem derrubar o comando
