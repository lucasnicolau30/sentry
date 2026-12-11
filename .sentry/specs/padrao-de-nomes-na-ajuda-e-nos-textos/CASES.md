# Padrão de nomes na ajuda e nos textos

## Prompt

A ajuda do comando, as mensagens de erro, os modelos que o init grava, o README e o site usam o mesmo padrão do manual: placeholder em MAIÚSCULA (NOME, MODULO, TIPO, NOME,NOME) e nome literal de exemplo só em exemplo, sempre do mesmo conjunto (specs cadastro e login, task redesign-tela, módulo pagamento, branch feature/login). Sem <slug>, <nome>, <task> nem A,B,C.

## Campos

- **placeholder_de_exemplo**: termo — o marcador que diz "aqui vai um valor seu" (NOME, MODULO, TIPO, NOME,NOME, IDIOMA), escrito em MAIÚSCULA e sem sinais de menor e maior.

## Caso: a ajuda de cada comando mostra o placeholder em maiúscula

- **Requisito:** quem lê a ajuda vê o mesmo marcador que o manual usa
- **Camada:** integração
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** placeholder_de_exemplo/valido
- **Dado:** os subcomandos new, check, run, review, archive, training, manual, slides e prompts
- **Quando:** o usuário pede a ajuda de cada um com -h
- **Então:** o uso traz NOME, MODULO ou TIPO em maiúscula, e o archive traz [--specs NOME,NOME]
- **Entrada:** `placeholder_de_exemplo = NOME`

## Caso: a ajuda não traz placeholder entre sinais de menor e maior

- **Requisito:** placeholder não pode parecer nome real nem tag
- **Camada:** integração
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** placeholder_de_exemplo/valido
- **Dado:** a ajuda de todos os subcomandos
- **Quando:** o texto é lido
- **Então:** nenhum trecho como <modulo>, <slug> ou <nome> aparece
- **Entrada:** `placeholder_de_exemplo = <modulo>`

## Caso: as mensagens de erro citam o placeholder em maiúscula

- **Requisito:** a mensagem de erro ensina a sintaxe com o mesmo marcador
- **Camada:** integração
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** placeholder_de_exemplo/valido
- **Dado:** um projeto sem spec, e um review com --spec repetido
- **Quando:** o comando falha
- **Então:** a mensagem cita sentry new NOME e --spec NOME,NOME, sem <nome> nem a,b
- **Entrada:** `placeholder_de_exemplo = NOME,NOME`

## Caso: os modelos que o init grava usam o placeholder em maiúscula

- **Requisito:** o agente recebe os comandos com o mesmo marcador do manual
- **Camada:** integração
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** placeholder_de_exemplo/valido
- **Dado:** a skill sentry-cases e o guia AGENT-SENTRY.md que o init grava
- **Quando:** o texto é lido
- **Então:** não traz <slug>, <nome>, <task>, <modulo>, <idioma>, <versao>, <tipo>, <pedido> nem A,B,C
- **Entrada:** `placeholder_de_exemplo = <slug>`

## Caso: o README e o site usam o placeholder em maiúscula

- **Requisito:** a documentação pública não mistura padrões
- **Camada:** integração
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** placeholder_de_exemplo/valido
- **Dado:** a tabela de comandos do README e a referência de comandos da página de docs do site
- **Quando:** o texto é lido
- **Então:** os comandos usam NAME ou NOME, MODULE ou MODULO, TYPE ou TIPO e LANGUAGE ou IDIOMA, e nenhum aparece entre sinais de menor e maior nem como A,B,C
- **Entrada:** `placeholder_de_exemplo = NAME,NAME`

## Classes não aplicáveis

- **placeholder_de_exemplo/vazio**: o placeholder é texto fixo escrito no código e na documentação, não um valor que o usuário informa.
- **placeholder_de_exemplo/tamanho-maximo-excedido**: idem, é texto fixo.
