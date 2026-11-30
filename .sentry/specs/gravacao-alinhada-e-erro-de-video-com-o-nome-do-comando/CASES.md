# Gravação alinhada e erro de vídeo com o nome do comando

## Prompt

Duas falhas reais do training: (1) a gravação do Playwright às vezes sai 11 a 19 s mais curta que o relógio dos passos, o que desalinha as legendas e faz a conferência recusar o vídeo; a primeira gravação depois de subir o app falhou duas vezes e a seguinte passou. (2) a mensagem de vídeo fora do padrão diz "gerado pelo agente" mesmo quando não há agente, porque `conferir_video` é compartilhada pelo promo e pelo training.

Decisões do Lucas: grava de novo uma vez quando a gravação diverge do relógio; a mensagem de erro nomeia o comando que gerou o vídeo.

Decisões de implementação: logo depois de gravar, o Sentry mede o `.webm` com o ffprobe e compara com o tempo que os passos levaram; se a diferença passa de 1,5 s, avisa e grava de novo, uma vez; se a segunda gravação também diverge, o comando para dizendo as duas medidas e que as legendas ficariam fora de sincronia. Vale para o `training` com e sem `--agent`. A mensagem de vídeo fora do padrão começa por "o vídeo do promo" ou "o vídeo do treinamento".

## Caso: gravacao que bate com o relogio nao e repetida

- **Requisito:** só repete quando a gravação diverge
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma gravação cujo vídeo difere do relógio dos passos em menos de 1,5 s
- **Quando:** `sentry training <modulo>` roda
- **Então:** grava uma vez só e o vídeo sai normalmente
- **Entrada:** `diferenca = 0,5 s`

## Caso: gravacao mais curta que o relogio e repetida uma vez

- **Requisito:** grava de novo uma vez quando a gravação diverge do relógio
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** uma primeira gravação 11 s mais curta que o relógio e uma segunda correta
- **Quando:** `sentry training <modulo>` roda
- **Então:** avisa que vai gravar de novo, usa a segunda gravação e o vídeo sai normalmente
- **Entrada:** `diferenca = 11 s, depois 0 s`

## Caso: gravacao que continua divergindo para com erro claro

- **Requisito:** sem legenda fora de sincronia
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** duas gravações seguidas 11 s mais curtas que o relógio
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro que traz as duas medidas e diz que as legendas ficariam fora de sincronia, e o vídeo anterior continua intacto
- **Entrada:** `diferenca = 11 s, duas vezes`

## Caso: a repeticao vale tambem com o agente

- **Requisito:** o mesmo desalinhamento acontece nos dois fluxos
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** uma primeira gravação desalinhada e uma segunda correta
- **Quando:** `sentry training <modulo> --agent` roda
- **Então:** grava de novo antes de acionar o agente, e o agente só recebe a segunda gravação
- **Entrada:** `--agent, diferenca = 11 s, depois 0 s`

## Caso: erro de video do promo nomeia o promo

- **Requisito:** a mensagem nomeia o comando que gerou o vídeo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um vídeo do promo fora do padrão
- **Quando:** `sentry promo` roda
- **Então:** o erro começa por "o vídeo do promo" e não fala em agente
- **Entrada:** `resolucao = 1280x720`

## Caso: erro de video do training nomeia o treinamento

- **Requisito:** a mensagem nomeia o comando que gerou o vídeo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um vídeo de treinamento fora do padrão, com e sem `--agent`
- **Quando:** `sentry training <modulo>` roda
- **Então:** o erro começa por "o vídeo do treinamento" e não fala em agente
- **Entrada:** `resolucao = 1280x720`

## Caso: video final aceita a mesma tolerancia da gravacao alinhada

- **Requisito:** a conferência do vídeo final não pode ser mais rígida que o alinhamento da gravação
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma gravação aceita pelo alinhamento (diferença de 1,2 s para o relógio) e um vídeo final 1,2 s mais curto que o relógio
- **Quando:** `sentry training <modulo>` roda
- **Então:** o vídeo final passa na conferência de duração e substitui o anterior
- **Entrada:** `diferenca = 1,2 s`
