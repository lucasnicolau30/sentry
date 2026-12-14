# Direção do vídeo promocional do Sentry

Este vídeo tem de parecer o Sentry de verdade: a abertura é a home do site, e o resto são terminais com os comandos reais. Não use uma abertura genérica.

## Cena 1, o gancho: a home do site, igual à de verdade

A abertura é a **home real do site**, igual à que o visitante vê. Ela está no ar em http://127.0.0.1:5173: capture a home em 1920x1080 e anime em cima dela. Não redesenhe, não mude a posição de nada e **não acrescente texto que a home não mostra**.

O que a home mostra, no quadro de 1920x1080 (medido na home real), e só isto:

- **Cabeçalho:** o logo e a palavra "SENTRY" à esquerda (x 410 a 590, no topo) e, à direita (x 1245 a 1500), o idioma PT, o ícone do GitHub, o ícone do pacote e "DOCS".
- **A palavra gigante "SENTRY"** em verde escuro, que esmaece para baixo, ocupando quase a largura toda (x 70 a 1880, y 230 a 600), ao fundo.
- **O fantasma** no centro (x 700 a 1220, y 400 a 995), grande, sobre a palavra. A imagem é `frontend/src/assets/sentry-hero-ghost-body.png`.
- **À direita do fantasma, o convite, em verde:** o texto escrito à mão "experimente em um comando:" (x 1285 a 1665, y 580 a 635, levemente inclinado) e, logo abaixo, a caixa escura com `$ pip install sentry-test` e o ícone de copiar (x 1280 a 1605, y 630 a 685). Uma **seta verde desenhada à mão** sai do lado do fantasma e aponta para essa caixa (x 1200 a 1270, y 630 a 680).
- **À esquerda do fantasma, um bilhete só**, escrito à mão e levemente inclinado, alinhado à direita (termina em x 695, y 495 a 650), com **duas frases juntas**: a primeira, maior e branca, "seu agente jura que testou. eu confiro."; a segunda, menor e acinzentada, logo abaixo, "e ainda deixo o vídeo, o manual e os slides com a cara do seu app." Uma **seta verde** sai de baixo do bilhete, faz uma curva e aponta para o fantasma (x 615 a 685, y 655 a 705).

**NÃO** escreva "Seu agente escreveu o código. O Sentry testa e padroniza.": na home essa frase existe só para leitores de tela e não aparece. **NÃO** ponha uma frase de cada lado do fantasma: as duas ficam no mesmo bilhete, à esquerda.

A ordem em que as coisas aparecem, igual à home:

1. 0 s: a home já está com o cabeçalho e a palavra "SENTRY". O fantasma entra. A cena toda é acelerada 1,5x: dura uns 6 s.
2. 1,3 s: o fantasma levanta a mão e **acena quatro vezes**, e volta a segurar o notebook.
3. 4,0 s: o convite à direita aparece ("experimente em um comando:" e a caixa do comando), e a seta verde se desenha, saindo do fantasma até a caixa.
4. 5,4 s: o bilhete à esquerda aparece (as duas frases) e, em seguida, a seta dele se desenha até o fantasma.
5. Segure o quadro completo um instante antes de seguir para os terminais.

**A home entra uma vez só.** Faça um único take contínuo, do 0 s até o quadro completo: o fantasma entra, acena, o convite e o bilhete aparecem, e a cena segue para os terminais. **Não** volte ao zero nem refaça a entrada: a cena não pode ter uma primeira versão sem os balões seguida de uma segunda completa.

## Cenas de uso e fluxo: os terminais com os comandos de verdade

Mostre terminais com o comando digitado e a saída **real**, copiada sem alterar (são as saídas do Sentry 2.4.0 num projeto de demonstração). Cada comando em um terminal, um de cada vez, com uma frase curta de legenda:

1. `sentry new "cadastro de cliente"`, legenda: "Guarda o pedido e cria a matriz de casos."
```
✓ Spec criada em .sentry\specs\cadastro-de-cliente
✓ Guardando o pedido — PROMPT.md
✓ Gerando o template de casos — CASES.md
```
2. `sentry check cadastro-de-cliente`, legenda: "Aponta o que falta na matriz."
```
✓ .sentry\specs\cadastro-de-cliente\CASES.md: 2 caso(s), 1 campo(s)
  ⚠ classe ausente: email/sem-arroba (tipo email)
  ⚠ classe ausente: email/sem-dominio (tipo email)
  ⚠ classe ausente: email/espacos (tipo email)
```
3. `sentry run --spec cadastro-de-cliente --run-tests`, legenda: "Caso sem teste: o Sentry reprova."
```
Análise f95cd4c1-0974-4376-845d-02ba702dc375: ✗ Reprovado
  - [crítica] Cenário sem teste associado: espaços nas pontas são removidos
Próximo passo: `sentry report` (relatório completo) ou `sentry context` (as lacunas em JSON).
```
4. `sentry run --spec cadastro-de-cliente --run-tests` de novo, com o teste escrito, legenda: "Com o teste escrito, aprova."
```
Análise 93330e83-c48d-4604-b47a-6994d29b797c: ✓ Aprovado
```
5. `sentry run --spec cadastro-de-cliente --run-tests` depois de uma mudança, legenda: "Diz o que a mudança quebrou e o que já falhava."
```
Análise 6a2da41e-45af-41a7-927b-671ee7f6eb24: ✗ Reprovado
  - [crítica] Há testes falhando na execução (já falhava antes desta mudança: 1; quebrados por esta mudança: 4; não verificados: 0).
    falhou: tests/test_antigo.py::test_antigo
    falhou: tests/test_cadastro.py::test_vazio
    falhou: tests/test_cadastro.py::test_sem_arroba
    falhou: tests/test_cadastro.py::test_sem_dominio
    falhou: tests/test_cadastro.py::test_espacos
```

6. `sentry hook install`, legenda: "Liga o Sentry ao git commit: reprovado, o commit não sai."
```
✓ hook de commit instalado em C:\demo-cadastro\.git\hooks\pre-commit.
```

## Aparência das janelas e dos ícones

- **Toda janela de terminal**, em todas as cenas e também dentro dos cartões, tem a barra de título com **três bolinhas coloridas**: vermelha `#ff5f56`, amarela `#ffbd2e` e verde `#27c93f`, seguidas do nome do diretório (por exemplo `../.sentry/`), em fonte monoespaçada clara. Nunca bolinhas cinza ou apagadas.
- **Os ícones SVG** (por exemplo os logos dos agentes em "Funciona com seu agente de IA") usam as **cores originais de cada marca**, não branco nem cinza.

## Fecho

Sem cartões de resultado: o que eles diziam ("veredito auditável e reproduzível", "matriz de casos em markdown", "lacunas em JSON para o agente", "nenhum modelo chamado no veredito") vai nas legendas dos comandos. O fecho é centralizado, sem o fantasma grande: o logo, "O Sentry nunca chama um modelo para chegar ao veredito." e o comando `pip install sentry-test`.

## Tempo e exceção de cor

- O vídeo tem uns 80 s (passa dos 60 s de propósito, por decisão do dono). **Todos os 18 comandos do Sentry aparecem**, cada um num terminal com a legenda que diz o que ele faz (por exemplo, "check mostra o que falta na matriz de casos, em markdown."): `init`, `new`, `check`, `run`, `hook`, `review`, `watch`, `status`, `context`, `report`, `history`, `clear`, `archive`, `promo`, `training`, `manual`, `slides` e `prompts`. Os seis do fluxo (`new`, `check`, `run`, `run`, `run` e `hook`) levam a saída real; os outros mostram só o comando digitado e a legenda, sem saída inventada, 3,5 s cada. Não use barra lateral nem lista de comandos.
- As cores das bolinhas das janelas e as cores originais dos ícones são **exceção** à regra de "uma só cor de destaque": valem mesmo com o verde da marca.

## Não faça

- Não invente comando, saída, número de comandos nem tela. Se algo não está aqui nem no README, não entra.
- Não use a abertura de "Cinco cenas" como texto de tela: a cena 1 é a home descrita acima.
