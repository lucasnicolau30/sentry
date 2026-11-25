# Wordmark SENTRY em degradê

## Prompt

Voltar o banner para a palavra SENTRY e arrumar as cores, pois os verdes antigos estavam horrendos.
Cor escolhida: degradê do branco ao verde do site, na CLI e na documentação.

## Campos

Não há campos de entrada: o banner é uma saída fixa de `render_wordmark`.

## Caso: wordmark vai do branco ao verde em degrade

- **Requisito:** "voltasse para a a palavra sentry, so queria arrumar as cores"; opção escolhida: degradê
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** o banner renderizado com cor e a versão 9.9.9
- **Quando:** `render_wordmark` monta as linhas
- **Então:** são seis linhas, a primeira branca, a última no verde #39ff14, cada uma num tom intermediário, sem verde escuro, e a versão no verde vivo

## Caso: site mostra o mesmo wordmark em degrade da CLI

- **Requisito:** o banner da documentação é o mesmo da CLI
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** baixa
- **Dado:** o terminal do `sentry init` na página de documentação
- **Quando:** a página é renderizada
- **Então:** aparece SENTRY nas letras grandes, branco no topo e verde na base, com a versão, e sem o fantasminha

## Classes não aplicáveis

- **banner/entrada**: o banner não recebe entrada do usuário além da versão, que vem do pacote.
