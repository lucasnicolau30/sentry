# Primeiro commit é comparado com a árvore vazia

## Prompt

O primeiro commit de um repositório não tem commit anterior. O Sentry compara com a árvore vazia do Git, e todo arquivo conta como novo, em vez de dizer que não há mudança a analisar. Vale num repositório sem nenhum commit (o hook no primeiro commit) e num commit raiz com a árvore limpa (a CI no primeiro push). O diff, a prova de falha prévia e os arquivos intocados usam a mesma base.

## Caso: repositório sem commit conta os arquivos como novos

- **Requisito:** o hook no primeiro commit mede o que está sendo commitado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório Git sem nenhum commit, com um arquivo no stage e outro ainda não rastreado
- **Quando:** o Sentry calcula o diff sem --base
- **Então:** os dois arquivos aparecem como novos, sem erro, e a base é a árvore vazia

## Caso: commit raiz com a árvore limpa conta tudo como novo

- **Requisito:** a CI no primeiro push mede o projeto, em vez de dizer que não há mudança
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório com um só commit e a árvore limpa
- **Quando:** o Sentry calcula o diff sem --base
- **Então:** os arquivos do commit aparecem como novos e a base é a árvore vazia

## Caso: commit raiz com edição não commitada mede só a edição

- **Requisito:** quem edita depois do primeiro commit continua vendo só a sua edição
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório com um só commit e um arquivo editado sem commitar
- **Quando:** o Sentry calcula o diff sem --base
- **Então:** só o arquivo editado aparece, como modificado, e a base é o commit atual
- **Comportamento:** preservado

## Caso: do segundo commit em diante a árvore limpa continua sem mudança

- **Requisito:** só o primeiro commit muda de regra
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório com dois commits e a árvore limpa
- **Quando:** o Sentry calcula o diff sem --base
- **Então:** nenhum arquivo aparece e não há erro
- **Comportamento:** preservado

## Caso: fora de um repositório continua com erro

- **Requisito:** quem roda fora do Git continua vendo o erro de repositório
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** uma pasta que não é um repositório Git
- **Quando:** o Sentry calcula o diff
- **Então:** o erro diz que o diretório não é um repositório Git
- **Comportamento:** preservado

## Caso: --base que não existe continua com erro

- **Requisito:** uma referência inexistente não vira árvore vazia por engano
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório sem commit e a referência nao-existe em --base
- **Quando:** o Sentry calcula o diff
- **Então:** o erro diz que a referência Git é inválida

## Caso: a prova de falha prévia do primeiro commit parte de uma pasta vazia

- **Requisito:** o teste de um arquivo novo precisa falhar sem o código novo, e no primeiro commit não existe código antes
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um repositório sem commit, com um arquivo rastreado
- **Quando:** o Sentry extrai a base para rodar os testes
- **Então:** a pasta extraída fica vazia e a base é identificada como a árvore vazia

## Caso: no primeiro commit nenhum arquivo é intocado

- **Requisito:** tudo é novo, então nada pode ser tratado como parado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** um repositório com um só commit e a árvore limpa
- **Quando:** o Sentry pergunta quais arquivos não mudaram desde a base
- **Então:** a resposta é vazia

## Caso: o review no primeiro commit mede de verdade

- **Requisito:** o hook e a CI não bloqueiam o primeiro commit por falta de mudança
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um repositório sem commit, com um módulo e o teste dele passando
- **Quando:** o sentry review roda com --task
- **Então:** o relatório lista o módulo como alterado e o veredito não é "não há nenhuma mudança a analisar"
