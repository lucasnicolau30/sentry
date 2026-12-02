# Árvore do Sentry mostra tudo e diz o que vai para o Git

## Prompt

essa parte nao esta mostrando tudo que o sentry gera. opcao 1: mostrar tudo, com uma marca em cada item: vai para o Git ou so na maquina. Substitui a decisao antiga de a arvore mostrar so o que vai para o GitHub.

## Caso: a arvore lista tudo o que o sentry cria em .sentry

- **Requisito:** a árvore mostra tudo, com a marca de cada item
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** média
- **Dado:** a árvore de `.sentry/` da página de documentação
- **Quando:** o texto da árvore é lido
- **Então:** ela traz specs, reports, slides, prompts, storage, manual, generated.json, training, video, brand, sentry.db, runs e test-plans

## Caso: cada item da arvore diz se vai para o git ou fica so na maquina

- **Requisito:** a árvore mostra tudo, com a marca de cada item
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** média
- **Dado:** a árvore
- **Quando:** o texto é lido
- **Então:** todo item tem a marca, própria ou herdada da pasta, nos dois idiomas

## Caso: o que o init ignora aparece como so na maquina

- **Requisito:** a árvore mostra tudo, com a marca de cada item
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** média
- **Dado:** as entradas que o `init` coloca no .gitignore
- **Quando:** a árvore é comparada com elas
- **Então:** cada uma aparece marcada como só na máquina

## Caso: o que o init nao ignora aparece como vai para o git

- **Requisito:** a árvore mostra tudo, com a marca de cada item
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** média
- **Dado:** a árvore
- **Quando:** os itens marcados como vai para o Git são comparados com o .gitignore do `init`
- **Então:** nenhum deles está ignorado
