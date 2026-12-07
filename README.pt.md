# Sentry

Leia em: Português | [English](README.md)

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)
[![PyPI](https://img.shields.io/pypi/v/sentry-test.svg?style=flat&label=PyPI&color=3775A9&logo=pypi&logoColor=white)](https://pypi.org/project/sentry-test/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat)](LICENSE)

CLI de qualidade de teste orientada a mudança. O `sentry` cria a pasta da spec, valida a matriz de casos em markdown, roda a suíte, lê o diff e a cobertura, e emite um veredito auditável — e deixa o fluxo escrito para o agente de IA que for implementar a mudança.

Markdown é a fonte da intenção: a CLI parseia e valida `CASES.md` e `PROMPT.md` — ela nunca os escreve. O agente de IA faz a redação; o Sentry garante estrutura, rastreabilidade e veredito.

> Não confundir com o [Sentry da getsentry](https://sentry.io) (monitoramento de erros). Este projeto é distribuído como `sentry-test`.

## A divisão de responsabilidade

- **O agente de IA declara intenção** — escreve o `CASES.md`: requisito, camada, tipo, prioridade, entrada, resultado esperado.
- **O Sentry mede a realidade** — decide status, teste associado, evidência e veredito.

O agente nunca escreve status. O Sentry nunca chama um modelo para chegar ao veredito. É isso que torna o veredito auditável e reproduzível. Os comandos de vídeo opcionais (`promo`, e `training --agent`) são a exceção: entregam o trabalho ao agente, que gasta tokens, e nunca mexem no veredito. Por padrão o `training` desenha as legendas sozinho, com o `ffmpeg`, e não gasta token. O `slides --render` funciona do mesmo jeito, para os slides.

## Instalação

Recomendamos usar uma venv (ambiente virtual): ela isola as dependências do Sentry das do resto da máquina e de outros projetos.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install sentry-test
```

Requer Python 3.11+. Confira com `sentry --version` (imprime a versão do pacote).

Se faltar `pytest` ou `coverage`, o `init` avisa. Para instalar junto:

```bash
sentry init --install
```

## Setup

```bash
cd seu-projeto
sentry init
```

Cria `.sentry/` (specs, execuções, relatórios e banco), o `sentry.toml`, as entradas do `.gitignore`, e escreve o fluxo em dois lugares:

- **Skill `sentry-cases`** (`SKILL.md`), gravada na(s) pasta(s) declarada(s) em `[init] skills_dirs` no `sentry.toml` — `.claude/skills/` por padrão; `--skills-dir` escolhe outra. O agente que lê skills dessa pasta a carrega automaticamente.
- **`AGENT-SENTRY.md`** na raiz do projeto — o mesmo fluxo em markdown puro, sem depender de convenção de nenhuma ferramenta.

Para outros agentes (Cursor, Windsurf, Codex, opencode), aponte-os para o `AGENT-SENTRY.md` no arquivo de regras que cada um já usa — por exemplo, uma linha em `.cursor/rules` ou `AGENTS.md`:

```markdown
Para escrever ou revisar casos de teste, siga AGENT-SENTRY.md.
```

`init` é idempotente: não apaga histórico, não sobrescreve configuração existente, não duplica estruturas. A skill e o guia de agente que você editou ficam como estão: o `init` avisa e, para pegar a versão nova, guarde o que quiser manter, apague o arquivo e rode de novo (o Sentry sabe o que gravou pelo `.sentry/generated.json`; sem esse registro, um arquivo diferente também é mantido). As análises (`run`, `review`, `status` e `watch`) não rodam o `init`: criam só o banco e as pastas de resultado, não mexem no `.gitignore` da raiz e apenas avisam se a skill ou o guia estiverem diferentes. Por isso, regras novas de uma versão nova chegam quando você roda `sentry init`.

## O fluxo

1. `sentry new "cadastro de cliente"` — cria `.sentry/specs/cadastro-de-cliente/` com `PROMPT.md` (pedido preservado) e `CASES.md` em branco
2. **`sentry-cases`** — seu agente pergunta o que estiver ambíguo e preenche o `CASES.md` seguindo o template
3. `sentry check cadastro-de-cliente` — estrutura válida? classes de equivalência do catálogo cobertas?
4. seu agente liga cada caso ao teste real com o marcador `# cenario: <nome exato do caso>`
5. `sentry watch` — deixe rodando enquanto escreve: reavalia a cada salvamento sem executar teste, e escala para a execução completa quando o arquivo salvo é um teste
6. `sentry context --json` — quando aparece lacuna, seu agente trabalha sobre ela em vez de reler o código
7. `sentry review` — `check` + `run` + relatório num comando só, como hook de pre-commit local
8. `sentry status` — periodicamente, a aplicação inteira em vez de só o diff: quais arquivos nenhum teste alcança
9. `sentry report` / `sentry history` — releitura e comparação entre execuções

Todo passo também funciona sem agente, pelos comandos abaixo.

## Comandos

Código de saída `0` em sucesso; veja a tabela de códigos adiante.

| Comando                                                   | O que faz                                                                                                                                                                                                                                                                                                                                         |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `sentry init [--install] [--skills-dir PASTA] [--app-url URL]`            | Prepara o repositório: `.sentry/`, `sentry.toml`, `.gitignore` (em blocos com comentário; os roteiros do `training` e as seções do manual ficam fora do Git), guia de agente e skills. Com `--install`, instala as dependências ausentes. `--skills-dir` (repetível) escolhe a(s) pasta(s) da skill `sentry-cases` e as registra em `[init] skills_dirs`; recusa pasta insegura (absoluta ou com `..`) e recusa sobrescrever o que o `sentry.toml` já declara. Também cria o `.sentry/brand.md` (que vai para o `.gitignore`), a identidade do projeto; com `--app-url <url>` lê o app no ar (nome, cores, fontes, logo) e preenche só os tokens vazios, sem nunca sobrescrever um valor escrito, e não cria nada se o app não responder. |
| `sentry new <nome> [--prompt "..."] [--json]`             | Cria a pasta da spec com slug derivado do nome. `--json` emite template, vocabulário aceito e classes cobradas, para o agente consumir.                                                                                                                                                                                                           |
| `sentry check [<slug>\|all]`                              | Valida `CASES.md`: estrutura, vocabulário e cobrança de classes de equivalência. `all` valida todas as specs juntas.                                                                                                                                                                                                                              |
| `sentry run [--spec <slug>\|all] [--run-tests]`           | Executa a análise e persiste. Sem `--run-tests` roda no modo instantâneo: nenhuma suíte é executada e a cobertura é a da última execução completa, carimbada como tal. Com `--run-tests`, uma execução completa cuja entrada não mudou volta do cache. Sem `--spec` e sem nenhum `CASES.md`, mede o que não depende de spec em vez de exigir uma. |
| `sentry review [--spec <slug>] [--base REF] [--no-tests]` | `check` + `run` + relatório num comando só, com testes por padrão. Funciona em repositório sem `.sentry/` e sem `sentry.toml`.                                                                                                                                                                                                                    |
| `sentry watch [--spec <slug>] [--interval SEGUNDOS]`      | Reavalia ao salvar. Modo instantâneo para o loop de digitação, escalando para a execução completa quando o arquivo salvo é um teste — é aí que a mudança vira evidência. Faz polling de mtime (intervalo padrão `0.4s`), sem acrescentar dependência de runtime.                                                                                  |
| `sentry context --json`                                   | Emite as lacunas da última análise em JSON, para o agente de IA: faixas de linha descobertas, caminhos de erro que nenhum teste executou, testes falhando com nome, cenários sem teste, classes de equivalência ausentes, marcadores órfãos e limitações declaradas.                                                                              |
| `sentry status [--json]`                                  | Mede a aplicação inteira, não só o diff: todo arquivo de código-fonte é tratado como alterado, contra todas as specs declaradas (`--spec all`). Sempre roda a suíte completa, nunca volta do cache — é a medição periódica e autoritativa, não o loop rápido. Reporta quais arquivos têm cobertura zero.                                          |
| `sentry report`                                           | Exibe o último relatório (`.sentry/reports/latest-<data>.md`), acusando quando ele é de um commit que não é mais o HEAD.                                                                                                                                                                                                                                 |
| `sentry history`                                          | Lista execuções e compara as duas últimas: cobertura, testes, achados novos, resolvidos e persistentes.                                                                                                                                                                                                                                           |
| `sentry clear [--keep-last N] [--yes]`                    | Poda execuções e relatórios antigos. Sem `--yes` apenas mostra o que sairia — apagar histórico é irreversível. Nunca toca em `.sentry/specs/`.                                                                                                                                                                                                    |
| `sentry archive <modulo> --version X.Y.Z [--specs A,B,C] [--image] [--video]` | Dois modos, escolhidos por como o módulo é declarado no `sentry.toml`. **Por specs** (`[modules] <modulo> = [...]`): executa a suíte e2e do módulo e, aprovada, arquiva a mídia dele em `.sentry/storage/<modulo>-<versao>/` com um `README.md` autossuficiente. Recusa veredito reprovado. A composição é declarada uma vez, com `--specs`, na versão 1.0.0. **Por rota** (`[modules.<modulo>] rotas = [...]`): fotografa cada rota declarada com Playwright (desktop + mobile, vídeo da navegação opcional), uma pasta por rota — mesmo para um módulo que o Sentry nunca testou. `login = true` mais `[archive.login]` faz login uma vez antes de fotografar, com credenciais só em `SENTRY_LOGIN_USUARIO`/`SENTRY_LOGIN_SENHA`, nunca no `sentry.toml`. Uma lista `specs` opcional dentro do módulo certifica o resultado do mesmo jeito; sem ela, o `README.md` avisa que é registro visual, não certificação. Uma rota que falha ao carregar não derruba as demais — o comando sai com o código de ressalva e o `README.md` nomeia qual rota falhou. Sem `--image`/`--video`, tudo que for produzido é arquivado; com uma das duas, só aquele tipo de mídia entra, e `--video` também liga a gravação de vídeo do Playwright nessa execução. |
| `sentry promo [--lang pt\|en]` | Gera o vídeo promocional do projeto com a skill brag, acionada pelo agente declarado em `[video] agente` no `sentry.toml` (o padrão é o Claude, acionado como `claude -p "/brag ..."`). Exige esse agente e o `ffmpeg`; se faltar algum, ou se o agente falhar ou não deixar um `.mp4`, para com erro claro e código de saída diferente de zero — nunca um fallback silencioso. Grava `.sentry/video/promo-<idioma>.mp4` (movido de `brag-output/`, a pasta de trabalho do brag, junto com o resto da saída dele: composição e texto de divulgação; o `init` põe `brag-output/` no `.gitignore`). Com o agente padrão, se falta só a skill brag, o Sentry a instala (`claude plugin marketplace add latent-spaces/brag` e `claude plugin install brag@brag`) e segue; com agente declarado a skill é assunto dele: o Sentry a pede pelo nome e não instala nada. `--lang en` roda o brag de novo em inglês; o padrão é português. Roda o agente, então gasta tokens, só quando você pede. Para alterar o vídeo não precisa rodar o comando de novo: peça ao agente para mudar o script (o projeto do brag em `.sentry/video/`) até chegar no resultado que você quer. |
| `sentry training <modulo> [--lang pt\|en] [--agent]` | Grava o vídeo de treinamento de um módulo. Lê o roteiro declarativo `.sentry/training/<modulo>.json` (`base`, `titulo` e `passos`; cada passo tem `titulo`, `fala` e uma `acao` que é dado, nunca código: `ir`, `digitar`, `clicar` ou `apontar`; um passo com `"manual": false` fica só no vídeo, fora do `sentry manual`), grava com o Playwright do Python (já no Sentry, então funciona em qualquer projeto) marcando o tempo de cada passo e o próprio Sentry monta o vídeo com o `ffmpeg`, sem agente e sem gastar token: 1920x1080, a gravação reduzida em cima e, embaixo, uma faixa de 120 px com uma legenda por passo, sempre (a `fala` do passo, nas cores do `brand.md` e na `fonte_corpo` se estiver instalada; senão, Arial ou DejaVu Sans). O resultado é conferido com o `ffprobe` (1920x1080 e a duração da gravação, com até 5 s a mais) antes de substituir o vídeo anterior. Logo depois de gravar, o Sentry mede o `.webm` e o compara com o tempo que os passos levaram; se diferirem mais de 1,5 s (as legendas ficariam fora de sincronia), avisa e grava de novo, uma vez, e se a segunda também divergir, para com erro. Ele não certifica nada: só grava e não dá veredito — só o veredito certifica. Grava `.sentry/video/training-<modulo>-<idioma>.mp4`. Para com erro claro e código diferente de zero se o nome do módulo for inseguro, o roteiro faltar ou for inválido (o `sentry check` também valida todos os roteiros), o app em `base` não responder, ou faltar o `ffmpeg`, o `ffprobe`, o filtro `drawtext` ou uma fonte, ou o vídeo sair fora do padrão (o anterior continua); sem fallback silencioso. O Playwright é instalado automaticamente, com o mesmo Python que executa o Sentry (`python -m pip install playwright` e depois `python -m playwright install chromium`, cerca de 150 MB). Se a instalação falhar, para e mostra os comandos manuais (`pip install playwright && playwright install chromium`). `--agent` monta o vídeo com a skill brag, pelo agente de `[video] agente`, e então gasta tokens, só quando você pede; `--lang` só nomeia o arquivo e avisa que as legendas usam o texto do roteiro (com `--agent`, `--lang en` roda o brag de novo em inglês). Para alterar o vídeo não precisa rodar o comando de novo: peça ao agente para mudar o roteiro (`.sentry/training/<modulo>.json`) até chegar no resultado que você quer. |
| `sentry manual [<modulo>] [--photo] [--lang pt\|en]` | Mantém o manual do usuário do projeto: um PDF só, `.sentry/manual/manual-<idioma>.pdf`, com uma seção por módulo, sem vídeo e sem agente, então não gasta token (foto de tela só quando você pede, com `--photo`). `sentry manual <modulo>` cria a seção do módulo em `.sentry/manual/secoes/<modulo>.md`, com os passos do roteiro do `training`, ou, se ela já existe, atualiza só os passos; `sentry manual` sem módulo atualiza os passos de todas as seções. O Markdown é do dev e fica fora do Git por padrão (o `init` põe `.sentry/manual/secoes/` no `.gitignore`; para versionar, escreva `!.sentry/manual/secoes/`): a introdução, os avisos (`> [!INFO] Título`, também `SUCESSO` e `ATENCAO`), os cartões lado a lado (`:::cartoes`) e o `**negrito**` ficam onde ele escrever, à mão ou pedindo ao agente, e o Sentry só reescreve o bloco `:::passos`. O PDF abre com a faixa "MANUAL DO USUÁRIO" na cor do app, a data de geração e, com duas seções ou mais, o sumário; cada seção começa em página nova, com os passos em cartões (selo numerado dentro de cada um). Toda página tem cabeçalho (logo e nome do app, "Seção N" à direita) e rodapé ("App · Manual do usuário", a página e, da segunda em diante, "Voltar ao sumário"; na capa, "Manual vigente · versão 1.0", ou a versão declarada em `[manual] versao` no `sentry.toml`). Uma seção sem roteiro é só texto, escrita à mão (um manual de linha de comando, por exemplo): o `sentry manual` não mexe nela e a inclui no PDF. Nome, cor e logo vêm do `.sentry/brand.md`. Sem `--photo`, o que ele não declara usa um padrão (o nome do projeto no `sentry.toml`, uma cor neutra e nenhum logo), o comando avisa o que faltou, nenhum navegador é aberto e o app não precisa estar no ar. Com `--photo`, o que faltar é lido na página de `base` do primeiro módulo com roteiro: o nome de `application-name`, `og:site_name` ou `<title>`; a cor de `theme-color` ou do fundo do primeiro botão colorido; o logo do ícone da página (só PNG ou JPEG), e o app precisa estar no ar. Para com erro claro e código diferente de zero se o nome do módulo for inseguro, o roteiro faltar ou for inválido, o Markdown estiver torto (a mensagem traz `arquivo:linha`), o manual não tiver nenhuma seção, o idioma for desconhecido ou, com `--photo`, nenhuma seção tiver roteiro ou o app não responder. `--lang en` traduz só os textos fixos; o que está nas seções fica como foi escrito. **Fotos.** `--photo` refaz o roteiro do `training` no Playwright (mesma regra de senha: o valor vem do ambiente ou do `.env`, nunca do roteiro, e nunca aparece numa mensagem) e fotografa a tela depois de cada passo em `.sentry/manual/fotos/<modulo>/passo-<n>.png`; sem agente e sem gastar token. O PDF põe cada foto dentro do cartão do passo dela (passo com `"manual": false` não leva foto). Sem `--photo` o PDF sai sem fotos, mesmo que haja fotos salvas; os arquivos continuam no disco, e o `init` põe `.sentry/manual/fotos/` no `.gitignore`. Com `--photo <módulo>`, os outros módulos usam as fotos salvas deles, só enquanto o endereço e as ações do roteiro continuarem iguais; o comando lista o que reaproveitou, com a data, e o que ficou de fora. Uma mudança só na tela do app não é percebida sem fotografar de novo. |
| `sentry prompts eject <tipo>` | Copia o template de prompt do `promo` (`promo.pt.md` e `promo.en.md`) ou do `training` (`training.md`) para `.sentry/prompts/`, onde o projeto o edita. O Sentry usa o arquivo do projeto se ele existir e o do pacote se não, e nunca sobrescreve um arquivo que já existe (apague-o para ejetar de novo). `{{brand}}` traz os tokens preenchidos e a prosa de `.sentry/brand.md`; `{{insumo}}`, o briefing de `.sentry/promo.md`. O `sentry check` recusa, com `arquivo:linha`, variável desconhecida, variável obrigatória ausente e arquivo de nome desconhecido em `.sentry/prompts/`. Um `brand.md` inválido recusa `promo` e `training` antes de acionar o agente. |
| `sentry hook install\|remove [--force] [--ci]` | Instala o hook de commit: um `pre-commit` que roda `sentry review --spec all` antes de cada commit e o bloqueia quando o veredito é reprovado ou inconclusivo (código de saída maior que 1); a ressalva deixa passar. Respeita `core.hooksPath`. Nunca apaga o hook de outra pessoa: sem `--force` para com código 3 e explica; com `--force` guarda o antigo em `pre-commit.antes-do-sentry`. Rodar de novo não muda nada. `--ci` cria também o modelo `.github/workflows/sentry.yml` (nunca sobrescreve), porque o hook é local e não vai no clone. `remove` apaga só o hook que é do Sentry e devolve o que estava guardado. |
| `sentry slides <modulo> [--type ensino\|promo] [--render] [--lang pt\|en]` | Monta os slides de um módulo. Sem `--render` só monta o esqueleto em `.sentry/slides/<modulo>.md`, a partir do mesmo roteiro do `training` e do `manual`: a capa (o título do roteiro), um slide por passo (os mesmos do manual, sem os marcados com `"manual": false`) e o fechamento. É só texto, sem agente e sem gastar token. Com o arquivo já existente, reescreve só o bloco `:::passos`; a capa, o fechamento e qualquer slide extra (`## Título`) são de quem escreve. Com `--render` entrega o esqueleto, a identidade do `.sentry/brand.md` e o template de prompt `slides` ao agente (o mesmo de `[video] agente`; por padrão o `claude -p` com a skill `frontend-slides`), que monta um HTML único em `.sentry/slides/<modulo>-<idioma>.html`, e o próprio Sentry exporta o PDF em `.sentry/slides/<modulo>-<idioma>.pdf`, uma página por slide em 1920x1080, pelo Playwright. Os slides usam exatamente as cores e as fontes do `brand.md`: sem prévias de estilo e sem presets. O `--render` roda o agente e gasta tokens, só quando você pede, e nunca muda o veredito. Antes do agente, para com erro claro e código 3 se o `brand.md` for inválido ou não tiver os cinco tokens obrigatórios, se o template do projeto ou o deck forem inválidos, ou se faltar o agente ou a skill `frontend-slides`. O `sentry check` valida o deck (bloco do topo com `modulo`, um `# Título`, título de slide, bloco de passos fechado) e, havendo slides, exige no `brand.md` os cinco tokens obrigatórios: `cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo` e `fonte_corpo`. O texto escrito à mão passa pelo estilo de texto (aviso). `--lang` define os rótulos e o idioma dos slides. **Dois tipos de deck (só texto e logo: as fotos ficam no manual).** `--type ensino` (o padrão) é o descrito acima, montado a partir dos passos. `--type promo` monta um deck promocional em `.sentry/slides/<modulo>-promo.md`: a capa, *Problema*, *Solução*, *Prova* e *Chamada*, sem bloco de passos e sem exigir roteiro do `training`; o texto vem do briefing de `.sentry/promo.md` e do `brand.md` quando você renderiza (`<modulo>-promo-<idioma>.html` e `.pdf`, com o template de prompt próprio `slides.promo`, ejetado por `sentry prompts eject slides`), e o Sentry nunca reescreve o deck depois de criado. |

## Dois modos, por desenho

O modo é o que decide o que o relatório pode afirmar sobre cobertura.

- **Instantâneo** — nenhum processo de teste é iniciado. Entrega estrutura, rastreabilidade, marcadores órfãos, o diff e a cobertura da última execução completa. A cobertura reaproveitada é sempre carimbada como vinda daquela execução, com o instante dela, nunca como medida agora. Sem nenhuma execução completa anterior, a cobertura sai indisponível e nenhum número é afirmado.
- **Completo** — executa a suíte. É o modo do hook de pre-commit e de tudo que precisa de contagem própria.

O `sentry watch` escolhe entre os dois a cada salvamento: instantâneo para arquivo de código, completo quando o arquivo salvo é um teste.

Uma execução completa reusa a anterior quando nada que importa mudou. A chave do cache é um hash de conteúdo de três entradas, e nada além delas: os arquivos que o diff lista, os arquivos de teste e as specs. Mudou qualquer uma, a suíte roda de novo — ou o código é outro, ou o que se cobra dele é outro. Uma execução que volta do cache diz isso no relatório, com o identificador e o instante da execução de onde a evidência veio: reusar sem dizer transformaria evidência velha em afirmação nova.

## O payload das lacunas

O `sentry context --json` é a outra metade do loop: o agente para de ler o código e passa a ler o que não tem evidência. Chaves: `summary`, `uncovered_lines`, `uncovered_error_paths`, `failing_tests`, `scenarios_without_tests`, `missing_equivalence_classes`, `orphan_markers`, `limitations`.

Toda chave sempre existe, vazia quando não há nada — chave ausente seria ambígua entre "nada a fazer" e "o Sentry não olhou". Nada ali é recalculado: cada lacuna já foi decidida por quem tinha o dado, e o payload só a recorta, então ele nunca pode discordar do relatório.

## Apresentações: uma identidade só

`promo`, `training`, `manual` e `slides` são as saídas de apresentação do Sentry. Elas dividem uma identidade, para que os vídeos, o manual e os slides de um projeto pareçam a própria aplicação, e não o que o agente imaginou naquele dia.

O **`.sentry/brand.md`** é essa identidade. Os tokens ficam num bloco `---` no topo, uma `chave: valor` por linha (as chaves são em português, como o resto do projeto); abaixo dele vai a prosa sobre tom e o que evitar, que o Sentry nunca toca. O arquivo é versionado no Git.

| Token | O que é |
|---|---|
| `nome`, `logo`, `idioma` | o nome do produto, o logo (URL ou caminho do projeto, PNG ou JPEG) e o idioma padrão (`pt` ou `en`) |
| `cor_fundo`, `cor_texto`, `cor_acento` | as cores de fundo, de texto e de destaque, em `#RGB` ou `#RRGGBB` |
| `cor_info`, `cor_sucesso`, `cor_atencao` | as cores dos avisos do manual |
| `fonte_titulo`, `fonte_corpo` | as famílias tipográficas dos títulos e do corpo |
| `limite_palavras` | palavras por frase de procedimento (padrão 20) |
| `evitar` | termos que o projeto proíbe, separados por vírgula, além da lista padrão |

- O `sentry init` cria o arquivo com todos os tokens vazios. O `sentry init --app-url <url>` lê o app no ar (nome, cores, fontes, logo) e preenche só os tokens vazios, sem nunca sobrescrever um valor que você escreveu; se o app não responder, nada é criado.
- O `sentry check` valida o que está preenchido (cor que não é hex, chave desconhecida e valor vazio entre aspas são erros) e não exige token ausente. Os cinco que os slides usam (`cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo`, `fonte_corpo`) só são exigidos havendo um deck em `.sentry/slides/`.
- **Onde é lido.** `promo`, `slides` (e o `training --agent`) põem os tokens preenchidos e a prosa no prompt do agente, e recusam um `brand.md` inválido antes de acionar o agente. O cursor do `training` usa `cor_acento` (sem ela, a cor que o app declara; sem ela, branco). O `manual` usa `nome`, `cor_acento`, `logo` e as cores de aviso do brand no lugar do que o app declara, e com `nome` e `cor_acento` preenchidos nem lê o app. As fontes chegam só aos prompts e aos slides: o PDF mantém as fontes que o fpdf2 embute.

**Templates de prompt.** Os prompts do `promo` (`promo.pt.md`, `promo.en.md`), do `training` e dos `slides` são templates Markdown com `{{variáveis}}`, no pacote. O `sentry prompts eject <tipo>` copia um para `.sentry/prompts/`, onde você o edita, e o Sentry usa o arquivo do projeto se ele existir. O `sentry check` recusa variável desconhecida, variável obrigatória ausente e nome de arquivo desconhecido. `{{brand}}`, `{{insumo}}` (o briefing opcional de `.sentry/promo.md`) e `{{estilo}}` são opcionais e já trazem a própria quebra de linha.

**Estilo de texto.** Texto genérico de IA e frases longas, com várias ações, pioram o mesmo texto no vídeo, no manual e nos slides. Por isso o `sentry check` avisa, sem nunca reprovar, sobre as falas dos roteiros e o texto escrito à mão das seções do manual e dos slides: palavras e frases de enchimento ("robusto", "vale ressaltar"), o padrão "não é X, é Y", gerundismo, mais de um travessão no mesmo parágrafo e os termos de `evitar`. Nas falas vale ainda o modo procedimento: frase acima de `limite_palavras` e mais de uma ação por frase. As listas são em português e ficam de fora com `idioma: en`. Os prompts levam as mesmas regras num bloco `{{estilo}}`: o `promo` recebe só a parte contra texto genérico, e o `training` e os `slides` também o modo procedimento.

## Decisão: todo roteiro de treinamento começa pelo login

Todo processo da aplicação começa pelo login, então o login é essencial no vídeo de treinamento e nunca é cortado, escondido nem feito fora da câmera. O motivo é a auditoria futura: cada vídeo deve mostrar, desde o primeiro quadro, quem entra, como entra e o que alcança. Na prática:

- Os primeiros passos de todo `.sentry/training/<modulo>.json` fazem o login, e o vídeo os grava.
- Esses passos levam `"manual": false`: o manual não os repete em cada seção, e explica o acesso uma vez, na introdução da primeira seção.
- A senha nunca aparece: não clique no ícone de mostrar a senha na câmera, e não escreva uma senha real de produção no roteiro.

## Decisão: o Sentry nunca guarda nem mostra senha

O Sentry não pode ser a origem do vazamento de uma senha. Como todo roteiro faz login (veja acima), a senha é o valor mais sensível do projeto, e a regra é absoluta:

- Senha nunca é escrita em `.sentry/training/<modulo>.json`. O `valor` de um passo `digitar` aceita `${NOME}`, uma variável de ambiente lida só na hora de gravar: primeiro do ambiente do processo e, se faltar, do `.env` do projeto.
- O `sentry check` (e todo comando que lê um roteiro) **recusa** valor literal num campo de senha (seletor com `password`, `passwd` ou `senha`). Ele só **avisa** quando a variável não está definida, porque um CI que confere roteiros pode não ter o segredo.
- O `sentry training` para antes de abrir o navegador se faltar uma variável, e o erro nomeia a variável e o passo, nunca um valor.
- O valor só existe na memória, durante a gravação. O manual, os slides e o prompt do agente continuam lendo `${NOME}`, e qualquer mensagem de erro mostra `***` no lugar de um segredo.

## Custo

Todo relatório termina com um bloco `## Custo`: os tokens que o Sentry gastou — **zero**, porque nenhum modelo é chamado para chegar ao veredito (os comandos de vídeo opcionais entregam o trabalho ao agente e ficam fora deste bloco), e é isso que faz o mesmo commit produzir sempre o mesmo veredito — e o tamanho do que ele resumiu, em bytes: o diff que leu e o próprio relatório. A conversão em tokens é declarada como estimativa a 4 caracteres por token, sem tokenizer real; é ordem de grandeza para dimensionar orçamento de contexto, não contagem exata.

## Códigos de saída

Quatro estados distinguíveis, para separar "código mal testado" de "meu ambiente quebrou":

| Código | Significado                            |
| ------ | -------------------------------------- |
| `0`    | aprovado                               |
| `1`    | aprovado com ressalvas                 |
| `2`    | reprovado                              |
| `3`    | inconclusivo ou erro de infraestrutura |

Erro de infraestrutura nunca produz veredito aprovado: uma suíte que não conseguiu rodar é diferente de uma suíte que reprovou.

`sentry check` mantém semântica própria: `0` estrutura válida, `1` erros estruturais, `2` não foi possível resolver a spec.

## Skills

Geradas para cada agente configurado; o `AGENT-SENTRY.md` cobre os demais.

| Workflow       | O que o agente faz                                                                                                                                                                                                                    |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `sentry-cases` | Recebe o pedido em texto livre, cria a spec, **pergunta antes de escrever** toda ambiguidade que mude um caso, preenche o `CASES.md`, liga cada caso ao teste com `# cenario:` e roda `check` até fechar limpo. Nunca escreve status. |

## Regras determinísticas

Dez regras, com severidade configurável por projeto.

| Regra                             | Severidade padrão | Dispara quando                                              |
| --------------------------------- | ----------------- | ----------------------------------------------------------- |
| `test-failing`                    | crítica           | a suíte tem teste falhando                                  |
| `case-spec-invalid`               | crítica           | o `CASES.md` tem erro estrutural                            |
| `changed-code-uncovered`          | alta              | cobertura do código alterado é zero                         |
| `scenario-without-test`           | crítica           | caso declarado sem teste associado                          |
| `scenario-test-not-run`           | crítica           | o teste de um caso declarado não rodou ou foi pulado        |
| `test-passed-before`              | crítica           | o teste de um caso novo ou alterado já passava antes. Conferido para pytest e Vitest, contra a base numa pasta temporária (no Vitest, com o `node_modules` do projeto ligado); com outro runner fica "não verificado". Arquivo do Vitest que não carrega por motivo que não seja o import do próprio teste fica "não verificado", nunca vale como prova |
| `error-path-without-test`         | alta              | `raise`/`throw` em linha alterada que nenhum teste executou |
| `missing-equivalence-class`       | alta              | classe exigida pelo catálogo que nenhum caso cobre          |
| `coverage-below-threshold`        | alta              | cobertura do código alterado abaixo do limiar declarado     |
| `requirement-without-scenario`    | média             | requisito sem cenário correspondente                        |
| `coverage-missing`                | média             | não foi possível calcular a cobertura do código alterado    |
| `global-coverage-below-threshold` | média             | cobertura global abaixo do limiar declarado                 |

Sem limiar declarado, o Sentry não inventa um mínimo. Quem define "quanto basta" é o projeto, e o relatório registra o número aplicado.

## Catálogo de classes de equivalência

Tabela fixa de situações que precisam de teste, **por tipo de campo**. Não gera casos: cobra os que o agente deixou de declarar.

Tipos conhecidos: `cpf`, `cnpj`, `email`, `senha`, `data`, `telefone`, `cep`, `inteiro`, `decimal`, `texto`, `rota`, `formulario`, `navegacao`, `responsivo`, `acessibilidade` — os quatro últimos são para casos de camada `frontend`, verificados por evidência de execução do Playwright, não por cobertura de linha.

Uma classe que não faz sentido para o campo pode ser dispensada **com justificativa**, em vez de virar caso artificial ou cobrança eterna:

```markdown
## Classes não aplicáveis

- **exclude/tamanho-maximo-excedido**: é parâmetro de configuração, não campo de formulário
```

A dispensa remove o achado, mas fica registrada no relatório — nada some em silêncio.

## Dimensões de cobertura

Cada uma reporta `coberta`, `parcial`, `não coberta` ou `não aplicável`, com evidência.

| Dimensão                                     | De onde tira a evidência                                      |
| -------------------------------------------- | ------------------------------------------------------------- |
| requisitos e regras de negócio               | cenários da spec com teste associado                          |
| APIs, persistência, transações e integrações | casos de tipo `contrato`/`integração` e camada `integração`   |
| exceções, resiliência e recuperação          | caminhos de erro alterados executados por algum teste         |
| segurança e autorização                      | campos de tipo `rota` com todas as classes de acesso cobertas |
| interface e fluxo de usuário                 | casos de camada `frontend` com evidência de execução e2e      |

`não aplicável` é distinto de `não coberta`: um projeto sem rotas não é punido na dimensão de segurança.

## Configuração

`sentry.toml` na raiz, versionável, sem segredos. Tudo é opcional além do que o `init` já escreve.

```toml
[project]
name = "meu-projeto"

[specs]
path = ".sentry/specs"

[test]                    # qualquer executor que exporte JUnit XML
command = "npx jest"
junit_xml = "reports/junit.xml"   # obrigatório fora do pytest: é a única fonte de contagem

[tests]                   # onde procurar testes
paths = ["tests"]         # padrão: tests, test, spec, __tests__

[coverage]                # relatório gerado pela suíte do próprio projeto
path = "coverage/lcov.info"
format = "lcov"           # opcional: detectado pelo conteúdo quando omitido

[e2e]                     # opcional: segunda suíte para casos de camada frontend
command = "npx playwright test --reporter=junit"
junit_xml = "frontend/reports/junit.xml"
paths = ["frontend/e2e"]

[video]                   # opcional: o agente que roda o brag (padrão: Claude)
agente = ["meu-agente", "--rodar", "{prompt}"]   # `{prompt}` marca onde entra o pedido

[init]                    # opcional: onde a skill sentry-cases é gravada (padrão: .claude/skills)
skills_dirs = [".claude/skills", ".agentes/skills"]   # uma ou mais pastas; [] não grava skill

[analysis]
run_tests_by_default = false
timeout_seconds = 300
exclude = ["frontend/"]   # diretórios fora do escopo da análise

[policy.thresholds]       # sem isto, nenhum mínimo é cobrado
changed_coverage = 85
global_coverage = 90

[policy.severities]       # sobrescreve a severidade de qualquer regra
coverage-missing = "alta"

[catalog.fields]          # tipos de campo do seu domínio
matricula = ["vazio", "formato-invalido", "valida"]

[dimensions]              # eixos que não se aplicam ao projeto
disabled = []
```

`.sentry/` guarda specs, execuções, relatórios e o banco. Fica fora do Git, inclusive o relatório atual, `.sentry/reports/latest-<data>.md`; o hook de commit também não o adiciona. Para versionar o relatório atual, escreva `!.sentry/reports/latest-*.md` no `.gitignore`: o `sentry init` mantém essa linha. O nome carrega a data e a hora da execução, e existe um só: o anterior sai quando uma execução nova grava.

O histórico é mantido indefinidamente, e cresce a cada execução. Para podar:

```bash
sentry clear --keep-last 10        # mostra o que sairia
sentry clear --keep-last 10 --yes  # remove
```

As specs nunca são removidas: são intenção declarada, não evidência gerada.

## Stacks suportadas

A **derivação** — do pedido à matriz de casos — é agnóstica de linguagem: o `CASES.md` é markdown e o catálogo raciocina sobre tipo de dado, não sobre código.

A **verificação** depende do formato de intercâmbio que sua suíte exporta, não da ferramenta:

| Capacidade                 | Suporte                                                                                                                                       |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Execução da suíte          | qualquer comando que exporte **JUnit XML** — pytest, Jest, Vitest, `go test` (gotestsum), Surefire, `dotnet test`, RSpec, PHPUnit             |
| Cobertura                  | **lcov** (nyc, c8, Jest, simplecov), **Cobertura XML** (JaCoCo, coverlet), **coverage.py** (JSON) — detectados pelo conteúdo. No lcov, a linha com um ramo (`BRDA`) nunca percorrido não conta como executada na cobertura alterada, nos caminhos de erro e nas lacunas; os percentuais global e por arquivo continuam por linha |
| Rastreabilidade caso↔teste | `.py`, `.js`/`.jsx`/`.ts`/`.tsx`, `.go`, `.java`/`.kt`, `.cs`, `.rb`, `.php`, `.rs` — e o marcador `cenario:` funciona em qualquer comentário |
| Caminhos de erro           | por AST em Python; por padrão sintático (`throw`, `catch`, `panic`, `rescue`, `panic!`) nas demais                                            |
| Análise de impacto         | 12 extensões de código-fonte                                                                                                                  |

A detecção de caminho de erro fora de Python é menos precisa que AST, e o relatório registra essa diferença como limitação — nunca a esconde.

Em Python, o **pytest** é o único runner instrumentado automaticamente: o Sentry o reconhece em `pytest`, `python -m pytest` e no executável do venv, embrulha em `coverage run` e coleta a contagem sozinho. Em Django, prefira `command = "python -m pytest"` com `pytest-django` a `manage.py test`. Qualquer outro comando — inclusive `python -m unittest` — roda **exatamente como declarado**, sem flag injetada: para medi-lo, declare o `junit_xml` que sua suíte gera, senão o veredito sai `não executado` por ausência de evidência.

Camada `frontend` é verificada por uma segunda suíte, declarada em `[e2e]` — o reporter JUnit do Playwright encaixa nativamente. Seus casos nunca ganham cobertura de linha: o status vem de **evidência de execução** (o cenário rodou e passou, trace/screenshot anexado), nunca de um número de cobertura, e o relatório registra isso como limitação declarada.

## Local-first

Nenhuma telemetria, nenhuma chamada externa, nenhum envio de código ou diff. Todo o histórico permanece na máquina.

## Desenvolvimento

```bash
python -m pip install -e .
python -m pytest
```

O Sentry se analisa: `sentry run --spec all --run-tests` na raiz do repositório
casa os casos declarados em `.sentry/specs/` com as funções de teste reais e
reporta as cinco dimensões.

## Licença

MIT
