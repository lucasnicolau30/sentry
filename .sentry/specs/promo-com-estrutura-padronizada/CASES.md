# Promo com estrutura padronizada

## Prompt

Padronizar o prompt do promo: o template do pacote passa a fixar a estrutura do vídeo (cenas, ordem, duração, resolução, uso do logo e do acento), para que todo projeto receba um promo com a mesma estrutura, mudando só a identidade do brand.md. O Sentry confere o .mp4 entregue (resolução e duração) e falha em vez de entregar um vídeo fora do padrão.

Decisões do Lucas: o template fixa as cinco cenas do brag-plan do Sentry, generalizadas (gancho, uso, fluxo, resultado, fecho), na mesma ordem em qualquer projeto. A duração é a que for preciso para vender o produto, no máximo 60 s, sem mínimo. O formato é 1920x1080. Quando a conferência falha, o comando termina com erro dizendo o que está fora do padrão e o vídeo reprovado não vai para `.sentry/video/` nem substitui o promo anterior. A conferência vale também para quem sobrescreve o template em `.sentry/prompts/`. Primeiro o promo; training e slides vêm depois.

## Campos

- **cenas**: lista — as cinco cenas que o template fixa, na ordem: gancho, uso, fluxo, resultado, fecho.
- **resolucao**: resolução — largura x altura do vídeo; só 1920x1080 vale.
- **duracao**: duração — em segundos; maior que zero e no máximo 60; exatamente 60 vale.
- **ffprobe_no_path**: booleano — se o `ffprobe` (que vem com o `ffmpeg`) é encontrado no PATH.

## Caso: template do promo em portugues fixa as cinco cenas na ordem

- **Requisito:** "o template do pacote passa a fixar a estrutura do vídeo (cenas, ordem)" — português
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** cenas/ordem-fixa
- **Dado:** o template padrão `promo.pt`
- **Quando:** o prompt do promo em português é montado
- **Então:** o texto traz as cinco cenas numeradas de 1 a 5, na ordem gancho, uso, fluxo, resultado e fecho
- **Entrada:** `cenas = promo.pt`

## Caso: template do promo em ingles fixa as mesmas cinco cenas

- **Requisito:** "o template do pacote passa a fixar a estrutura do vídeo (cenas, ordem)" — inglês
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** cenas/ordem-fixa
- **Dado:** o template padrão `promo.en`
- **Quando:** o prompt do promo em inglês é montado
- **Então:** o texto traz as mesmas cinco cenas, na mesma ordem, e continua pedindo todo texto em inglês
- **Entrada:** `cenas = promo.en`

## Caso: template fixa o formato e a duracao maxima do video

- **Requisito:** "fixar resolução, duração, uso do logo e do acento"
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** resolucao/valida
- **Dado:** os templates `promo.pt` e `promo.en`
- **Quando:** o prompt é montado
- **Então:** o texto pede 1920x1080, no máximo 60 segundos, e o logo e o acento do brand.md nas cenas, com os mesmos números que a conferência usa
- **Entrada:** `resolucao = 1920x1080`

## Caso: promo grava o video que esta no padrao

- **Requisito:** "o Sentry confere o .mp4 entregue" — caminho feliz
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** resolucao/valida
- **Dado:** um agente que entrega um .mp4 de 1920x1080 com 25 s
- **Quando:** `sentry promo` roda
- **Então:** o vídeo é gravado em `.sentry/video/promo-pt.mp4` e o comando termina com sucesso
- **Entrada:** `resolucao = 1920x1080`, `duracao = 25`

## Caso: promo aceita video de exatamente 60 segundos

- **Requisito:** "no máximo 60 s" — limite
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** duracao/limite
- **Dado:** um agente que entrega um .mp4 de 1920x1080 com 60 s
- **Quando:** `sentry promo` roda
- **Então:** o vídeo é gravado em `.sentry/video/`
- **Entrada:** `duracao = 60`

## Caso: promo recusa video com resolucao fora do padrao sem gravar

- **Requisito:** "falha em vez de entregar um vídeo fora do padrão" — resolução
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** resolucao/invalida
- **Dado:** um agente que entrega um .mp4 de 1280x720
- **Quando:** `sentry promo` roda
- **Então:** o comando termina com erro que cita 1280x720 e 1920x1080, e nada é gravado em `.sentry/video/`
- **Entrada:** `resolucao = 1280x720`

## Caso: promo recusa video com mais de 60 segundos sem gravar

- **Requisito:** "falha em vez de entregar um vídeo fora do padrão" — duração
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** duracao/acima-do-maximo
- **Dado:** um agente que entrega um .mp4 de 1920x1080 com 75 s
- **Quando:** `sentry promo` roda
- **Então:** o comando termina com erro que cita a duração de 75 s e o máximo de 60 s, e nada é gravado em `.sentry/video/`
- **Entrada:** `duracao = 75`

## Caso: promo recusa video que o ffprobe nao consegue ler

- **Requisito:** "falha em vez de entregar um vídeo fora do padrão" — arquivo ilegível
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** duracao/ilegivel
- **Dado:** um agente que entrega um arquivo .mp4 que o `ffprobe` não lê, ou que lê com duração zero
- **Quando:** `sentry promo` roda
- **Então:** o comando termina com erro dizendo que o vídeo não pôde ser conferido, e nada é gravado em `.sentry/video/`
- **Entrada:** `duracao = 0`

## Caso: video reprovado nao substitui o promo anterior

- **Requisito:** "o vídeo reprovado não vai para `.sentry/video/` nem substitui o promo anterior"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** resolucao/invalida
- **Dado:** um `promo-pt.mp4` já em `.sentry/video/` e um agente que entrega um vídeo de 1280x720
- **Quando:** `sentry promo` roda
- **Então:** o comando termina com erro e o `promo-pt.mp4` anterior continua intacto
- **Entrada:** `resolucao = 1280x720`

## Caso: promo para antes de acionar o agente quando falta o ffprobe

- **Requisito:** "falha em vez de entregar" sem gastar uma rodada do agente à toa
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** ffprobe_no_path/ausente
- **Dado:** um PATH sem o `ffprobe`
- **Quando:** `sentry promo` roda
- **Então:** o comando termina com erro dizendo que falta o `ffprobe`, com onde instalar, e o agente não é acionado
- **Entrada:** `ffprobe_no_path = falso`

## Caso: conferencia vale tambem para template sobrescrito pelo projeto

- **Requisito:** "todos que usarem o Sentry recebem resultados iguais": a conferência não depende do template
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** resolucao/invalida
- **Dado:** um `.sentry/prompts/promo.pt.md` do projeto e um agente que entrega um vídeo de 1280x720
- **Quando:** `sentry promo` roda
- **Então:** o comando termina com erro, como acontece com o template do pacote
- **Entrada:** `resolucao = 1280x720`

## Classes não aplicáveis

- **cenas/fora-de-ordem**: o template é um arquivo do pacote; a ordem fixa é o que o caso de contrato verifica.
- **duracao/zero-valido**: zero segundos não é um vídeo; é coberto como `duracao/ilegivel`.
