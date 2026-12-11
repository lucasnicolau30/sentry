# O cache mantém o teste que falha

## Prompt

Segunda execução do review sem mudar nada voltava do cache com o teste quebrado esquecido: Reprovado virava Aprovado com ressalvas. O cache tem de dar o mesmo veredito da execução original.

## Campos

- **status**: texto — falhou, coberto ou não executado

## Caso: execução com teste falhando volta do cache ainda reprovada

- **Requisito:** o cache dá o mesmo veredito da execução original
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** uma análise completa em que a suíte tem um teste falhando, e uma segunda análise sem mudar nada
- **Quando:** a segunda análise volta do cache
- **Então:** o veredito é o mesmo da primeira (reprovado), o achado `test-failing` aparece e o status da execução continua `falhou`

## Caso: o status da execução vai para o payload guardado

- **Requisito:** o que o cache guarda basta para refazer o veredito
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** status/valido
- **Dado:** uma execução de testes com status `falhou`
- **Quando:** o payload da execução é montado
- **Então:** o payload traz o status
- **Entrada:** `status = falhou`

## Caso: execução guardada antes de o status existir no payload

- **Requisito:** o cache já gravado continua dando o veredito certo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um payload sem o campo status, com contagem de testes falhados, de testes só passados e com erro de infraestrutura
- **Quando:** a execução é reconstruída a partir do payload
- **Então:** com falhas o status é `falhou`, só com passados é `coberto`, e com erro de infraestrutura é `não executado`

## Classes não aplicáveis

- **status/vazio**: o status é derivado da contagem quando falta, que é o caso "execução guardada antes de o status existir no payload".
- **status/caracteres-especiais**: o status é um de três valores fixos (falhou, coberto ou não executado), calculado pelo Sentry e nunca digitado.
- **status/tamanho-maximo-excedido**: o mesmo conjunto fechado de três valores, sem texto livre.
