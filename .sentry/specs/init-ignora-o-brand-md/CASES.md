# init ignora o brand.md e as fotos do manual

## Prompt

quero que o /brand va para o ignore automaticamente

a pasta /fotos tb deve ir para o ignore automaticamente

sim eh pra incluir ne (a pasta .sentry/brand/)

## Campos

- **gitignore**: booleano — o conteúdo do `.gitignore` do projeto depois do `init`

## Caso: o gitignore escrito pelo init ignora o brand.md

- **Requisito:** o brand.md vai para o ignore automaticamente
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** gitignore/valido
- **Dado:** um projeto novo
- **Quando:** `sentry init` roda
- **Então:** o `.gitignore` traz `.sentry/brand.md` num bloco com comentário, e o Git ignora o arquivo
- **Entrada:** `gitignore = sem arquivo`

## Caso: projeto ja inicializado ganha a linha do brand md sem duplicar

- **Requisito:** a linha chega também a quem já tinha rodado o `init`
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** gitignore/valido
- **Dado:** um projeto com o `brand.md` preenchido e um `.gitignore` sem a linha dele
- **Quando:** `sentry init` roda duas vezes
- **Então:** a linha aparece uma única vez e o conteúdo do `brand.md` não muda
- **Entrada:** `gitignore = arquivo sem a linha`

## Caso: init respeita quem versiona o brand md

- **Requisito:** quem quiser versionar o arquivo continua podendo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** gitignore/valido
- **Dado:** um `.gitignore` com a linha `!.sentry/brand.md`
- **Quando:** `sentry init` roda
- **Então:** o `init` não acrescenta `.sentry/brand.md`
- **Entrada:** `gitignore = arquivo com a negação`

## Caso: o gitignore escrito pelo init ignora as fotos do manual

- **Requisito:** a pasta de fotos vai para o ignore automaticamente
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** gitignore/valido
- **Dado:** um projeto novo com uma foto em `.sentry/manual/fotos/<modulo>/`
- **Quando:** `sentry init` roda
- **Então:** o `.gitignore` traz `.sentry/manual/fotos/` num bloco com comentário e o Git ignora a foto; quem escreveu `!.sentry/manual/fotos/` não ganha a linha
- **Entrada:** `gitignore = sem arquivo`

## Caso: o gitignore escrito pelo init ignora a pasta brand

- **Requisito:** a pasta brand também vai para o ignore automaticamente
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** gitignore/valido
- **Dado:** um projeto novo com um arquivo em `.sentry/brand/`
- **Quando:** `sentry init` roda
- **Então:** o `.gitignore` traz `.sentry/brand/` no bloco do `brand.md` e o Git ignora o arquivo; quem escreveu `!.sentry/brand/` não ganha a linha
- **Entrada:** `gitignore = sem arquivo`
