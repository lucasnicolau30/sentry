# docs: identidade, estilo de texto e as flags novas nos documentos

## Prompt

Etapa 7 do planejamento-sentry.md: os documentos (README.md, README.pt.md, AGENT-SENTRY.md com o guia do skills.py, e a página de documentação) explicam o brand.md, o estilo de texto e as flags novas, e não divergem do código: todo token do brand.md (brand.CHAVES, a fonte da verdade) aparece nos READMEs e no guia do agente; o init --app-url e o slides --render aparecem nos quatro documentos; a aba de vídeos da página ganha a seção de identidade, texto e slides, em português e em inglês.

## Campos

- **token_do_brand**: token — uma chave do `brand.md` (`brand.CHAVES`).
- **flag_nova**: flag — `--app-url` do `init` e `--render` do `slides`.
- **documento**: documento — `README.md`, `README.pt.md`, `AGENT-SENTRY.md` (e o guia do `skills.py`) e `DocsPage.tsx`.

## Caso: todo token do brand.md aparece nos READMEs e no guia do agente

- **Requisito:** a documentação não diverge do código: a lista de tokens vem de `brand.CHAVES`
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** token_do_brand/documentado
- **Dado:** as chaves de `brand.CHAVES`
- **Quando:** os textos de `README.md`, `README.pt.md`, `AGENT-SENTRY.md` e do guia do `skills.py` são lidos
- **Então:** cada documento cita todas as chaves, em código (entre crases)
- **Entrada:** `token_do_brand = brand.CHAVES`

## Caso: as flags novas aparecem nos quatro documentos

- **Requisito:** `init --app-url` e `slides --render` estão documentados em todo lugar
- **Camada:** backend
- **Tipo:** contrato
- **Prioridade:** alta
- **Classe:** flag_nova/documentada
- **Dado:** o parser da CLI, onde `init` aceita `--app-url` e `slides` aceita `--render`
- **Quando:** os quatro documentos são lidos
- **Então:** cada um cita `--app-url` e `--render`
- **Entrada:** `flag_nova = --app-url, --render`

## Caso: a aba de videos ganha a secao de identidade em portugues e em ingles

- **Requisito:** a página de documentação explica a identidade, o texto e os slides
- **Camada:** frontend
- **Tipo:** contrato
- **Prioridade:** média
- **Classe:** documento/aba-de-videos
- **Dado:** a aba "Vídeos" da página de documentação
- **Quando:** a lista de seções e o corpo da aba são lidos
- **Então:** há a seção `identidade` na navegação, nos dois idiomas, e o corpo cita `.sentry/brand.md`, `sentry slides` e `sentry prompts eject` em português e em inglês
- **Entrada:** `documento = aba de videos`

## Classes não aplicáveis
