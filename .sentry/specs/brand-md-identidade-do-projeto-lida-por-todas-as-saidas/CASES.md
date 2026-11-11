# brand.md: identidade do projeto lida por todas as saídas

## Prompt

Etapa 1 do planejamento-sentry.md (D8): criar o .sentry/brand.md, a identidade única do projeto (cores, fontes, logo, idioma, limite de palavras), com tokens no topo (front matter, chaves em português: nome, cor_fundo, cor_texto, cor_acento, cor_info, cor_sucesso, cor_atencao, fonte_titulo, fonte_corpo, logo, idioma, limite_palavras) e prosa de direção no corpo. Decisões do Lucas: (1) chaves em português; (2) o sentry check só valida o que está preenchido: cor que não é hex válido, chave desconhecida ou fonte vazia é erro; token ausente não é erro, quem exige os 5 obrigatórios (fundo, texto, acento, fonte de título e de corpo) é o comando que os usa, os slides; (3) sentry init cria o esqueleto do brand.md sem sobrescrever e, com --app-url <url>, lê o app no Playwright (o mesmo do manual) e preenche só os tokens vazios, nunca sobrescreve o que foi escrito à mão; sem a flag só cria o esqueleto. Sem mudar nenhuma saída existente (promo, training, manual) nesta etapa. O brand.md é versionado (não entra no .gitignore).

## Campos

- **brand_md**: arquivo — o `.sentry/brand.md` do projeto: tokens no front matter (`chave: valor`, entre duas linhas `---`) e prosa de direção no corpo. Ausente é um estado válido: nenhum comando existente passa a exigi-lo.
- **cor**: cor — valor dos tokens `cor_fundo`, `cor_texto`, `cor_acento`, `cor_info`, `cor_sucesso` e `cor_atencao`: `#RGB` ou `#RRGGBB`, sem diferenciar maiúsculas de minúsculas.
- **fonte**: fonte — valor de `fonte_titulo` e `fonte_corpo`: o nome de uma família tipográfica; vazio entre aspas é inválido.
- **chave**: chave — nome de um token no front matter; só valem as chaves `nome`, `cor_fundo`, `cor_texto`, `cor_acento`, `cor_info`, `cor_sucesso`, `cor_atencao`, `fonte_titulo`, `fonte_corpo`, `logo`, `idioma`, `limite_palavras` e `evitar`.
- **idioma**: idioma — valor do token `idioma`: `pt` ou `en`.
- **limite_palavras**: inteiro — palavras por frase de procedimento; inteiro maior ou igual a 1; sem teto declarado.
- **app_url**: url — valor de `--app-url` no `sentry init`: um endereço `http://` ou `https://` de um app no ar.

## Caso: brand.md ausente não é erro nem muda o check

- **Requisito:** "Sem mudar nenhuma saída existente nesta etapa"; token ausente não é erro
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** brand_md/ausente
- **Dado:** um projeto sem `.sentry/brand.md`
- **Quando:** o brand é carregado e o `sentry check` roda
- **Então:** o carregamento devolve vazio, não há nenhum erro de brand e o `check` termina como terminava antes desta mudança
- **Entrada:** `brand_md = arquivo inexistente`

## Caso: brand.md valido tem os tokens lidos e a prosa preservada

- **Requisito:** tokens no topo (front matter) e prosa de direção no corpo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** brand_md/valido
- **Dado:** um `brand.md` com `nome`, `cor_acento`, `fonte_corpo` e um parágrafo de direção abaixo do front matter
- **Quando:** o brand é carregado
- **Então:** cada token é devolvido com o valor escrito, sem as aspas, e o corpo em prosa é devolvido intacto
- **Entrada:** `brand_md = front matter com 3 tokens e 1 paragrafo`

## Caso: brand.md sem front matter e so prosa nao tem tokens nem erro

- **Requisito:** o `check` só valida o que está preenchido
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** brand_md/sem-front-matter
- **Dado:** um `brand.md` que só tem texto, sem as linhas `---`
- **Quando:** o brand é carregado e validado
- **Então:** nenhum token é devolvido e nenhum erro é produzido
- **Entrada:** `brand_md = apenas prosa`

## Caso: linha do front matter sem dois pontos e erro com o numero da linha

- **Requisito:** erro claro, dizendo em que linha
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** brand_md/front-matter-malformado
- **Dado:** um `brand.md` cujo front matter tem a linha `cor_acento #39ff14`
- **Quando:** o brand é validado
- **Então:** há um erro que cita `.sentry/brand.md`, a linha do problema e que faltam os dois pontos
- **Entrada:** `brand_md = linha sem dois pontos`

## Caso: front matter aberto e nunca fechado e erro

- **Requisito:** erro claro para arquivo malformado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** brand_md/front-matter-sem-fechamento
- **Dado:** um `brand.md` que começa com `---` e não tem a linha `---` de fechamento
- **Quando:** o brand é validado
- **Então:** há um erro dizendo que o front matter não foi fechado, e nenhum token é devolvido
- **Entrada:** `brand_md = abre --- e nao fecha`

## Caso: cor em hex de 3 ou 6 digitos e aceita em qualquer caixa

- **Requisito:** cor que não é hex válido é erro; as válidas passam
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** cor/valida
- **Dado:** tokens de cor `#39ff14`, `#0A0` e `#050806`
- **Quando:** o brand é validado
- **Então:** nenhum erro é produzido
- **Entrada:** `cor = #39ff14, #0A0, #050806`

## Caso: cor que nao e hex e erro com o token e o valor

- **Requisito:** "cor que não é hex válido ... é erro"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** cor/invalida
- **Dado:** `cor_acento: verde` e `cor_fundo: #12345`
- **Quando:** o brand é validado
- **Então:** há um erro por token, cada um citando a chave, o valor recebido e o formato aceito (`#RGB` ou `#RRGGBB`)
- **Entrada:** `cor = verde, #12345`

## Caso: cor vazia entre aspas e erro e cor sem valor e ignorada

- **Requisito:** token ausente não é erro; só o que está preenchido é validado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** cor/vazia
- **Dado:** `cor_texto:` sem valor e `cor_info: ""` com aspas vazias
- **Quando:** o brand é validado
- **Então:** `cor_texto` não gera erro, e `cor_info` gera um erro dizendo que o valor está vazio
- **Entrada:** `cor = (sem valor) e ""`

## Caso: fonte preenchida e aceita e fonte vazia entre aspas e erro

- **Requisito:** "fonte vazia entre aspas é erro"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** fonte/valida
- **Dado:** `fonte_titulo: Geist` e `fonte_corpo: ""`
- **Quando:** o brand é validado
- **Então:** `fonte_titulo` não gera erro e `fonte_corpo` gera um erro de valor vazio
- **Entrada:** `fonte = Geist e ""`

## Caso: fonte ausente nao e erro

- **Requisito:** token ausente não é erro
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** fonte/ausente
- **Dado:** um `brand.md` sem `fonte_titulo` nem `fonte_corpo`
- **Quando:** o brand é validado
- **Então:** nenhum erro é produzido
- **Entrada:** `fonte = (ausente)`

## Caso: chave desconhecida e erro listando as chaves aceitas

- **Requisito:** "chave desconhecida ... é erro"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** chave/desconhecida
- **Dado:** um `brand.md` com `cor_destaque: #39ff14`
- **Quando:** o brand é validado
- **Então:** há um erro que cita `cor_destaque` e lista as chaves aceitas
- **Entrada:** `chave = cor_destaque`

## Caso: todas as chaves declaradas sao aceitas

- **Requisito:** chaves em português, as 13 declaradas
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** chave/conhecida
- **Dado:** um `brand.md` com as 13 chaves, cada uma com valor válido
- **Quando:** o brand é validado
- **Então:** nenhum erro é produzido e os 13 tokens são devolvidos
- **Entrada:** `chave = nome, cor_fundo, cor_texto, cor_acento, cor_info, cor_sucesso, cor_atencao, fonte_titulo, fonte_corpo, logo, idioma, limite_palavras, evitar`

## Caso: idioma pt ou en e aceito e outro valor e erro

- **Requisito:** o idioma segue o `--lang pt|en` dos vídeos
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** idioma/valido
- **Dado:** `idioma: pt`, depois `idioma: en`, depois `idioma: es`
- **Quando:** o brand é validado em cada caso
- **Então:** `pt` e `en` não geram erro e `es` gera um erro que lista `pt` e `en`
- **Entrada:** `idioma = pt, en, es`

## Caso: limite de palavras ausente ou sem valor e aceito

- **Requisito:** token ausente não é erro
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** limite_palavras/vazio
- **Dado:** um `brand.md` sem `limite_palavras`, e outro com `limite_palavras:` sem valor
- **Quando:** o brand é validado
- **Então:** nenhum erro é produzido nos dois
- **Entrada:** `limite_palavras = (ausente) e (sem valor)`

## Caso: limite de palavras que nao e numero e erro

- **Requisito:** o limite é um inteiro
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** limite_palavras/nao-numerico
- **Dado:** `limite_palavras: vinte`
- **Quando:** o brand é validado
- **Então:** há um erro dizendo que o limite deve ser um inteiro maior ou igual a 1
- **Entrada:** `limite_palavras = vinte`

## Caso: limite de palavras negativo e erro

- **Requisito:** o limite é um inteiro maior ou igual a 1
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** limite_palavras/negativo
- **Dado:** `limite_palavras: -5`
- **Quando:** o brand é validado
- **Então:** há um erro dizendo que o limite deve ser um inteiro maior ou igual a 1
- **Entrada:** `limite_palavras = -5`

## Caso: limite de palavras zero e erro

- **Requisito:** o limite é um inteiro maior ou igual a 1
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** limite_palavras/zero
- **Dado:** `limite_palavras: 0`
- **Quando:** o brand é validado
- **Então:** há o mesmo erro de inteiro maior ou igual a 1
- **Entrada:** `limite_palavras = 0`

## Caso: limite de palavras 20 e aceito

- **Requisito:** limite de palavras por frase de procedimento (20 no modo procedimento)
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** limite_palavras/valido
- **Dado:** `limite_palavras: 20`
- **Quando:** o brand é validado
- **Então:** nenhum erro é produzido e o token é devolvido como o inteiro 20
- **Entrada:** `limite_palavras = 20`

## Caso: os cinco tokens obrigatorios dos slides faltam quando o brand esta vazio

- **Requisito:** quem exige os 5 obrigatórios (fundo, texto, acento, fonte de título e de corpo) é o comando que os usa
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** brand_md/tokens-obrigatorios-ausentes
- **Dado:** um `brand.md` com só `nome` e `logo` preenchidos
- **Quando:** o brand é consultado pelos tokens obrigatórios dos slides
- **Então:** a consulta devolve `cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo` e `fonte_corpo` como ausentes, e `sentry check` continua sem erro de brand
- **Entrada:** `brand_md = so nome e logo`

## Caso: o check mostra o erro do brand.md invalido e sai com codigo 1

- **Requisito:** o `sentry check` valida o `brand.md` preenchido
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** brand_md/invalido
- **Dado:** um projeto com uma spec válida e um `brand.md` com `cor_acento: verde`
- **Quando:** `sentry check` roda
- **Então:** a saída traz o erro de brand citando `.sentry/brand.md`, `cor_acento` e `verde`, e o código de saída é 1
- **Entrada:** `brand_md = cor_acento: verde`

## Caso: o check segue verde com um brand.md valido e so com tokens vazios

- **Requisito:** "token ausente não é erro"; o esqueleto do `init` passa no `check`
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** brand_md/esqueleto
- **Dado:** um projeto com uma spec válida e o `brand.md` exatamente como o `init` o criou, com todos os tokens vazios
- **Quando:** `sentry check` roda
- **Então:** não há erro de brand e o código de saída é 0
- **Entrada:** `brand_md = esqueleto do init`

## Caso: init cria o esqueleto do brand.md com os 13 tokens e comentarios

- **Requisito:** "sentry init cria o esqueleto do brand.md"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** brand_md/criado-pelo-init
- **Dado:** um projeto sem `.sentry/brand.md`
- **Quando:** `sentry init` roda sem `--app-url`
- **Então:** `.sentry/brand.md` existe, traz as 13 chaves sem valor, comentários explicando cada uma e quais são obrigatórios para slides, e `.sentry/brand.md` aparece na lista do que o `init` criou
- **Entrada:** `brand_md = projeto novo`

## Caso: init repetido nao sobrescreve o brand.md existente

- **Requisito:** "sem sobrescrever"; o `init` é idempotente
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** brand_md/preservado
- **Dado:** um `.sentry/brand.md` já preenchido à mão
- **Quando:** `sentry init` roda de novo, com e sem `--app-url`
- **Então:** o conteúdo do `brand.md` fica idêntico byte a byte e o arquivo não consta como criado
- **Entrada:** `brand_md = preenchido a mao`

## Caso: o gitignore escrito pelo init nao ignora o brand.md

- **Requisito:** "O brand.md é versionado (não entra no .gitignore)"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** brand_md/versionado
- **Dado:** um projeto novo
- **Quando:** `sentry init` roda
- **Então:** nenhuma linha do `.gitignore` escrito pelo `init` casa com `.sentry/brand.md`, e o Git não o ignora
- **Entrada:** `brand_md = .gitignore do init`

## Caso: app-url valida preenche os tokens vazios com o que o app declara

- **Requisito:** `--app-url` lê o app no Playwright e preenche os tokens vazios
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** app_url/valida
- **Dado:** um app no ar cujo tema declara nome, fundo, texto, acento, fontes de título e de corpo e logo, e um `brand.md` com todos os tokens vazios
- **Quando:** `sentry init --app-url <url>` roda
- **Então:** `nome`, `cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo`, `fonte_corpo` e `logo` são preenchidos com o que o app declara, as cores em `#rrggbb`, o `logo` como endereço absoluto, e os demais tokens continuam vazios
- **Entrada:** `app_url = http://127.0.0.1:5173`

## Caso: a leitura do app nunca sobrescreve um token ja escrito

- **Requisito:** "preenche só os tokens vazios, nunca sobrescreve o que foi escrito à mão"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** app_url/token-ja-preenchido
- **Dado:** um `brand.md` com `cor_acento: #ff0000` e `fonte_corpo: Inter`, e um app cujo tema declara outras cores e fontes
- **Quando:** `sentry init --app-url <url>` roda
- **Então:** `cor_acento` e `fonte_corpo` mantêm os valores escritos, e só os tokens vazios recebem o que o app declara
- **Entrada:** `app_url = app com tema diferente do brand.md`

## Caso: a leitura preserva a prosa e os comentarios do brand.md

- **Requisito:** a prosa de direção é de quem escreve; o Sentry só preenche tokens
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** app_url/preserva-prosa
- **Dado:** um `brand.md` com prosa de direção e comentários no front matter
- **Quando:** `sentry init --app-url <url>` preenche os tokens
- **Então:** a prosa e os comentários continuam no arquivo, na mesma ordem
- **Entrada:** `app_url = brand.md com prosa`

## Caso: app-url sem http ou https e recusada antes de criar qualquer coisa

- **Requisito:** tudo que dá para recusar sem gravar é recusado antes
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** app_url/formato-invalido
- **Dado:** um projeto novo
- **Quando:** `sentry init --app-url localhost:5173` roda
- **Então:** o erro diz que o endereço precisa começar com `http://` ou `https://`, e nada é criado (nem `.sentry/`, nem `sentry.toml`, nem `brand.md`)
- **Entrada:** `app_url = localhost:5173`

## Caso: app fora do ar recusa o init com mensagem clara e nada criado

- **Requisito:** erro claro, sem fallback silencioso
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** app_url/app-fora-do-ar
- **Dado:** nenhum servidor escutando no endereço
- **Quando:** `sentry init --app-url http://127.0.0.1:9` roda
- **Então:** o erro diz que o app não respondeu e para subi-lo antes de ler a identidade, o código de saída indica falha de infraestrutura e nada é criado
- **Entrada:** `app_url = http://127.0.0.1:9`

## Caso: Playwright ausente recusa o init com a instrucao de instalar

- **Requisito:** "lê o app no Playwright (o mesmo do manual)"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** app_url/playwright-ausente
- **Dado:** um ambiente sem o pacote Playwright
- **Quando:** `sentry init --app-url <url>` roda
- **Então:** o erro diz que falta o Playwright e traz o comando de instalação, sem instalar nada sozinho, e nada é criado
- **Entrada:** `app_url = http://127.0.0.1:5173 sem playwright`

## Caso: init sem app-url nao abre navegador nem exige Playwright

- **Requisito:** "sem a flag só cria o esqueleto"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** app_url/ausente
- **Dado:** um ambiente sem Playwright
- **Quando:** `sentry init` roda sem `--app-url`
- **Então:** o `init` termina como antes, cria o esqueleto do `brand.md` e não tenta carregar o navegador
- **Entrada:** `app_url = (flag ausente)`

## Classes não aplicáveis

- **limite_palavras/limite-superior**: o limite de palavras não tem teto declarado.
