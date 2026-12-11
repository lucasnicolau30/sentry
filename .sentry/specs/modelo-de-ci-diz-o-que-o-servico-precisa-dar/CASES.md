# Modelo de CI diz o que o serviço precisa dar

## Prompt

Os modelos que o `sentry hook install --ci` gera (GitHub Actions e Azure Pipelines) listam no topo o que qualquer CI precisa dar ao Sentry: o histórico completo do Git, a base, o nome da branch e as dependências do projeto. Os valores que dependem do serviço vêm marcados, para quem usa outro serviço trocar só eles. O comportamento dos modelos não muda.

## Caso: o modelo do GitHub lista o que a CI precisa dar

- **Requisito:** quem monta a pipeline em outro serviço sabe o que o Sentry precisa
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um projeto com requirements.txt
- **Quando:** o Sentry gera o modelo do GitHub
- **Então:** o topo cita o histórico completo, a base (--base), o nome da branch (--task) e as dependências

## Caso: o modelo do Azure lista o que a CI precisa dar

- **Requisito:** o mesmo aviso vale para o Azure Pipelines
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um projeto com requirements.txt
- **Quando:** o Sentry gera o pipeline do Azure
- **Então:** o topo cita o histórico completo, a base (--base), o nome da branch (--task) e as dependências

## Caso: os valores do serviço vêm marcados

- **Requisito:** quem usa outro serviço troca só os valores que são do GitHub ou do Azure
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um projeto com requirements.txt
- **Quando:** o Sentry gera os dois modelos
- **Então:** o do GitHub marca os valores como "Valores do GitHub", e o do Azure como "Valores do Azure Pipelines" e pede para conferir o nome das variáveis

## Caso: os modelos continuam comparando com a base e passando a task

- **Requisito:** o aviso novo não muda o que a CI executa
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um projeto com requirements.txt
- **Quando:** o Sentry gera os dois modelos
- **Então:** os dois continuam YAML válido, com a base do pull request ou do commit anterior e o --task no review
- **Comportamento:** preservado
