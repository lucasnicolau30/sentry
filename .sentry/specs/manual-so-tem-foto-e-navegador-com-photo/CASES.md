# Manual só tem foto e navegador com --photo

## Prompt

o --photo era para gerar o manual com foto e sem a flag eh pra fazer sem foto e nao abrir um navegador e tirar fotos.... vamos arrumar isso

## Campos

- **flag_photo**: enum — presença de `--photo` no comando `sentry manual`

## Caso: sem photo o pdf nao leva foto mesmo com fotos salvas

- **Requisito:** sem a flag o manual é feito sem foto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** flag_photo/ausente
- **Dado:** um módulo com as fotos de todos os passos salvas de uma execução anterior
- **Quando:** `sentry manual <módulo>` roda
- **Então:** o PDF sai sem nenhuma foto
- **Entrada:** `flag_photo = (ausente)`

## Caso: sem photo as fotos salvas continuam no disco

- **Requisito:** deixar a foto fora do PDF não apaga o que já foi fotografado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** flag_photo/ausente
- **Dado:** um módulo com fotos salvas
- **Quando:** `sentry manual <módulo>` roda
- **Então:** os arquivos das fotos continuam na pasta do módulo
- **Entrada:** `flag_photo = (ausente)`

## Caso: sem photo o manual nao abre navegador nem consulta o app

- **Requisito:** sem a flag nenhum navegador é aberto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** flag_photo/ausente
- **Dado:** um projeto sem `brand.md` e sem Playwright
- **Quando:** `sentry manual <módulo>` roda
- **Então:** o PDF é gerado sem fotografar, sem ler o app e sem testar se ele responde
- **Entrada:** `flag_photo = (ausente)`

## Caso: sem photo e sem brand a identidade e a padrao com aviso

- **Requisito:** sem navegador, o que o brand.md não declara vem de um padrão
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** flag_photo/ausente
- **Dado:** um `sentry.toml` com o nome do projeto e nenhum `brand.md`
- **Quando:** `sentry manual <módulo>` roda
- **Então:** o manual usa o nome do projeto, a cor neutra e nenhum logo, e a saída avisa o que preencher no `brand.md`
- **Entrada:** `flag_photo = (ausente)`

## Caso: com photo as fotos entram no pdf

- **Requisito:** com a flag o manual é gerado com foto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** flag_photo/presente
- **Dado:** um módulo cujas fotos são tiradas na execução
- **Quando:** `sentry manual <módulo> --photo` roda
- **Então:** o módulo é fotografado e o PDF leva as fotos dos passos do manual
- **Entrada:** `flag_photo = --photo`

## Classes não aplicáveis

- **flag_photo/vazio**: a flag não recebe valor.
- **flag_photo/tamanho-maximo-excedido**: a flag não recebe valor.
- **flag_photo/caracteres-especiais**: a flag não recebe valor.
- **flag_photo/valido**: a flag não recebe valor; os casos `presente` e `ausente` cobrem as duas formas.
