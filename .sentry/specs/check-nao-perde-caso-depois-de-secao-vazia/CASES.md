# check não perde caso depois de seção vazia

## Prompt

arruma o check pf agr

## Campos

- **matriz**: arquivo — o `CASES.md` lido pelo `check`

## Caso: secao vazia nao engole o caso seguinte

- **Requisito:** o check lê todos os casos escritos
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** matriz/secao-vazia
- **Dado:** uma matriz com a seção `## Campos` vazia, seguida de um caso
- **Quando:** a matriz é lida
- **Então:** o caso aparece na leitura e nenhum campo é inventado
- **Entrada:** `matriz = Campos vazio`

## Caso: prompt vazio nao engole os campos

- **Requisito:** vale para qualquer seção vazia, e não só para os campos
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** matriz/secao-vazia
- **Dado:** uma matriz com a seção `## Prompt` vazia, seguida de `## Campos` e de um caso
- **Quando:** a matriz é lida
- **Então:** o prompt sai vazio, o campo e o caso continuam lidos
- **Entrada:** `matriz = Prompt vazio`
