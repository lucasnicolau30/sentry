# Brag Plan: Sentry

## O que é
CLI de qualidade de teste orientada a mudança. É linha de comando: as cenas de uso são terminal com saída real.
O site em `/docs` é só documentação.

## Rubrica
1. App: CLI que cobra a matriz de casos, roda a suíte e emite um veredito.
2. Frase forte: "O Sentry nunca chama um modelo para chegar ao veredito."
3. Gancho visual: terminal preto, verde só no que importa, logo do fantasma.
4. Mostrar: `new`, `check`, `run`, `context --json` e o relatório.
5. Duração: 51,3 s (formato do Sentry, máximo 60 s).
6. Tom: polished / deadpan, direção do `.sentry/brand.md`.
7. Áudio: trilha baixa, teclas na digitação, poucos acentos.
8. Legenda: ver `share-copy.txt`.
9. Fluxo: criar spec, cobrar classes, rodar, ler a lacuna, aprovar.

## Origem das saídas
Todas vieram de execuções reais do `sentry` 2.4.0 num projeto de demonstração descartável (`loja`),
fora do repositório. Os IDs de análise foram abreviados, o banner e o bloco de template foram omitidos,
e as listas longas foram recortadas.

## Storyboard (30 fps, 1920x1080, cortes na grade de batidas)

### 1. Gancho: 0 a 5,34 s
Logo, "Sentry", "CLI de qualidade de teste orientada a mudança.", "Código alterado que nenhum teste executou."

### 2. Uso: 5,34 a 15,84 s
`sentry new "cadastro de cliente"` digitado, 3 linhas de saída. Depois `sentry check`: 2 casos e 3 classes ausentes.

### 3. Fluxo: 15,84 a 33,83 s (um passo por vez)
a. `check` limpo, 5 casos. b. `run --run-tests`: aprovado com ressalvas.
c. `context --json`: caso sem teste. d. marcador `# cenario:`, novo `run`: aprovado.

### 4. Resultado: 33,83 a 45,28 s
Quatro cartões, um a cada 3 batidas (34,38; 36,01; 37,65; 39,28) e todos na tela até o fim:
veredito, matriz de casos, dimensões de cobertura, zero tokens. Sem imagens: o produto não tem interface.

### 5. Fecho: 45,28 a 51,29 s
Logo, "O Sentry nunca chama um modelo para chegar ao veredito.", `pip install sentry-test`.

## Identidade (.sentry/brand.md)
#000000, #ffffff, #39ff14 (único destaque; cinzas são o branco com opacidade). Geist Variable nos títulos,
Arial no corpo, inclusive no terminal.

## Áudio
Happy Beats vol-12 (109,96 BPM), volume 0,26, fade de entrada e saída. SFX: teclas, drop nas saídas,
impacto no corte do fluxo (15,84) e sino no fecho (45,28), os dois em strong cues.
Reatividade ao áudio: não aplicada (tom contido).
