# Slides com estrutura padronizada

## Prompt

Padronizar o prompt dos slides: o template fixa o layout por tipo de slide (capa, passo, fecho) com o logo na capa e no fecho, e o Sentry confere o HTML do agente (um slide por item do deck e palco 1920x1080) antes de exportar o PDF, falhando em vez de gerar um PDF fora do padrão.

Decisões do Lucas: o layout por tipo vale para todo projeto, só a identidade muda: capa com o logo, o título grande e o subtítulo; passo com o número grande na cor de acento, o título e o corpo curto; fecho com a frase final, o próximo passo e o logo. O Sentry confere dois pontos no HTML: o número de slides é exatamente o do deck (a capa, um por passo do bloco `:::passos` e um por `## Título`, o fechamento incluído) e o palco mede 1920x1080. Não confere as cores. Se algo não bater, o comando termina com erro dizendo o que está fora do padrão e nenhum PDF é gerado. A conferência vale também para quem sobrescreve o template em `.sentry/prompts/`. Segue as specs `promo-com-estrutura-padronizada` e `training-com-estrutura-padronizada`.

## Campos

- **slides_do_html**: contagem — o número de `class="slide"` no HTML; tem de ser igual a 1 mais os passos do bloco `:::passos` mais os `## Título` do deck.
- **palco**: resolução — largura x altura do slide ativo com a janela em 1920x1080; só 1920x1080 vale.
- **layout**: layout — o layout por tipo de slide que o template descreve: capa, passo e fecho.

## Caso: template dos slides fixa o layout por tipo e o logo na capa e no fecho

- **Requisito:** "o template fixa o layout por tipo de slide (capa, passo, fecho) com o logo na capa e no fecho"
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** layout/fixo
- **Dado:** o template padrão `slides`
- **Quando:** o prompt dos slides é montado
- **Então:** o texto descreve a capa (logo, título grande, subtítulo), o slide de passo (número grande na cor de acento, título e corpo curto) e o fecho (frase final, próximo passo e logo), e mantém o que já pedia: palco de 1920x1080, identidade do brand.md e o HTML exatamente no caminho de saída
- **Entrada:** `layout = slides`

## Caso: slides grava o PDF quando o HTML esta no padrao

- **Requisito:** "o Sentry confere o HTML do agente" — caminho feliz
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** slides_do_html/igual-ao-deck
- **Dado:** um deck com a capa, 2 passos e o fechamento, e um agente que entrega um HTML com 4 slides num palco de 1920x1080
- **Quando:** `sentry slides <modulo> --render` roda
- **Então:** o HTML e o PDF são gravados e o comando termina com sucesso
- **Entrada:** `slides_do_html = 4`, `palco = 1920x1080`

## Caso: slides conta tambem os slides extras escritos a mao

- **Requisito:** "um slide por item do deck (capa, um por passo, um por `##`)"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** slides_do_html/igual-ao-deck
- **Dado:** um deck com a capa, 2 passos, um `## Extra` e o fechamento (5 slides), e um agente que entrega um HTML com 4 slides
- **Quando:** `sentry slides <modulo> --render` roda
- **Então:** o comando termina com erro que cita os 4 slides do HTML e os 5 do deck, e nenhum PDF é gerado
- **Entrada:** `slides_do_html = 4`

## Caso: slides recusa HTML com slides a menos sem gerar o PDF

- **Requisito:** "falhando em vez de gerar um PDF fora do padrão" — faltam slides
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** slides_do_html/menor-que-o-deck
- **Dado:** um deck de 4 slides e um agente que entrega um HTML com 3
- **Quando:** `sentry slides <modulo> --render` roda
- **Então:** o comando termina com erro que cita os 3 slides do HTML e os 4 do deck, e nenhum PDF é gerado
- **Entrada:** `slides_do_html = 3`

## Caso: slides recusa HTML com slides a mais sem gerar o PDF

- **Requisito:** "falhando em vez de gerar um PDF fora do padrão" — sobram slides
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** slides_do_html/maior-que-o-deck
- **Dado:** um deck de 4 slides e um agente que entrega um HTML com 6
- **Quando:** `sentry slides <modulo> --render` roda
- **Então:** o comando termina com erro que cita os 6 slides do HTML e os 4 do deck, e nenhum PDF é gerado
- **Entrada:** `slides_do_html = 6`

## Caso: slides recusa HTML com palco fora de 1920x1080 sem gerar o PDF

- **Requisito:** "o palco mede 1920x1080"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** palco/invalido
- **Dado:** um agente que entrega um HTML com o número certo de slides e um palco de 1280x720
- **Quando:** `sentry slides <modulo> --render` roda
- **Então:** o comando termina com erro que cita 1280x720 e 1920x1080, e nenhum PDF é gerado
- **Entrada:** `palco = 1280x720`

## Caso: html reprovado nao deixa PDF de rodada anterior

- **Requisito:** "nenhum PDF é gerado" quando o HTML está fora do padrão
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** palco/invalido
- **Dado:** um PDF de uma rodada anterior em `.sentry/slides/` e um agente que entrega um HTML com o palco errado
- **Quando:** `sentry slides <modulo> --render` roda
- **Então:** o comando termina com erro e não sobra PDF algum no caminho de saída, para ninguém tomar o antigo pelo novo
- **Entrada:** `palco = 1280x720`

## Caso: conferencia dos slides vale tambem para template sobrescrito pelo projeto

- **Requisito:** "todos recebem resultados iguais": a conferência não depende do template
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** slides_do_html/menor-que-o-deck
- **Dado:** um `.sentry/prompts/slides.md` do projeto e um agente que entrega um HTML com slides a menos
- **Quando:** `sentry slides <modulo> --render` roda
- **Então:** o comando termina com erro, como acontece com o template do pacote
- **Entrada:** `slides_do_html = 1`

## Classes não aplicáveis

- **layout/variavel**: o layout é fixo por decisão; não há variação a testar.
