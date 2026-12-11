---
modulo: sentry-uso
---
# Como usar o Sentry

Do comando de instalação ao commit que só passa com prova.

:::passos
1. Abrir o site e ver como instalar
   Esta é a página inicial do Sentry. Ele se instala com um comando só, o pip install sentry-test, de preferência dentro de uma venv.
2. Copiar o comando
   Clique no ícone de copiar. Depois, cole o comando no terminal, com a venv ativa.
3. Abrir a documentação
   A documentação reúne tudo o que o Sentry faz. Clique em DOCS, no topo da página.
4. Preparar o projeto
   Na aba Setup e configuração você cria a venv, instala a CLI e roda o sentry init no seu projeto.
5. Conhecer o fluxo de trabalho
   Na aba O fluxo de trabalho está o ciclo de cada mudança. Você declara a intenção, valida os casos, roda com cobertura e revisa antes de commitar.
6. Consultar os comandos
   Em Comandos e Habilidades fica a referência de todos os comandos, com o que cada flag faz.
7. Travar o commit com o hook
   O sentry hook install liga o Sentry ao git commit. Se a análise reprova, o commit é bloqueado.
8. Gerar o manual do usuário
   O sentry manual monta o manual do usuário em PDF. Ele usa os mesmos roteiros, sem agente e sem gastar token.
9. Ver os vídeos
   Na aba Vídeos você aprende a gerar o vídeo promocional e o vídeo de treinamento do seu projeto.
:::

## Fechamento

Você sabe instalar o Sentry e conferir cada mudança. Rode `sentry init` no seu projeto e depois `sentry hook install`.
