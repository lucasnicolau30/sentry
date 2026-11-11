# templates de prompt: promo e training saem de arquivos .md com override no projeto

## Prompt

Etapa 2 do planejamento-sentry.md (D6, D9, D13): mover os prompts do promo (PROMPTS pt e en, em promo.py) e do training (montar_prompt, em training.py) para templates .md embutidos no pacote (promo.pt.md, promo.en.md, training.md), com variáveis {{nome}}. O projeto pode sobrescrever criando .sentry/prompts/<nome>.md (sentry prompts eject <tipo> copia o padrão; nunca sobrescreve um arquivo existente); o Sentry usa o do projeto se existir, senão o do pacote. O sentry check valida os templates do projeto (variável desconhecida, variável obrigatória ausente, nome de arquivo desconhecido = erro). Sem brand.md e sem promo.md, o prompt de promo e de training sai idêntico ao de hoje. Com brand.md, os tokens preenchidos e a prosa entram no prompt como bloco de identidade ({{brand}}); com .sentry/promo.md opcional, o briefing entra no prompt do promo ({{insumo}}). Um brand.md inválido recusa o promo e o training antes de acionar o agente.

## Campos

- **template**: arquivo — um template de prompt em Markdown com variáveis `{{nome}}`; o do pacote é o padrão e o de `.sentry/prompts/<nome>.md` o sobrescreve.
- **variavel**: variavel — um nome entre `{{ }}`. Aceitas no promo: `brand` e `insumo` (ambas opcionais). Aceitas no training: `titulo`, `gravacao`, `duracao`, `idioma`, `saida` e `passos` (todas obrigatórias) e `brand` (opcional).
- **tipo**: tipo — o argumento de `sentry prompts eject`: `promo` ou `training`.
- **brand_md**: arquivo — o `.sentry/brand.md` do projeto, que alimenta `{{brand}}`.
- **promo_md**: arquivo — o `.sentry/promo.md` opcional, que alimenta `{{insumo}}`: o briefing do promo.

## Caso: o prompt do promo em portugues sai identico ao de hoje sem brand.md nem promo.md

- **Requisito:** "Sem brand.md e sem promo.md, o prompt de promo ... sai idêntico ao de hoje"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** template/pacote-padrao
- **Dado:** um projeto sem `.sentry/prompts/`, sem `brand.md` e sem `promo.md`
- **Quando:** o prompt do promo em português é montado
- **Então:** o texto, até o bloco de estilo do texto (etapa 4), é exatamente o que `PROMPTS["pt"]` tinha antes desta mudança
- **Entrada:** `template = promo.pt.md do pacote`

## Caso: o prompt do promo em ingles sai identico ao de hoje

- **Requisito:** idem, no idioma inglês
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** template/pacote-padrao-en
- **Dado:** um projeto sem override, sem `brand.md` e sem `promo.md`
- **Quando:** o prompt do promo em inglês é montado
- **Então:** o texto, até o bloco de estilo do texto (etapa 4), é exatamente o que `PROMPTS["en"]` tinha antes desta mudança
- **Entrada:** `template = promo.en.md do pacote`

## Caso: o prompt do training sai identico ao de hoje sem brand.md

- **Requisito:** "o prompt de ... training sai idêntico ao de hoje"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** template/pacote-padrao-training
- **Dado:** um roteiro, uma gravação com os tempos de cada passo e um projeto sem `brand.md`
- **Quando:** o prompt do training é montado
- **Então:** o texto, com o JSON dos passos e sem o bloco de estilo do texto (etapa 4), é exatamente o que `montar_prompt` produzia antes desta mudança
- **Entrada:** `template = training.md do pacote`

## Caso: o template do projeto sobrescreve o do pacote

- **Requisito:** "o Sentry usa o do projeto se existir"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** template/override-do-projeto
- **Dado:** `.sentry/prompts/promo.pt.md` com um texto próprio
- **Quando:** o prompt do promo em português é montado
- **Então:** o prompt é o texto do projeto, e o do pacote não é usado
- **Entrada:** `template = .sentry/prompts/promo.pt.md`

## Caso: o override de um idioma nao afeta o outro

- **Requisito:** cada arquivo de template vale só para o seu nome
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** template/override-so-do-nome
- **Dado:** só `.sentry/prompts/promo.pt.md` existe no projeto
- **Quando:** o prompt do promo em inglês é montado
- **Então:** o prompt é o do pacote, igual ao de hoje
- **Entrada:** `template = promo.pt.md no projeto, promo.en.md do pacote`

## Caso: chaves que nao sao variaveis ficam como estao

- **Requisito:** só `{{nome}}` é variável; o resto do texto não é tocado
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** template/chaves-literais
- **Dado:** um template do projeto com `{"a": 1}`, `{ }` e `{{ }}` sem nome
- **Quando:** o prompt é montado
- **Então:** esses trechos aparecem no prompt exatamente como foram escritos
- **Entrada:** `template = texto com chaves literais`

## Caso: o check recusa variavel desconhecida no template do projeto

- **Requisito:** "variável desconhecida ... = erro"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** variavel/desconhecida
- **Dado:** `.sentry/prompts/promo.pt.md` com `{{marca}}`
- **Quando:** `sentry check` roda
- **Então:** o erro cita `.sentry/prompts/promo.pt.md`, a linha, a variável `marca` e lista as aceitas para aquele template, e o código de saída é 1
- **Entrada:** `variavel = marca`

## Caso: o check recusa template do training sem uma variavel obrigatoria

- **Requisito:** "variável obrigatória ausente ... = erro"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** variavel/obrigatoria-ausente
- **Dado:** `.sentry/prompts/training.md` sem `{{passos}}`
- **Quando:** `sentry check` roda
- **Então:** o erro cita o arquivo e diz que falta `{{passos}}`, e o código de saída é 1
- **Entrada:** `variavel = passos (ausente)`

## Caso: o check recusa arquivo de template com nome desconhecido

- **Requisito:** "nome de arquivo desconhecido = erro"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** template/nome-desconhecido
- **Dado:** `.sentry/prompts/slides-antigo.md`
- **Quando:** `sentry check` roda
- **Então:** o erro cita o arquivo e lista os nomes que valem, e o código de saída é 1
- **Entrada:** `template = .sentry/prompts/slides-antigo.md`

## Caso: o check aceita os templates ejetados sem alteracao

- **Requisito:** o padrão ejetado precisa ser um template válido
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** template/ejetado-valido
- **Dado:** os templates de `promo` e `training` ejetados para `.sentry/prompts/`
- **Quando:** `sentry check` roda
- **Então:** nenhum erro de template é produzido
- **Entrada:** `template = copias ejetadas`

## Caso: eject copia os templates do tipo para o projeto

- **Requisito:** "`sentry prompts eject <tipo>` copia o padrão"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** tipo/promo
- **Dado:** um projeto sem `.sentry/prompts/`
- **Quando:** `sentry prompts eject promo` roda
- **Então:** `.sentry/prompts/promo.pt.md` e `.sentry/prompts/promo.en.md` existem, iguais aos do pacote, e a saída diz o que foi copiado
- **Entrada:** `tipo = promo`

## Caso: eject do training copia o template unico

- **Requisito:** idem, para o training
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** tipo/training
- **Dado:** um projeto sem `.sentry/prompts/`
- **Quando:** `sentry prompts eject training` roda
- **Então:** `.sentry/prompts/training.md` existe, igual ao do pacote
- **Entrada:** `tipo = training`

## Caso: eject nao sobrescreve um template ja existente

- **Requisito:** "nunca sobrescreve um arquivo existente"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** tipo/ja-existente
- **Dado:** `.sentry/prompts/promo.pt.md` editado à mão
- **Quando:** `sentry prompts eject promo` roda
- **Então:** o erro diz que o arquivo já existe e que é preciso apagá-lo para ejetar de novo, o conteúdo editado fica intacto e `promo.en.md` não é criado
- **Entrada:** `tipo = promo (com promo.pt.md editado)`

## Caso: eject de tipo desconhecido e recusado

- **Requisito:** só os tipos com template (`promo`, `training`, e `slides` desde a etapa 6) valem
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** tipo/desconhecido
- **Dado:** qualquer projeto
- **Quando:** `sentry prompts eject video` roda
- **Então:** o erro lista os tipos que valem e nada é criado
- **Entrada:** `tipo = video`

## Caso: os tokens preenchidos do brand.md entram no prompt do promo

- **Requisito:** "os tokens preenchidos e a prosa entram no prompt como bloco de identidade"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** brand_md/com-tokens
- **Dado:** um `brand.md` com `nome`, `cor_acento` e `fonte_corpo` preenchidos e os demais vazios
- **Quando:** o prompt do promo em português é montado
- **Então:** o prompt termina com um bloco de identidade que traz esses três valores, diz para não inventar cor nem fonte fora deles, e não cita nenhum token vazio
- **Entrada:** `brand_md = 3 tokens preenchidos`

## Caso: a prosa do brand.md entra no prompt sem os comentarios

- **Requisito:** a prosa de direção é parte da identidade
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** brand_md/com-prosa
- **Dado:** um `brand.md` com um parágrafo de direção e um comentário HTML `<!-- -->` abaixo do front matter
- **Quando:** o prompt do promo é montado
- **Então:** o parágrafo aparece no bloco de identidade e o comentário não
- **Entrada:** `brand_md = prosa e comentario`

## Caso: o bloco de identidade do promo em ingles sai em ingles

- **Requisito:** o prompt do promo em inglês fala inglês
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** brand_md/idioma-en
- **Dado:** um `brand.md` com `cor_acento` preenchido
- **Quando:** o prompt do promo em inglês é montado
- **Então:** o cabeçalho do bloco de identidade está em inglês e o valor da cor aparece igual
- **Entrada:** `brand_md = cor_acento`

## Caso: o esqueleto vazio do brand.md nao muda o prompt

- **Requisito:** só o que está preenchido entra; "idêntico ao de hoje" vale sem identidade escrita
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** brand_md/so-esqueleto
- **Dado:** o `brand.md` exatamente como o `init` o cria, com todos os tokens vazios
- **Quando:** o prompt do promo é montado
- **Então:** o prompt é idêntico ao de um projeto sem `brand.md`
- **Entrada:** `brand_md = esqueleto do init`

## Caso: o training tambem recebe o bloco de identidade

- **Requisito:** "promo, training e slides recebem o brand dentro do prompt"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** brand_md/no-training
- **Dado:** um `brand.md` com `cor_acento` e `fonte_titulo` preenchidos e um roteiro gravado
- **Quando:** o prompt do training é montado
- **Então:** o bloco de identidade vem antes da linha "Passos:" e os passos continuam no fim, intactos
- **Entrada:** `brand_md = cor_acento e fonte_titulo`

## Caso: brand.md invalido recusa o promo antes de acionar o agente

- **Requisito:** "Um brand.md inválido recusa o promo e o training antes de acionar o agente"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** brand_md/invalido
- **Dado:** um `brand.md` com `cor_acento: verde` e um agente que registra se foi chamado
- **Quando:** `sentry promo` roda
- **Então:** o erro cita `.sentry/brand.md` e `cor_acento`, o código de saída indica falha de infraestrutura e o agente não é chamado
- **Entrada:** `brand_md = cor_acento: verde`

## Caso: brand.md invalido recusa o training antes de gravar

- **Requisito:** idem, para o training
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** brand_md/invalido-no-training
- **Dado:** um `brand.md` com `cor_acento: verde` e um roteiro válido
- **Quando:** `sentry training <modulo>` roda
- **Então:** o erro cita `.sentry/brand.md`, nada é gravado e o agente não é chamado
- **Entrada:** `brand_md = cor_acento: verde`

## Caso: o briefing do promo.md entra no prompt do promo

- **Requisito:** "com .sentry/promo.md opcional, o briefing entra no prompt do promo"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** promo_md/com-briefing
- **Dado:** um `.sentry/promo.md` com a mensagem-chave e o público
- **Quando:** o prompt do promo é montado
- **Então:** o briefing aparece no prompt, num bloco rotulado, depois da instrução principal
- **Entrada:** `promo_md = mensagem-chave e publico`

## Caso: promo.md vazio ou so com comentarios nao muda o prompt

- **Requisito:** `promo.md` é opcional; sem conteúdo, nada entra
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** promo_md/sem-conteudo
- **Dado:** um `.sentry/promo.md` que só tem comentários HTML e linhas em branco
- **Quando:** o prompt do promo é montado
- **Então:** o prompt é idêntico ao de um projeto sem `promo.md`
- **Entrada:** `promo_md = so comentarios`

## Caso: o promo.md nao entra no prompt do training

- **Requisito:** `{{insumo}}` só existe no template do promo
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** promo_md/fora-do-training
- **Dado:** um `.sentry/promo.md` preenchido e um roteiro gravado
- **Quando:** o prompt do training é montado
- **Então:** o briefing não aparece no prompt do training
- **Entrada:** `promo_md = preenchido`

## Classes não aplicáveis
