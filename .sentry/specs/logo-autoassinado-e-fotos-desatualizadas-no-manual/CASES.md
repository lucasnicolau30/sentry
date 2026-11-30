# Logo com certificado autoassinado e fotos desatualizadas no manual

## Prompt

corrija: o logo em apps com certificado autoassinado; as fotos salvas de outros modulos podem estar desatualizadas, porque so sao descartadas se a quantidade de passos mudar; o manual do Sentry ainda descreve o training do jeito antigo

## Campos

- **logo**: arquivo — o ícone do app, baixado do endereço que a página declara
- **fotos_salvas**: arquivo — as fotos de um módulo e a assinatura do roteiro com que foram tiradas

## Caso: logo do app com certificado autoassinado e baixado

- **Requisito:** o logo de um app com certificado autoassinado entra no manual
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** logo/autoassinado
- **Dado:** um logo no mesmo endereço do app, servido com certificado autoassinado
- **Quando:** a identidade do app é lida
- **Então:** o logo é baixado
- **Entrada:** `logo = https do app, autoassinado`

## Caso: logo de outro endereco continua com o certificado verificado

- **Requisito:** a exceção vale só para o app que o usuário apontou
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** logo/outro-endereco
- **Dado:** um logo em endereço diferente do app, com certificado inválido
- **Quando:** a identidade do app é lida
- **Então:** o certificado é verificado e o manual fica sem logo, sem erro
- **Entrada:** `logo = https de outro endereço`

## Caso: foto de acao trocada e descartada com a mesma quantidade de passos

- **Requisito:** foto velha não pode passar como atual
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** fotos_salvas/roteiro-mudou
- **Dado:** fotos salvas e um roteiro em que a ação de um passo, a ordem ou o endereço mudou, com o mesmo número de passos
- **Quando:** o manual com fotos é montado sem fotografar esse módulo
- **Então:** nenhuma foto do módulo entra no PDF
- **Entrada:** `fotos_salvas = de outro roteiro`

## Caso: mudar so o texto do passo mantem a foto

- **Requisito:** só o que muda a tela invalida a foto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** fotos_salvas/validas
- **Dado:** fotos salvas e um roteiro em que só o título e a fala mudaram
- **Quando:** o manual com fotos é montado
- **Então:** as fotos continuam no PDF
- **Entrada:** `fotos_salvas = mesmas ações`

## Caso: foto sem assinatura e descartada

- **Requisito:** sem saber de qual roteiro é, a foto não é usada
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** fotos_salvas/sem-assinatura
- **Dado:** fotos tiradas por uma versão anterior, sem assinatura
- **Quando:** o manual com fotos é montado
- **Então:** elas não entram no PDF
- **Entrada:** `fotos_salvas = sem assinatura`

## Caso: fotografar grava a assinatura sem o valor das variaveis

- **Requisito:** a assinatura segue a regra de senha do training
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** fotos_salvas/segredo
- **Dado:** um passo que digita `${SENHA}`
- **Quando:** o módulo é fotografado com valores diferentes da variável
- **Então:** a assinatura é gravada junto das fotos e é a mesma, qualquer que seja o valor
- **Entrada:** `fotos_salvas = roteiro com variável`

## Caso: comando avisa as fotos reaproveitadas e as descartadas

- **Requisito:** quem gera o manual sabe quais fotos não são desta execução
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** fotos_salvas/reaproveitadas
- **Dado:** três módulos, um fotografado agora, um com fotos salvas válidas e um com fotos de roteiro antigo
- **Quando:** `sentry manual <módulo> --photo` roda
- **Então:** a saída traz o módulo reaproveitado com a data das fotos e o módulo cujas fotos foram descartadas, com o comando para refazê-las
- **Entrada:** `fotos_salvas = outros módulos`
