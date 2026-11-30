# --spec só pode ser informada uma vez por comando

## Prompt

Duas specs no mesmo comando: se voce escrever --spec duas vezes, so a ultima e analisada e o Sentry nao avisa. avise que so pode uma por vez

## Caso: spec repetida no run e recusada com aviso

- **Requisito:** avisar que só pode uma spec por vez
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o comando run com --spec escrito duas vezes
- **Quando:** o comando é executado
- **Então:** nada é analisado e a mensagem diz que só pode uma spec por vez e cita --spec all

## Caso: spec repetida no review e no watch tambem e recusada

- **Requisito:** vale para todo comando que aceita --spec
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** os comandos review e watch com --spec escrito duas vezes
- **Quando:** os comandos são executados
- **Então:** os dois recusam com a mesma mensagem

## Caso: uma spec so continua aceita

- **Requisito:** o uso normal não muda
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** cada comando com --spec uma vez
- **Quando:** os argumentos são lidos
- **Então:** o nome da spec é lido normalmente
