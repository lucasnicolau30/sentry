# estilo de texto: padrões PT-BR e modo procedimento no check e nos prompts

## Prompt

Etapa 4 do planejamento-sentry.md (D4, D14, D15): o estilo de texto entra na padronização. (1) Os padrões de texto genérico em português (palavras e frases a evitar, "não é X, é Y", gerundismo) ficam embutidos no pacote. (2) O sentry check avisa, sem nunca reprovar nem mudar o código de saída, sobre o texto das falas dos roteiros do training e do texto escrito à mão das seções do manual: palavra ou frase banida, padrão "não é X, é Y", gerundismo, mais de um travessão no mesmo parágrafo e termo que o projeto pediu para evitar; nas falas ainda valem o modo procedimento: frase acima do limite de palavras (20, ou o limite_palavras do brand.md) e mais de uma ação na mesma frase. (3) O brand.md ganha o token evitar (lista separada por vírgula de termos que o projeto proíbe). (4) Os templates de prompt ganham a variável opcional {{estilo}}: um bloco de estilo do texto, com o modo procedimento (training, e slides depois) e a lista do que evitar, no idioma do prompt; o promo recebe só a parte contra texto genérico. Projeto com idioma en no brand não tem o texto verificado (as listas são em português).

## Campos

- **texto**: trecho — o texto de uma fala de roteiro ou de um parágrafo escrito à mão numa seção do manual.
- **palavra_banida**: termo — uma palavra ou frase da lista de texto genérico em português, ou um termo de `evitar` no `brand.md`.
- **limite_de_palavras**: limite — palavras por frase de procedimento: 20, ou o `limite_palavras` do `brand.md`; maior ou igual a 1.
- **evitar**: lista — o token `evitar` do `brand.md`: termos separados por vírgula, sem item vazio.
- **estilo**: bloco — a variável `{{estilo}}` dos templates de prompt.
- **fonte_do_texto**: fonte — de onde o texto vem: `fala` (roteiro) ou `secao` (Markdown do manual).

## Caso: palavra banida numa fala gera aviso com o arquivo e o passo

- **Requisito:** "palavra ou frase banida" nas falas dos roteiros
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** palavra_banida/palavra
- **Dado:** um roteiro cujo passo 2 tem a fala "Uma ferramenta robusta para criar contas."
- **Quando:** os avisos de texto do projeto são calculados
- **Então:** há um aviso que cita o roteiro, o passo 2 e a palavra `robusta`
- **Entrada:** `palavra_banida = robusta`

## Caso: a busca ignora maiusculas e acentos

- **Requisito:** a lista pega a palavra como ela vier escrita
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** palavra_banida/caixa-e-acento
- **Dado:** falas com "ROBUSTO" e com "Revolucionario" (sem acento)
- **Quando:** os avisos de texto são calculados
- **Então:** cada uma gera um aviso
- **Entrada:** `palavra_banida = ROBUSTO, Revolucionario`

## Caso: palavra banida so vale inteira

- **Requisito:** `robustez` não é `robusto`; só a palavra inteira conta
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** palavra_banida/dentro-de-outra
- **Dado:** uma fala com "A robustez do cadastro."
- **Quando:** os avisos de texto são calculados
- **Então:** nenhum aviso é produzido
- **Entrada:** `palavra_banida = robustez`

## Caso: frase banida gera aviso

- **Requisito:** frases de enchimento ("vale ressaltar que", "no mundo atual"...)
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** palavra_banida/frase
- **Dado:** uma fala com "Vale ressaltar que o cadastro é rápido."
- **Quando:** os avisos de texto são calculados
- **Então:** há um aviso citando a frase `vale ressaltar`
- **Entrada:** `palavra_banida = vale ressaltar`

## Caso: o padrao nao e X e Y gera aviso

- **Requisito:** "padrão 'não é X, é Y'"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** palavra_banida/nao-e-x-e-y
- **Dado:** uma fala com "Não é um teste, é uma garantia."
- **Quando:** os avisos de texto são calculados
- **Então:** há um aviso do padrão "não é X, é Y"
- **Entrada:** `texto = Não é um teste, é uma garantia.`

## Caso: o padrao nao se trata de X mas de Y gera aviso

- **Requisito:** a variante do mesmo padrão
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** palavra_banida/nao-se-trata
- **Dado:** uma fala com "Não se trata de velocidade, mas de confiança."
- **Quando:** os avisos de texto são calculados
- **Então:** há um aviso do padrão "não é X, é Y"
- **Entrada:** `texto = Não se trata de velocidade, mas de confiança.`

## Caso: gerundismo gera aviso

- **Requisito:** "gerundismo"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** palavra_banida/gerundismo
- **Dado:** uma fala com "Vou estar enviando o formulário."
- **Quando:** os avisos de texto são calculados
- **Então:** há um aviso de gerundismo
- **Entrada:** `texto = Vou estar enviando o formulário.`

## Caso: frase acima do limite padrao de 20 palavras gera aviso com a contagem

- **Requisito:** "frase acima do limite de palavras (20...)" nas falas
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** limite_de_palavras/acima
- **Dado:** uma fala de uma frase com 25 palavras e um projeto sem `limite_palavras`
- **Quando:** os avisos de texto são calculados
- **Então:** há um aviso dizendo que a frase tem 25 palavras e que o limite é 20
- **Entrada:** `limite_de_palavras = 25 palavras, limite 20`

## Caso: frase de exatamente 20 palavras passa

- **Requisito:** o limite é "até 20"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** limite_de_palavras/no-limite
- **Dado:** uma fala de uma frase com exatamente 20 palavras
- **Quando:** os avisos de texto são calculados
- **Então:** nenhum aviso de tamanho é produzido
- **Entrada:** `limite_de_palavras = 20 palavras`

## Caso: o limite_palavras do brand.md vale no lugar do 20

- **Requisito:** "ou o limite_palavras do brand.md"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** limite_de_palavras/do-brand
- **Dado:** `limite_palavras: 10` no `brand.md` e uma fala com uma frase de 14 palavras
- **Quando:** os avisos de texto são calculados
- **Então:** há um aviso dizendo que a frase tem 14 palavras e que o limite é 10
- **Entrada:** `limite_de_palavras = 10 (brand), frase de 14`

## Caso: duas acoes na mesma frase geram aviso

- **Requisito:** "mais de uma ação na mesma frase"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** limite_de_palavras/duas-acoes
- **Dado:** uma fala com "Clique em Salvar e digite o seu nome."
- **Quando:** os avisos de texto são calculados
- **Então:** há um aviso de mais de uma ação na mesma frase, citando `clique` e `digite`
- **Entrada:** `texto = Clique em Salvar e digite o seu nome.`

## Caso: uma acao por frase passa

- **Requisito:** o aviso é só para mais de uma ação
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** limite_de_palavras/uma-acao
- **Dado:** uma fala com "Clique em Salvar. Digite o seu nome."
- **Quando:** os avisos de texto são calculados
- **Então:** nenhum aviso é produzido
- **Entrada:** `texto = Clique em Salvar. Digite o seu nome.`

## Caso: mais de um travessao no mesmo paragrafo gera aviso

- **Requisito:** "mais de um travessão no mesmo parágrafo"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** palavra_banida/travessao
- **Dado:** uma fala com dois travessões, e outra com um só
- **Quando:** os avisos de texto são calculados
- **Então:** só a primeira gera aviso
- **Entrada:** `texto = dois travessoes / um travessao`

## Caso: termo de evitar do brand.md gera aviso

- **Requisito:** "termo que o projeto pediu para evitar"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** evitar/termo-do-projeto
- **Dado:** `evitar: seção, área` no `brand.md` e uma fala com "Abra a área de cadastro."
- **Quando:** os avisos de texto são calculados
- **Então:** há um aviso citando `área`
- **Entrada:** `evitar = seção, área`

## Caso: o token evitar aceita lista separada por virgula

- **Requisito:** "lista separada por vírgula de termos que o projeto proíbe"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** evitar/lista
- **Dado:** `evitar: seção,  área , bloco`
- **Quando:** o brand é lido
- **Então:** os termos são `seção`, `área` e `bloco`, sem espaços nas pontas
- **Entrada:** `evitar = seção,  área , bloco`

## Caso: o token evitar com item vazio e erro do brand

- **Requisito:** a lista não aceita item vazio
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** evitar/item-vazio
- **Dado:** `evitar: seção, , bloco`
- **Quando:** o brand é validado
- **Então:** há um erro que cita `evitar` e diz que há um item vazio
- **Entrada:** `evitar = seção, , bloco`

## Caso: texto limpo nao gera aviso

- **Requisito:** só o que bate com o padrão é avisado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** texto/limpo
- **Dado:** falas "Abra a página inicial." e "Clique em Criar conta."
- **Quando:** os avisos de texto são calculados
- **Então:** nenhum aviso é produzido
- **Entrada:** `texto = falas curtas e diretas`

## Caso: todas as falas dos roteiros sao verificadas

- **Requisito:** "o texto das falas dos roteiros do training"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** fonte_do_texto/fala
- **Dado:** dois roteiros, cada um com uma fala com palavra banida
- **Quando:** os avisos de texto do projeto são calculados
- **Então:** há um aviso por roteiro, citando o arquivo de cada um
- **Entrada:** `fonte_do_texto = 2 roteiros`

## Caso: o texto escrito a mao das secoes do manual e verificado com arquivo e linha

- **Requisito:** "o texto escrito à mão das seções do manual"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** fonte_do_texto/secao
- **Dado:** uma seção `.sentry/manual/secoes/cadastro.md` com a palavra `poderoso` na linha 9
- **Quando:** os avisos de texto do projeto são calculados
- **Então:** há um aviso citando `.sentry/manual/secoes/cadastro.md:9` e a palavra
- **Entrada:** `fonte_do_texto = secao com poderoso na linha 9`

## Caso: a secao ignora o bloco de passos os comentarios e o front matter

- **Requisito:** os passos vêm do roteiro; comentário e metadados não são texto do manual
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** fonte_do_texto/secao-so-o-que-e-de-quem-escreve
- **Dado:** uma seção com `robusto` dentro do bloco `:::passos`, dentro de um comentário `<!-- -->` e no front matter
- **Quando:** os avisos de texto são calculados
- **Então:** nenhum aviso é produzido por esses três trechos
- **Entrada:** `fonte_do_texto = robusto em passos, comentario e front matter`

## Caso: as regras de procedimento nao valem para o paragrafo da secao

- **Requisito:** limite de palavras e uma ação por frase são do modo procedimento, das falas
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** fonte_do_texto/secao-sem-procedimento
- **Dado:** um parágrafo de seção com uma frase de 30 palavras e duas ações
- **Quando:** os avisos de texto são calculados
- **Então:** nenhum aviso de tamanho nem de ação é produzido para ele
- **Entrada:** `fonte_do_texto = paragrafo longo de secao`

## Caso: projeto com idioma en no brand nao tem o texto verificado

- **Requisito:** "as listas são em português"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** texto/idioma-en
- **Dado:** `idioma: en` no `brand.md` e uma fala com `robusto`
- **Quando:** os avisos de texto são calculados
- **Então:** nenhum aviso é produzido
- **Entrada:** `texto = fala com robusto, idioma en`

## Caso: o check mostra os avisos de texto e continua com codigo 0

- **Requisito:** "avisa, sem nunca reprovar nem mudar o código de saída"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** texto/no-check
- **Dado:** uma spec válida e um roteiro com uma fala com palavra banida
- **Quando:** `sentry check` roda
- **Então:** a saída traz o aviso com o arquivo e o passo, e o código de saída é 0
- **Entrada:** `texto = fala com robusta`

## Caso: o check sem avisos de texto nao imprime a secao de avisos

- **Requisito:** só aparece quando há o que dizer
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** texto/check-limpo
- **Dado:** uma spec válida e um roteiro com falas limpas
- **Quando:** `sentry check` roda
- **Então:** a saída não tem nenhuma linha de aviso de texto, e o código de saída é 0
- **Entrada:** `texto = falas limpas`

## Caso: o prompt do promo traz o bloco de estilo sem as regras de procedimento

- **Requisito:** "o promo recebe só a parte contra texto genérico"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** estilo/promo
- **Dado:** um projeto sem `brand.md`
- **Quando:** o prompt do promo em português é montado
- **Então:** o prompt traz o bloco "Estilo do texto" com o aviso contra texto genérico e o teste de "serve em outro produto", e não traz "modo procedimento" nem limite de palavras
- **Entrada:** `estilo = promo.pt`

## Caso: o prompt do training traz o modo procedimento com o limite do brand

- **Requisito:** "o modo procedimento (training, e slides depois)"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** estilo/training
- **Dado:** `limite_palavras: 15` no `brand.md`
- **Quando:** o prompt do training é montado
- **Então:** o bloco traz o modo procedimento (verbo no imperativo, uma ação por frase) com "até 15 palavras", e vem antes da linha "Passos:"
- **Entrada:** `estilo = training, limite 15`

## Caso: o bloco de estilo do promo em ingles sai em ingles

- **Requisito:** "no idioma do prompt"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** estilo/promo-en
- **Dado:** um projeto sem `brand.md`
- **Quando:** o prompt do promo em inglês é montado
- **Então:** o bloco de estilo está em inglês e não cita as palavras em português
- **Entrada:** `estilo = promo.en`

## Caso: os termos de evitar do brand entram no bloco de estilo

- **Requisito:** a lista do projeto vai junto da lista padrão
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** estilo/evitar
- **Dado:** `evitar: seção, área` no `brand.md`
- **Quando:** o prompt do training é montado
- **Então:** o bloco cita `seção` e `área` como termos que o projeto evita
- **Entrada:** `estilo = evitar seção, área`

## Caso: template do projeto sem a variavel estilo nao recebe o bloco

- **Requisito:** `{{estilo}}` é opcional; quem a tira do template não a recebe
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** estilo/template-sem-a-variavel
- **Dado:** `.sentry/prompts/promo.pt.md` sem `{{estilo}}`
- **Quando:** o prompt do promo é montado
- **Então:** o prompt não traz o bloco de estilo, e o `check` não acusa a falta
- **Entrada:** `estilo = template do projeto sem {{estilo}}`

## Classes não aplicáveis

