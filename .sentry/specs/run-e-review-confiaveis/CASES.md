# run e review confiáveis

## Prompt

ARRUMA ISSO. ODEIO ESSA DEMORA SERIO. (problemas do sentry run e do sentry review)

## Campos

- **analise**: arquivo — a suíte, o relatório e as specs que o `run` e o `review` leem

## Caso: contagem de ponta a ponta soma todos os grupos do relatorio

- **Requisito:** a contagem de e2e reflete o relatório inteiro
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** analise/confiavel
- **Dado:** um JUnit com um grupo por arquivo
- **Quando:** a contagem é lida
- **Então:** passados, falhos e pulados somam todos os grupos
- **Entrada:** `analise = projeto`

## Caso: caso de frontend recebe o resultado do proprio teste

- **Requisito:** falha em outro arquivo não deixa o caso parcial
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** analise/confiavel
- **Dado:** casos ligados a testes que passaram, falharam e foram pulados, numa suíte com falha
- **Quando:** o status é calculado
- **Então:** cada caso sai coberto, falhou ou não executado; sem resultado próprio, continua parcial
- **Entrada:** `analise = projeto`

## Caso: run diz o motivo do veredito o teste que falhou e o proximo passo

- **Requisito:** o run explica o veredito
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** analise/confiavel
- **Dado:** um teste que falha
- **Quando:** `sentry run --run-tests` roda
- **Então:** a saída traz o achado, o nome do teste e os comandos para ver mais
- **Entrada:** `analise = projeto`

## Caso: raise em arquivo de teste nao conta como caminho de erro

- **Requisito:** teste não é código de produção
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** analise/confiavel
- **Dado:** linhas de erro alteradas no app e em arquivos de teste
- **Quando:** os caminhos de erro são selecionados
- **Então:** só a do app é cobrada
- **Entrada:** `analise = projeto`

## Caso: a suite roda sem as variaveis locais do git

- **Requisito:** rodar de dentro de um hook não muda o resultado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** analise/confiavel
- **Dado:** variáveis locais do Git no ambiente
- **Quando:** a suíte roda
- **Então:** ela não as recebe, e as variáveis de autoria continuam
- **Entrada:** `analise = projeto`

## Caso: spec invalida que a mudanca nao tocou nao reprova o review

- **Requisito:** spec alheia não bloqueia o commit
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** analise/confiavel
- **Dado:** uma spec inválida já commitada e sem alteração
- **Quando:** `sentry review --spec all` roda
- **Então:** o veredito não reprova por ela, e a saída avisa qual é
- **Entrada:** `analise = projeto`

## Caso: spec invalida que a mudanca tocou continua reprovando

- **Requisito:** o portão continua valendo para o que mudou
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** analise/confiavel
- **Dado:** uma spec inválida alterada pela mudança
- **Quando:** `sentry review --spec all` roda
- **Então:** o veredito reprova com `case-spec-invalid`
- **Entrada:** `analise = projeto`

## Caso: spec invalida fora do git continua reprovando

- **Requisito:** na dúvida sobre a spec ter mudado, o portão continua valendo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** analise/confiavel
- **Dado:** uma spec inválida que não está no Git
- **Quando:** `sentry review --spec all` roda
- **Então:** o veredito reprova com `case-spec-invalid`
- **Entrada:** `analise = projeto`

## Caso: analise de uma lista de specs continua funcionando

- **Requisito:** a regra das specs intocadas não pode quebrar o `archive` por specs
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** analise/confiavel
- **Dado:** um módulo declarado por uma lista de specs
- **Quando:** a análise recebe a lista
- **Então:** ela roda só as specs da lista, sem erro
- **Entrada:** `analise = projeto`

## Caso: check all continua acusando qualquer spec invalida

- **Requisito:** o check segue estrito
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** analise/confiavel
- **Dado:** uma spec inválida, mesmo sem alteração
- **Quando:** `sentry check all` roda
- **Então:** o código de saída é 1
- **Entrada:** `analise = projeto`
