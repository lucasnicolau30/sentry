# Slides promocionais

## Prompt

Slides do Sentry: criar slides promocionais (deck promo, a partir do briefing .sentry/promo.md e do brand.md) além dos de ensino, (as fotos ficaram só no manual).

## Campos

- **tipo_do_deck**: enum — `ensino` (padrão) ou `promo`

## Caso: esqueleto promocional tem a estrutura fixa

- **Requisito:** criar slides promocionais
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** tipo_do_deck/promo
- **Dado:** um módulo sem deck
- **Quando:** `sentry slides <módulo> --type promo` roda sem `--render`
- **Então:** `.sentry/slides/<módulo>-promo.md` nasce com capa, Problema, Solução, Prova e Chamada, sem bloco de passos
- **Entrada:** `tipo_do_deck = promo`

## Caso: o deck de ensino continua o mesmo

- **Requisito:** não quebrar os slides de ensino
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** tipo_do_deck/ensino
- **Dado:** um módulo com roteiro
- **Quando:** `sentry slides <módulo>` roda sem `--type`
- **Então:** o deck é `.sentry/slides/<módulo>.md`, com o bloco de passos, como antes
- **Entrada:** `tipo_do_deck = ensino`

## Caso: tipo desconhecido é recusado

- **Requisito:** só dois tipos de deck
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** tipo_do_deck/invalido
- **Dado:** qualquer módulo
- **Quando:** o tipo pedido é `curso`
- **Então:** erro claro que lista `ensino` e `promo`, e nenhum arquivo é criado
- **Entrada:** `tipo_do_deck = curso`

## Caso: prompt promocional usa o briefing

- **Requisito:** o conteúdo promo vem do briefing e do brand.md
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** tipo_do_deck/promo
- **Dado:** um `.sentry/promo.md` com texto
- **Quando:** o prompt do render promo é montado
- **Então:** ele traz o briefing e o deck promo, e não o texto de passos de ensino
- **Entrada:** `tipo_do_deck = promo`

## Classes não aplicáveis

- **tipo_do_deck/vazio**: sem `--type` vale o padrão `ensino`, coberto pelo caso de ensino.
- **tipo_do_deck/tamanho-maximo-excedido**: valor de enum fechado; qualquer texto fora dele cai em `invalido`.
- **tipo_do_deck/caracteres-especiais**: idem, cai em `invalido`.
