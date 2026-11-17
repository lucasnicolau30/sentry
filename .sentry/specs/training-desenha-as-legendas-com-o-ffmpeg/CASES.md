# Training desenha as legendas com o ffmpeg

## Prompt

As legendas do vídeo de treinamento eram desenhadas pelo agente (brag) e saíam diferentes de um vídeo para outro (tamanho, quebra de linha, posição); nada garantia que existissem. O Sentry deve desenhar as legendas ele mesmo, com o ffmpeg, a partir do roteiro que ele já grava: uma legenda por passo, sempre, idêntica em todo vídeo, só mudando as cores e a fonte do brand.md. Sem agente e sem gastar tokens.

Decisões do Lucas: legenda por ação é obrigatória e vale para todo vídeo de treinamento; o Sentry a desenha pelo fluxo, com o ffmpeg.

Decisões de implementação: o `sentry training` passa a montar o vídeo sozinho: grava o roteiro no Playwright, reduz a gravação para 1707x960, centraliza em cima de um fundo na cor do brand e desenha as legendas numa faixa de 120 px embaixo, separada por uma linha na cor de acento. Cada legenda fica na tela do início do seu passo até o início do próximo (a última, até o fim). O texto é o da `fala` do passo, em até duas linhas de 38 px (três linhas de 28 px se for longo). Cores: `cor_fundo`, `cor_texto` e `cor_acento` do brand.md, com padrões sem brand; fonte: `fonte_corpo`, procurada nas fontes instaladas, com Arial ou DejaVu Sans como reserva. O vídeo continua conferido (1920x1080 e duração da gravação até +5 s). O fluxo antigo, com o brag, fica disponível com `--agente`. Como não há agente para traduzir, `--lang` só nomeia o arquivo e avisa que o texto é o do roteiro. Passos marcados `"manual": false` também ganham legenda.

## Campos

- **legenda**: legenda — a fala de um passo, desenhada na faixa de baixo durante o passo.
- **faixa**: layout — faixa de 120 px embaixo, com a gravação reduzida a 1707x960 em cima; fixa em todo vídeo.
- **cores**: cores — fundo, texto e acento, vindos do brand.md (ou os padrões).
- **fonte**: fonte — a `fonte_corpo` do brand.md, procurada nas fontes instaladas.
- **ffmpeg**: ferramenta — o `ffmpeg` com o filtro `drawtext`, e o `ffprobe`, no PATH.

## Caso: training desenha uma legenda por passo na faixa fixa

- **Requisito:** "uma legenda por passo, sempre, idêntica em todo vídeo"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** faixa/fixa
- **Dado:** um roteiro com 3 passos gravados, dois deles marcados `"manual": false`
- **Quando:** o filtro do ffmpeg é montado
- **Então:** há exatamente uma legenda por passo, incluindo os de `"manual": false`, todas na faixa de 120 px embaixo, com a gravação em 1707x960 centralizada em cima e a linha de acento entre elas
- **Entrada:** `faixa = 1920x1080 com 120 px de legenda`

## Caso: legenda fica na tela ate o inicio do proximo passo

- **Requisito:** "uma legenda por passo" sem buracos entre as ações
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** legenda/continua
- **Dado:** passos que começam em 1,5 s, 6,0 s e 11,0 s numa gravação de 15 s
- **Quando:** o filtro do ffmpeg é montado
- **Então:** a legenda 1 vai de 1,5 s a 6,0 s, a 2 de 6,0 s a 11,0 s, e a última, de 11,0 s ao fim da gravação
- **Entrada:** `legenda = inicio de cada passo`

## Caso: legenda usa as cores e a fonte do brand

- **Requisito:** "só mudando as cores e a fonte do brand.md"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** cores/do-brand
- **Dado:** um brand.md com `cor_fundo`, `cor_texto`, `cor_acento` e `fonte_corpo` preenchidos
- **Quando:** o filtro do ffmpeg é montado
- **Então:** o fundo, o texto e a linha usam essas três cores, e a fonte é a procurada para `fonte_corpo`
- **Entrada:** `cores = brand.md completo`

## Caso: sem brand a legenda usa cores e fonte padrao

- **Requisito:** a legenda existe sempre, mesmo sem brand.md
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** cores/padrao
- **Dado:** um projeto sem brand.md
- **Quando:** o filtro do ffmpeg é montado
- **Então:** usa o fundo escuro, o texto claro e o acento padrão do Sentry, e uma fonte reserva do sistema
- **Entrada:** `cores = sem brand`

## Caso: texto longo quebra em linhas e reduz a fonte

- **Requisito:** "idêntica em todo vídeo": o texto sempre cabe na faixa
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** legenda/longa
- **Dado:** falas de 40, 120 e 260 caracteres
- **Quando:** o texto é quebrado para a faixa
- **Então:** a de 40 fica em uma linha de 38 px, a de 120 em duas linhas de 38 px, e a de 260 em três linhas de 28 px, sem passar da largura da faixa
- **Entrada:** `legenda = 40, 120, 260 caracteres`

## Caso: training nao aciona agente nem gasta tokens

- **Requisito:** "sem agente e sem gastar tokens"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** ffmpeg/presente
- **Dado:** um projeto sem o `claude` no PATH e sem a skill brag
- **Quando:** `sentry training <modulo>` roda
- **Então:** o vídeo sai em `.sentry/video/training-<modulo>-pt.mp4` sem nenhuma chamada ao agente
- **Entrada:** `ffmpeg = presente, agente = ausente`

## Caso: video final passa na conferencia e substitui o anterior

- **Requisito:** o vídeo continua conferido (1920x1080 e duração da gravação até +5 s)
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** faixa/fixa
- **Dado:** um vídeo anterior em `.sentry/video/` e uma montagem que dá 1920x1080 com a duração da gravação
- **Quando:** `sentry training <modulo>` roda
- **Então:** o vídeo novo substitui o anterior e o comando termina com sucesso
- **Entrada:** `faixa = 1920x1080`

## Caso: montagem fora do padrao nao grava nem substitui o anterior

- **Requisito:** continua valendo a conferência do vídeo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** faixa/invalida
- **Dado:** um vídeo anterior em `.sentry/video/` e uma montagem que sai com resolução diferente de 1920x1080
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro que cita as duas resoluções e o vídeo anterior continua intacto
- **Entrada:** `faixa = 1280x720`

## Caso: training para claro quando falta o ffmpeg ou o ffprobe

- **Requisito:** erro claro, sem gravar à toa
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** ffmpeg/ausente
- **Dado:** um PATH sem o `ffmpeg`, ou sem o `ffprobe`
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro dizendo o que falta e onde instalar, antes de abrir o navegador
- **Entrada:** `ffmpeg = ausente`

## Caso: training para claro quando o ffmpeg nao tem o filtro de texto

- **Requisito:** erro claro: sem o filtro `drawtext` não há legenda
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** ffmpeg/sem-drawtext
- **Dado:** um `ffmpeg` cuja lista de filtros não traz `drawtext`
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro dizendo que esse ffmpeg não desenha texto e sugerindo a versão completa, antes de gravar
- **Entrada:** `ffmpeg = sem drawtext`

## Caso: training para claro quando nao acha a fonte

- **Requisito:** erro claro em vez de legenda com a fonte errada às escondidas
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** fonte/ausente
- **Dado:** um sistema sem a `fonte_corpo` do brand.md nem as fontes reserva
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro dizendo qual fonte faltou e como resolver
- **Entrada:** `fonte = ausente`

## Caso: falha do ffmpeg vira erro claro sem deixar video parcial

- **Requisito:** erro claro, sem arquivo pela metade
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** ffmpeg/falha
- **Dado:** um `ffmpeg` que termina com código diferente de zero
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro que traz o fim da mensagem do ffmpeg, e não sobra vídeo parcial em `.sentry/video/`
- **Entrada:** `ffmpeg = falha`

## Caso: flag agente mantem o fluxo do brag

- **Requisito:** o fluxo com agente continua disponível
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** ffmpeg/presente
- **Dado:** um projeto com o agente e o brag instalados
- **Quando:** `sentry training <modulo> --agente` roda
- **Então:** o agente é acionado como antes, com o prompt do template `training`
- **Entrada:** `--agente`

## Caso: lang en avisa que a legenda usa o texto do roteiro

- **Requisito:** sem agente para traduzir, o idioma não pode enganar
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** legenda/continua
- **Dado:** um roteiro em português
- **Quando:** `sentry training <modulo> --lang en` roda
- **Então:** o vídeo sai como `training-<modulo>-en.mp4` e o comando avisa que as legendas usam o texto do roteiro
- **Entrada:** `--lang en`

## Caso: ffmpeg real desenha as legendas num video de teste

- **Requisito:** a legenda existe de verdade no arquivo, não só no comando
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** faixa/fixa
- **Dado:** um vídeo sintético de 6 s e dois passos, com o `ffmpeg` real
- **Quando:** o vídeo final é montado
- **Então:** sai um mp4 de 1920x1080 com a duração do original, e a faixa de baixo muda entre o quadro do passo 1 e o do passo 2
- **Entrada:** `faixa = 1920x1080 real`

## Classes não aplicáveis

- **cores/invalidas**: cor inválida no brand.md já é recusada pelo `check` e pela validação do brand antes da gravação.
- **legenda/vazia**: o roteiro exige `fala` não vazia em todo passo; é coberto pela validação do roteiro.
