# slides fase 1: esqueleto em Markdown a partir do roteiro, validado no check

## Prompt

Etapa 5 do planejamento-sentry.md (D2, D10, D11, D12): sentry slides <modulo> [--lang pt|en] monta .sentry/slides/<modulo>.md a partir do mesmo roteiro do training e do manual, sem agente e sem gastar token: a capa (título do roteiro), o bloco :::passos (um slide por passo, os mesmos do manual, sem os passos com manual false) e o fechamento. Com o arquivo já existente, o Sentry reescreve só o bloco :::passos e nunca toca no resto (capa, fechamento e slides extras são de quem escreve). O sentry check valida os arquivos de .sentry/slides/ (bloco do topo com modulo, um título #, título de slide vazio, bloco :::passos fechado) e, havendo slides declarados, recusa brand.md sem os cinco tokens obrigatórios (cor_fundo, cor_texto, cor_acento, fonte_titulo, fonte_corpo). O texto escrito à mão dos slides passa pelo estilo de texto (aviso). Sem render nesta etapa (a fase 2 é o agente). Os arquivos de .sentry/slides/ são versionados.

## Campos

- **slides_md**: arquivo — o `.sentry/slides/<modulo>.md`: bloco `---` no topo com `modulo`, um `# Título` (a capa), `## Título` para cada slide extra e o bloco `:::passos` com um slide por passo do roteiro.
- **modulo**: modulo — o nome do módulo; o roteiro é `.sentry/training/<modulo>.json`.
- **idioma**: idioma — `pt` ou `en`: o idioma dos rótulos do esqueleto.
- **brand_md**: arquivo — o `.sentry/brand.md`, de onde os slides tiram a identidade.

## Caso: slides cria o esqueleto com a capa, os passos e o fechamento

- **Requisito:** "monta .sentry/slides/<modulo>.md ... a capa, o bloco :::passos ... e o fechamento"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** slides_md/criado
- **Dado:** um roteiro `cadastro` com três passos e nenhum arquivo em `.sentry/slides/`
- **Quando:** `sentry slides cadastro` roda
- **Então:** `.sentry/slides/cadastro.md` existe, com `modulo: cadastro` no topo, o título do roteiro como `# Título`, o bloco `:::passos` com os três passos e um slide `## Fechamento` com um comentário a preencher
- **Entrada:** `slides_md = cadastro, 3 passos`

## Caso: a ordem do esqueleto e capa, passos e fechamento

- **Requisito:** a ordem do deck
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** slides_md/ordem
- **Dado:** o esqueleto recém-criado
- **Quando:** o arquivo é lido de cima para baixo
- **Então:** o `# Título` vem antes do bloco `:::passos`, e o bloco vem antes do slide `## Fechamento`
- **Entrada:** `slides_md = esqueleto novo`

## Caso: os passos sao os mesmos do manual e pulam os marcados com manual false

- **Requisito:** "os mesmos do manual, sem os passos com manual false"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** slides_md/passos-do-manual
- **Dado:** um roteiro cujo primeiro passo (entrar no sistema) tem `"manual": false`
- **Quando:** `sentry slides <modulo>` roda
- **Então:** o bloco `:::passos` não traz esse passo e numera os demais de novo, a partir de 1
- **Entrada:** `slides_md = roteiro com passo manual false`

## Caso: com --lang en os rotulos do esqueleto saem em ingles

- **Requisito:** "`--lang pt|en`" (D12)
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** idioma/en
- **Dado:** um roteiro `cadastro`
- **Quando:** `sentry slides cadastro --lang en` roda
- **Então:** o slide de fechamento se chama `## Closing` e o comentário a preencher está em inglês; as falas dos passos ficam como no roteiro
- **Entrada:** `idioma = en`

## Caso: rodar de novo reescreve so o bloco de passos

- **Requisito:** "reescreve só o bloco :::passos e nunca toca no resto"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** slides_md/atualizado
- **Dado:** um `cadastro.md` em que o dev escreveu o subtítulo da capa, o texto do fechamento e um slide extra `## Antes de começar`, e um roteiro cuja fala do passo 2 mudou
- **Quando:** `sentry slides cadastro` roda de novo
- **Então:** a fala do passo 2 está atualizada, e a capa, o fechamento e o slide extra estão exatamente como o dev os deixou
- **Entrada:** `slides_md = deck editado, roteiro alterado`

## Caso: rodar de novo sem mudanca no roteiro nao altera o arquivo

- **Requisito:** idempotência
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** slides_md/idempotente
- **Dado:** um `cadastro.md` criado pelo Sentry
- **Quando:** `sentry slides cadastro` roda de novo, sem mudar o roteiro
- **Então:** o conteúdo do arquivo fica idêntico byte a byte
- **Entrada:** `slides_md = deck criado, roteiro igual`

## Caso: o que o dev editou dentro do bloco de passos e substituido

- **Requisito:** o bloco `:::passos` é do Sentry
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** slides_md/bloco-do-sentry
- **Dado:** um `cadastro.md` em que o dev trocou a fala de um passo dentro do bloco `:::passos`
- **Quando:** `sentry slides cadastro` roda de novo
- **Então:** a fala volta a ser a do roteiro (quem quer mudar um passo muda o roteiro)
- **Entrada:** `slides_md = fala editada dentro do bloco`

## Caso: modulo sem roteiro e recusado e nada e criado

- **Requisito:** erro claro, sem criar arquivo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** modulo/sem-roteiro
- **Dado:** nenhum `.sentry/training/inexistente.json`
- **Quando:** `sentry slides inexistente` roda
- **Então:** o erro diz que o roteiro não foi encontrado, o código de saída indica falha de infraestrutura e `.sentry/slides/` não é criada
- **Entrada:** `modulo = inexistente`

## Caso: slides recusa modulo com separador de caminho

- **Requisito:** o nome do módulo vira nome de arquivo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** modulo/inseguro
- **Dado:** qualquer projeto
- **Quando:** `sentry slides ../../segredo` roda
- **Então:** o erro diz que o nome é inválido, e nada é lido nem criado fora de `.sentry/slides/`
- **Entrada:** `modulo = ../../segredo`

## Caso: slides recusa idioma desconhecido

- **Requisito:** só `pt` e `en`
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** idioma/desconhecido
- **Dado:** um roteiro `cadastro`
- **Quando:** `sentry slides cadastro --lang es` roda
- **Então:** o erro lista `pt` e `en` e nada é criado
- **Entrada:** `idioma = es`

## Caso: slides sem brand completo cria o arquivo e avisa o que falta para o render

- **Requisito:** o esqueleto não precisa de identidade; o render, sim
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** brand_md/incompleto-ao-criar
- **Dado:** um projeto sem `brand.md` e um roteiro `cadastro`
- **Quando:** `sentry slides cadastro` roda
- **Então:** o arquivo é criado, o código de saída é 0 e a saída lista os cinco tokens obrigatórios que faltam no `brand.md`
- **Entrada:** `brand_md = ausente`

## Caso: slides com brand completo nao avisa de token faltando

- **Requisito:** o aviso só aparece quando falta algo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** brand_md/completo-ao-criar
- **Dado:** um `brand.md` com os cinco tokens obrigatórios
- **Quando:** `sentry slides cadastro` roda
- **Então:** a saída não cita token faltando
- **Entrada:** `brand_md = 5 tokens`

## Caso: o check valida o bloco do topo dos slides

- **Requisito:** "bloco do topo com modulo"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** slides_md/sem-modulo
- **Dado:** um `.sentry/slides/x.md` com bloco do topo sem a chave `modulo`, e um `brand.md` completo
- **Quando:** `sentry check` roda
- **Então:** o erro cita `.sentry/slides/x.md`, a chave `modulo` e o código de saída é 1
- **Entrada:** `slides_md = topo sem modulo`

## Caso: o check recusa slides sem o titulo da capa

- **Requisito:** "um título #"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** slides_md/sem-titulo
- **Dado:** um deck com o bloco do topo e nenhum `# Título`
- **Quando:** `sentry check` roda
- **Então:** o erro cita o arquivo e diz que falta o título `# `, com código de saída 1
- **Entrada:** `slides_md = sem # Titulo`

## Caso: o check recusa titulo de slide vazio com a linha

- **Requisito:** "título de slide vazio"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** slides_md/slide-sem-titulo
- **Dado:** um deck com `## ` sem texto na linha 12
- **Quando:** `sentry check` roda
- **Então:** o erro cita `.sentry/slides/x.md:12` e diz que o slide não tem título
- **Entrada:** `slides_md = ## vazio na linha 12`

## Caso: o check recusa bloco de passos aberto e nunca fechado

- **Requisito:** "bloco :::passos fechado"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** slides_md/bloco-aberto
- **Dado:** um deck com `:::passos` sem o `:::` de fechamento
- **Quando:** `sentry check` roda
- **Então:** o erro cita o arquivo e diz que o bloco não foi fechado
- **Entrada:** `slides_md = :::passos aberto`

## Caso: o check recusa slides declarados com brand sem os tokens obrigatorios

- **Requisito:** "havendo slides declarados, recusa brand.md sem os cinco tokens obrigatórios"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** brand_md/slides-sem-tokens
- **Dado:** um deck válido e um `brand.md` só com `cor_acento`
- **Quando:** `sentry check` roda
- **Então:** o erro lista `cor_fundo`, `cor_texto`, `fonte_titulo` e `fonte_corpo` como ausentes, e o código de saída é 1
- **Entrada:** `brand_md = so cor_acento`

## Caso: o check recusa slides declarados sem brand.md nenhum

- **Requisito:** idem, sem o arquivo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** brand_md/slides-sem-brand
- **Dado:** um deck válido e nenhum `brand.md`
- **Quando:** `sentry check` roda
- **Então:** o erro lista os cinco tokens obrigatórios e o código de saída é 1
- **Entrada:** `brand_md = ausente`

## Caso: o check aceita slides validos com o brand completo

- **Requisito:** o caminho feliz
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** slides_md/valido
- **Dado:** o deck que `sentry slides` criou e um `brand.md` com os cinco tokens obrigatórios
- **Quando:** `sentry check` roda
- **Então:** nenhum erro de slides é produzido e o código de saída é 0
- **Entrada:** `slides_md = deck criado, brand completo`

## Caso: sem slides declarados o brand incompleto nao e erro

- **Requisito:** quem exige os tokens é quem os usa
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** brand_md/sem-slides
- **Dado:** nenhum arquivo em `.sentry/slides/` e um `brand.md` só com `nome`
- **Quando:** `sentry check` roda
- **Então:** nenhum erro de brand é produzido e o código de saída é 0
- **Entrada:** `slides_md = nenhum`

## Caso: o texto escrito a mao dos slides passa pelo estilo de texto

- **Requisito:** "O texto escrito à mão dos slides passa pelo estilo de texto (aviso)"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** slides_md/estilo-de-texto
- **Dado:** um deck com `poderosa` num parágrafo da capa (linha 6) e `robusta` na fala de um passo dentro do bloco `:::passos`
- **Quando:** `sentry check` roda
- **Então:** há um aviso de texto citando `.sentry/slides/x.md:6` e `poderosa`, nenhum aviso pelo bloco de passos, e o código de saída é 0
- **Entrada:** `slides_md = poderosa na capa, robusta no bloco`

## Classes não aplicáveis
