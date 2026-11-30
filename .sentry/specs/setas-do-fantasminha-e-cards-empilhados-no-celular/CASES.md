# Setas do fantasminha e cards empilhados no celular

## Prompt

[Image #1] [Image #2] erro na responsividade. Esclarecimentos: o problema são as setas, que ficaram feias e não ficam igual a telas maiores; elas deveriam sair do fantasminha. Em "Um roteiro, quatro entregas", no celular os cards ficam empilhados.

## Campos

- **tela_da_home**: responsivo — celular e tablet abaixo de 1024 px mostram as setas ligadas ao fantasminha; os cards empilham abaixo de 640 px

## Caso: frase fica acima e comando abaixo do fantasminha no celular

- **Requisito:** composição escolhida para o celular: "Frase acima", com o comando embaixo do fantasminha
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Classe:** tela_da_home/mobile
- **Dado:** a home em 360, 390 e 768 px
- **Quando:** a home é aberta
- **Então:** o texto da frase fica todo acima do fantasminha, o convite com o comando fica abaixo dele e a página não tem rolagem lateral
- **Entrada:** `largura = 360, 390, 768`

## Caso: seta do bilhete sai do fantasminha no celular

- **Requisito:** no celular, a seta da frase sai do fantasminha, como na tela grande
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Classe:** tela_da_home/mobile
- **Dado:** a home em 360 e 390 px, com as animações terminadas
- **Quando:** se medem as pontas da seta do bilhete
- **Então:** nenhum traço da seta chega a menos de 6 px do desenho do fantasminha, uma ponta fica a até 24 px desse desenho e a outra a até 24 px do texto do bilhete, sem a seta passar por cima do texto; a ponta do lado do fantasminha fica na lateral esquerda dele, na altura do rosto (entre 35% e 70% da altura do desenho), como no computador
- **Entrada:** `largura = 360, 390`

## Caso: seta do comando sai do fantasminha no celular

- **Requisito:** no celular, a seta do convite sai do fantasminha, como na tela grande
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Classe:** tela_da_home/mobile
- **Dado:** a home em 360 e 390 px, com as animações terminadas
- **Quando:** se medem as pontas da seta do convite
- **Então:** nenhum traço da seta chega a menos de 6 px do desenho do fantasminha, uma ponta fica a até 24 px desse desenho e a outra a até 24 px do convite ou do comando, sem a seta passar por cima do bilhete, do convite ou do comando e sem rolagem lateral; a ponta do lado do fantasminha fica na lateral direita dele, na altura do rosto (entre 35% e 70% da altura do desenho), como no computador
- **Entrada:** `largura = 360, 390`

## Caso: setas continuam saindo do fantasminha no tablet

- **Requisito:** o tablet usa a mesma composição do celular
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Classe:** tela_da_home/tablet
- **Dado:** a home em 768 px, com as animações terminadas
- **Quando:** se medem as duas setas
- **Então:** nenhuma encosta no desenho do fantasminha (folga mínima de 6 px) e as duas têm uma ponta a até 24 px desse desenho e a outra a até 24 px do seu texto
- **Entrada:** `largura = 768`

## Caso: setas ficam paradas enquanto o comando e digitado

- **Requisito:** a seta não pode se soltar do fantasminha conforme o texto digitado muda de tamanho
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Classe:** tela_da_home/mobile
- **Dado:** a home em 390 px
- **Quando:** a posição da seta e a largura da caixa do comando são medidas em momentos diferentes da digitação
- **Então:** nenhuma das duas muda
- **Entrada:** `largura = 390`

## Caso: tela grande mantem as setas ao lado do fantasminha

- **Requisito:** a correção do celular não muda a composição da tela grande
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Classe:** tela_da_home/desktop
- **Dado:** a home em 1280 px
- **Quando:** a home é aberta
- **Então:** a seta do bilhete fica abaixo do texto dele e a seta do convite fica à esquerda do comando

## Caso: cards das entregas ficam empilhados no celular

- **Requisito:** no celular, os quatro cards ficam um embaixo do outro, sem corte
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Classe:** tela_da_home/mobile
- **Dado:** a home em 360 e 390 px
- **Quando:** se medem os cards de "Um roteiro, quatro entregas"
- **Então:** os quatro têm a largura da área de conteúdo, o mesmo alinhamento à esquerda e posições verticais crescentes, sem rolagem lateral na lista
- **Entrada:** `largura = 360, 390`

## Caso: entregas ficam em duas colunas no tablet

- **Requisito:** pedido seguinte, sobre o tablet: "tira esse scroll so tabllet"
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Classe:** tela_da_home/tablet
- **Dado:** a home em 640 e 768 px
- **Quando:** se medem os cards
- **Então:** os quatro ficam em duas linhas de dois, a lista não rola na horizontal e não há setas de anterior e próximo
- **Entrada:** `largura = 640, 768`
