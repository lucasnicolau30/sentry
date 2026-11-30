# Órbita e fantasminha no tablet

## Prompt

aqui no tablet nao tem aquele carossel girando em torno do fantasminha, a responsividade esta perdendo as melhores partes do frontend

## Caso: no tablet os cards orbitam o fantasminha

- **Requisito:** a órbita do "Como funciona" aparece no tablet, com o fantasminha no meio e os cards inteiros na tela.
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Dado:** a home numa janela de 768 x 1024
- **Quando:** a pessoa rola até o meio da seção "Como funciona"
- **Então:** os nove cards orbitam sozinhos, nenhum sai pelos lados e o fantasminha que veio do topo está no meio

## Caso: no tablet a órbita termina numa grade que cabe na tela

- **Requisito:** no fim da rolagem a grade é legível e o fantasminha não fica por cima dela.
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Dado:** a home numa janela de 640 x 900
- **Quando:** a pessoa rola até o fim da seção e continua descendo
- **Então:** os cards formam três colunas dentro da tela e o fantasminha some, sem reaparecer sobre os cards

## Caso: janela baixa fica com a grade parada

- **Requisito:** com o celular deitado não há altura para a órbita.
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a home numa janela de 844 x 390
- **Quando:** a página abre
- **Então:** a seção mostra a grade parada, sem órbita
