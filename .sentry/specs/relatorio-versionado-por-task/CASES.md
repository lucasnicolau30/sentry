# Relatório versionado por task

## Prompt

O sentry review exige --task, grava o relatorio da task em .sentry/reports/latest-<task>.md sem apagar os das outras tasks, e o init deixa esse arquivo versionado para o time rastrear o resultado de cada task. O hook de commit usa o nome da branch como task e adiciona o relatorio ao commit quando o dev ainda nao o colocou no stage. O --spec aceita uma lista de specs, e a CI passa --task e deixa de guardar o relatorio.

## Caso: o review sem --task não roda e sugere o nome da branch

- **Requisito:** todo relatório tem o nome de uma task
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um repositório Git na branch feature/login com uma spec
- **Quando:** o review roda sem --task
- **Então:** o comando termina com código diferente de zero, a mensagem diz que --task é obrigatória e sugere feature-login, e nenhum relatório é gravado

## Caso: o review grava o relatório com o nome da task

- **Requisito:** cada task deixa o próprio relatório
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um projeto com a spec cadastro-de-cliente
- **Quando:** o review roda com --spec cadastro-de-cliente --task redesign-tela
- **Então:** existe .sentry/reports/latest-redesign-tela.md com o conteúdo do relatório, e o relatório mostrado na tela é o dessa rodada

## Caso: o relatório de outra task continua na pasta

- **Requisito:** o relatório é incremental, uma task não apaga a outra
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o relatório da task redesign-tela já gravado
- **Quando:** o review roda com --task login-com-senha
- **Então:** os dois arquivos existem em .sentry/reports, e o de redesign-tela não mudou

## Caso: rodar a mesma task de novo sobrescreve o relatório dela

- **Requisito:** uma task tem um relatório só, o da última rodada
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** o relatório da task redesign-tela já gravado
- **Quando:** o review roda de novo com --task redesign-tela
- **Então:** a pasta continua com um só arquivo dessa task, com o conteúdo da rodada nova

## Caso: o nome da task vira nome de arquivo seguro

- **Requisito:** o nome digitado não escapa da pasta de relatórios
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** nomes de task como feature/login, refs/heads/fix/cadastro, ../fora e um nome só de espaços
- **Quando:** o nome do arquivo do relatório é calculado
- **Então:** feature/login vira latest-feature-login.md, refs/heads/fix/cadastro vira latest-fix-cadastro.md, ../fora vira um nome dentro da pasta sem barra nem ponto-ponto, e o nome vazio é recusado com mensagem

## Caso: os outros comandos gravam o relatório local latest.md

- **Requisito:** só o review exige --task
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** o relatório da task redesign-tela já gravado
- **Quando:** o sentry run roda duas vezes seguidas, sem --task
- **Então:** existe um só relatório local, o latest.md, a segunda rodada o troca, e o relatório da task não é apagado

## Caso: o relatório local não é confundido com o de uma task

- **Requisito:** o relatório local é o latest.md e o da task é latest-<task>.md
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** a pasta de relatórios com o latest.md local e o latest-redesign-tela.md de uma task
- **Quando:** o Sentry procura o relatório local para exibir ou limpar
- **Então:** só o latest.md é devolvido, e o da task nunca é apagado nem trocado por uma rodada sem --task

## Caso: o --spec aceita uma lista de specs

- **Requisito:** uma task pode ter várias specs
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** duas specs, cadastro-de-cliente e login-com-senha
- **Quando:** o review roda com --spec cadastro-de-cliente,login-com-senha --task redesign-tela
- **Então:** o relatório traz os casos das duas specs, e uma spec que não existe na lista termina o comando com a mensagem de spec não encontrada

## Caso: o --spec repetido continua recusado

- **Requisito:** o aviso de --spec repetido não se perde
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** baixa
- **Dado:** uma spec
- **Quando:** o review roda com --spec escrito duas vezes
- **Então:** o comando recusa e a mensagem manda usar --spec a,b para várias specs

## Caso: o init versiona o relatório da task e ignora o resto

- **Requisito:** o relatório de cada task sobe no push
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um repositório Git recém-criado
- **Quando:** o init roda
- **Então:** .sentry/reports/latest-redesign-tela.md não é ignorado pelo Git, e .sentry/reports/latest.md e .sentry/reports/abc.json continuam ignorados

## Caso: o init atualiza o .gitignore de um projeto que já tinha o init

- **Requisito:** projetos existentes passam a versionar sem editar o arquivo à mão
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** um .gitignore criado por uma versão anterior, só com .sentry/reports/*
- **Quando:** o init roda duas vezes
- **Então:** as linhas novas aparecem uma vez cada, na ordem que faz o Git respeitar, e a segunda rodada não muda o arquivo

## Caso: o hook roda o review com o nome da branch

- **Requisito:** o hook nomeia o relatório sozinho
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o hook instalado num repositório na branch feature/login com CASES.md
- **Quando:** o hook roda
- **Então:** o sentry review é chamado com --spec all e --task feature/login

## Caso: o hook adiciona ao commit o relatório que o dev não colocou no stage

- **Requisito:** o commit sempre leva o relatório
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o hook instalado, review aprovado e o relatório da task fora do stage
- **Quando:** o hook termina
- **Então:** o relatório da task está no stage do commit

## Caso: o hook não mexe no relatório que o dev já colocou no stage

- **Requisito:** o relatório estreito do dev não é trocado pelo geral
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o relatório da task no stage com o conteúdo do dev
- **Quando:** o hook roda e o review grava outro conteúdo no mesmo arquivo
- **Então:** o stage continua com o conteúdo do dev, e o arquivo da pasta volta a ser igual ao do stage

## Caso: o hook não adiciona nada quando bloqueia ou não há branch

- **Requisito:** só commit liberado leva relatório
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** o hook com review reprovado, ou o repositório sem branch (HEAD solto)
- **Quando:** o hook roda
- **Então:** o relatório não vai para o stage, e no review reprovado o commit é bloqueado

## Caso: o modelo de CI do GitHub passa a task e não guarda o relatório

- **Requisito:** a CI nomeia o relatório e deixa o rastreio para o Git
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o modelo de CI do GitHub gerado
- **Quando:** o modelo é lido
- **Então:** o review recebe --task com o nome da branch do push ou do PR, e não há passo de artifact nem de resumo

## Caso: o pipeline do Azure passa a task e não guarda o relatório

- **Requisito:** o mesmo comportamento no Azure
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o pipeline do Azure gerado
- **Quando:** o pipeline é lido
- **Então:** o review recebe --task com o nome da branch, com o prefixo refs/heads/ tirado pelo Sentry, e não há passo de artefato nem de resumo

## Classes não aplicáveis

- **texto/muito_longo**: o nome da task vira nome de arquivo, e o limite é o do sistema de arquivos.
