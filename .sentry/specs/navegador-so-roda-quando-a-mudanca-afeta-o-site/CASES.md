# Navegador só roda quando a mudança afeta o site

## Prompt

pular os testes de navegador quando a mudanca em Python nao afetar o site

## Caso: mudanca em python que nao afeta o site pula o navegador

- **Requisito:** reduzir a demora sem afirmar teste que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** o projeto declara o que afeta o site e só um outro arquivo Python mudou
- **Quando:** a análise roda com testes
- **Então:** a suíte de navegador não roda e a de Python roda inteira

## Caso: casos de navegador que nao rodaram aparecem como nao executados

- **Requisito:** reduzir a demora sem afirmar teste que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** o navegador foi pulado
- **Quando:** a análise roda com testes
- **Então:** os casos provados só por ele não aparecem como cobertos e o relatório avisa

## Caso: sem a lista declarada o navegador continua rodando

- **Requisito:** reduzir a demora sem afirmar teste que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** um projeto sem a lista
- **Quando:** a análise roda com testes
- **Então:** a suíte de navegador roda

## Caso: mudanca num arquivo da lista roda o navegador

- **Requisito:** reduzir a demora sem afirmar teste que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** mudou um arquivo declarado como afetando o site
- **Quando:** a análise roda com testes
- **Então:** a suíte de navegador roda

## Caso: mudanca no site junto com python roda o navegador

- **Requisito:** reduzir a demora sem afirmar teste que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** crítica
- **Dado:** mudaram o site e um arquivo Python
- **Quando:** a análise roda com testes
- **Então:** a suíte de navegador roda

## Caso: spec nova com caso de navegador roda o navegador

- **Requisito:** reduzir a demora sem afirmar teste que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** a mudança cria uma spec com caso de navegador
- **Quando:** a análise roda com testes
- **Então:** a suíte de navegador roda

## Caso: status e arvore sem mudanca rodam o navegador

- **Requisito:** reduzir a demora sem afirmar teste que não rodou
- **Camada:** backend
- **Tipo:** integração
- **Prioridade:** alta
- **Dado:** o status, ou uma árvore sem mudança
- **Quando:** a análise roda com testes
- **Então:** a suíte de navegador roda
