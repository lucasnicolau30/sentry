# Hover nos terminais da home

## Prompt

aqui nao tem a animação do hover do terminal (seção Como funciona do site)
aqui tb (seção O que o Sentry confere)
pq tu colocou esse fundo??? eu queria o exato mesmo comportamento que tem nesse terminal aqui (o da documentação)

## Caso: terminal do Como funciona sobe no hover

- **Requisito:** o terminal da seção Como funciona tem a mesma animação de hover dos outros terminais do site
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a home numa tela grande, na seção Como funciona
- **Quando:** o mouse passa sobre o terminal da frente
- **Então:** o terminal sobe 4px e volta quando o mouse sai, com a sombra escura do terminal da documentação, sem brilho verde

## Caso: terminal do O que o Sentry confere sobe no hover

- **Requisito:** o terminal da seção O que o Sentry confere também tem a animação de hover
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a home numa tela grande, na seção O que o Sentry confere
- **Quando:** o mouse passa sobre o terminal
- **Então:** o terminal sobe 4px e volta quando o mouse sai, com a sombra escura do terminal da documentação, sem brilho verde
