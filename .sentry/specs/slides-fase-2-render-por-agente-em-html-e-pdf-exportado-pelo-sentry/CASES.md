# slides fase 2: render por agente em HTML e PDF exportado pelo Sentry

## Prompt

Etapa 6 do planejamento-sentry.md (D3, D9, D10): sentry slides <modulo> --render [--lang pt|en] entrega ao agente (o mesmo de [video] agente; padrão claude -p com a skill frontend-slides) o esqueleto .sentry/slides/<modulo>.md, a identidade do brand.md e o template de prompt slides.md; o agente monta um HTML único em .sentry/slides/<modulo>-<idioma>.html; o Sentry exporta o PDF .sentry/slides/<modulo>-<idioma>.pdf (uma página por slide, 1920x1080, pelo Playwright, não pelo agente). Gasta tokens, só quando o usuário pede, e nunca toca no veredito. Os slides seguem a identidade do app: o prompt não pede nem permite previews de estilo, presets ou cor fora do brand. Antes de acionar o agente o Sentry recusa: brand.md inválido ou sem os cinco tokens obrigatórios (cor_fundo, cor_texto, cor_acento, fonte_titulo, fonte_corpo), template do projeto inválido, deck inválido, agente ausente, skill frontend-slides ausente (agente padrão). Depois: agente com erro, agente que não grava o HTML, HTML sem nenhum elemento com class slide. O template slides.md é embutido no pacote com override em .sentry/prompts/slides.md e sentry prompts eject slides. Sem --render o comando continua sendo só a fase 1, sem agente.

## Campos

- **render**: render — a execução de `sentry slides <modulo> --render`: o agente monta o HTML e o Sentry exporta o PDF.
- **prompt_de_slides**: prompt — o texto entregue ao agente, montado do template `slides.md` com as variáveis `titulo`, `idioma`, `deck`, `saida`, `brand` e `estilo`.
- **pre_requisito**: requisito — o que precisa existir antes de acionar o agente: brand com os cinco tokens, deck válido, agente, skill e Playwright.
- **html**: arquivo — o HTML que o agente grava em `.sentry/slides/<modulo>-<idioma>.html`: um `<section class="slide">` por slide.
- **pdf**: arquivo — o `.sentry/slides/<modulo>-<idioma>.pdf`: uma página por slide, 1920x1080.

## Caso: o prompt de slides traz o titulo o idioma o destino e os slides sem comentarios

- **Requisito:** o agente recebe o esqueleto do deck
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** prompt_de_slides/conteudo
- **Dado:** um deck com capa, o bloco `:::passos` e o fechamento, com comentários `<!-- -->` e o bloco do topo
- **Quando:** o prompt de slides em português é montado
- **Então:** o prompt cita o título, o idioma `português do Brasil`, o caminho exato de saída `.sentry/slides/<modulo>-pt.html` e o Markdown dos slides, sem o bloco do topo e sem os comentários
- **Entrada:** `prompt_de_slides = deck cadastro, pt`

## Caso: o prompt de slides nao pede previews de estilo nem permite cor fora do brand

- **Requisito:** "os slides seguem a identidade do app: o prompt não pede nem permite previews de estilo, presets ou cor fora do brand"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** prompt_de_slides/sem-estilo-livre
- **Dado:** o template padrão de slides
- **Quando:** o prompt é montado
- **Então:** o prompt diz que a identidade é a do `.sentry/brand.md`, proíbe prévias, presets e cor ou fonte fora do brand, pede um HTML único com um `<section class="slide">` por slide num palco de 1920x1080, e pede para salvar exatamente no caminho de saída
- **Entrada:** `prompt_de_slides = template padrao`

## Caso: o prompt de slides leva os tokens do brand e o bloco de estilo do texto

- **Requisito:** os slides recebem o brand e o modo procedimento (D4)
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** prompt_de_slides/brand-e-estilo
- **Dado:** um `brand.md` com os cinco tokens obrigatórios e `limite_palavras: 15`
- **Quando:** o prompt de slides é montado
- **Então:** o prompt traz o bloco de identidade com os cinco valores e o bloco de estilo com o modo procedimento "até 15 palavras por frase"
- **Entrada:** `prompt_de_slides = brand completo, limite 15`

## Caso: o template slides do projeto sobrescreve o do pacote e o eject o copia

- **Requisito:** "O template slides.md é embutido no pacote com override em .sentry/prompts/slides.md e sentry prompts eject slides"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** prompt_de_slides/override
- **Dado:** um projeto sem `.sentry/prompts/`
- **Quando:** `sentry prompts eject slides` roda e depois o arquivo é editado
- **Então:** `.sentry/prompts/slides.md` existe, igual ao do pacote, o `check` o aceita sem alteração, e depois de editado o prompt montado usa o texto do projeto
- **Entrada:** `prompt_de_slides = .sentry/prompts/slides.md`

## Caso: o check recusa template de slides sem uma variavel obrigatoria

- **Requisito:** a validação dos templates cobre o novo tipo
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** prompt_de_slides/variavel-ausente
- **Dado:** `.sentry/prompts/slides.md` sem `{{deck}}`
- **Quando:** `sentry check` roda
- **Então:** o erro cita o arquivo e diz que falta `{{deck}}`, com código de saída 1
- **Entrada:** `prompt_de_slides = sem {{deck}}`

## Caso: render monta o esqueleto aciona o agente e grava o html e o pdf

- **Requisito:** o caminho feliz da fase 2
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** render/feliz
- **Dado:** um roteiro `cadastro`, um `brand.md` com os cinco tokens, um agente que grava o HTML pedido e um exportador de PDF
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** `.sentry/slides/cadastro.md` é criado, o agente é chamado uma vez com o prompt de slides, `.sentry/slides/cadastro-pt.html` e `.sentry/slides/cadastro-pt.pdf` existem, e a saída lista os três arquivos
- **Entrada:** `render = cadastro, brand completo`

## Caso: o agente padrao e o claude com as ferramentas liberadas e o declarado em video agente vale

- **Requisito:** "o mesmo de [video] agente; padrão claude -p com a skill frontend-slides"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** render/agente
- **Dado:** primeiro sem declaração e depois `[video] agente = ["meu-agente", "--rodar", "{prompt}"]` no `sentry.toml`
- **Quando:** `sentry slides cadastro --render` roda nos dois casos
- **Então:** sem declaração o comando é `claude -p <pedido> --allowedTools ...`, com o pedido começando por `/frontend-slides`; com a declaração é o `meu-agente`, e o pedido começa por "Use a skill frontend-slides."
- **Entrada:** `render = agente padrao e declarado`

## Caso: brand sem os cinco tokens recusa o render antes de acionar o agente

- **Requisito:** "recusa ... brand.md ... sem os cinco tokens obrigatórios"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** pre_requisito/brand-incompleto
- **Dado:** um `brand.md` só com `cor_acento` e um agente que registra se foi chamado
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o erro lista `cor_fundo`, `cor_texto`, `fonte_titulo` e `fonte_corpo`, o código de saída indica falha de infraestrutura, o agente não é chamado e nenhum HTML nem PDF é criado
- **Entrada:** `pre_requisito = brand so com cor_acento`

## Caso: brand invalido recusa o render antes de acionar o agente

- **Requisito:** brand inválido recusa antes
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** pre_requisito/brand-invalido
- **Dado:** um `brand.md` com `cor_acento: verde`
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o erro cita `.sentry/brand.md` e `cor_acento`, e o agente não é chamado
- **Entrada:** `pre_requisito = cor_acento: verde`

## Caso: deck invalido recusa o render antes de acionar o agente

- **Requisito:** deck inválido recusa antes
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** pre_requisito/deck-invalido
- **Dado:** um `.sentry/slides/cadastro.md` com o bloco `:::passos` aberto e nunca fechado
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o erro cita o arquivo e diz que o bloco não foi fechado, e o agente não é chamado
- **Entrada:** `pre_requisito = deck com :::passos aberto`

## Caso: sem o agente no PATH o render para com mensagem clara

- **Requisito:** agente ausente
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** pre_requisito/sem-agente
- **Dado:** nenhum `claude` no PATH
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o erro diz que falta o agente e onde declarar outro (`[video] agente`), sem chamar nada
- **Entrada:** `pre_requisito = sem claude`

## Caso: sem a skill frontend-slides o render para com a instrucao

- **Requisito:** "skill frontend-slides ausente (agente padrão)"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** pre_requisito/sem-skill
- **Dado:** o agente padrão e nenhuma pasta `frontend-slides/SKILL.md` no projeto nem na conta
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o erro diz que falta a skill `frontend-slides`, em quais pastas ela é procurada, e o agente não é chamado
- **Entrada:** `pre_requisito = sem a skill`

## Caso: com agente declarado a skill nao e procurada

- **Requisito:** o Sentry só sabe onde o agente padrão guarda skills
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** pre_requisito/agente-declarado
- **Dado:** `[video] agente` declarado e nenhuma skill instalada
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o agente declarado é chamado, sem erro de skill ausente
- **Entrada:** `pre_requisito = agente declarado, sem skill`

## Caso: agente que termina com erro para o render com o detalhe

- **Requisito:** erro claro, sem fallback silencioso
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** render/agente-falhou
- **Dado:** um agente que sai com código 1 e uma mensagem
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o erro cita o código e o fim da mensagem do agente, o código de saída indica falha de infraestrutura e nenhum PDF é criado
- **Entrada:** `render = agente com codigo 1`

## Caso: agente que nao grava o html para o render com o que ele respondeu

- **Requisito:** "agente que não grava o HTML"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** render/sem-html
- **Dado:** um agente que termina com sucesso sem gravar o arquivo pedido
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o erro diz que o agente terminou mas não deixou o HTML, traz a resposta dele, e nenhum PDF é criado
- **Entrada:** `render = agente sem gravar`

## Caso: html antigo e apagado antes de acionar o agente

- **Requisito:** um HTML de uma rodada anterior não pode passar por saída nova
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** render/html-antigo
- **Dado:** um `.sentry/slides/cadastro-pt.html` de uma rodada anterior e um agente que não grava nada
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o render falha por falta do HTML, em vez de exportar o antigo
- **Entrada:** `render = html antigo, agente sem gravar`

## Caso: agente que passa do tempo maximo para o render

- **Requisito:** o agente não pode rodar sem fim
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** render/tempo-esgotado
- **Dado:** um agente que estoura o tempo máximo
- **Quando:** `sentry slides cadastro --render` roda
- **Então:** o erro diz que o agente passou do tempo sem terminar e nada é gravado
- **Entrada:** `render = timeout`

## Caso: o pdf tem uma pagina por slide na ordem e em 16 por 9

- **Requisito:** "uma página por slide, 1920x1080, pelo Playwright"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** pdf/uma-pagina-por-slide
- **Dado:** um HTML com três `<section class="slide">` de textos diferentes, só o ativo visível
- **Quando:** o PDF é exportado
- **Então:** o PDF tem três páginas, na ordem dos slides, cada uma com a proporção 16 por 9 e o texto do slide correspondente
- **Entrada:** `pdf = 3 slides`

## Caso: html sem nenhum slide recusa a exportacao

- **Requisito:** "HTML sem nenhum elemento com class slide"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** pdf/sem-slides
- **Dado:** um HTML sem nenhum elemento com `class="slide"`
- **Quando:** o PDF é exportado
- **Então:** o erro diz que o HTML não tem nenhum slide e como o Sentry os reconhece, e nenhum PDF é gravado
- **Entrada:** `pdf = html sem .slide`

## Caso: falha do navegador na exportacao vira erro claro

- **Requisito:** erro claro, sem fallback silencioso
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** pdf/navegador-falhou
- **Dado:** um Playwright cujo navegador falha ao abrir
- **Quando:** o PDF é exportado
- **Então:** o erro diz que a exportação falhou e traz o motivo, e nenhum PDF é gravado
- **Entrada:** `pdf = navegador que falha`

## Caso: sem a flag render o comando continua so na fase 1

- **Requisito:** "Sem --render o comando continua sendo só a fase 1, sem agente"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** render/sem-flag
- **Dado:** um roteiro `cadastro` e um agente que registra se foi chamado
- **Quando:** `sentry slides cadastro` roda, sem `--render`
- **Então:** só o esqueleto é criado, o agente não é chamado e nenhum HTML nem PDF é criado
- **Entrada:** `render = (flag ausente)`

## Classes não aplicáveis
