# training desenha as legendas com o ffmpeg

As legendas do vídeo de treinamento eram desenhadas pelo agente (brag) e saíam diferentes de um vídeo para outro (tamanho, quebra de linha, posição); nada garantia que existissem. O Sentry deve desenhar as legendas ele mesmo, com o ffmpeg, a partir do roteiro que ele já grava: uma legenda por passo, sempre, idêntica em todo vídeo, só mudando as cores e a fonte do brand.md. Sem agente e sem gastar tokens.
