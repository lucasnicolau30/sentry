# App local com certificado próprio

## Prompt

Apps de desenvolvimento costumam rodar em https com certificado autoassinado (o HealthLink, por exemplo). Hoje o training, o manual e o init --app-url recusam esse app: o urlopen falha na verificação do certificado e o Playwright aborta com ERR_CERT_AUTHORITY_INVALID. O Sentry só fala com o app que o próprio roteiro ou o usuário aponta, e esse app é local, então deve aceitar o certificado autoassinado.

Decisão de implementação: a checagem de que o app responde e todo contexto do Playwright (gravação, leitura da cor do cursor, identidade do manual e do brand) ignoram erro de certificado.

## Caso: checagem do app aceita https com certificado autoassinado

- **Requisito:** o app em https com certificado próprio conta como no ar
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** um app em https cujo certificado não é de uma autoridade conhecida
- **Quando:** o training confere se o app responde
- **Então:** a conferência não verifica o certificado e o app conta como no ar
- **Entrada:** `base = https://localhost:3002`

## Caso: todo contexto do playwright ignora erro de certificado

- **Requisito:** gravar, ler a cor do cursor e ler a identidade funcionam num app com certificado próprio
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Dado:** o código do Sentry que abre contextos do Playwright (training, manual e brand)
- **Quando:** cada contexto é criado
- **Então:** todos pedem para ignorar erro de certificado
- **Entrada:** `base = https://localhost:3002`
