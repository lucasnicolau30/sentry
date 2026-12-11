# Sentry Report

- Run: 58809564-abb3-4590-aa08-311b386a40ae
- Projeto: sentry
- Commit analisado: 2971f84a9e29b76bbade50d34c2258672794f024
- Branch: padronizador-de-apresentacoes
- Analisado em: 10/12/2026 10:08:12 (UTC-4)
- Veredito: **aprovado** — nenhum achado relevante — pode seguir.
- Prova de falha prévia: 85 caso(s) conferido(s) contra HEAD: 85 provaram a mudança, 0 já passavam antes, 0 não verificados (navegador, outro runner ou falha de ambiente).

## Achados

- Nenhum achado registrado.

## Contexto

- Arquivos alterados: 44
- Testes impactados: 79
- Testes não relacionados: 31
- Cenários sem teste: 0
- Cobertura global (todo o projeto): 98,67%
- Cobertura alterada (só o código desta mudança): 100,00%
- Casos: 17 (coberto=17)
- Testes: 1404 passados, 0 falhos, 0 ignorados, 0 nao executados
- Duracao: 198.06 s
- Testes e2e: 61 passados, 0 falhos, 0 ignorados, 0 nao executados
- Duracao e2e: 99.35 s

## Dimensões de cobertura

| Dimensão | Status | Evidência | Justificativa |
| --- | --- | --- | --- |
| requisitos e regras de negócio | coberta | 17/17 cenários da spec com teste associado | todos os itens têm evidência de cobertura |
| APIs, persistência, transações e integrações | coberta | 13/13 casos de contrato ou integração cobertos | todos os itens têm evidência de cobertura |
| exceções, resiliência e recuperação | coberta | 18/18 caminhos de erro alterados executados por algum teste | todos os itens têm evidência de cobertura |
| segurança e autorização | não aplicável | nenhum campo do tipo `rota` declarado | nada desta dimensão foi declarado ou alterado nesta análise |
| interface e fluxo de usuário | não aplicável | nenhum caso de camada frontend declarado | nada desta dimensão foi declarado ou alterado nesta análise |

## Limitações

> O Sentry não conseguiu verificar isto — não é aprovação nem reprovação, é ausência de evidência.

- Nenhuma limitação registrada.

## Evidência

### Arquivos alterados

- Comparado com: árvore de trabalho contra `HEAD`

- CHANGELOG.md
- README.md
- README.pt.md
- src/sentrytest/adapters/local_tools.py
- src/sentrytest/application/analyze.py
- src/sentrytest/application/estilo.py
- src/sentrytest/application/falha_antes.py
- src/sentrytest/application/falha_antes_runners.py
- src/sentrytest/application/formatting.py
- src/sentrytest/application/manual.py
- src/sentrytest/application/manual_md.py
- src/sentrytest/application/reporting.py
- src/sentrytest/application/reuse.py
- src/sentrytest/application/traceability.py
- src/sentrytest/cli.py
- src/sentrytest/hook.py
- src/sentrytest/init_project.py
- src/sentrytest/skills.py
- tests/test_analise_sem_init.py
- tests/test_archive.py
- tests/test_cache.py
- tests/test_docs_arvore_sentry.py
- tests/test_docs_bem_vindo_videos.py
- tests/test_estilo.py
- tests/test_falha_antes.py
- tests/test_falha_previa_outros_executores.py
- tests/test_falha_previa_python_django.py
- tests/test_hook_de_commit.py
- tests/test_init_brag_output.py
- tests/test_init_project.py
- tests/test_manual.py
- tests/test_manual_md.py
- tests/test_relatorio_fora_do_git.py
- tests/test_relatorio_mais_facil.py
- tests/test_relatorio_nome_com_data.py
- tests/test_relatorio_versionado_por_task.py
- tests/test_review_cli.py
- tests/test_run_review_confiavel.py
- tests/test_spec_uma_por_vez.py
- "avalia\303\247\303\243o.md"
- planejamento-sentry.md
- relatorio-atual.md
- relatorio-mudancas-conversadas.md
- sentry.md

### Execução de testes

- Comando: `C:\Users\lucas.ferreira\AppData\Local\Programs\Python\Python312\python.exe -m coverage run -m pytest -n 8`
- Saida resumida:
```
.............................................. [ 20%]
........................................................................ [ 25%]
........................................................................ [ 30%]
........................................................................ [ 35%]
........................................................................ [ 41%]
........................................................................ [ 46%]
........................................................................ [ 51%]
........................................................................ [ 56%]
........................................................................ [ 61%]
........................................................................ [ 66%]
........................................................................ [ 71%]
........................................................................ [ 76%]
........................................................................ [ 82%]
........................................................................ [ 87%]
........................................................................ [ 92%]
........................................................................ [ 97%]
....................................                                     [100%]
- generated xml file: C:\Users\LUCAS~1.FER\AppData\Local\Temp\tmpz1iymlxh\junit.xml -
====================== 1404 passed in 196.37s (0:03:16) =======================

```

## Matriz de casos

- Total: 17
- Por status: coberto=17

### Backend

- `coberto` **o nome da task vira nome de arquivo seguro** (TC-05) — feature/login vira latest-feature-login.md, refs/heads/fix/cadastro vira latest-fix-cadastro.md, ../fora vira um nome dentro da pasta sem barra nem ponto-ponto, e o nome vazio é recusado com mensagem (alta, unitário) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o relatório local não é confundido com o de uma task** (TC-07) — só o latest.md é devolvido, e o da task nunca é apagado nem trocado por uma rodada sem --task (alta, unitário) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o modelo de CI do GitHub passa a task e não guarda o relatório** (TC-16) — o review recebe --task com o nome da branch do push ou do PR, e não há passo de artifact nem de resumo (alta, unitário) — tests\test_hook_de_commit.py
- `coberto` **o pipeline do Azure passa a task e não guarda o relatório** (TC-17) — o review recebe --task com o nome da branch, com o prefixo refs/heads/ tirado pelo Sentry, e não há passo de artefato nem de resumo (alta, unitário) — tests\test_hook_de_commit.py

### Integração

- `coberto` **o review sem --task não roda e sugere o nome da branch** (TC-01) — o comando termina com código diferente de zero, a mensagem diz que --task é obrigatória e sugere feature-login, e nenhum relatório é gravado (alta, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o review grava o relatório com o nome da task** (TC-02) — existe .sentry/reports/latest-redesign-tela.md com o conteúdo do relatório, e o relatório mostrado na tela é o dessa rodada (alta, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o relatório de outra task continua na pasta** (TC-03) — os dois arquivos existem em .sentry/reports, e o de redesign-tela não mudou (alta, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **rodar a mesma task de novo sobrescreve o relatório dela** (TC-04) — a pasta continua com um só arquivo dessa task, com o conteúdo da rodada nova (média, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **os outros comandos gravam o relatório local latest.md** (TC-06) — existe um só relatório local, o latest.md, a segunda rodada o troca, e o relatório da task não é apagado (média, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o --spec aceita uma lista de specs** (TC-08) — o relatório traz os casos das duas specs, e uma spec que não existe na lista termina o comando com a mensagem de spec não encontrada (alta, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o --spec repetido continua recusado** (TC-09) — o comando recusa e a mensagem manda usar --spec a,b para várias specs (baixa, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o init versiona o relatório da task e ignora o resto** (TC-10) — .sentry/reports/latest-redesign-tela.md não é ignorado pelo Git, e .sentry/reports/latest.md e .sentry/reports/abc.json continuam ignorados (alta, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o init atualiza o .gitignore de um projeto que já tinha o init** (TC-11) — as linhas novas aparecem uma vez cada, na ordem que faz o Git respeitar, e a segunda rodada não muda o arquivo (média, integração) — tests\test_relatorio_versionado_por_task.py
- `coberto` **o hook roda o review com o nome da branch** (TC-12) — o sentry review é chamado com --spec all e --task feature/login (alta, integração) — tests\test_hook_de_commit.py
- `coberto` **o hook adiciona ao commit o relatório que o dev não colocou no stage** (TC-13) — o relatório da task está no stage do commit (alta, integração) — tests\test_hook_de_commit.py
- `coberto` **o hook não mexe no relatório que o dev já colocou no stage** (TC-14) — o stage continua com o conteúdo do dev, e o arquivo da pasta volta a ser igual ao do stage (alta, integração) — tests\test_hook_de_commit.py
- `coberto` **o hook não adiciona nada quando bloqueia ou não há branch** (TC-15) — o relatório não vai para o stage, e no review reprovado o commit é bloqueado (média, integração) — tests\test_hook_de_commit.py

## Classes não aplicáveis

> Dispensadas de propósito, com justificativa declarada no CASES.md — não é lacuna do Sentry.

- texto/muito_longo — o nome da task vira nome de arquivo, e o limite é o do sistema de arquivos.

## Custo

- Tokens gastos pelo Sentry: **zero**. Nenhum modelo é chamado em nenhum ponto da análise — é por isso que o mesmo commit sempre produz o mesmo veredito.
- Diff resumido: 2.245.438 bytes ≈ 557.762 tokens
- Este relatório: 9.787 bytes ≈ 2.386 tokens (medido sem este bloco de custo)
- Razão: o relatório é 233,8× menor que o diff cru.

> Conversão a 4 caracteres por token, sem tokenizer real: é ordem de grandeza para dimensionar o orçamento de contexto, não contagem exata.
