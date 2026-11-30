# Manual com fotos

## Prompt

O manual do usuário deve ter fotos da tela em cada passo; tirar as fotos dos slides (só o manual tem fotos).

## Campos

- **foto_do_passo**: arquivo — uma por passo do roteiro, em `.sentry/manual/fotos/<modulo>/passo-<n>.png`
- **flag_fotos_do_slides**: enum — presença de `--photo` no comando `sentry slides`

## Caso: manual fotografa cada passo do roteiro

- **Requisito:** fotos da tela em cada passo do manual
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** foto_do_passo/valida
- **Dado:** um roteiro de 2 passos e um app que responde
- **Quando:** `sentry manual <módulo> --photo` roda
- **Então:** `passo-1.png` e `passo-2.png` existem em `.sentry/manual/fotos/<módulo>/`
- **Entrada:** `foto_do_passo = passo-1.png`

## Caso: foto aparece no cartão do passo do PDF

- **Requisito:** cada passo do manual mostra a foto dele
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** foto_do_passo/valida
- **Dado:** uma seção com 2 passos e as 2 fotos na pasta
- **Quando:** o PDF do manual é montado com `--photo`
- **Então:** o PDF contém 2 imagens
- **Entrada:** `foto_do_passo = passo-1.png`

## Caso: passo marcado manual false não leva foto

- **Requisito:** a foto acompanha só os passos que estão no manual
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** foto_do_passo/valida
- **Dado:** um roteiro de 3 passos em que o 1º tem `"manual": false`, e 3 fotos
- **Quando:** o PDF do manual é montado com `--photo`
- **Então:** o PDF contém 2 imagens, as dos passos 2 e 3
- **Entrada:** `foto_do_passo = passo-2.png`

## Caso: sem fotos o manual continua só texto

- **Requisito:** não quebrar o manual atual
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** foto_do_passo/ausente
- **Dado:** uma seção com roteiro e nenhuma foto tirada
- **Quando:** o PDF do manual é montado
- **Então:** o PDF sai sem imagens e sem erro
- **Entrada:** `foto_do_passo = (nenhuma)`

## Caso: fotos de um roteiro que mudou são ignoradas

- **Requisito:** não ligar foto velha a passo novo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** foto_do_passo/desatualizada
- **Dado:** 1 foto na pasta e um roteiro que hoje tem 2 passos
- **Quando:** o PDF do manual é montado com `--photo`
- **Então:** o PDF sai sem imagens
- **Entrada:** `foto_do_passo = passo-1.png (de 1 passo)`

## Caso: senha do roteiro não vaza no erro das fotos

- **Requisito:** fotos seguem a regra de senha do training
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** foto_do_passo/segredo
- **Dado:** um passo que digita `${SENHA}` e uma falha durante as fotos
- **Quando:** `sentry manual --photo` roda
- **Então:** a mensagem de erro mascara o valor da variável
- **Entrada:** `foto_do_passo = (falha)`

## Caso: slides não têm mais --photo

- **Requisito:** tirar as fotos dos slides
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** flag_fotos_do_slides/presente
- **Dado:** qualquer módulo
- **Quando:** `sentry slides <módulo> --photo` roda
- **Então:** o comando recusa a flag como argumento desconhecido
- **Entrada:** `flag_fotos_do_slides = --photo`

## Classes não aplicáveis

- **foto_do_passo/vazio**: um roteiro sem passos já é recusado pela validação do roteiro.
- **foto_do_passo/tamanho-maximo-excedido**: o nome do arquivo é fixo (`passo-<n>.png`).
- **foto_do_passo/caracteres-especiais**: o nome do arquivo é fixo.
- **flag_fotos_do_slides/vazio**: a flag não recebe valor.
- **flag_fotos_do_slides/tamanho-maximo-excedido**: a flag não recebe valor.
- **flag_fotos_do_slides/caracteres-especiais**: a flag não recebe valor.
- **flag_fotos_do_slides/valido**: a flag deixou de existir; o caso `presente` já cobre a recusa.
