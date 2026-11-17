# Promo se adapta ao tipo de produto

## Prompt

O template do promo trata todo produto como linha de comando: a cena Uso pede o comando digitado. No HealthLink Sentinel, um painel web, o agente mostrou docker compose e Invoke-WebRequest e nunca a interface. Ajustar o template: nomear o problema no gancho, adaptar as cenas Uso e Fluxo ao tipo de produto (comando para CLI, telas reais para interface), nunca inventar tela e deixar a instalação só para o fecho.

Decisões do Lucas: ajustar o template do promo pelo fluxo do Sentry. Continuam valendo as cinco cenas na mesma ordem (gancho, uso, fluxo, resultado, fecho), o formato 1920x1080 e o máximo de 60 s da spec `promo-com-estrutura-padronizada`; muda só o conteúdo que cada cena pede.

Decisões de implementação: o agente decide o tipo do produto lendo o projeto (linha de comando ou biblioteca, de um lado; produto com interface, do outro), porque o Sentry não sabe o que o projeto é. Com interface, as telas vêm do app em execução (o endereço está no README) ou das imagens já arquivadas do projeto; se não houver nenhuma tela real, o agente mostra o terminal e diz isso na resposta, em vez de desenhar uma tela. O template é a única mudança: o Sentry não passa a capturar telas nem a conferir o conteúdo do vídeo.

## Campos

- **tipo_de_produto**: tipo — como o agente classifica o projeto: linha de comando ou biblioteca, ou produto com interface.
- **cenas**: lista — as cinco cenas do template, na ordem: gancho, uso, fluxo, resultado, fecho.
- **tela**: origem — de onde vem cada tela mostrada no vídeo: o app em execução ou imagens já arquivadas do projeto.

## Caso: gancho do promo nomeia o problema que o produto resolve

- **Requisito:** "nomear o problema no gancho" — português
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** cenas/gancho-com-problema
- **Dado:** o template padrão `promo.pt`
- **Quando:** o prompt do promo em português é montado
- **Então:** a cena 1 pede o logo, o nome, a frase do que o produto faz e uma linha que nomeia o problema que ele resolve
- **Entrada:** `cenas = promo.pt`

## Caso: gancho do promo em ingles nomeia o problema que o produto resolve

- **Requisito:** "nomear o problema no gancho" — inglês
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** cenas/gancho-com-problema
- **Dado:** o template padrão `promo.en`
- **Quando:** o prompt do promo em inglês é montado
- **Então:** a cena 1 pede o logo, o nome, a frase do que o produto faz e uma linha que nomeia o problema que ele resolve
- **Entrada:** `cenas = promo.en`

## Caso: cenas uso e fluxo se adaptam ao tipo de produto em portugues

- **Requisito:** "adaptar as cenas Uso e Fluxo ao tipo de produto (comando para CLI, telas reais para interface)" — português
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** crítica
- **Classe:** tipo_de_produto/com-interface
- **Dado:** o template padrão `promo.pt`
- **Quando:** o prompt é montado
- **Então:** as cenas 2 e 3 pedem o comando digitado e a saída real para linha de comando ou biblioteca, e a tela principal real e as telas e ações em sequência para produto com interface
- **Entrada:** `tipo_de_produto = com interface`

## Caso: cenas uso e fluxo se adaptam ao tipo de produto em ingles

- **Requisito:** "adaptar as cenas Uso e Fluxo ao tipo de produto" — inglês
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** crítica
- **Classe:** tipo_de_produto/com-interface
- **Dado:** o template padrão `promo.en`
- **Quando:** o prompt é montado
- **Então:** as cenas 2 e 3 pedem as duas variantes, como no template em português
- **Entrada:** `tipo_de_produto = com interface`

## Caso: template manda mostrar telas reais e proibe inventar tela

- **Requisito:** "nunca inventar tela"
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** crítica
- **Classe:** tela/app-ou-arquivada
- **Dado:** os templates `promo.pt` e `promo.en`
- **Quando:** o prompt é montado
- **Então:** o texto manda capturar o app em execução ou usar as imagens já arquivadas do projeto, proíbe desenhar uma tela que não existe e manda mostrar o terminal e avisar na resposta quando não houver tela real
- **Entrada:** `tela = app em execução, imagens arquivadas`

## Caso: template deixa a instalacao so para o fecho

- **Requisito:** "deixar a instalação só para o fecho"
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** cenas/instalacao-so-no-fecho
- **Dado:** os templates `promo.pt` e `promo.en`
- **Quando:** o prompt é montado
- **Então:** o texto diz que os comandos de instalação ou de subida do ambiente só aparecem no fecho
- **Entrada:** `cenas = promo.pt, promo.en`

## Caso: ajuste preserva as cinco cenas na ordem e o formato

- **Requisito:** continuam valendo as cinco cenas, 1920x1080 e 60 s da spec anterior
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** cenas/ordem-fixa
- **Dado:** os templates `promo.pt` e `promo.en` ajustados
- **Quando:** o prompt é montado
- **Então:** as cinco cenas seguem numeradas de 1 a 5 na ordem gancho, uso, fluxo, resultado e fecho, com 1920x1080 e no máximo 60 segundos
- **Entrada:** `cenas = promo.pt, promo.en`

## Classes não aplicáveis

- **tipo_de_produto/linha-de-comando**: o comportamento para linha de comando é o que o template já tinha; o caso de adaptação confere que ele continua pedido.
- **tela/inventada**: o Sentry não confere o conteúdo do vídeo; a proibição está só no texto do prompt, conferida como contrato.
