# Agente com progresso, sem lixo e com gasto

## Prompt

Os comandos que acionam o agente (`promo`, `training --agent`, `slides --render`) ficavam mudos por minutos quando não havia terminal interativo, deixavam uma pasta para trás quando o brag demorava a soltá-la e não diziam quanto token gastaram. Passam a escrever um lembrete com o tempo e o último arquivo que o agente mexeu, a esperar mais antes de desistir da pasta e a mostrar os tokens e o custo, lidos da resposta em JSON do `claude -p`.

## Caso: sem terminal o spinner escreve um lembrete com o tempo e o ultimo arquivo

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma espera longa sem terminal interativo e uma função que diz o último arquivo que o agente mexeu
- **Quando:** o tempo do lembrete passa
- **Então:** uma linha nova traz o tempo decorrido e o último arquivo

## Caso: com terminal a animacao mostra o ultimo arquivo

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma espera num terminal interativo e uma função de detalhe
- **Quando:** a animação roda
- **Então:** a linha da animação traz o último arquivo

## Caso: sem lembrete o spinner continua com uma linha so

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma espera curta sem terminal interativo
- **Quando:** o bloco termina antes do lembrete
- **Então:** só a linha inicial foi escrita
- **Comportamento:** preservado

## Caso: o ultimo arquivo do brag aparece como caminho relativo

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** arquivos em brag-output e em brag-output com data
- **Quando:** o Sentry procura o último arquivo
- **Então:** o caminho relativo do mais recente

## Caso: o Sentry espera o brag soltar a pasta antes de desistir

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma pasta do brag que continua em uso
- **Quando:** o Sentry tenta levá-la
- **Então:** ele espera dez segundos ou mais entre as tentativas antes de desistir

## Caso: o gasto de tokens aparece com o agente padrao

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o agente padrão que responde em JSON com o uso
- **Quando:** o Sentry termina a chamada
- **Então:** uma linha diz os tokens de entrada e de saída e o custo

## Caso: agente declarado nao mostra gasto

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um agente declarado no sentry.toml
- **Quando:** o Sentry termina a chamada
- **Então:** a resposta continua sendo texto e nenhuma linha de gasto aparece
- **Comportamento:** preservado

## Caso: resposta que nao e json nao derruba

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o agente padrão que responde texto simples
- **Quando:** o Sentry termina a chamada
- **Então:** a resposta é lida como texto e nenhuma linha de gasto aparece
- **Comportamento:** preservado

## Caso: o comando mostra o gasto depois do video

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o agente que gastou tokens
- **Quando:** o `sentry promo` termina
- **Então:** o gasto aparece depois da linha do vídeo gerado

## Caso: o comando padrao pede a resposta em json

- **Requisito:** quem roda o agente vê o progresso, não fica lixo para trás e sabe quanto gastou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** a skill de slides instalada
- **Quando:** o Sentry monta o comando do agente padrão
- **Então:** o comando inclui `--output-format json`
