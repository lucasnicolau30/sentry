# promo e training nao falham quando o brag deixa pasta em uso

No Windows, o sentry promo e o sentry training gravam o .mp4 em .sentry/video/ e depois travam ao levar o resto da pasta do brag (brag-output/composition) com PermissionError: [WinError 32] o arquivo já está sendo usado por outro processo (um node do brag ainda aberto). O comando termina com traceback e código 1 embora o vídeo esteja pronto. Corrigir: tentar de novo e, se continuar em uso, avisar o que ficou em brag-output/ sem derrubar o comando.
