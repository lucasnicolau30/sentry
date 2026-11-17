# Training com estrutura padronizada

## Prompt

Padronizar o prompt do training: o template fixa a faixa de legenda e o formato do vídeo, e o Sentry confere o .mp4 entregue (1920x1080 e duração da gravação até +5 s) e falha em vez de gravar um vídeo fora do padrão.

Decisões do Lucas: o vídeo final é 1920x1080, com a legenda numa faixa fixa abaixo do quadro (fonte do corpo, cor de texto e cor de fundo do brand.md, uma legenda por passo, nos tempos da gravação), sem abertura nem encerramento. A duração do vídeo não pode ser menor que a da gravação (cortaria passos) nem passar de 5 s a mais. Quando a conferência falha, o comando termina com erro dizendo o que está fora do padrão, e o vídeo reprovado não vai para `.sentry/video/` nem substitui o treinamento anterior. A conferência vale também para quem sobrescreve o template em `.sentry/prompts/`. Segue a spec `promo-com-estrutura-padronizada`.

Decisão de implementação: a duração da gravação é medida pelo relógio do Sentry durante o Playwright, e o vídeo final é medido pelo `ffprobe`; por isso o limite inferior tem 1 s de margem de medida (gravação menos 1 s).

## Campos

- **resolucao**: resolução — largura x altura do vídeo; só 1920x1080 vale.
- **duracao**: duração — em segundos; vale de (duração da gravação menos 1) até (duração da gravação mais 5), os dois extremos incluídos.
- **ffprobe_no_path**: booleano — se o `ffprobe` (que vem com o `ffmpeg`) é encontrado no PATH.
- **faixa_de_legenda**: layout — a faixa fixa abaixo do quadro, que o template descreve.

## Caso: template do training fixa o formato e a faixa de legenda

- **Requisito:** "o template fixa a faixa de legenda e o formato do vídeo"
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** faixa_de_legenda/fixa
- **Dado:** o template padrão `training`
- **Quando:** o prompt do training é montado
- **Então:** o texto pede 1920x1080, a faixa de legenda de 120 px embaixo com a gravação reduzida e centralizada acima dela, a fonte do corpo e as cores de texto e de fundo do brand.md, uma legenda por passo, nenhuma abertura nem encerramento, e a duração da gravação com no máximo 5 s a mais
- **Entrada:** `faixa_de_legenda = training`

## Caso: training grava o video que esta no padrao

- **Requisito:** "o Sentry confere o .mp4 entregue" — caminho feliz
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** resolucao/valida
- **Dado:** uma gravação de 12,5 s e um agente que entrega um .mp4 de 1920x1080 com 14 s
- **Quando:** `sentry training <modulo>` roda
- **Então:** o vídeo é gravado em `.sentry/video/training-<modulo>-pt.mp4` e o comando termina com sucesso
- **Entrada:** `resolucao = 1920x1080`, `duracao = 14`

## Caso: training aceita os dois extremos da duracao

- **Requisito:** "duração da gravação até +5 s" — limites
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** duracao/limite
- **Dado:** uma gravação de 12,5 s e um agente que entrega 1920x1080 com 11,5 s (limite inferior) ou 17,5 s (limite superior)
- **Quando:** `sentry training <modulo>` roda
- **Então:** o vídeo é gravado em `.sentry/video/` nos dois casos
- **Entrada:** `duracao = 11.5`, `duracao = 17.5`

## Caso: training recusa video com resolucao fora do padrao sem gravar

- **Requisito:** "falha em vez de gravar um vídeo fora do padrão" — resolução
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** resolucao/invalida
- **Dado:** um agente que entrega um .mp4 de 1280x720
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro que cita 1280x720 e 1920x1080, e nada é gravado em `.sentry/video/`
- **Entrada:** `resolucao = 1280x720`

## Caso: training recusa video mais longo que a gravacao mais 5 segundos

- **Requisito:** "duração da gravação até +5 s" — acima do máximo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** duracao/acima-do-maximo
- **Dado:** uma gravação de 12,5 s e um agente que entrega 1920x1080 com 30 s
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro que cita os 30 s e o máximo de 17,5 s, e nada é gravado em `.sentry/video/`
- **Entrada:** `duracao = 30`

## Caso: training recusa video mais curto que a gravacao

- **Requisito:** "a duração não pode ser menor que a da gravação (cortaria passos)"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** duracao/abaixo-do-minimo
- **Dado:** uma gravação de 12,5 s e um agente que entrega 1920x1080 com 6 s
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro que cita os 6 s e o mínimo de 11,5 s, e nada é gravado em `.sentry/video/`
- **Entrada:** `duracao = 6`

## Caso: training recusa video que o ffprobe nao consegue ler

- **Requisito:** "falha em vez de gravar um vídeo fora do padrão" — arquivo ilegível
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** duracao/ilegivel
- **Dado:** um agente que entrega um arquivo .mp4 que o `ffprobe` não lê
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro dizendo que o vídeo não pôde ser conferido, e nada é gravado em `.sentry/video/`
- **Entrada:** `duracao = 0`

## Caso: video reprovado nao substitui o training anterior

- **Requisito:** "o vídeo reprovado não vai para `.sentry/video/` nem substitui o treinamento anterior"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** resolucao/invalida
- **Dado:** um `training-<modulo>-pt.mp4` já em `.sentry/video/` e um agente que entrega um vídeo de 1280x720
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro e o vídeo anterior continua intacto
- **Entrada:** `resolucao = 1280x720`

## Caso: training para antes de gravar quando falta o ffprobe

- **Requisito:** falhar sem gastar uma gravação nem uma rodada do agente à toa
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** ffprobe_no_path/ausente
- **Dado:** um PATH sem o `ffprobe`
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro dizendo que falta o `ffprobe`, com onde instalar, e nem a gravação nem o agente são acionados
- **Entrada:** `ffprobe_no_path = falso`

## Caso: conferencia do training vale tambem para template sobrescrito pelo projeto

- **Requisito:** "todos recebem resultados iguais": a conferência não depende do template
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** resolucao/invalida
- **Dado:** um `.sentry/prompts/training.md` do projeto e um agente que entrega um vídeo de 1280x720
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro, como acontece com o template do pacote
- **Entrada:** `resolucao = 1280x720`

## Classes não aplicáveis

- **faixa_de_legenda/variavel**: o layout é fixo por decisão; não há variação a testar.
- **duracao/zero-valido**: zero segundos não é um vídeo; é coberto como `duracao/ilegivel`.
