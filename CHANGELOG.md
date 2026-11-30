# Notas das versões

## Não publicado

### Mudou: as análises não rodam mais o `sentry init`

Antes, `run`, `review`, `status` e `watch` rodavam o `sentry init` por dentro. Uma análise podia alterar o `.gitignore`
e **apagar sem aviso o que você tinha escrito** na skill ou no `AGENT-SENTRY.md`.

- **Análises:** criam só o banco e as pastas de resultado. Se a skill ou o guia estiverem diferentes da versão
  instalada, elas avisam e não alteram nada.
- **`sentry init`:** mantém a skill e o guia que você editou. Ele anota o que gravou em `.sentry/generated.json`.
  Recomendamos versionar esse arquivo junto com o guia.
- **`sentry manual --photo`:** a pasta das fotos fica fora do Git mesmo sem o `init`, salvo se o `.gitignore` tiver
  `!.sentry/manual/fotos/`.

### O que você precisa fazer

- **Para receber configurações novas**, como linhas do `.gitignore`, rode `sentry init`. Uma análise não faz mais isso.
- **Em projeto que já usava o Sentry**, ainda não há registro do que foi gravado. Por isso, uma skill ou um guia
  diferente da versão nova é mantido, mesmo que você nunca tenha editado. Para atualizar: guarde o que quiser manter,
  apague o arquivo e rode `sentry init`.
