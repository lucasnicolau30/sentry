# Sentry

Read in: [Português](README.pt.md) | English

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)
[![PyPI](https://img.shields.io/pypi/v/sentry-test.svg?style=flat&label=PyPI&color=3775A9&logo=pypi&logoColor=white)](https://pypi.org/project/sentry-test/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat)](LICENSE)

Your AI agent says it tested it. Sentry checks whether that's true: it runs the tests, measures what the change covered, and gives a verdict you can audit.

> Not to be confused with [getsentry's Sentry](https://sentry.io) (error monitoring). This project is distributed as `sentry-test`.

## What you get

- **You know the change was really tested.** The agent declares the expected test cases. Each case needs a real test that ran. A case without a test, a skipped test and a failing test all fail the change.
- **Tests that prove the change.** The test of a new case has to fail without the new code. If it already passed before, it proves nothing, and Sentry fails it. The check exists for pytest, Vitest, Jest, Playwright and JUnit (Maven and Gradle).
- **Coverage of what changed.** Sentry measures the lines the diff touched, not the project average. A `raise` that no test executed shows up as a gap.
- **What broke and what already failed.** The report separates old failures from the ones the change caused.
- **No commit without proof.** `sentry hook install` blocks the commit when the analysis fails or is inconclusive.
- **A verdict that repeats.** No AI model decides. The same code with the same tests gives the same verdict, and the report shows where each number came from.
- **Everything stays on your machine.** No telemetry and no code leaves it.
- **It works with your suite.** Any runner that exports JUnit XML will do: pytest, Jest, Vitest, `go test`, JUnit, `dotnet test`, RSpec, PHPUnit.

What the result looks like, in a demo project:

```text
Análise 6a2da41e-45af-41a7-927b-671ee7f6eb24: ✗ Reprovado
  - [crítica] Há testes falhando na execução (já falhava antes desta mudança: 1; quebrados por esta mudança: 4; não verificados: 0).
    falhou: tests/test_antigo.py::test_antigo
    falhou: tests/test_cadastro.py::test_vazio
```

## How it works

The agent declares the intent. Sentry measures reality.

- **The AI agent** writes `CASES.md` (requirement, layer, type, priority, input, expected result) and the tests. It never writes the status.
- **Sentry** decides the status, the associated test, the evidence and the verdict.

Sentry never calls a model to reach a verdict. That makes the verdict auditable and reproducible. Markdown is the source of intent: Sentry reads and validates `CASES.md` and `PROMPT.md`, and never writes them.

The optional video commands (`promo` and `training --agent`) are the exception: they hand the work to the agent, which spends tokens, and they never touch the verdict. By default `training` draws the captions itself, with `ffmpeg`, and spends no tokens. `slides --render` works the same way.

## Installation

Use a venv. It keeps Sentry's dependencies apart from the rest of your machine.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install sentry-test
```

Requires Python 3.11 or newer. Check with `sentry --version`. If `pytest` or `coverage` are missing, `init` warns you. To install them along the way, use `sentry init --install`.

## Getting started

```bash
cd your-project
sentry init
```

`init` creates:

- `.sentry/` (specs, runs, reports and database), `sentry.toml` and the `.gitignore` entries.
- **The `sentry-cases` skill** (`SKILL.md`), written to the folders in `[init] skills_dirs` in `sentry.toml` (`.claude/skills/` by default). `--skills-dir` picks another. An agent that reads skills from that folder loads it on its own.
- **`AGENT-SENTRY.md`** at the root: the same workflow in plain Markdown, for any agent.

For Cursor, Windsurf, Codex or opencode, point the agent to `AGENT-SENTRY.md` in the rules file it already uses, such as `.cursor/rules` or `AGENTS.md`:

```markdown
To write or review test cases, follow AGENT-SENTRY.md.
```

`init` is idempotent: it doesn't delete history, overwrite configuration or duplicate anything. A skill and a guide you edited stay as they are. To get the new version, keep what you want, delete the file and run `init` again. Analyses (`run`, `review`, `status` and `watch`) don't run `init`: they create only the database and the result folders, and warn if the skill or the guide differ. New rules from a new version arrive when you run `sentry init`.

## The workflow of a change

1. `sentry new "customer registration"` creates `.sentry/specs/customer-registration/` with `PROMPT.md` (the request) and a blank `CASES.md`.
2. The agent, through the `sentry-cases` skill, asks about anything ambiguous and fills in `CASES.md`.
3. `sentry check customer-registration` checks the structure and the equivalence classes: the kinds of input the matrix has to cover, like an email without an `@`.
4. The agent links each case to a real test with the marker `# cenario: <exact case name>`.
5. `sentry watch` re-evaluates on every saved file. It only runs the tests when the saved file is a test.
6. `sentry context --json` hands the gaps to the agent, which works on them instead of rereading the code.
7. `sentry review` does `check`, `run` and the report in one command.
8. `sentry hook install` makes step 7 run on every commit.
9. `sentry status` measures the whole application from time to time. `sentry report` and `sentry history` show the result and compare runs.

Every step also works without an agent.

## Commands

Exit code `0` on success. The code table is further down.

| Command | What it does |
| --- | --- |
| `sentry init [--install] [--skills-dir DIR] [--app-url URL]` | Prepares the repository: `.sentry/`, `sentry.toml`, `.gitignore`, the agent guide, the skill and `.sentry/brand.md`. `--install` installs what's missing. `--skills-dir` (repeatable) picks the skill folder and records it in `[init] skills_dirs`. `--app-url <url>` reads the running app (name, colors, fonts, logo) and fills in only the empty `brand.md` tokens. |
| `sentry new <name> [--prompt "..."] [--json]` | Creates the spec folder. `--prompt` stores the request; if the request changes, repeat the command with the same name and the new request: `PROMPT.md` gets a `Mudança de pedido` section and the first request stays. `--json` emits the template, the accepted vocabulary and the required classes, for the agent to read. |
| `sentry check [<slug>\|all]` | Validates `CASES.md`: structure, vocabulary and the equivalence-class requirements. It also validates the `training` scripts, `brand.md` and the texts. |
| `sentry run [--spec <slug>\|all] [--run-tests]` | Runs the analysis and stores the result. Without `--run-tests` no suite runs and the coverage is the last full run's, stamped as such. With `--run-tests` the run is full; if the input didn't change, it comes back from the cache. |
| `sentry review --task <name> [--spec <slug>\|a,b\|all] [--base REF] [--no-tests]` | `check`, `run` and the report in one command, with tests by default. `--task` is required: it names the report, written to `.sentry/reports/latest-<name>.md`, which goes up with the push. Without it the review doesn't run and suggests the branch name (a slash becomes a hyphen). `--spec` takes a list (`--spec a,b`) and doesn't change the report's name. Works in a repository with no `.sentry/` and no `sentry.toml`. |
| `sentry watch [--spec <slug>] [--interval SECONDS]` | Re-evaluates on save. Runs the tests only when the saved file is a test. Polls the disk every `0.4s`. |
| `sentry context --json` | Emits the last analysis' gaps as JSON, for the agent: uncovered lines, error paths without a test, failing tests, scenarios without a test, missing classes and orphan markers. |
| `sentry status [--json]` | Measures the whole application, not just the diff, against every spec. Always runs the full suite. Points to the files with zero coverage. |
| `sentry report` | Shows the latest run's report (`review` writes `.sentry/reports/latest-<task>.md`; `run`, `status`, `watch` and `archive` write `.sentry/reports/latest.md`) and warns when it belongs to a commit that is no longer HEAD. The report opens with the verdict and the reason, and the case matrix comes last. For each failing test, it says whether it already failed before the change or the change broke it. A change with nothing to measure (only text, for example) comes out approved, with the reason "nada a medir" (nothing to measure). |
| `sentry history` | Lists the runs and compares the last two: coverage, tests and new, resolved and persistent findings. |
| `sentry clear [--keep-last N] [--yes]` | Prunes old runs and reports. Without `--yes` it only shows what would go. Never touches `.sentry/specs/`. |
| `sentry hook install\|remove [--force] [--ci [github\|azure]]` | Installs the commit hook: a `pre-commit` that runs `sentry review --spec all --task <branch>` and blocks the commit when the verdict is failed or inconclusive (exit code above 1). A caveat lets it through. It never deletes someone else's hook: without `--force` it stops with code 3 and explains; with `--force` it keeps the old one in `pre-commit.antes-do-sentry`. `--ci` also creates `.github/workflows/sentry.yml`, because the hook is local and doesn't ship in the clone. Respects `core.hooksPath`. With the review cleared, the hook adds the task's report to the commit, unless you already staged it; with no branch (detached HEAD) it adds nothing. |
| `sentry archive <module> --version X.Y.Z [--specs A,B,C] [--image] [--video]` | Archives a module's media in `.sentry/storage/<module>-<version>/`, with a `README.md` that explains itself. **By specs** (`[modules] <module> = [...]`): runs the e2e suite and, if it passes, archives; refuses a failed verdict. **By route** (`[modules.<module>] rotas = [...]`): photographs each route with Playwright, on desktop and mobile. To sign in before photographing, use `login = true` and `[archive.login]`, with the credentials only in `SENTRY_LOGIN_USUARIO` and `SENTRY_LOGIN_SENHA`. A route that fails doesn't take the others down: the command exits with the caveat code. |
| `sentry promo [--lang pt\|en]` | Makes the promo video with the brag skill, driven by the agent declared in `[video] agente` in `sentry.toml` (the default is Claude). It needs that agent and `ffmpeg`; if either is missing, it stops with an error and a non-zero exit code. Writes `.sentry/video/promo-<language>.mp4`, and the brag project in `.sentry/video/` stays there for you to edit. `--lang en` runs it again in English. It runs the agent, so it spends tokens, only when you ask. To change the video, ask the agent to change the script, without running the command again. |
| `sentry training <module> [--lang pt\|en] [--agent]` | Records a module's training video from the script `.sentry/training/<module>.json` (`base`, `titulo` and `passos`; each step has `titulo`, `fala` and an `acao`: `ir`, `digitar`, `clicar` or `apontar`). Sentry records the screen with Playwright and builds the video with `ffmpeg`, at 1920x1080, with one caption per step, with no agent and no tokens. A step with `"manual": false` stays in the video only. `--agent` builds the video through the agent in `[video] agente` and spends tokens, only when you ask. It certifies nothing: only the verdict certifies. To change the video, ask the agent to change the script. It stops with an error if the script is missing or invalid, if the app in `base` doesn't respond, or if `ffmpeg` is missing. |
| `sentry manual [<module>] [--photo] [--lang pt\|en]` | Keeps the user manual: one PDF, `.sentry/manual/manual-<language>.pdf`, with one section per module. It uses no agent and spends no tokens. `sentry manual <module>` creates the section from the `training` script, or updates just its steps. Without a module, it updates all of them. The sections live in `.sentry/manual/secoes/pt/` (translations in `secoes/en/`) and are yours: Sentry only rewrites the `:::passos` block. A section can cite another with `[text](#module)`: in the PDF it becomes a link to that section's first page. If `module` is not a section of the manual, `sentry manual` stops with an error and does not build the PDF. `--photo` replays the script in Playwright and puts each step's photo in the PDF; the app must be running. Name, color and logo come from `.sentry/brand.md`. `--lang en` reads the sections from `.sentry/manual/secoes/en/<module>.md`; a section with no translation stays in Portuguese. It also translates the fixed texts. |
| `sentry slides <module> [--type ensino\|promo] [--render] [--lang pt\|en]` | Builds a module's slides. Without `--render` it writes only the skeleton, in `.sentry/slides/<module>.md`, from the same script: the cover, one slide per step and the closing. No agent and no tokens. With `--render`, the agent builds the HTML with the `brand.md` identity and Sentry exports the PDF (one page per slide, 1920x1080). `--render` spends tokens, only when you ask. `--type promo` builds a five-part deck (cover, problem, solution, proof and call to action) from `.sentry/promo.md`. |
| `sentry prompts eject <type>` | Copies the prompt template of `promo`, `training` or `slides` to `.sentry/prompts/`, where you edit it. Sentry uses the project's file if it exists and the package's if not. It never overwrites a file that already exists. |

### Instant and full

Instant mode starts no test. It delivers the structure, the traceability, the diff and the coverage of the last full run, always stamped with where it came from. With no earlier full run, the coverage comes out unavailable and no number is claimed. Full mode runs the suite and is the one the commit hook uses.

A full run comes back from the cache only if nothing that matters changed: the files in the diff, the test files and the specs. The report says which run the evidence came from.

## What Sentry checks

Thirteen rules, with severity configurable per project.

| Rule | Default severity | Fires when |
| --- | --- | --- |
| `test-failing` | critical | the suite has a failing test |
| `case-spec-invalid` | critical | `CASES.md` has a structural error |
| `scenario-without-test` | critical | a declared case has no test |
| `scenario-test-not-run` | critical | the test of a declared case didn't run or was skipped |
| `test-passed-before` | critical | the test of a new or changed case already passed before the change. Checked for pytest and Vitest, against the base, in a temporary folder (for Vitest, with the project's `node_modules` linked). With another runner it stays "not verified". A Vitest file that fails to load for a reason other than the test's own imports is also "not verified", and never counts as proof |
| `changed-code-uncovered` | high | the coverage of the changed code is zero |
| `error-path-without-test` | high | a `raise` or `throw` on a changed line that no test executed |
| `missing-equivalence-class` | high | a class required by the catalog has no case |
| `coverage-below-threshold` | high | the coverage of the changed code is below the declared threshold |
| `requirement-without-scenario` | medium | a requirement has no scenario |
| `orphan-scenario-marker` | medium | a `# cenario:` marker points to a case that doesn't exist |
| `coverage-missing` | medium | the coverage of the changed code couldn't be computed |
| `global-coverage-below-threshold` | medium | the global coverage is below the declared threshold |

Without a declared threshold, Sentry doesn't invent a minimum. The project decides "how much is enough", and the report records the number applied. In an lcov report, a line with a branch that no test took counts as not executed in the coverage of what changed.

### A change with nothing to measure

When the change has no line of code to measure (only comments, only text or only configuration), Sentry does not ask for coverage:

- **With the tests running and passing:** approved, with the reason "nothing to measure". A failing test fails the review, as always, and a case in the spec without a test is still a finding.
- **Without running the tests** (`run` without `--run-tests`, or `review --no-tests`): inconclusive, because with no coverage read there is no way to approve.
- **No change at all** (empty diff): inconclusive, with the reason "there is no change to analyze".

Coverage decides what counts as a line of code to measure: when read, it makes a `.py` file with only comments come out as "nothing to measure". Without it, Sentry goes by the file extension: `.py`, `.js`, `.jsx`, `.ts`, `.tsx`, `.java`, `.kt`, `.kts`, `.cs`, `.go`, `.rs` and `.php` count as code; `.md`, `.json` and the others do not.

### Exit codes

Four states, to tell "badly tested code" from "my environment broke":

| Code | Meaning |
| --- | --- |
| `0` | approved |
| `1` | approved with caveats |
| `2` | failed |
| `3` | inconclusive or infrastructure error |

An infrastructure error never produces an approved verdict. A suite that couldn't run is different from a suite that failed. `sentry check` has its own codes: `0` valid structure, `1` structural errors, `2` the spec couldn't be resolved.

### Coverage dimensions

Each dimension reports `covered`, `partial`, `not covered` or `not applicable`, with the evidence.

| Dimension | Where the evidence comes from |
| --- | --- |
| requirements and business rules | spec scenarios with an associated test |
| APIs, persistence, transactions and integrations | cases of type `contrato` or `integração` and layer `integração` |
| exceptions, resilience and recovery | changed error paths that some test executed |
| security and authorization | fields of type `rota` with every access class covered |
| UI and user flow | `frontend`-layer cases that ran in the browser suite |

`not applicable` is different from `not covered`: a project with no routes isn't punished on the security dimension. A UI case only counts as e2e if it ran in the browser. A component test counts as "no browser".

### Equivalence class catalog

A fixed table of situations that need a test, by field type. Sentry doesn't generate cases: it asks for the ones the agent left out.

Known types: `cpf`, `cnpj`, `email`, `senha`, `data`, `telefone`, `cep`, `inteiro`, `decimal`, `texto`, `rota`, `formulario`, `navegacao`, `responsivo`, `acessibilidade`. The last four are for `frontend`-layer cases, verified by Playwright execution evidence, not by line coverage.

A class that makes no sense for the field can be dismissed with a justification, instead of becoming an artificial case:

```markdown
## Classes não aplicáveis

- **exclude/tamanho-maximo-excedido**: é parâmetro de configuração, não campo de formulário
```

The dismissal removes the finding, but it stays recorded in the report.

## Configuration

`sentry.toml` sits at the root, can go in Git and holds no secrets. Everything is optional beyond what `init` already writes.

```toml
[project]
name = "my-project"

[specs]
path = ".sentry/specs"

[test]                    # any runner that exports JUnit XML
command = "npx jest"
junit_xml = "reports/junit.xml"   # required outside pytest: it's the only source of counts

[tests]                   # where to look for tests
paths = ["tests"]         # default: tests, test, spec, __tests__

[coverage]                # report generated by the project's own suite
path = "coverage/lcov.info"
format = "lcov"           # optional: detected from the content when omitted

[e2e]                     # optional: a second suite for frontend-layer cases
command = "npx playwright test --reporter=junit"
junit_xml = "frontend/reports/junit.xml"
paths = ["frontend/e2e"]

[video]                   # optional: the agent that runs the brag (default: Claude)
agente = ["meu-agente", "--rodar", "{prompt}"]   # `{prompt}` marks where the request goes

[init]                    # optional: where the sentry-cases skill is written (default: .claude/skills)
skills_dirs = [".claude/skills", ".agentes/skills"]   # one or more folders; [] writes no skill

[analysis]
run_tests_by_default = false
timeout_seconds = 300
exclude = ["frontend/"]   # directories outside the analysis scope

[policy.thresholds]       # without this, no minimum is required
changed_coverage = 85
global_coverage = 90

[policy.severities]       # overrides the severity of any rule
coverage-missing = "alta"

[catalog.fields]          # field types of your domain
matricula = ["vazio", "formato-invalido", "valida"]

[dimensions]              # axes that don't apply to the project
disabled = []
```

`.sentry/` holds specs, runs, reports and the database. The report goes up with the push: each task has its own, in `.sentry/reports/latest-<task>.md`, so the team sees in the repository itself what was tested in each change and the result. The name comes from `--task` on `sentry review`. Running the same task again replaces its file, and `git log` keeps the old versions; other tasks' reports stay where they are. The local report (`latest.md`, from `run`, `status`, `watch` and `archive`), the `.json` files, the database and the runs stay on your machine.

History grows with every run. To prune it:

```bash
sentry clear --keep-last 10        # shows what would go
sentry clear --keep-last 10 --yes  # removes it
```

Specs are never removed: they are declared intent, not generated evidence.

### Supported stacks

Derivation, from the request to the case matrix, doesn't depend on a language: `CASES.md` is Markdown, and the catalog reasons about the data type. Verification depends on the format your suite exports, not on the tool.

| Capability | Support |
| --- | --- |
| Running the suite | any command that exports **JUnit XML**: pytest, Jest, Vitest, `go test` (gotestsum), Surefire, `dotnet test`, RSpec, PHPUnit |
| Coverage | **lcov** (nyc, c8, Jest, Vitest, simplecov), **Cobertura XML** (JaCoCo, coverlet) and **coverage.py** (JSON), detected from the content. In lcov, a line with a branch (`BRDA`) that no test took doesn't count as executed in the changed coverage, the error paths and the gaps. The global and per-file percentages stay line-based |
| Case-to-test traceability | `.py`, `.js`, `.jsx`, `.ts`, `.tsx`, `.go`, `.java`, `.kt`, `.cs`, `.rb`, `.php`, `.rs`. The `cenario:` marker works in any comment |
| Error paths | by AST in Python; by syntactic pattern (`throw`, `catch`, `panic`, `rescue`, `panic!`) in the other languages |
| Impact analysis | 12 source-code extensions |

Error-path detection outside Python is less precise than the AST. The report records that difference as a limitation.

In Python, **pytest** is the only runner instrumented automatically: Sentry recognizes it in `pytest`, `python -m pytest` and the venv's executable, and collects the count on its own. In Django, prefer `command = "python -m pytest"` with `pytest-django` over `manage.py test`. Any other command, including `python -m unittest`, runs exactly as declared, with no flag injected. To measure it, declare the `junit_xml` your suite produces. Without it, the verdict comes out "not executed".

The `frontend` layer is verified by a second suite, declared in `[e2e]`. The status of its cases comes from execution evidence (the scenario ran and passed), never from a coverage number. The report records this as a declared limitation.

## Videos, manual and slides with your app's identity

`promo`, `training`, `manual` and `slides` share one identity, so a project's video, manual and slides look like the app itself, and not like whatever the agent imagined that day.

**`.sentry/brand.md`** is that identity. The tokens go in a `---` block at the top, one `key: value` per line (the keys are in Portuguese, like the rest of the project). Below it goes prose about tone and what to avoid, which Sentry never changes. The file goes in `.gitignore`: the identity stays on your machine unless you write `!.sentry/brand.md`.

| Token | What it is |
| --- | --- |
| `nome`, `logo`, `idioma` | the product name, the logo (a URL or a project path, PNG or JPEG) and the default language (`pt` or `en`) |
| `cor_fundo`, `cor_texto`, `cor_acento` | the background, text and accent colors, as `#RGB` or `#RRGGBB` |
| `cor_info`, `cor_sucesso`, `cor_atencao` | the colors of the manual's notices |
| `fonte_titulo`, `fonte_corpo` | the font families of titles and body |
| `limite_palavras` | words per procedure sentence (default 20) |
| `evitar` | terms the project bans, comma-separated, on top of the default list |

- `sentry init` creates the file with empty tokens. With `--app-url <url>` it reads the running app and fills in only the empty tokens, never overwriting a value of yours. If the app doesn't respond, it creates nothing.
- `sentry check` validates what is filled in (a color that isn't hex, an unknown key and an empty quoted value are errors). The five tokens the slides use (`cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo` and `fonte_corpo`) are only required when there is a deck in `.sentry/slides/`.
- `promo`, `slides --render` and `training --agent` put the filled-in tokens in the agent's prompt and refuse an invalid `brand.md` before calling it. The manual uses `nome`, `cor_acento`, `logo` and the notice colors. Fonts reach only the prompts and the slides: the manual's PDF keeps the fonts `fpdf2` embeds.

**Prompt templates.** The prompts for `promo` (`promo.pt.md`, `promo.en.md`), `training` and `slides` are Markdown templates with `{{variables}}`, shipped in the package. `sentry prompts eject <type>` copies one to `.sentry/prompts/`. `sentry check` refuses an unknown variable, a missing required variable and an unknown file name, with `file:line`. `{{brand}}`, `{{insumo}}` (the optional briefing in `.sentry/promo.md`) and `{{estilo}}` are optional.

**Text style.** Generic AI text and long sentences make the same text worse in the video, the manual and the slides. `sentry check` warns, without failing, about the scripts' lines and the hand-written text: filler words ("robust", "it is worth noting"), the "not X, it's Y" pattern, more than one dash in a paragraph and the `evitar` terms. In the scripts' lines it also warns about a sentence above `limite_palavras` and about more than one action per sentence. The lists are in Portuguese and are skipped with `idioma: en`.

### Login and password in the training script

Every process in the application starts with login, so login is never cut or done off camera. The reason is audit: each video shows, from the first frame, who signs in, how, and what they reach.

- The first steps of every `.sentry/training/<module>.json` do the login and carry `"manual": false`. The manual explains access once, in the first section's introduction.
- Sentry never stores or shows a password. The `valor` of a `digitar` step accepts `${NAME}`, an environment variable read only at recording time: first from the environment and, if missing, from the project's `.env`.
- `sentry check` refuses a literal value in a password field (a selector with `password`, `passwd` or `senha`). It only warns when the variable isn't defined, because a CI may not have the secret.
- `sentry training` stops before opening the browser if a variable is missing. The error names the variable and the step, never a value. Any error message shows `***` in place of a secret.
- Don't click the show-password icon on camera.

## Local-first and cost

No telemetry, no external call, no code or diff sent anywhere. All history stays on your machine.

Every report ends with a `## Cost` block: the tokens Sentry spent, which are zero, because no model is called to reach the verdict, and the size of what it summarized, in bytes. The token conversion is an estimate of 4 characters per token, an order of magnitude to size the context, not an exact count. The optional video commands are outside that block.

## Skills

Generated for each configured agent. `AGENT-SENTRY.md` covers the rest.

| Workflow | What the agent does |
| --- | --- |
| `sentry-cases` | Takes the request in free text, creates the spec, asks before writing any ambiguity that changes a case, fills in `CASES.md`, links each case to its test with `# cenario:` and runs `check` until it closes clean. Never writes status. |

## Development

```bash
python -m pip install -e .
python -m pytest
```

Sentry analyzes itself: `sentry run --spec all --run-tests` at the repository root matches the cases declared in `.sentry/specs/` against the real test functions and reports the five dimensions.

## License

MIT
