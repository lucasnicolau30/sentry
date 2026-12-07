# O Sentry instala o hook de commit

## Prompt

O Sentry não instala o hook de commit sozinho: sem ele nada obriga a rodar a análise antes do commit, e uma regressão passou no HealthLink sem ninguém ver. Criar o comando sentry hook install, que cria o pre-commit chamando sentry review, sem apagar hook de outra pessoa; sentry hook remove; e --ci, que cria um modelo de workflow do GitHub.

## Caso: hook install cria o pre-commit que chama o review e bloqueia reprovado e inconclusivo

- **Requisito:** instalar o hook de commit com um comando
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório Git sem hook de pre-commit
- **Quando:** o usuário roda `sentry hook install`
- **Então:** o arquivo pre-commit existe, chama `sentry review --spec all`, bloqueia o commit com código de saída maior que 1 e deixa passar a ressalva

## Caso: instalar de novo não duplica nada

- **Requisito:** instalar o hook de commit com um comando
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um repositório em que o hook do Sentry já foi instalado
- **Quando:** o usuário roda `sentry hook install` outra vez
- **Então:** o arquivo continua igual, com uma só chamada ao review, e o comando diz que o hook já estava instalado

## Caso: hook de outra pessoa não é sobrescrito

- **Requisito:** não apagar hook de outra pessoa
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** um repositório com um pre-commit que não é do Sentry
- **Quando:** o usuário roda `sentry hook install` sem `--force`
- **Então:** o arquivo não muda, o comando sai com código de infraestrutura e diz que existe outro hook e como seguir

## Caso: com force o hook de outra pessoa é guardado antes de ser trocado

- **Requisito:** não apagar hook de outra pessoa
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório com um pre-commit que não é do Sentry
- **Quando:** o usuário roda `sentry hook install --force`
- **Então:** o hook antigo fica guardado em `pre-commit.antes-do-sentry` e o pre-commit passa a ser o do Sentry

## Caso: fora de um repositório Git o comando explica

- **Requisito:** instalar o hook de commit com um comando
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** uma pasta que não é repositório Git
- **Quando:** o usuário roda `sentry hook install`
- **Então:** nada é criado e o comando diz que a pasta não é um repositório Git

## Caso: hook remove apaga só o hook do Sentry

- **Requisito:** remover o hook de commit com um comando
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um pre-commit do Sentry e, em outro repositório, um pre-commit de outra pessoa
- **Quando:** o usuário roda `sentry hook remove` em cada um
- **Então:** o do Sentry é apagado e o de outra pessoa continua intacto, com um aviso

## Caso: o hook respeita a pasta de hooks configurada no Git

- **Requisito:** instalar o hook de commit com um comando
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um repositório com `core.hooksPath` apontando para outra pasta
- **Quando:** o usuário roda `sentry hook install`
- **Então:** o pre-commit é criado na pasta configurada, e não em `.git/hooks`

## Caso: hook install com ci cria o modelo de workflow sem sobrescrever

- **Requisito:** dar um modelo de CI, porque o hook é local
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um repositório sem `.github/workflows/sentry.yml`
- **Quando:** o usuário roda `sentry hook install --ci` duas vezes
- **Então:** o workflow é criado na primeira, roda `sentry review --spec all` e falha com código maior que 1; na segunda, o arquivo existente não muda

## Caso: sem o git instalado o comando explica em vez de quebrar

- **Requisito:** instalar o hook de commit com um comando
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** uma máquina em que o programa `git` não pode ser executado
- **Quando:** o usuário roda `sentry hook install`
- **Então:** nada é criado e o comando diz que a pasta não é um repositório Git, sem mostrar erro técnico
- **Comportamento:** preservado

## Caso: pre-commit ilegível conta como hook de outra pessoa

- **Requisito:** não apagar hook de outra pessoa
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um pre-commit que o Sentry não consegue ler
- **Quando:** o usuário roda `sentry hook install` sem `--force`
- **Então:** o arquivo não é tocado e o comando sai com código de infraestrutura
- **Comportamento:** preservado
