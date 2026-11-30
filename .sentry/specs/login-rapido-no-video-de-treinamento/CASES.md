# Login rápido no vídeo de treinamento

## Prompt

Medido no HealthLink: o login ocupa ~19 s de um vídeo de 38 s e só o primeiro passo leva 6,4 s antes de o login começar (navegação de 1 a 2 s, espera fixa de 1,5 s e 3,4 s para ler a fala). O login fica em todo vídeo (decisão de auditoria), mas deve ser rápido. Os passos marcados `"manual": false` são o preparo repetido em todo módulo: ganham ritmo próprio.

Decisões de implementação: um passo `"manual": false` dura no mínimo 1,6 s (os demais, 2,5 s), conta 250 ms por palavra (os demais, 380 ms), digita com 35 ms por caractere (os demais, 70 ms) e move o mouse em 20 quadros (os demais, 40); a espera depois de abrir a página cai de 1,5 s para 0,6 s.

## Caso: passo de preparo digita mais rapido

- **Requisito:** o login deve ser rápido
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um passo `digitar` marcado `"manual": false` e outro sem a marca
- **Quando:** os passos são executados
- **Então:** o de preparo digita com 35 ms por caractere e o outro com 70 ms
- **Entrada:** `manual = false`

## Caso: passo de preparo move o mouse em menos quadros

- **Requisito:** o login deve ser rápido
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um passo `clicar` marcado `"manual": false` e outro sem a marca
- **Quando:** os passos são executados
- **Então:** o mouse chega ao alvo em 20 quadros no de preparo e em 40 no outro
- **Entrada:** `manual = false`

## Caso: passo de preparo dura menos que um passo comum

- **Requisito:** o login deve ser rápido, sem tirar a legenda da tela
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** dois passos `apontar` com fala curta, um de preparo e um comum, gravados no navegador
- **Quando:** o roteiro é gravado
- **Então:** o de preparo dura menos de 2,3 s e o comum dura ao menos 2,5 s
- **Entrada:** `fala = 3 palavras`

## Caso: espera depois de abrir a pagina e curta

- **Requisito:** o login não começa só depois de segundos parados
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** o ritmo declarado do Sentry
- **Quando:** a gravação abre a página de `base`
- **Então:** a espera antes do primeiro passo é de 0,6 s
- **Entrada:** `espera = 600 ms`
