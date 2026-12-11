# Manual com links entre seções

## Prompt

No PDF do manual, uma seção deve poder citar outra com um link clicável; a sintaxe é [texto](#modulo). Link para módulo que não existe é erro.

## Campos

- **alvo_do_link**: texto — o módulo de uma seção do manual, depois do `#` em `[texto](#modulo)`

## Caso: link para outra seção leva à página dela

- **Requisito:** a seção cita outra com um link clicável
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** alvo_do_link/valido
- **Dado:** duas seções, e o texto da primeira tem `[a segunda](#modulo2)`
- **Quando:** o PDF do manual é montado
- **Então:** o PDF tem um link interno que leva à página da segunda seção
- **Entrada:** `alvo_do_link = modulo2`

## Caso: link para seção que não existe é recusado

- **Requisito:** link para módulo que não existe é erro
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** alvo_do_link/inexistente
- **Dado:** uma seção com `[x](#nao-existe)` e nenhuma seção com esse módulo
- **Quando:** `ligacoes_quebradas` lê as seções
- **Então:** devolve a seção de origem e o alvo `nao-existe`
- **Entrada:** `alvo_do_link = nao-existe`

## Classes não aplicáveis

- **alvo_do_link/vazio**: `[texto](#)` não casa com a sintaxe e fica como texto comum
- **alvo_do_link/tamanho-maximo-excedido**: o módulo é o nome de um arquivo de seção, sem limite próprio
- **alvo_do_link/caracteres-especiais**: a sintaxe só aceita letras, números, `-`, `_` e `.`; o resto fica como texto comum
