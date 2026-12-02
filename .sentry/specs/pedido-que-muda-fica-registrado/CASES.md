# Pedido que muda fica registrado

## Prompt

O PROMPT.md guarda só o primeiro pedido; os seguintes iam só para o texto dos casos. Quando o pedido muda, `sentry new <mesmo nome> --prompt "<novo pedido>"` acrescenta uma seção `Mudança de pedido` com a data, sem apagar o que já estava. O mesmo texto repetido não duplica.

## Caso: pedido novo e acrescentado sem apagar o primeiro

- **Requisito:** o PROMPT.md guarda todos os pedidos, não só o primeiro
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma spec que já tem o pedido original no PROMPT.md
- **Quando:** o `sentry new` roda de novo com `--prompt` e um pedido diferente
- **Então:** o PROMPT.md mantém o pedido original e ganha uma seção `Mudança de pedido` com a data e o texto novo

## Caso: mesmo pedido repetido nao duplica

- **Requisito:** o PROMPT.md guarda todos os pedidos, não só o primeiro
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma spec cujo PROMPT.md já tem o pedido
- **Quando:** o `sentry new` roda de novo com o mesmo texto
- **Então:** o PROMPT.md não muda
- **Comportamento:** preservado

## Caso: new sem prompt numa spec existente nao mexe

- **Requisito:** o PROMPT.md guarda todos os pedidos, não só o primeiro
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma spec que já tem PROMPT.md
- **Quando:** o `sentry new` roda só com o nome
- **Então:** o PROMPT.md não muda
- **Comportamento:** preservado

## Caso: o comando avisa que o pedido foi atualizado

- **Requisito:** o PROMPT.md guarda todos os pedidos, não só o primeiro
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma spec existente e um pedido novo
- **Quando:** o `sentry new` roda
- **Então:** a saída diz que o pedido foi atualizado no PROMPT.md
