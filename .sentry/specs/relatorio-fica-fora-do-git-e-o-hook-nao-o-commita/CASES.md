# Relatório fica fora do Git e o hook não o commita

## Prompt

O hook instalado por sentry hook install adicionava .sentry/reports ao commit, e o sentry init deixava o latest-*.md fora do .gitignore para versioná-lo. No HealthLink, cada commit levava o relatório junto. Veredito no PR não é objetivo do produto. O hook deixa de adicionar o relatório, e o init passa a ignorar a pasta de relatórios inteira; quem quiser versionar o relatório atual escreve !.sentry/reports/latest-*.md no .gitignore, e o init respeita.

## Caso: o hook não adiciona nada ao commit

- **Requisito:** o commit leva só o que o dev adicionou
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório Git
- **Quando:** o usuário roda `sentry hook install`
- **Então:** o `pre-commit` criado não roda nenhum `git add`

## Caso: o init ignora o relatório atual

- **Requisito:** o relatório é evidência local e fica fora do Git
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um projeto sem `.gitignore`
- **Quando:** o usuário roda `sentry init`
- **Então:** o Git ignora `.sentry/reports/latest-<data>.md` e os relatórios por identificador

## Caso: quem versiona o relatório de propósito continua versionando

- **Requisito:** o init respeita a negação escrita pelo dev
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Comportamento:** preservado
- **Dado:** um `.gitignore` com `.sentry/reports/*` e `!.sentry/reports/latest-*.md`
- **Quando:** o usuário roda `sentry init` de novo
- **Então:** a negação continua no arquivo, o Git segue vendo o `latest-<data>.md`, e o init não acrescenta nenhuma linha
