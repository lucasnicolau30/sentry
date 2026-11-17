# docs: árvore do .sentry com training e media

## Prompt

A árvore de .sentry/ na documentação ainda não tem as pastas dos vídeos. Adicionar training/ (roteiros) e media/ (vídeos gerados por promo e training) e dizer na seção O que fica versionado o que vai para o Git.

Decisões do Lucas: a árvore da documentação (`DocsPage.tsx`) passa a mostrar `training/` com o roteiro
do módulo e `media/` com os vídeos de `promo` e `training`. Os roteiros são versionados (intenção
declarada, como as specs); `.sentry/video/` fica fora do Git por padrão, porque os vídeos podem ser regerados
(é o que o `.gitignore` gerado pelo `init` já faz). Em 2026-10-02 o pool `.sentry/media/` deixou de existir e a
pasta dos vídeos passou a se chamar `.sentry/video/`; o `sentry clear` não a toca. Depois, o Lucas pediu que a árvore mostrasse onde
ficam os `.mp4` e dissesse que eles podem ser versionados se o dev precisar: o brag grava o original em
`brag-output/`, na raiz do projeto, e o Sentry copia para `.sentry/video/`. Depois o Lucas escolheu a opção A: o
`init` passa a ignorar `brag-output/` (spec `init-ignora-a-pasta-de-trabalho-do-brag`), e a pasta oficial dos
vídeos vira só `.sentry/video/`.

## Campos

- **documento**: booleano — se a página de documentação mostra a árvore e a seção de versionamento com as
  pastas dos vídeos, em português e em inglês.

## Caso: a arvore do sentry mostra os videos e so o que vai para o git

- **Requisito:** "adicionar training/ (roteiros) e media/ (vídeos gerados por promo e training)"
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** média
- **Classe:** documento/valido
- **Dado:** a árvore de `.sentry/` da página de documentação
- **Quando:** o texto da árvore é lido
- **Então:** a árvore não mostra `training/` nem o `.json` do roteiro, que ficam fora do Git por padrão ("tira o training/.json"), e mostra `video/` com `promo-<idioma>.mp4` e `training-<modulo>-<idioma>.mp4` `composition/` e `share-copy.txt` (a saída do brag que o Sentry leva para lá) e, ao lado dos `.mp4`, a nota de que podem ser versionados; ao lado de `composition/`, a nota de que são o roteiro e a composição que geram o promo; e não mostra `brag-output/`, que é a pasta de trabalho do brag e fica ignorada pelo `init`
- **Entrada:** `documento = DocsPage.tsx`

## Caso: a secao o que fica versionado diz o que vai para o git

- **Requisito:** "dizer na seção O que fica versionado o que vai para o Git"
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** média
- **Classe:** documento/valido
- **Dado:** a seção "O que fica versionado" da página de documentação
- **Quando:** o texto da seção é lido, em português e em inglês
- **Então:** a seção diz que os roteiros em `.sentry/training/` e as seções do manual em `.sentry/manual/secoes/` ficam fora do Git por padrão (o `init` os ignora) e que os vídeos de `.sentry/video/` ficam fora do Git por padrão, e remete à aba "Vídeos", onde estão o detalhe de como versionar, o `brag-output/` e o `sentry clear` (spec `docs-sem-repeticao-dos-videos`)
- **Entrada:** `documento = DocsPage.tsx`

## Caso: a arvore do sentry mostra do manual so o pdf que vai para o git

- **Requisito:** "aqui não está com o manual" e "nessa árvore só entra o que de fato vai para o GitHub, essa secoes não vai": a árvore mostra a pasta do `sentry manual`, mas só o PDF, que é versionado; as seções ficam fora do Git por padrão e não aparecem
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** média
- **Classe:** documento/valido
- **Dado:** a árvore de `.sentry/` da página de documentação
- **Quando:** o texto da árvore é lido
- **Então:** a árvore mostra `manual/` logo depois de `training/` e antes de `storage/`, só com `manual-<idioma>.pdf` (a nota de que é o manual do usuário, um PDF só), em português e em inglês, e sem a pasta `secoes/`
- **Entrada:** `documento = DocsPage.tsx`

## Classes não aplicáveis

- **documento/vazio**: o documento já existe e descreve a árvore; um documento vazio é coberto pelo teste de
  consistência dos comandos.
