# Falha prévia também para Jest, Playwright e JUnit

## Prompt

A prova de que o teste novo falha sem a mudança só existia para pytest e Vitest. Fazer o mesmo para Jest, Playwright e JUnit (Maven e Gradle): rodar os testes tocados contra a base e ler o resultado de cada um. Falha de ambiente (app fora do ar, navegador ausente, erro de compilação) nunca vale como prova.

## Caso: o executor sai do comando declarado

- **Requisito:** saber qual executor roda a suíte do projeto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** comandos de Jest, Vitest, Playwright, Maven, Gradle e um `npm test` cujo script do `package.json` chama o Jest
- **Quando:** o executor é detectado
- **Então:** cada comando devolve o seu executor, o `npm test` devolve o do script, e um comando desconhecido devolve nada

## Caso: o marcador de um teste de Java aponta para o método que ele precede

- **Requisito:** achar o teste de JUnit de cada caso
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um arquivo .java com `// cenario:` acima de um método `@Test`
- **Quando:** a rastreabilidade lê o arquivo
- **Então:** o caso fica ligado ao método, com o nome e a linha do marcador

## Caso: teste de Java alterado pela mudança entra na conferência

- **Requisito:** conferir só o teste que a mudança escreveu ou alterou
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** uma classe de teste com dois métodos em que só as linhas do segundo mudaram
- **Quando:** os testes tocados são calculados
- **Então:** só o caso do segundo método entra, e o do primeiro fica de fora

## Caso: teste de Jest que falha na base prova a mudança

- **Requisito:** o teste novo tem de falhar com o código de antes
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o resultado em JSON do Jest rodado na base, com o teste do caso falhando
- **Quando:** a conferência lê o resultado
- **Então:** o teste conta como falhou na base, e o caso fica provado

## Caso: teste de Jest que já passava na base não prova a mudança

- **Requisito:** teste que já passava não prova nada
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o resultado em JSON do Jest rodado na base, com o teste do caso passando
- **Quando:** a conferência lê o resultado
- **Então:** o teste conta como passou na base, e o caso aparece como "passou antes"

## Caso: arquivo de Jest que não carrega só prova se o import perdido é do próprio teste

- **Requisito:** erro de ambiente não pode valer como prova
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** uma suíte do Jest que falhou ao carregar, uma vez por um módulo que o próprio teste importa e outra vez por um módulo que o teste não importa
- **Quando:** a conferência lê o resultado
- **Então:** no primeiro caso o teste conta como falhou, e no segundo fica sem resposta, "não verificado"

## Caso: teste de Playwright que falha numa asserção na base prova a mudança

- **Requisito:** o teste de navegador novo tem de falhar com o código de antes
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o resultado em JSON do Playwright rodado na base, com o teste do caso falhando em um `expect(...)`
- **Quando:** a conferência lê o resultado
- **Então:** o teste conta como falhou na base, e o caso fica provado

## Caso: falha de Playwright por causa do ambiente fica não verificada

- **Requisito:** app fora do ar ou navegador ausente não prova a mudança
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** o resultado do Playwright com o teste do caso falhando por conexão recusada, e outro com erros de configuração no topo do resultado
- **Quando:** a conferência lê o resultado
- **Então:** o teste fica sem resposta, "não verificado", nos dois casos

## Caso: teste de Playwright que já passava na base não prova a mudança

- **Requisito:** teste que já passava não prova nada
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o resultado em JSON do Playwright rodado na base, com o teste do caso passando
- **Quando:** a conferência lê o resultado
- **Então:** o teste conta como passou na base

## Caso: teste de JUnit que falha na base prova a mudança

- **Requisito:** o teste novo tem de falhar com o código de antes
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o relatório do Surefire (Maven) rodado na base, com o método do caso falhando
- **Quando:** a conferência lê o relatório
- **Então:** o método conta como falhou na base, e um método que passou conta como passou

## Caso: Maven sem relatório fica não verificado

- **Requisito:** erro de compilação na base não prova a mudança
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Dado:** uma base em que o Maven não gerou relatório nenhum
- **Quando:** a conferência lê a pasta de relatórios
- **Então:** todos os testes ficam sem resposta, "não verificado"

## Caso: Gradle lê o relatório do Gradle

- **Requisito:** a prova também vale para projetos Gradle
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Dado:** o relatório de teste do Gradle rodado na base
- **Quando:** a conferência lê o relatório
- **Então:** o resultado de cada método é lido de `build/test-results/test`

## Caso: cada teste usa o executor certo

- **Requisito:** num projeto com Vitest e Playwright, cada arquivo roda no seu executor
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um projeto cujos comandos declarados são de Vitest e de Playwright, com um teste que importa `@playwright/test` e outro que não
- **Quando:** o executor de cada teste é escolhido
- **Então:** o primeiro vai para o Playwright e o segundo para o Vitest

## Caso: a conferência roda os testes tocados contra a base com o executor certo

- **Requisito:** a prova funciona de ponta a ponta para cada executor
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** testes tocados de Jest, Playwright, Maven e Gradle e uma função que faz o papel do executor
- **Quando:** a conferência roda
- **Então:** cada executor é chamado com os arquivos e o comando próprios dele, e o resultado volta por teste

## Caso: executor sem prova continua não verificado

- **Requisito:** quem não é suportado não vira reprovação nem aprovação
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma mudança com teste novo num projeto cujo comando é de um executor que o Sentry não sabe rodar na base
- **Quando:** a análise roda
- **Então:** o caso aparece como não verificado, e o veredito não muda por isso

## Caso: a análise confere o teste de Jest contra a base

- **Requisito:** o Sentry usa a prova nova no fluxo real
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma mudança com teste novo num projeto cujo comando é de Jest, e uma função no lugar do executor que devolve o teste passando na base
- **Quando:** a análise roda
- **Então:** o relatório diz que o teste já passava antes e reprova a mudança

## Caso: Django lê a saída do manage.py test

- **Requisito:** conferir o teste de classe do Django contra a base
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** a saída de `manage.py test -v 2` com um teste que falha por asserção, um que passa, um com outro erro e um arquivo que importa um módulo novo do projeto
- **Quando:** o Sentry lê a saída
- **Então:** a asserção e o import do projeto valem como prova, o que passou fica como passou, e o outro erro e a biblioteca ausente ficam sem veredito

## Caso: falha de ambiente nunca vale como prova no Python

- **Requisito:** não aprovar uma mudança por falha que não é do teste
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** falhas de biblioteca que o Python do Sentry não tem, de módulo do próprio projeto e de Django sem configuração
- **Quando:** o Sentry decide se a falha é de ambiente
- **Então:** biblioteca ausente e Django sem configuração são ambiente; módulo do projeto não é; sem a pasta do projeto, nada é ambiente

## Caso: o método de classe é achado

- **Requisito:** conferir testes de `unittest` e de `TestCase`
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um arquivo com duas classes que têm um método de mesmo nome
- **Quando:** o marcador aponta para um dos métodos
- **Então:** o Sentry acha a classe e as linhas do método certo, e função aninhada continua sem como rodar só ela

## Caso: o pytest roda cada arquivo e separa a falha de regra da de ambiente

- **Requisito:** um arquivo que não carrega não derruba os outros
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um arquivo de classe `unittest`, um que importa um módulo novo do projeto e um que importa uma biblioteca ausente, num pytest de verdade
- **Quando:** o Sentry confere os testes contra a base
- **Então:** a asserção e o import do projeto valem como prova, o que já passava fica como passou, e a biblioteca ausente fica sem veredito

## Caso: JUnit 4 parametrizado

- **Requisito:** ler o teste parametrizado do JUnit 4
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um relatório do Surefire com `dobraVarios[0]` e `dobraVarios[1]`, o segundo com falha
- **Quando:** o Sentry lê o relatório
- **Então:** o método `dobraVarios` conta como falhou

## Caso: o manage.py test roda os testes de classe contra a base

- **Requisito:** provar o teste de classe do Django contra a base
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um projeto com `manage.py` (na raiz ou numa subpasta) e testes de classe tocados, com o `manage.py test` de mentira
- **Quando:** o Sentry confere os testes
- **Então:** ele roda `manage.py test` com o rótulo de cada teste, na pasta do `manage.py`; sem `manage.py`, estouro de tempo ou sem base, o teste fica sem veredito

## Caso: Django com manage.py test confere o teste de classe pelo próprio manage.py

- **Requisito:** usar o executor que o projeto declarou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um projeto cujo comando de teste é `manage.py test` e um teste novo em método de classe
- **Quando:** a análise confere a falha prévia
- **Então:** o teste vai para o executor do Django, com a classe, e o pytest não roda

## Caso: sem manage.py test o teste de classe vai para o pytest

- **Requisito:** conferir a classe pelo pytest quando o Django não é o executor
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** um projeto sem `manage.py` no comando de teste e um teste novo em método de classe
- **Quando:** a análise confere a falha prévia
- **Então:** o pytest roda com a classe do teste e o executor do Django não roda
