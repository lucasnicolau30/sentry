# Mudança só no site é julgada pelos testes de navegador

## Prompt

quando a mudanca for no site, o Sentry deve julgar pelos testes de navegador. Aprovar se os casos da mudanca tiverem teste ligado a eles, esses testes rodarem e passarem e nao houver outro problema. Se faltar um teste ou ele nao rodar, nao aprovar. O relatorio precisa dizer que a aprovacao veio dos casos testados no navegador, e nao da cobertura de linhas. A mudanca no site precisa ter uma spec propria

## Caso: mudanca so no site com spec propria e testes passando e aprovada

- **Requisito:** julgar a mudança no site pelos testes de navegador
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** só arquivos do site mudaram, com uma spec nova cujo caso tem teste de navegador
- **Quando:** a análise roda com testes e o teste do caso passa
- **Então:** o veredito é aprovado

## Caso: spec escolhida pelo nome e nova tambem aprova

- **Requisito:** vale também para uma spec escolhida pelo nome
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** a mesma mudança
- **Quando:** a análise pede só a spec nova
- **Então:** o veredito é aprovado

## Caso: mudanca so no site sem spec nova ou alterada fica inconclusiva

- **Requisito:** a mudança no site precisa de spec própria
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** o site mudou e nenhuma spec foi criada nem alterada
- **Quando:** a análise roda com testes e os testes antigos passam
- **Então:** o veredito é inconclusivo e o motivo cita a spec

## Caso: spec antiga escolhida pelo nome nao aprova mudanca no site

- **Requisito:** testes antigos passando não aprovam uma novidade
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o site mudou e a spec pedida já estava commitada sem alteração
- **Quando:** a análise roda com testes
- **Então:** o veredito é inconclusivo

## Caso: caso de navegador pulado nao aprova

- **Requisito:** se o teste não rodar, não aprovar
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** o teste do caso novo é pulado
- **Quando:** a análise roda
- **Então:** o veredito é inconclusivo e o motivo cita o caso

## Caso: teste de navegador falhando reprova

- **Requisito:** os testes precisam passar
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** o teste do caso novo falha
- **Quando:** a análise roda
- **Então:** o veredito é reprovado

## Caso: sem suite de navegador a mudanca no site fica inconclusiva

- **Requisito:** sem execução não há prova
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o projeto não declara bateria de navegador
- **Quando:** só o site muda
- **Então:** o veredito segue inconclusivo

## Caso: o relatorio diz que a aprovacao veio dos casos do navegador

- **Requisito:** o relatório diz de onde veio a aprovação
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** uma mudança no site aprovada
- **Quando:** o relatório é gravado
- **Então:** ele diz que a aprovação veio dos casos testados no navegador, não por cobertura de linhas

## Caso: o relatorio diz por que a mudanca no site ficou sem prova

- **Requisito:** quem fica bloqueado precisa saber o que falta
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** uma mudança no site sem spec própria
- **Quando:** o relatório é gravado
- **Então:** ele diz o motivo

## Caso: mudanca que tambem tem python continua julgada pela cobertura

- **Requisito:** a regra nova vale só para mudança no site
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** mudaram o site e um arquivo Python
- **Quando:** a análise roda
- **Então:** a regra do site não se aplica

## Caso: mudanca so em texto nao e tratada como mudanca no site

- **Requisito:** a regra nova vale só para mudança no site
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** média
- **Dado:** só um arquivo de texto mudou
- **Quando:** a análise roda
- **Então:** a regra do site não se aplica e o veredito segue como antes
