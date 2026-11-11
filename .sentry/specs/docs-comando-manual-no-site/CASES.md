# docs: o comando manual aparece no site

## Prompt

o sentry manual existe na CLI e no back mas nao aparece no site: faltam a entrada do comando na referencia e uma frase na landing

Decisões do Lucas: o `sentry manual` entra na referência de comandos da página de documentação, em português e em
inglês, com a mesma forma das entradas do `promo` e do `training`, e a landing page ganha uma frase no card dos
vídeos dizendo que o manual em PDF sai do mesmo roteiro, sem agente e sem gastar token. A fonte da verdade da
sintaxe é a própria CLI.

## Campos

- **entrada_do_manual**: booleano — se o `sentry manual` aparece, em português e em inglês, na referência de comandos da documentação e no card dos vídeos da landing.

## Caso: a referencia de comandos traz o manual em portugues e em ingles

- **Requisito:** "o novo comando ainda não está no front": a referência de comandos da documentação precisa trazer o `sentry manual`
- **Camada:** frontend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** entrada_do_manual/valido
- **Dado:** a página de documentação, com a lista de comandos de cada idioma
- **Quando:** as entradas `sentry manual` são lidas
- **Então:** há uma entrada por idioma, com a sintaxe `sentry manual [<modulo>] [--lang pt|en]` (EN: `<module>`), o PDF em `.sentry/manual/manual-<idioma>.pdf`, e a nota de que é só texto, sem agente e sem gastar token, com remissão à aba Vídeos
- **Entrada:** `entrada_do_manual = pt e en`

## Caso: o card dos videos da landing cita o manual em portugues e em ingles

- **Requisito:** o manual é o caminho "por escrito" do mesmo roteiro do `training`, e a landing precisa dizer isso
- **Camada:** frontend
- **Tipo:** contrato
- **Prioridade:** média
- **Classe:** entrada_do_manual/valido
- **Dado:** o card "Vídeos prontos pelo próprio Sentry" (EN: "Videos made by Sentry itself") da landing
- **Quando:** o texto do card é lido
- **Então:** ele cita o `sentry manual` destacado como os demais comandos e diz que o PDF sai do mesmo roteiro, sem agente e sem gastar token, nos dois idiomas
- **Entrada:** `entrada_do_manual = card da landing`

## Classes não aplicáveis

- **entrada_do_manual/vazio**: o comando existe na CLI, então a ausência dele no site é justamente o defeito que o caso válido pega.
