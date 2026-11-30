# Caso só conta como coberto com o marcador exato

## Prompt

vamos corrigir a cobertura falsa: o caso so conta como testado quando o comentario tiver o nome exato dele. Diferenca de maiuscula ou acento continua aceita. Se houver apenas um nome parecido, o relatorio avisa que pode ser o teste daquele caso, mas o deixa como nao coberto

## Caso: o marcador com o nome do caso cobre mesmo sem acento e em maiusculas

- **Requisito:** diferença de maiúscula ou acento continua aceita
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um teste com o marcador do caso, em maiúsculas e sem acento
- **Quando:** a ligação entre caso e teste é calculada
- **Então:** o caso fica coberto por esse arquivo

## Caso: nome contido no nome de outro caso nao cobre

- **Requisito:** o caso só conta como testado com o nome exato
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** só o teste de um caso, cujo nome está contido no nome de um segundo caso
- **Quando:** a ligação é calculada para os dois
- **Então:** o primeiro fica coberto e o segundo fica sem teste

## Caso: nome de funcao parecido sem marcador nao cobre

- **Requisito:** sem comentário, não há cobertura adivinhada
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** uma função de teste com palavras do caso e nenhum marcador
- **Quando:** a ligação é calculada
- **Então:** o caso fica sem teste

## Caso: caso com marcador exato lista so os arquivos marcados

- **Requisito:** a evidência não mostra arquivo a mais
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um arquivo com o marcador do caso e outro com uma função de nome parecido
- **Quando:** a ligação é calculada
- **Então:** só o arquivo marcado é listado

## Caso: o relatorio aponta o teste parecido sem contar como coberto

- **Requisito:** o relatório avisa que pode ser o teste daquele caso
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um caso sem marcador e um teste de nome parecido
- **Quando:** o sentry run analisa a spec
- **Então:** o achado de cenário sem teste cita o arquivo parecido e a linha que deve ser escrita

## Caso: marcador com o nome pela metade escrito na mudanca e orfao

- **Requisito:** só o nome exato vale
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um marcador escrito nesta mudança com parte do nome de um caso
- **Quando:** a ligação é calculada
- **Então:** o marcador é apontado como sem caso correspondente
