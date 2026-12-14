# Responsividade da documentação e da home

## Prompt

responsividade primeiro

## Campos

- **responsivo**: responsivo — a largura da tela
- **navegacao**: navegacao — o índice da página

## Caso: opcoes dos comandos nao quebram no meio

- **Requisito:** as opções dos comandos ficam inteiras
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Classe:** responsivo/mobile
- **Dado:** a aba Comandos em 360 px
- **Quando:** a página é desenhada
- **Então:** cada parte da assinatura e cada opção citada fica numa linha só, dentro da tela
- **Entrada:** `responsivo = mobile`

## Caso: texto da documentacao e justificado no tablet

- **Requisito:** no tablet o texto fica justificado; sem justificar, só no celular
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Comportamento:** preservado
- **Classe:** responsivo/tablet
- **Dado:** as seis abas em 768 px
- **Quando:** a página é desenhada
- **Então:** os parágrafos são justificados
- **Entrada:** `responsivo = tablet`

## Caso: codigo da documentacao cabe sem rolagem lateral no celular

- **Requisito:** o código não fica cortado no celular
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Classe:** responsivo/mobile
- **Dado:** as seis abas em 360 px
- **Quando:** a página é desenhada
- **Então:** nenhum bloco precisa de rolagem lateral e a página não rola para o lado
- **Entrada:** `responsivo = mobile`

## Caso: celular tem um indice recolhivel que leva a secao

- **Requisito:** o celular tem índice da página
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Classe:** navegacao/rota-existe
- **Dado:** a aba Setup em 360 px
- **Quando:** o índice é aberto e um item é tocado
- **Então:** o índice fica no topo, começa fechado, tem alvos de 44 px, leva à seção e se fecha
- **Entrada:** `navegacao = rota-existe`

## Caso: no tablet o indice lateral da lugar ao recolhivel

- **Requisito:** no tablet o índice lateral não espreme o texto
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Classe:** responsivo/tablet
- **Dado:** uma aba com índice
- **Quando:** ela é vista em 768 e em 1280 px
- **Então:** em 768 px aparece o índice recolhível e em 1280 px a lateral
- **Entrada:** `responsivo = tablet`

## Caso: diagrama dos papers fica em uma coluna com setas no celular

- **Requisito:** a ordem dos diagramas fica clara no celular
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Classe:** responsivo/mobile
- **Dado:** a aba Papers em 360 px
- **Quando:** o diagrama é desenhado
- **Então:** os passos ficam numa coluna, na ordem, com uma seta entre cada dois
- **Entrada:** `responsivo = mobile`

## Caso: alvos de toque da documentacao tem pelo menos 44 px

- **Requisito:** os alvos de toque são grandes o bastante
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Classe:** responsivo/mobile
- **Dado:** a documentação em 390 px
- **Quando:** os botões são medidos
- **Então:** voltar, copiar, anterior, próxima e os links do rodapé têm pelo menos 44 x 44 px
- **Entrada:** `responsivo = mobile`

## Caso: anterior e proxima ficam alinhados com nomes longos

- **Requisito:** o rodapé das abas fica alinhado
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** baixa
- **Classe:** responsivo/mobile
- **Dado:** a aba Vídeos em 360 px
- **Quando:** o rodapé é desenhado
- **Então:** os dois lados começam na mesma altura, sem sobrepor, um alinhado à esquerda e o outro à direita
- **Entrada:** `responsivo = mobile`

## Caso: alvos de toque da home tem 44 px e mostram cursor de clique

- **Requisito:** os botões da home são fáceis de tocar
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Classe:** responsivo/mobile
- **Dado:** a home em 390 px
- **Quando:** os botões são medidos
- **Então:** copiar, silenciar, tela cheia e os links do rodapé têm 44 px e cursor de clique
- **Entrada:** `responsivo = mobile`

## Caso: vaos entre as secoes da home no celular nao passam de 120 px

- **Requisito:** o espaçamento da home no celular é regular
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Classe:** responsivo/mobile
- **Dado:** a home em 360 e 390 px
- **Quando:** os vãos entre as seções são medidos
- **Então:** todos ficam entre 64 e 120 px, sem rolagem lateral
- **Entrada:** `responsivo = mobile`

## Classes não aplicáveis

- **responsivo/desktop**: a largura de computador entra como comparação no caso do índice lateral.
- **navegacao/rota-inexistente**: o índice só lista seções da própria página.
- **navegacao/voltar**: o índice não muda de rota.
- **navegacao/deep-link**: os endereços das seções não mudaram.
