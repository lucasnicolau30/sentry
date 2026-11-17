# Senha do roteiro vem do ambiente

## Prompt

Decisão de segurança do Lucas: o Sentry não pode ser culpado de vazamento de senha. Com o login em todo vídeo de treinamento, a senha não pode ficar escrita no roteiro (`.sentry/training/<modulo>.json`). O valor de um passo `digitar` aceita `${NOME}`: o Sentry lê NOME do ambiente do processo ou, se faltar, do `.env` do projeto, só na hora de gravar. O `sentry check` recusa senha escrita à mão num campo de senha e avisa quando a variável não existe. A senha nunca é impressa, nem em erro.

Decisões de implementação: só o `valor` de `digitar` é expandido; a leitura do roteiro para manual, slides e prompt continua com o `${NOME}` literal; o ambiente do processo vence o `.env`; campo de senha é o que tem `password`, `passwd` ou `senha` no seletor; o valor de um campo de senha só pode ser feito de referências `${NOME}` (ou vazio).

## Caso: digitar usa o valor da variavel de ambiente

- **Requisito:** a senha vem do ambiente na hora de gravar
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um roteiro com `valor` igual a `${SENHA_DO_APP}` e a variável definida no ambiente
- **Quando:** o Sentry prepara o roteiro para gravar
- **Então:** o passo digita o valor da variável
- **Entrada:** `valor = ${SENHA_DO_APP}`

## Caso: variavel ausente do ambiente e lida do env do projeto

- **Requisito:** ambiente do processo ou, se faltar, o `.env` do projeto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** a variável só no `.env` do projeto, com aspas, `export` e comentários ao redor
- **Quando:** o Sentry prepara o roteiro para gravar
- **Então:** o passo digita o valor do `.env`, sem as aspas
- **Entrada:** `.env = SENHA_DO_APP="abc123"`

## Caso: ambiente do processo vence o env do projeto

- **Requisito:** o ambiente do processo vence o `.env`
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** a mesma variável com valores diferentes no ambiente e no `.env`
- **Quando:** o Sentry prepara o roteiro para gravar
- **Então:** vale o valor do ambiente
- **Entrada:** `SENHA_DO_APP = ambiente e .env`

## Caso: variavel indefinida para antes de gravar e nao mostra valor

- **Requisito:** erro claro antes de abrir o navegador
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um roteiro que usa `${SENHA_DO_APP}`, sem a variável no ambiente nem no `.env`
- **Quando:** `sentry training <modulo>` roda
- **Então:** o comando termina com erro que nomeia a variável e o passo, e nada é gravado
- **Entrada:** `SENHA_DO_APP = ausente`

## Caso: check recusa senha escrita a mao em campo de senha

- **Requisito:** `sentry check` recusa senha escrita à mão num campo de senha
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um passo `digitar` num seletor com `password` ou `senha` e um valor literal
- **Quando:** o roteiro é validado
- **Então:** o erro diz o passo e manda usar `${NOME}`, sem repetir o valor escrito
- **Entrada:** `valor = admin123`

## Caso: check aceita campo de senha com referencia

- **Requisito:** a referência a variável é o jeito aceito
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um passo `digitar` num campo de senha com `${SENHA_DO_APP}`, e outro com valor vazio
- **Quando:** o roteiro é validado
- **Então:** nenhum erro
- **Entrada:** `valor = ${SENHA_DO_APP}`

## Caso: campo que nao e de senha aceita valor literal

- **Requisito:** só o campo de senha é protegido; e-mail pode ser escrito
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um passo `digitar` num campo de e-mail com valor literal
- **Quando:** o roteiro é validado
- **Então:** nenhum erro
- **Entrada:** `valor = nome@empresa.com`

## Caso: check avisa quando a variavel nao esta definida

- **Requisito:** avisar quando a variável não existe, sem reprovar
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um roteiro com `${SENHA_DO_APP}` sem a variável no ambiente nem no `.env`
- **Quando:** `sentry check` roda
- **Então:** o aviso nomeia a variável e o passo, e o comando não reprova por isso
- **Entrada:** `SENHA_DO_APP = ausente`

## Caso: erro de gravacao nao revela a senha

- **Requisito:** a senha nunca é impressa, nem em erro
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** uma gravação que falha com uma mensagem que contém o valor da senha
- **Quando:** `sentry training <modulo>` roda
- **Então:** a mensagem mostrada troca o valor por `***`
- **Entrada:** `senha = valor lido do ambiente`

## Caso: manual e slides continuam com a referencia

- **Requisito:** a senha só existe na hora de gravar
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um roteiro com `${SENHA_DO_APP}` e a variável definida
- **Quando:** o roteiro é carregado para o manual e para os slides
- **Então:** o valor segue como `${SENHA_DO_APP}`, e o valor da variável não aparece em nada que o Sentry grava
- **Entrada:** `valor = ${SENHA_DO_APP}`
