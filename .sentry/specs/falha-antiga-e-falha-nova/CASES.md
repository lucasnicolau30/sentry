# Falha antiga e falha nova

## Prompt

Quando um teste falha, o Sentry roda esse teste só contra o código de antes da mudança. Falhava antes também: o relatório diz que já falhava antes desta mudança. Passava antes e falha agora: diz que foi quebrado por esta mudança. Se não der para conferir, aparece como não verificado. O veredito não muda: falha reprova nos dois casos. Só pytest no começo.

## Caso: teste que ja falhava antes e marcado como antigo

- **Requisito:** dizer de quem é a culpa de cada teste que falha
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um teste que falha agora e também falhava com o código de antes da mudança
- **Quando:** a análise roda
- **Então:** o relatório diz que ele já falhava antes desta mudança

## Caso: teste que passava antes e falha agora e marcado como quebrado

- **Requisito:** dizer de quem é a culpa de cada teste que falha
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um teste que passava com o código de antes e falha agora
- **Quando:** a análise roda
- **Então:** o relatório diz que ele foi quebrado por esta mudança

## Caso: teste novo que falha e marcado como quebrado

- **Requisito:** dizer de quem é a culpa de cada teste que falha
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um teste que não existia antes da mudança e falha agora
- **Quando:** a análise roda
- **Então:** o relatório diz que ele foi quebrado por esta mudança

## Caso: teste que nao da para conferir fica como nao verificado

- **Requisito:** dizer de quem é a culpa de cada teste que falha
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um teste que falha e é parametrizado, de classe ou não roda na base
- **Quando:** a análise roda
- **Então:** o relatório o lista como não verificado

## Caso: falha continua reprovando mesmo quando ja era antiga

- **Requisito:** dizer de quem é a culpa de cada teste que falha
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um teste que já falhava antes
- **Quando:** a análise roda
- **Então:** o veredito continua reprovado, só o texto diz de quem é a falha

## Caso: relatorio conta as falhas por origem

- **Requisito:** dizer de quem é a culpa de cada teste que falha
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** falhas antigas, novas e não verificadas
- **Quando:** o relatório é gerado
- **Então:** uma linha traz quantas já falhavam, quantas a mudança quebrou e quantas não foram verificadas
