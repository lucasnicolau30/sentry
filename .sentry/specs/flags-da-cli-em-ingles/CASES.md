# Flags da CLI em inglês

## Prompt

As flags devem ser em inglês: `--fotos` vira `--photo`, `--tipo` vira `--type` e `--agente` vira `--agent`.
Os nomes antigos nunca saíram em versão publicada e não ficam como alternativa.

## Campos

Não há campos de entrada: a mudança é só no nome das flags.

## Caso: as flags em ingles sao aceitas

- **Requisito:** "as flags devem ser em ingles"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** o parser da CLI
- **Quando:** `manual --photo`, `slides --type promo` e `training --agent` são lidos
- **Então:** cada um liga a opção correspondente

## Caso: os nomes em portugues deixam de existir

- **Requisito:** "as flags devem ser em ingles", sem manter o nome antigo como alternativa
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** o parser da CLI
- **Quando:** `--fotos`, `--tipo` ou `--agente` são passados
- **Então:** o comando é recusado como argumento não reconhecido
