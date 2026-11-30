# Training não recarrega a página de abertura

## Prompt

Os dois primeiros segundos do vídeo de treinamento mostram a tela de login, cortam e voltam para ela. Causa: o `gravar` abre a `base` antes dos passos e o primeiro passo do roteiro (`ir /`) abre a mesma página de novo, recarregando a animação de entrada; além disso a faixa de legenda fica vazia até o início do passo 1. Decisão do Lucas: o `ir` inicial não é necessário.

Decisões de implementação: um `ir` que é o primeiro passo e aponta para a própria `base` não navega, porque a página já está aberta (o passo continua valendo para o tempo e a legenda); qualquer outro `ir` navega como antes, inclusive um `ir` para a base mais adiante; o passo 1 passa a começar no instante 0, então a legenda aparece desde o primeiro quadro.

## Caso: primeiro passo ir para a propria base nao recarrega a pagina

- **Requisito:** o `ir` inicial não é necessário
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um primeiro passo `ir "/"` numa base `http://app:3000`, e a página já aberta pelo `gravar`
- **Quando:** o passo é executado
- **Então:** o navegador não é mandado para nenhuma página
- **Entrada:** `ir = /`

## Caso: ir para outra pagina no primeiro passo ainda navega

- **Requisito:** só o `ir` redundante deixa de navegar
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um primeiro passo `ir "/login"` numa base `http://app:3000`
- **Quando:** o passo é executado
- **Então:** o navegador vai para `http://app:3000/login`
- **Entrada:** `ir = /login`

## Caso: primeiro passo ir para a pagina em que a base terminou nao recarrega

- **Requisito:** o `ir` inicial não é necessário, mesmo quando a base redireciona
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** uma base `http://app:3000` que redireciona para `http://app:3000/login` e um primeiro passo `ir "/login"`
- **Quando:** o passo é executado
- **Então:** o navegador não é mandado para nenhuma página
- **Entrada:** `ir = /login, pagina = /login`

## Caso: ir para a base depois do primeiro passo navega

- **Requisito:** o `ir` continua servindo para trocar de página no meio do roteiro
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um `ir "/"` que não é o primeiro passo
- **Quando:** o passo é executado
- **Então:** o navegador vai para a base
- **Entrada:** `ir = /, passo 3`

## Caso: gravacao real abre a pagina inicial uma vez so

- **Requisito:** sem o corte e a animação de entrada repetida
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um app local e um roteiro cujo primeiro passo é `ir "/"`
- **Quando:** o roteiro é gravado no navegador
- **Então:** o app recebe um único pedido da página inicial
- **Entrada:** `primeiro passo = ir /`

## Caso: legenda do primeiro passo comeca no instante zero

- **Requisito:** legenda desde o primeiro quadro
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma gravação com a página parada antes do primeiro passo
- **Quando:** os instantes dos passos são marcados
- **Então:** o passo 1 começa em 0 s e os seguintes em sequência, sem buraco
- **Entrada:** `passo 1 = 0 s`
