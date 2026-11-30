# Órbita de comandos no Como funciona

## Prompt

vamos fazer isso no sentry na home page no lugar de Como funciona (video: cards em órbita ao redor do logo que formam uma grade)
aumenta um pouquinho e diminui a velocidade um pouco
hover aqui nao esta igual ao da aplicação

## Caso: os cards orbitam o fantasminha

- **Requisito:** o efeito do vídeo no lugar do Como funciona
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Dado:** a home numa tela grande, na primeira parte da seção
- **Quando:** a página fica parada
- **Então:** os nove cards giram ao redor do centro

## Caso: no fim da rolagem os cards formam uma grade de três por três

- **Requisito:** os cards saem da órbita e formam a grade, como no vídeo
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** alta
- **Dado:** a home numa tela grande
- **Quando:** a rolagem chega ao fim da seção
- **Então:** os cards ficam em três colunas e três linhas dentro da janela, e o hover é o mesmo brilho na borda dos outros cards do site

## Caso: no celular os cards ficam numa coluna sem órbita

- **Requisito:** a seção continua usável no celular
- **Camada:** frontend
- **Tipo:** e2e
- **Prioridade:** média
- **Dado:** a home numa tela de 390px
- **Quando:** a página carrega
- **Então:** os nove cards ficam em uma coluna, sem rolagem lateral
