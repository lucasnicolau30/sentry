# Cobertura ausente diz o que fazer

## Prompt

Quando o arquivo de cobertura não existe, a análise dizia só "arquivo de cobertura ausente". Quem não conhece o Sentry não sabia que faltava declarar `[coverage]` no `sentry.toml` nem que o Vitest precisa do `@vitest/coverage-v8`. A mensagem passa a dizer a causa e o que fazer, com uma dica para Vitest, Jest e pytest. O adaptador continua devolvendo o mesmo texto: quem completa é a análise.

## Caso: sem coverage declarado a mensagem explica o que falta declarar

- **Requisito:** quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um projeto que não declara [coverage] e cujo comando de teste não gera cobertura
- **Quando:** a análise acusa o arquivo de cobertura ausente
- **Então:** a mensagem diz que o sentry.toml não declara [coverage] e pede o path e o format

## Caso: com coverage declarado a mensagem cita o caminho que a suite nao gerou

- **Requisito:** quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um [coverage] path declarado cujo arquivo não existe
- **Quando:** a análise acusa o arquivo de cobertura ausente
- **Então:** a mensagem cita o caminho e manda conferir se o comando de teste gera a cobertura nele

## Caso: com vitest a mensagem cita o pacote e as opcoes

- **Requisito:** quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um comando de teste do Vitest sem cobertura
- **Quando:** a análise acusa o arquivo de cobertura ausente
- **Então:** a mensagem cita @vitest/coverage-v8 e as opções --coverage e lcov

## Caso: com jest a mensagem cita as opcoes

- **Requisito:** quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um comando de teste do Jest sem cobertura
- **Quando:** a análise acusa o arquivo de cobertura ausente
- **Então:** a mensagem cita --coverage e --coverageReporters=lcov

## Caso: com pytest a mensagem fala do coverage py

- **Requisito:** quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um comando pytest que não gerou o arquivo de cobertura
- **Quando:** a análise acusa o arquivo de cobertura ausente
- **Então:** a mensagem manda conferir se o coverage está instalado, sem pedir [coverage]

## Caso: outro comando nao recebe dica de ferramenta

- **Requisito:** quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um comando de teste que não é Vitest, Jest nem pytest
- **Quando:** a análise acusa o arquivo de cobertura ausente
- **Então:** a mensagem não cita ferramenta nenhuma

## Caso: a mensagem continua comecando por arquivo de cobertura ausente

- **Requisito:** quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** qualquer caso de cobertura ausente
- **Quando:** a análise acusa o erro
- **Então:** o texto começa com `arquivo de cobertura ausente`
- **Comportamento:** preservado

## Caso: outro erro de cobertura nao e alterado

- **Requisito:** quando falta o arquivo de cobertura, a mensagem diz a causa e o que fazer
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um erro de formato de cobertura não reconhecido
- **Quando:** a análise acusa o erro
- **Então:** a mensagem fica como o adaptador a escreveu
- **Comportamento:** preservado
