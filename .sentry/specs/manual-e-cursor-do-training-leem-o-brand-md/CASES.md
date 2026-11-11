# manual e cursor do training leem o brand.md

## Prompt

Etapa 3 do planejamento-sentry.md (D5, D3): o cursor do training deixa de ser #39ff14 fixo: a cor vem do brand.md (cor_acento); sem ele, da cor que o app declara (a leitura de identidade do manual, antes de gravar); sem ela, um neutro. O contorno do cursor é escolhido pela luminância da cor, para continuar visível em fundo claro ou escuro, e a onda do clique usa a mesma cor. O manual passa a ler o brand.md: nome, cor_acento, logo (URL ou caminho do projeto, PNG ou JPEG) e as cores de aviso (cor_info, cor_sucesso, cor_atencao) vencem o que o app declara; sem brand.md o manual sai como hoje. Com nome e cor_acento no brand, o manual não lê o app (nem exige o app no ar). Um brand.md inválido recusa o manual antes de ler o app. As fontes do brand não mudam o PDF (as fontes embutidas são as padrão). O repositório do Sentry ganha o próprio .sentry/brand.md, com a identidade real do site.

## Campos

- **cursor**: cursor — o cursor e a onda do clique injetados na página gravada pelo `training`: uma cor de preenchimento e um contorno.
- **cor_do_app**: cor — a cor de acento que a página de `base` do roteiro declara (`theme-color` ou o primeiro botão colorido).
- **identidade**: identidade — o nome, a cor, o logo e as cores de aviso com que o manual é montado.
- **logo**: logo — o valor do token `logo` do `brand.md`: um endereço `http(s)://` ou um caminho relativo ao projeto, de um PNG ou JPEG de até 2 MB.
- **aviso**: aviso — o tipo de aviso do manual (`info`, `sucesso` ou `atencao`) e a cor dele.
- **brand_md**: arquivo — o `.sentry/brand.md` do projeto.

## Caso: o cursor usa a cor_acento do brand.md no cursor e na onda do clique

- **Requisito:** "a cor vem do brand.md (cor_acento)"; "a onda do clique usa a mesma cor"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** cursor/cor-do-brand
- **Dado:** um `brand.md` com `cor_acento: #15803d`
- **Quando:** o script do cursor do `training` é montado
- **Então:** o preenchimento do cursor e a borda da onda do clique usam `#15803d`, e `#39ff14` não aparece
- **Entrada:** `cursor = cor_acento #15803d`

## Caso: sem brand.md a cor do cursor e a que o app declara

- **Requisito:** "sem ele, da cor que o app declara"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** crítica
- **Classe:** cursor/cor-do-app
- **Dado:** um projeto sem `brand.md` e um app que declara `#0a66c2`
- **Quando:** a cor do cursor é decidida
- **Então:** a cor é `#0a66c2`
- **Entrada:** `cor_do_app = #0a66c2`

## Caso: sem brand.md nem cor no app o cursor e branco

- **Requisito:** "sem ela, um neutro"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** cursor/neutro
- **Dado:** um projeto sem `brand.md` e um app que não declara cor nenhuma
- **Quando:** a cor do cursor é decidida
- **Então:** a cor é `#ffffff`
- **Entrada:** `cor_do_app = (nenhuma)`

## Caso: falha ao ler a cor do app nao derruba a gravacao

- **Requisito:** o cursor é cosmético; a gravação não pode parar por causa dele
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** cursor/leitura-falhou
- **Dado:** um projeto sem `brand.md` e uma leitura do app que falha
- **Quando:** a cor do cursor é decidida
- **Então:** a cor é `#ffffff` e nenhum erro é levantado
- **Entrada:** `cor_do_app = leitura que falha`

## Caso: com cor_acento no brand o app nao e lido so para achar a cor

- **Requisito:** a ordem é brand, depois app, depois neutro
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** cursor/brand-dispensa-leitura
- **Dado:** um `brand.md` com `cor_acento` e uma leitura do app que registra se foi chamada
- **Quando:** a cor do cursor é decidida
- **Então:** a leitura do app não é chamada
- **Entrada:** `cursor = cor_acento no brand`

## Caso: o contorno do cursor e escuro sobre cor clara e claro sobre cor escura

- **Requisito:** "o contorno do cursor é escolhido pela luminância da cor, para continuar visível em fundo claro ou escuro"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** cursor/contorno
- **Dado:** as cores `#39ff14` (clara), `#ffffff` (clara) e `#15803d`, `#000000` (escuras)
- **Quando:** o contorno de cada uma é escolhido
- **Então:** as claras recebem um contorno escuro e as escuras recebem um contorno claro
- **Entrada:** `cursor = #39ff14, #ffffff, #15803d, #000000`

## Caso: a cor do cursor aceita hex de 3 digitos

- **Requisito:** o brand aceita `#RGB`
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** cursor/hex-curto
- **Dado:** um `brand.md` com `cor_acento: #0A0`
- **Quando:** o script do cursor é montado
- **Então:** o cursor usa `#00aa00`
- **Entrada:** `cursor = #0A0`

## Caso: nenhuma cor fixa sobra no codigo do cursor

- **Requisito:** "O cursor ... deixa de ser #39ff14 fixo"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** cursor/sem-cor-fixa
- **Dado:** o script do cursor montado para a cor `#123456`
- **Quando:** o texto do script é lido
- **Então:** `#39ff14` e o contorno antigo `#021002` não aparecem
- **Entrada:** `cursor = #123456`

## Caso: o nome do brand.md vence o do app no manual

- **Requisito:** "nome ... vencem o que o app declara"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** identidade/nome-do-brand
- **Dado:** um `brand.md` com `nome: Loja do Brand` e um app que declara `Loja Verde`
- **Quando:** `sentry manual <modulo>` roda
- **Então:** o PDF é montado com o nome `Loja do Brand`
- **Entrada:** `identidade = nome no brand e no app`

## Caso: a cor_acento do brand.md vence a cor do app no manual

- **Requisito:** "cor_acento ... vencem o que o app declara"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** identidade/cor-do-brand
- **Dado:** um `brand.md` com `cor_acento: #b45309` e um app que declara `#15803d`
- **Quando:** `sentry manual <modulo>` roda
- **Então:** o PDF é montado com `#b45309`
- **Entrada:** `identidade = cor no brand e no app`

## Caso: com nome e cor_acento no brand o manual nao le o app

- **Requisito:** "Com nome e cor_acento no brand, o manual não lê o app (nem exige o app no ar)"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** identidade/brand-completo
- **Dado:** um `brand.md` com `nome` e `cor_acento`, e um app fora do ar
- **Quando:** `sentry manual <modulo>` roda
- **Então:** o PDF é gerado, o app não é consultado e o Playwright não é exigido
- **Entrada:** `identidade = brand com nome e cor_acento, app fora do ar`

## Caso: brand.md so com o nome completa o resto pela leitura do app

- **Requisito:** o app continua sendo a fonte do que o brand não declara
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** alta
- **Classe:** identidade/brand-parcial
- **Dado:** um `brand.md` só com `nome: Loja do Brand` e um app que declara a cor `#15803d` e um logo
- **Quando:** `sentry manual <modulo>` roda
- **Então:** o nome é o do brand, e a cor e o logo vêm do app
- **Entrada:** `identidade = brand so com nome`

## Caso: sem brand.md o manual usa a identidade do app como antes

- **Requisito:** "sem brand.md o manual sai como hoje"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** identidade/sem-brand
- **Dado:** um projeto sem `brand.md` e um app que declara nome, cor e logo
- **Quando:** `sentry manual <modulo>` roda
- **Então:** o PDF é montado com o nome, a cor e o logo do app, e o app é lido uma vez
- **Entrada:** `identidade = so o app`

## Caso: o logo do brand.md como endereco http e baixado

- **Requisito:** "logo (URL ou caminho do projeto, PNG ou JPEG)"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** logo/url
- **Dado:** `logo: http://127.0.0.1:<porta>/logo.png` e um servidor local que serve um PNG
- **Quando:** a identidade do manual é montada
- **Então:** o logo é o PNG servido
- **Entrada:** `logo = http://127.0.0.1:<porta>/logo.png`

## Caso: o logo do brand.md como caminho do projeto e lido do disco

- **Requisito:** idem, por caminho relativo ao projeto
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** logo/caminho
- **Dado:** `logo: assets/logo.png` e um PNG nesse caminho dentro do projeto
- **Quando:** a identidade do manual é montada
- **Então:** o logo é o conteúdo do arquivo
- **Entrada:** `logo = assets/logo.png`

## Caso: logo inexistente ou em outro formato fica sem logo e sem erro

- **Requisito:** o logo é enfeite (como o manual já tratava o do app)
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** logo/invalido
- **Dado:** `logo: assets/nao-existe.png`, depois `logo: assets/icone.svg` (um arquivo que não é PNG nem JPEG)
- **Quando:** a identidade do manual é montada em cada caso
- **Então:** o manual fica sem logo nos dois e nenhum erro é levantado
- **Entrada:** `logo = assets/nao-existe.png, assets/icone.svg`

## Caso: as cores de aviso do brand.md mudam os avisos do manual

- **Requisito:** "as cores de aviso (cor_info, cor_sucesso, cor_atencao) vencem"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** aviso/do-brand
- **Dado:** um `brand.md` com `cor_sucesso: #0a66c2`
- **Quando:** as cores de aviso do manual são montadas
- **Então:** o aviso de sucesso usa `#0a66c2` e um fundo claro derivado dela, e os avisos `info` e `atencao` ficam com as cores fixas
- **Entrada:** `aviso = sucesso #0a66c2`

## Caso: sem cores de aviso no brand os avisos mantem as cores fixas

- **Requisito:** sem o token, nada muda
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** média
- **Classe:** aviso/fixo
- **Dado:** um `brand.md` sem `cor_info`, `cor_sucesso` e `cor_atencao`
- **Quando:** as cores de aviso do manual são montadas
- **Então:** os três avisos têm as cores fixas de hoje
- **Entrada:** `aviso = (sem tokens)`

## Caso: brand.md invalido recusa o manual antes de ler o app

- **Requisito:** "Um brand.md inválido recusa o manual antes de ler o app"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** crítica
- **Classe:** brand_md/invalido
- **Dado:** um `brand.md` com `cor_acento: verde` e um roteiro válido
- **Quando:** `sentry manual <modulo>` roda
- **Então:** o erro cita `.sentry/brand.md` e `cor_acento`, o código de saída indica falha de infraestrutura, o app não é lido e nenhum PDF é gravado
- **Entrada:** `brand_md = cor_acento: verde`

## Caso: as fontes do brand.md nao mudam o PDF nem geram erro

- **Requisito:** "As fontes do brand não mudam o PDF (as fontes embutidas são as padrão)"
- **Camada:** integração
- **Tipo:** integração
- **Prioridade:** média
- **Classe:** brand_md/fontes-ignoradas
- **Dado:** um `brand.md` com `fonte_titulo: Geist` e `fonte_corpo: Fraunces`
- **Quando:** `sentry manual <modulo>` roda
- **Então:** o PDF é gerado sem erro, com as mesmas fontes de sempre
- **Entrada:** `brand_md = fontes preenchidas`

## Caso: o brand.md do repositorio e valido e tem os cinco tokens dos slides

- **Requisito:** "O repositório do Sentry ganha o próprio .sentry/brand.md, com a identidade real do site"
- **Camada:** backend
- **Tipo:** unitário
- **Prioridade:** alta
- **Classe:** brand_md/do-repositorio
- **Dado:** o `.sentry/brand.md` do próprio repositório do Sentry
- **Quando:** o brand é validado
- **Então:** não há erro, os cinco tokens obrigatórios dos slides estão preenchidos e o `logo` aponta para um arquivo que existe no repositório
- **Entrada:** `brand_md = .sentry/brand.md do Sentry`

## Classes não aplicáveis
