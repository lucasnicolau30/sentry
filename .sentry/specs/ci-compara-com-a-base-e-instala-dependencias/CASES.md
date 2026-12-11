# O modelo de CI compara com a base, instala dependências e pula spec ausente

## Prompt

O modelo de CI do sentry hook install --ci: comparar com a base do pull request, instalar as dependencias do projeto conforme os arquivos que ele tem, e so usar --spec all quando existir CASES.md (no modelo e no hook de commit).

## Campos

- **dependências**: arquivo — requirements.txt, package.json ou outro que o modelo instala

## Caso: o modelo compara o pull request com a branch de destino

- **Requisito:** comparar com a base do pull request
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um projeto qualquer
- **Quando:** o modelo de CI é gerado
- **Então:** num pull request o review usa `--base origin/` seguido da branch de destino, e num push usa o commit anterior

## Caso: o modelo instala as dependências que o projeto tem

- **Requisito:** instalar as dependências do projeto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um projeto com requirements.txt, ou pyproject.toml, ou package-lock.json, ou package.json, ou pom.xml, ou build.gradle
- **Quando:** o modelo de CI é gerado
- **Então:** o modelo traz o passo certo de cada arquivo (pip, npm ci, npm install, Maven, Gradle) e, para Node e Java, prepara o Node ou o Java antes

## Caso: projeto sem arquivo de dependências mantém o aviso

- **Requisito:** não inventar instalação que o projeto não tem
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um projeto sem nenhum arquivo de dependências conhecido
- **Quando:** o modelo de CI é gerado
- **Então:** o modelo não traz passo de instalação e mantém o aviso para o usuário preencher

## Caso: o comando avisa na tela quando não acha arquivo de dependências

- **Requisito:** quem não tem arquivo de dependências precisa saber que falta preencher o passo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** um projeto sem nenhum arquivo de dependências conhecido
- **Quando:** `sentry hook install --ci` cria o modelo
- **Então:** a saída do comando avisa e aponta o arquivo a preencher, e com arquivo de dependências não há aviso

## Caso: sem CASES.md o modelo e o hook não usam spec

- **Requisito:** projeto sem spec não pode sair inconclusivo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um repositório sem nenhum CASES.md em .sentry/specs
- **Quando:** o review roda pelo script do hook ou pelo modelo de CI
- **Então:** o review roda sem `--spec` e não sai com código 3 por falta de spec

## Caso: o hook e o modelo avisam na tela quando não há spec

- **Requisito:** quem não tem spec precisa saber que os casos não foram conferidos
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** um repositório sem nenhum CASES.md em .sentry/specs
- **Quando:** o review roda pelo script do hook ou pelo modelo de CI
- **Então:** a saída diz que só testes e cobertura foram conferidos e como criar uma spec, e com CASES.md não há aviso

## Caso: com CASES.md o modelo e o hook usam spec all

- **Requisito:** quem tem spec continua conferindo os casos
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um repositório com ao menos um CASES.md em .sentry/specs
- **Quando:** o review roda pelo script do hook ou pelo modelo de CI
- **Então:** o review roda com `--spec all`

## Classes não aplicáveis

- **dependências/mais de um arquivo**: o modelo instala todos os que existem, e isso já está no caso das dependências.
