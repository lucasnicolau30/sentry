# archive por rota funciona fora do repositório do Sentry

## Prompt

termina todos os comando

## Campos

- **captura**: arquivo — o script de captura e o projeto onde ele roda

## Caso: captura usa o script do pacote num projeto comum

- **Requisito:** o modo por rota funciona em qualquer projeto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** captura/projeto
- **Dado:** um projeto com o Playwright do Node na raiz ou em frontend/, sem a pasta de scripts do Sentry
- **Quando:** a captura roda
- **Então:** o script do pacote é executado de dentro do node_modules do projeto
- **Entrada:** `captura = projeto`

## Caso: sem o playwright do node o erro diz o que instalar

- **Requisito:** o erro diz como resolver
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** captura/projeto
- **Dado:** um projeto sem o Playwright do Node
- **Quando:** a captura roda
- **Então:** o erro traz os dois comandos de instalação, sem chamar o Node
- **Entrada:** `captura = projeto`

## Caso: o script de captura vai dentro do pacote

- **Requisito:** quem instala o Sentry recebe o script
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** captura/projeto
- **Dado:** o pyproject do Sentry
- **Quando:** o pacote é montado
- **Então:** o script está dentro do pacote e declarado como dado dele
- **Entrada:** `captura = projeto`
