# O --ci também gera o pipeline do Azure

## Prompt

sentry hook install --ci aceita um servico (github ou azure): com azure cria o azure-pipelines.yml, com a mesma base do pull request, as dependencias do projeto e o --spec all so quando existe CASES.md.

## Campos

- **servico**: texto — o valor de --ci, github ou azure

## Caso: --ci azure cria o pipeline sem sobrescrever

- **Requisito:** gerar o pipeline do Azure com uma flag
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** servico/valido
- **Dado:** um repositório Git sem azure-pipelines.yml
- **Quando:** `sentry hook install --ci azure` roda, e depois roda de novo com o arquivo alterado
- **Então:** o arquivo azure-pipelines.yml é criado na raiz, o do GitHub não é criado, e na segunda vez o arquivo existente não é alterado
- **Entrada:** `servico = azure`

## Caso: --ci sem valor continua criando o do GitHub

- **Requisito:** não quebrar quem já usa `--ci`
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um repositório Git
- **Quando:** `sentry hook install --ci` roda sem informar o serviço, e depois `sentry hook install --ci github` roda em outro repositório
- **Então:** nos dois casos cria .github/workflows/sentry.yml e não cria azure-pipelines.yml

## Caso: o pipeline do Azure compara o pull request com a branch de destino

- **Requisito:** comparar com a base do pull request também no Azure
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um projeto qualquer
- **Quando:** o pipeline do Azure é gerado
- **Então:** o pipeline lê a branch de destino do pull request, usa `--base origin/` seguido dela, e num build sem pull request usa o commit anterior; o checkout traz o histórico inteiro

## Caso: o pipeline do Azure instala as dependências que o projeto tem

- **Requisito:** instalar as dependências do projeto no Azure
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um projeto com requirements.txt, ou pyproject.toml, ou package.json, ou pom.xml, ou build.gradle
- **Quando:** o pipeline do Azure é gerado
- **Então:** o pipeline traz o passo certo de cada arquivo e, sem nenhum arquivo, mantém o aviso para preencher

## Caso: o pipeline do Azure só usa spec quando existe CASES.md

- **Requisito:** projeto sem spec não pode sair inconclusivo no Azure
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um repositório com e outro sem CASES.md em .sentry/specs
- **Quando:** o script do pipeline do Azure roda
- **Então:** com CASES.md o review roda com `--spec all` e a base do pull request, e sem CASES.md roda sem `--spec` e avisa na tela

## Caso: serviço desconhecido é recusado

- **Requisito:** não gerar arquivo para um serviço que o Sentry não conhece
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** média
- **Dado:** um repositório Git
- **Quando:** `sentry hook install --ci gitlab` roda
- **Então:** o comando recusa, diz quais serviços existem e não cria arquivo nenhum

## Classes não aplicáveis

- **servico/vazio**: `--ci` sem valor é o caso do GitHub, coberto acima.
- **servico/caracteres-especiais**: o valor é github ou azure; qualquer outro é recusado, que é o caso do gitlab acima.
- **servico/tamanho-maximo-excedido**: o valor é github ou azure; qualquer texto fora disso é recusado, como no caso do gitlab acima.
