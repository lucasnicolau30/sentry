# falha previa tambem no vitest

A prova de falha prévia (o teste novo tem de falhar com o código de antes da mudança) só existia para pytest; no Vitest o caso ficava 'não verificado' e um teste que já passava antes aprovava a mudança sem provar nada. Para teste de Vitest (ts, tsx, js) cujo caso a mudança escreveu ou alterou, o Sentry roda o arquivo de teste contra a base num diretório temporário, com o node_modules do projeto ligado, e lê o resultado pelo JUnit: falhou na base prova, passou na base reprova com test-passed-before, e o que não dá para rodar fica não verificado.
