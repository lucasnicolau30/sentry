# Branch no relatório

## Prompt

No latest guardar o nome da branch que foi trabalhado, para rastrear a cobertura de uma task. Em detached HEAD gravar (detached).

## Campos

- **nome_da_branch**: texto — nome da branch do checkout; `(detached)` quando o HEAD está destacado; ausente fora de repositório Git

## Caso: branch trabalhada é gravada na análise

- **Requisito:** gravar o nome da branch trabalhada
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** nome_da_branch/valido
- **Dado:** um repositório Git na branch `feat/minha-task`
- **Quando:** o Sentry lê a mudança do repositório
- **Então:** a mudança traz `branch = feat/minha-task`
- **Entrada:** `nome_da_branch = feat/minha-task`

## Caso: HEAD destacado grava (detached)

- **Requisito:** em detached HEAD gravar (detached)
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** nome_da_branch/head-destacado
- **Dado:** um repositório Git com HEAD destacado
- **Quando:** o Sentry lê a mudança do repositório
- **Então:** a mudança traz `branch = (detached)`, nunca a palavra `HEAD`
- **Entrada:** `nome_da_branch = HEAD`

## Caso: relatório mostra a branch analisada

- **Requisito:** a branch aparece no latest
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** nome_da_branch/valido
- **Dado:** uma análise com a branch `feat/minha-task` gravada
- **Quando:** o relatório em Markdown é gerado
- **Então:** o cabeçalho tem a linha `- Branch: feat/minha-task`
- **Entrada:** `nome_da_branch = feat/minha-task`

## Caso: relatório sem branch declara indisponível

- **Requisito:** fora de repositório Git não inventar nome
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** nome_da_branch/ausente
- **Dado:** uma análise sem branch gravada
- **Quando:** o relatório em Markdown é gerado
- **Então:** o cabeçalho tem a linha `- Branch: indisponível`
- **Entrada:** `nome_da_branch = (ausente)`

## Classes não aplicáveis

- **nome_da_branch/vazio**: o Git nunca devolve nome vazio; o adapter converte vazio em ausente, coberto pelo caso sem branch.
- **nome_da_branch/tamanho-maximo-excedido**: o nome vem do Git e é impresso como texto, sem limite de tamanho próprio.
- **nome_da_branch/caracteres-especiais**: o nome é gravado e impresso literal (`/`, `-`, `_`); o caso `feat/minha-task` já cobre a barra.
