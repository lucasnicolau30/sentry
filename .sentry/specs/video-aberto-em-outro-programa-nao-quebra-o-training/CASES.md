# Vídeo aberto em outro programa não quebra o training

## Prompt

No Windows, se o vídeo anterior (`.sentry/video/training-<modulo>-pt.mp4`) está aberto num player, o training grava tudo e quebra com PermissionError e traceback ao substituir o arquivo. Deve dar erro claro dizendo para fechar o arquivo.

Decisão de implementação: o erro nomeia o arquivo, diz que ele está aberto em outro programa e pede para fechá-lo e rodar de novo; o vídeo anterior continua como estava.

## Caso: video anterior aberto em outro programa da erro claro

- **Requisito:** erro claro em vez de traceback
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um vídeo anterior em `.sentry/video/` que o sistema não deixa substituir porque outro programa o mantém aberto
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro que nomeia o arquivo e pede para fechá-lo, sem traceback, e o vídeo anterior continua intacto
- **Entrada:** `arquivo = travado`
