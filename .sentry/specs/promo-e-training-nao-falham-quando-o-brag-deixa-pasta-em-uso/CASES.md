# Promo e training não falham quando o brag deixa pasta em uso

## Prompt

No Windows, o sentry promo e o sentry training gravam o .mp4 em .sentry/video/ e depois travam ao levar o resto da pasta do brag (brag-output/composition) com PermissionError: [WinError 32] o arquivo já está sendo usado por outro processo (um node do brag ainda aberto). O comando termina com traceback e código 1 embora o vídeo esteja pronto. Corrigir: tentar de novo e, se continuar em uso, avisar o que ficou em brag-output/ sem derrubar o comando.

Decisões do Lucas: corrigir pelo fluxo do Sentry. Decisão de implementação: cada item que o brag deixou é movido com até 3 tentativas, 1 s entre elas; o que continuar em uso fica onde está e o comando avisa, com o nome do que ficou e o que fazer, e termina com sucesso, porque o vídeo já foi conferido e gravado. O aviso é explícito, não é um fallback silencioso. O que não está em uso é levado mesmo quando outro item fica. Vale para o `promo` e para o `training`, que compartilham a mesma limpeza.

## Campos

- **item_do_brag**: item — cada arquivo ou pasta que o brag deixou em `brag-output/`, ao lado do vídeo (composição, texto de divulgação).
- **tentativas**: contagem — quantas vezes o Sentry tenta mover um item em uso antes de desistir; são 3.

## Caso: promo grava o video e avisa o que ficou quando a pasta do brag esta em uso

- **Requisito:** "se continuar em uso, avisar o que ficou em brag-output/ sem derrubar o comando" — promo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** item_do_brag/em-uso
- **Dado:** um agente que entrega o vídeo e deixa `brag-output/composition`, e um sistema que recusa mover essa pasta com PermissionError sempre
- **Quando:** `sentry promo` roda
- **Então:** o comando termina com sucesso, o vídeo está em `.sentry/video/promo-pt.mp4`, o aviso cita `composition` e `brag-output`, e a pasta continua em `brag-output/`
- **Entrada:** `item_do_brag = composition (em uso)`

## Caso: training grava o video e avisa o que ficou quando a pasta do brag esta em uso

- **Requisito:** "se continuar em uso, avisar o que ficou em brag-output/ sem derrubar o comando" — training
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** item_do_brag/em-uso
- **Dado:** um agente que entrega o vídeo do treinamento e deixa `brag-output/composition`, e um sistema que recusa mover essa pasta com PermissionError sempre
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com sucesso, o vídeo está em `.sentry/video/training-<modulo>-pt.mp4` e o aviso cita `composition`
- **Entrada:** `item_do_brag = composition (em uso)`

## Caso: sentry tenta de novo e leva tudo quando o uso passa

- **Requisito:** "tentar de novo"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** item_do_brag/liberado-na-tentativa
- **Dado:** uma pasta do brag que recusa ser movida nas 2 primeiras tentativas e é liberada na 3ª
- **Quando:** `sentry promo` roda
- **Então:** a pasta chega a `.sentry/video/composition`, nenhum aviso aparece e `brag-output/` some
- **Entrada:** `tentativas = 3`

## Caso: sentry desiste depois de tres tentativas

- **Requisito:** "tentar de novo" com limite, para o comando não travar
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** item_do_brag/em-uso
- **Dado:** uma pasta do brag que recusa ser movida sempre
- **Quando:** `sentry promo` roda
- **Então:** o Sentry tenta mover a pasta exatamente 3 vezes e só então avisa
- **Entrada:** `tentativas = 3`

## Caso: item em uso nao impede que os outros sejam levados

- **Requisito:** "avisar o que ficou" — só o que ficou
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** item_do_brag/em-uso
- **Dado:** um agente que deixa `composition` (em uso) e `share-copy.txt`
- **Quando:** `sentry promo` roda
- **Então:** `share-copy.txt` está em `.sentry/video/`, `composition` ficou em `brag-output/`, e o aviso cita só `composition`
- **Entrada:** `item_do_brag = composition (em uso), share-copy.txt (livre)`

## Caso: composicao antiga em uso no destino tambem vira aviso

- **Requisito:** "sem derrubar o comando": o item do destino que será substituído também pode estar em uso
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** item_do_brag/destino-em-uso
- **Dado:** uma `.sentry/video/composition` de rodada anterior que o sistema recusa apagar com PermissionError, e uma composição nova em `brag-output/`
- **Quando:** `sentry promo` roda
- **Então:** o comando termina com sucesso, o vídeo novo está gravado e o aviso cita `composition`
- **Entrada:** `item_do_brag = composition (destino em uso)`

## Classes não aplicáveis

- **item_do_brag/inexistente**: o Sentry só move o que listou na pasta do brag; um item que sumiu entre a listagem e o movimento cai no mesmo tratamento do item em uso.
