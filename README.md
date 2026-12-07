# Sentry

Read in: [Português](README.pt.md) | English

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)
[![PyPI](https://img.shields.io/pypi/v/sentry-test.svg?style=flat&label=PyPI&color=3775A9&logo=pypi&logoColor=white)](https://pypi.org/project/sentry-test/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat)](LICENSE)

Change-oriented test quality CLI. `sentry` creates the spec folder, validates the case matrix in markdown, runs the suite, reads the diff and the coverage, and issues an auditable verdict — and writes the workflow down for the AI agent that will implement the change.

Markdown is the source of intent: the CLI parses and validates `CASES.md` and `PROMPT.md` — it never writes them. The AI agent does the drafting; Sentry guarantees structure, traceability and a verdict.

> Not to be confused with [getsentry's Sentry](https://sentry.io) (error monitoring). This project is distributed as `sentry-test`.

## The division of responsibility

- **The AI agent declares intent** — writes `CASES.md`: requirement, layer, type, priority, input, expected result.
- **Sentry measures reality** — decides status, associated test, evidence and verdict.

The agent never writes status. Sentry never calls a model to reach a verdict. That's what makes the verdict auditable and reproducible. The optional video commands (`promo`, and `training --agent`) are the exception: they hand the work to the agent, which spends tokens, and they never touch the verdict. By default `training` draws its captions itself, with `ffmpeg`, and spends no tokens. `slides --render` works the same way, for slides.

## Installation

Using a virtual environment (venv) is recommended: it keeps Sentry's dependencies apart from the rest of your machine and from other projects.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install sentry-test
```

Requires Python 3.11+. Check with `sentry --version` (prints the package version).

If `pytest` or `coverage` are missing, `init` warns you. To install them too:

```bash
sentry init --install
```

## Setup

```bash
cd your-project
sentry init
```

Creates `.sentry/` (specs, runs, reports and database), `sentry.toml`, the `.gitignore` entries, and writes the workflow in two places:

- **`sentry-cases` skill** (`SKILL.md`), written to the folder(s) declared in `[init] skills_dirs` in `sentry.toml` — `.claude/skills/` by default; `--skills-dir` picks another. An agent that reads skills from that folder loads it automatically.
- **`AGENT-SENTRY.md`** at the project root — the same workflow in plain markdown, without depending on any tool's convention.

For other agents (Cursor, Windsurf, Codex, opencode), point them to `AGENT-SENTRY.md` from the rules file each one already uses — for example, a line in `.cursor/rules` or `AGENTS.md`:

```markdown
To write or review test cases, follow AGENT-SENTRY.md.
```

`init` is idempotent: it doesn't erase history, doesn't overwrite existing configuration, doesn't duplicate structures. A skill or agent guide you edited stays as it is: `init` warns you and, to get the new version, save what you want to keep, delete the file and run it again (Sentry knows what it wrote through `.sentry/generated.json`; without that record, a different file is also kept). Analyses (`run`, `review`, `status` and `watch`) don't run `init`: they only create the database and the result folders, leave the root `.gitignore` alone and just warn when the skill or the guide differ. So new rules from a new version arrive when you run `sentry init`.

It also creates `.sentry/brand.md`, the project's identity for videos, manual and slides; `init` adds it to `.gitignore` (to version it, write `!.sentry/brand.md`). With `sentry init --app-url <url>` it reads the running app and fills the empty tokens (see [Presentations](#presentations-one-identity)).

## The workflow

1. `sentry new "customer registration"` — creates `.sentry/specs/customer-registration/` with `PROMPT.md` (request preserved) and a blank `CASES.md`
2. **`sentry-cases`** — your agent asks about anything ambiguous and fills in `CASES.md` following the template
3. `sentry check customer-registration` — is the structure valid? are the catalog's equivalence classes covered?
4. your agent links each case to the real test with the `# scenario: <exact case name>` marker
5. `sentry watch` — leave it running while you write: it re-evaluates on every save without executing tests, and escalates to the full run when the file you saved is a test
6. `sentry context --json` — when a gap shows up, your agent works over the gaps instead of re-reading the code
7. `sentry review` — `check` + `run` + report in one command, as a local pre-commit hook
8. `sentry status` — periodically, the whole application instead of just the diff: which files no test reaches at all
9. `sentry report` / `sentry history` — read back and compare between runs

Every step also works without an agent, via the commands below.

## Commands

Exit code `0` on success; see the exit code table further down.

| Command                                                                       | What it does                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ----------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `sentry init [--install] [--skills-dir DIR] [--app-url URL]`                                  | Prepares the repository: `.sentry/`, `sentry.toml`, `.gitignore` (in commented blocks; `training` scripts and manual sections stay out of Git), agent guide and skills. With `--install`, installs missing dependencies. `--skills-dir` (repeatable) picks the folder(s) for the `sentry-cases` skill and records them in `[init] skills_dirs`; it refuses an unsafe folder (absolute or with `..`) and refuses to override what `sentry.toml` already declares. It also creates `.sentry/brand.md` (added to `.gitignore`), the project's identity; with `--app-url <url>` it reads the running app (name, colors, fonts, logo) and fills only the empty tokens, never overwriting a value you wrote, and it creates nothing if the app does not answer. |
| `sentry new <name> [--prompt "..."] [--json]`                                 | Creates the spec folder with a slug derived from the name. `--json` emits the template, accepted vocabulary and required classes, for the agent to consume.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `sentry check [<slug>\|all]`                                                  | Validates `CASES.md`: structure, vocabulary and equivalence class coverage. `all` validates every spec together.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `sentry run [--spec <slug>\|all] [--run-tests]`                               | Runs the analysis and persists it. Without `--run-tests` it runs in instant mode: no suite is executed and coverage is the one from the last full run, stamped as such. With `--run-tests`, a full run whose inputs haven't changed comes back from the cache. With no `--spec` and no `CASES.md` at all, it measures what doesn't depend on a spec instead of demanding one.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `sentry review [--spec <slug>] [--base REF] [--no-tests]`                     | `check` + `run` + report in a single command, with tests on by default. Works in a repository with no `.sentry/` and no `sentry.toml`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `sentry watch [--spec <slug>] [--interval SECONDS]`                           | Re-evaluates on save. Instant mode for the typing loop, escalating to the full run when the saved file is a test — that's where a change becomes evidence. Polls file mtime (default interval `0.4s`), so it adds no runtime dependency.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `sentry context --json`                                                       | Emits the last run's gaps as JSON, for the AI agent: uncovered line ranges, error paths no test executed, failing tests by name, scenarios without a test, missing equivalence classes, orphan markers and declared limitations.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `sentry status [--json]`                                                      | Measures the whole application, not just the diff: every source file is treated as changed, against every declared spec (`--spec all`). Always runs the full suite, never from the cache — it's the periodic, authoritative snapshot, not the fast loop. Reports which files have zero coverage at all.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `sentry report`                                                               | Shows the latest report (`.sentry/reports/latest-<date>.md`), flagging it when its commit is no longer HEAD.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| `sentry history`                                                              | Lists runs and compares the last two: coverage, tests, new/resolved/persistent findings.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `sentry clear [--keep-last N] [--yes]`                                        | Prunes old runs and reports. Without `--yes` it only shows what would be removed — deleting history is irreversible. Never touches `.sentry/specs/`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `sentry archive <module> --version X.Y.Z [--specs A,B,C] [--image] [--video]` | Two modes, chosen by how the module is declared in `sentry.toml`. **By specs** (`[modules] <module> = [...]`): runs the module's e2e suite and, once approved, archives its media under `.sentry/storage/<module>-<version>/` with a self-contained `README.md`. Refuses a rejected verdict. The composition is declared once, with `--specs`, on version 1.0.0. **By route** (`[modules.<module>] rotas = [...]`): photographs each declared route with Playwright (desktop + mobile, optional navigation video), one folder per route — even for a module the Sentry has never tested. `login = true` plus `[archive.login]` logs in once before photographing, with credentials only from `SENTRY_LOGIN_USUARIO`/`SENTRY_LOGIN_SENHA`, never in `sentry.toml`. An optional `specs` list inside the module certifies the result the same way; without it, the `README.md` states it's a visual record, not a certification. A route that fails to load doesn't stop the others — the command exits with the warning code and the `README.md` names which route failed. Without `--image`/`--video`, everything produced is archived; with either, only that media type is kept, and `--video` also turns on Playwright's video recording for that run.                                                                                                                                                                                                                                                                             |
| `sentry promo [--lang pt\|en]`                                                | Generates the project's promo video with the brag skill, run by the agent declared in `[video] agente` in `sentry.toml` (Claude by default, run as `claude -p "/brag ..."`). Needs that agent and `ffmpeg`; if either is missing, or the agent fails or leaves no `.mp4`, it stops with a clear error and a non-zero exit code — never a silent fallback. Saves `.sentry/video/promo-<lang>.mp4` (moved from `brag-output/`, brag's working folder, together with the rest of its output: composition and share copy; `init` adds `brag-output/` to `.gitignore`). With the default agent, if only the brag skill is missing, the Sentry installs it (`claude plugin marketplace add latent-spaces/brag` and `claude plugin install brag@brag`) and carries on; with a declared agent the skill is that agent's business: the Sentry asks for it by name and installs nothing. `--lang en` runs brag again in English; Portuguese is the default. It runs the agent, so it spends tokens, only when you ask. To change the video you don't need to run the command again: ask the agent to change the script (the brag project in `.sentry/video/`) until you get the result you want.                                                                                                                                                                                                                                                                                                                                               |
| `sentry training <module> [--lang pt\|en] [--agent]`                                    | Records a module's training video. Reads the declarative script `.sentry/training/<module>.json` (`base`, `titulo` and `passos`; each step has `titulo`, `fala` and an `acao` that is data, never code: `ir`, `digitar`, `clicar` or `apontar`; a step with `"manual": false` stays in the video only, out of `sentry manual`), records it with Python Playwright (bundled in the Sentry, so it works in any project) timing every step, and Sentry itself assembles the video with `ffmpeg`, with no agent and no tokens: 1920x1080, the recording scaled down on top and, below it, a 120 px strip with one caption per step, always (the step's `fala`, in the `brand.md` colors and in `fonte_corpo` when installed; otherwise Arial or DejaVu Sans). The result is checked with `ffprobe` (1920x1080 and the recording's duration, up to 5 s more) before it replaces the previous video. Right after recording, Sentry measures the `.webm` against the time the steps took; if they differ by more than 1.5 s (captions would drift), it warns and records again, once, and stops with an error if the second take also diverges. It certifies nothing: it only records and issues no verdict — only the verdict certifies. Saves `.sentry/video/training-<module>-<lang>.mp4`. Stops with a clear error and a non-zero exit code if the module name is unsafe, the script is missing or invalid (`sentry check` validates every script too), the app in `base` doesn't answer, `ffmpeg`, `ffprobe`, the `drawtext` filter or a font is missing, or the video comes out off-standard (the previous one stays); no silent fallback. Playwright is installed automatically, with the same Python that runs the Sentry (`python -m pip install playwright`, then `python -m playwright install chromium`, about 150 MB). If that installation fails, it stops and shows the manual commands (`pip install playwright && playwright install chromium`). `--agent` assembles the video with the brag skill instead, through the agent in `[video] agente`, so it spends tokens, only when you ask; `--lang` only names the file and warns that captions use the script's text (with `--agent`, `--lang en` runs brag again in English). To change the video you don't need to run the command again: ask the agent to change the script (`.sentry/training/<module>.json`) until you get the result you want. |
| `sentry manual [<module>] [--photo] [--lang pt\|en]` | Keeps the project's user manual: a single PDF, `.sentry/manual/manual-<lang>.pdf`, with one section per module, no video and no agent, so it spends no tokens (screenshots only when you ask for them with `--photo`). `sentry manual <module>` creates the module's section in `.sentry/manual/secoes/<module>.md`, with the steps from the `training` script, or, if it already exists, updates only the steps; `sentry manual` with no module updates the steps of every section. The Markdown belongs to the dev and stays out of Git by default (`init` puts `.sentry/manual/secoes/` in `.gitignore`; to version it, write `!.sentry/manual/secoes/`): the introduction, the notices (`> [!INFO] Title`, also `SUCESSO` and `ATENCAO`), the side-by-side cards (`:::cartoes`) and the `**bold**` stay wherever they write them, by hand or by asking the agent, and the Sentry only rewrites the `:::passos` block. The PDF opens with the "USER MANUAL" band in the app's color, the generation date and, from two sections on, a contents list; each section starts on a new page, with the steps in cards (a numbered badge inside each one). Every page has a header (logo and app name, "Section N" on the right) and a footer ("App · User manual", the page and, from the second on, "Back to contents"; on the cover, "Current manual · version 1.0", or the version declared in `[manual] versao` of `sentry.toml`). A section without a script is text only, written by hand (a command-line manual, for instance): `sentry manual` leaves it alone and includes it in the PDF. Name, color and logo come from `.sentry/brand.md`. Without `--photo`, whatever it does not declare falls back to a default (the project name from `sentry.toml`, a neutral color and no logo), the command says what is missing, no browser is opened and the app does not need to be running. With `--photo`, whatever is missing is read from the `base` page of the first module that has a script: the name from `application-name`, `og:site_name` or `<title>`; the color from `theme-color` or from the background of the first colored button; the logo from the page icon (PNG or JPEG only), and the app must be running. Stops with a clear error and a non-zero exit code if the module name is unsafe, the script is missing or invalid, the Markdown is malformed (the message carries `file:line`), the manual has no sections, the language is unknown or, with `--photo`, no section has a script or the app doesn't answer. `--lang en` translates only the fixed texts; what is in the sections stays as written. **Photos.** `--photo` redoes the `training` script in Playwright (same password rule: the value comes from the environment or `.env`, never from the script, and never shows in a message) and photographs the screen after each step in `.sentry/manual/fotos/<module>/passo-<n>.png`; no agent, no tokens. The PDF puts each photo inside its step's card (steps marked `"manual": false` get none). Without `--photo` the PDF has no photos, even when some are saved; the files stay on disk, and `init` adds `.sentry/manual/fotos/` to `.gitignore`. With `--photo <module>`, the other modules use their saved photos, only while the address and the actions in their script stay the same; the command lists what it reused, with the date, and what it left out. A change that only affects the screen cannot be detected without photographing again. |
| `sentry prompts eject <type>` | Copies the prompt template of `promo` (`promo.pt.md` and `promo.en.md`) or `training` (`training.md`) to `.sentry/prompts/`, where the project edits it. Sentry uses the project's file when it exists and the packaged one when it does not, and never overwrites an existing file (delete it to eject again). `{{brand}}` carries the filled tokens and the prose of `.sentry/brand.md`; `{{insumo}}`, the brief in `.sentry/promo.md`. `sentry check` rejects, with `file:line`, an unknown variable, a missing required one and an unknown file name in `.sentry/prompts/`. An invalid `brand.md` stops `promo` and `training` before the agent runs. |
| `sentry hook install\|remove [--force] [--ci]` | Installs the commit hook: a `pre-commit` that runs `sentry review --spec all` before every commit and blocks it when the verdict is rejected or inconclusive (exit code above 1); a caveat lets it pass. It honors `core.hooksPath`. It never deletes someone else's hook: without `--force` it stops with code 3 and explains; with `--force` it keeps the old one as `pre-commit.antes-do-sentry`. Running it again changes nothing. `--ci` also creates the `.github/workflows/sentry.yml` template (never overwrites), because the hook is local and does not travel with the clone. `remove` deletes only a hook that belongs to Sentry, and gives the kept one back. |
| `sentry slides <module> [--type ensino\|promo] [--render] [--lang pt\|en]` | Builds a module's slides. Without `--render` it only builds the skeleton at `.sentry/slides/<module>.md`, from the same script as `training` and `manual`: the cover (the script's title), one slide per step (the same as the manual, without those marked `"manual": false`) and the closing. That is text only, with no agent and no tokens spent. When the file already exists, it rewrites only the `:::passos` block; the cover, the closing and any extra slide (`## Title`) belong to whoever writes them. With `--render` it hands the skeleton, the identity in `.sentry/brand.md` and the `slides` prompt template to the agent (the same as `[video] agente`; by default `claude -p` with the `frontend-slides` skill), which builds one HTML file at `.sentry/slides/<module>-<lang>.html`, and Sentry itself exports the PDF at `.sentry/slides/<module>-<lang>.pdf`, one page per slide at 1920x1080, through Playwright. The slides use exactly the colors and fonts of `brand.md`: no style previews and no presets. `--render` runs the agent and spends tokens, only when you ask, and never changes the verdict. Before the agent it stops, with a clear error and code 3, on an invalid `brand.md` or one without the five mandatory tokens, an invalid project template or deck, a missing agent or a missing `frontend-slides` skill. `sentry check` validates the deck (top block with `modulo`, one `# Title`, slide titles, closed steps block) and, when slides exist, requires the five mandatory tokens in `brand.md`: `cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo` and `fonte_corpo`. Hand-written text goes through the text style check (warning). `--lang` sets the labels and the language of the slides. **Two kinds of deck (text and logo only: photos live in the manual).** `--type ensino` (the default) is the one above, built from the steps. `--type promo` builds a promotional deck at `.sentry/slides/<module>-promo.md`: the cover, *Problem*, *Solution*, *Proof* and *Call to action*, with no steps block and no need for a `training` script; the text comes from the brief in `.sentry/promo.md` and from `brand.md` when you render it (`<module>-promo-<lang>.html` and `.pdf`, with its own `slides.promo` prompt template, ejected by `sentry prompts eject slides`), and Sentry never rewrites the deck after creating it. |

## Two modes, by design

The mode decides what the report is allowed to claim about coverage.

- **Instant** — no test process is started. It reports structure, traceability, orphan markers, the diff, and the coverage of the last full run. Reused coverage is always stamped as coming from that run, with its timestamp, never as measured now. With no previous full run, coverage comes out unavailable and no number is asserted.
- **Full** — executes the suite. It's the mode for the pre-commit hook and for anything that needs a count of its own.

`sentry watch` picks between them on every save: instant for source files, full when the saved file is a test.

A full run reuses the previous one when nothing that matters has changed. The cache key is a content hash of three inputs and nothing else: the files the diff lists, the test files, and the specs. Change any of them and the suite runs again — either the code is different, or what's being asked of it is. A run that comes back from the cache says so in the report, with the id and the timestamp of the run the evidence came from: reusing without saying it would turn old evidence into a new claim.

## The gap payload

`sentry context --json` is the loop's other half: the agent stops reading the code and reads what has no evidence. Keys: `summary`, `uncovered_lines`, `uncovered_error_paths`, `failing_tests`, `scenarios_without_tests`, `missing_equivalence_classes`, `orphan_markers`, `limitations`.

Every key always exists, empty when there's nothing — an absent key would be ambiguous between "nothing to do" and "Sentry didn't look". Nothing there is recalculated: each gap was already decided by whatever held the data, and the payload only crops it, so it can never disagree with the report.

## Presentations: one identity

`promo`, `training`, `manual` and `slides` are Sentry's presentation outputs. They share one identity, so a project's videos, manual and slides look like the application itself and not like whatever the agent felt that day.

**`.sentry/brand.md`** is that identity. The tokens go in a `---` block at the top, one `key: value` per line (the keys are in Portuguese, like the rest of the project); below it goes prose about tone and what to avoid, which Sentry never touches. The file is versioned in Git.

| Token | What it is |
|---|---|
| `nome`, `logo`, `idioma` | the product name, the logo (a URL or a project path, PNG or JPEG) and the default language (`pt` or `en`) |
| `cor_fundo`, `cor_texto`, `cor_acento` | the background, text and accent colors, as `#RGB` or `#RRGGBB` |
| `cor_info`, `cor_sucesso`, `cor_atencao` | the colors of the manual's notices |
| `fonte_titulo`, `fonte_corpo` | the font families of titles and body |
| `limite_palavras` | words per procedure sentence (default 20) |
| `evitar` | terms the project bans, comma-separated, on top of the default list |

- `sentry init` creates the file with every token empty. `sentry init --app-url <url>` reads the running app (name, colors, fonts, logo) and fills only the empty tokens, never overwriting a value you wrote; if the app does not answer, nothing is created.
- `sentry check` validates what is filled (a color that is not hex, an unknown key and an empty quoted value are errors) and does not require a missing token. The five that slides need (`cor_fundo`, `cor_texto`, `cor_acento`, `fonte_titulo`, `fonte_corpo`) are required only when `.sentry/slides/` has a deck.
- **Where it is read.** `promo`, `slides` (and `training --agent`) put the filled tokens and the prose in the agent's prompt, and refuse an invalid `brand.md` before running the agent. The `training` cursor takes `cor_acento` (otherwise the accent the app declares, otherwise white). The `manual` takes `nome`, `cor_acento`, `logo` and the notice colors over what the app declares, and with `nome` and `cor_acento` set it does not read the app at all. The fonts reach the prompts and the slides only: the PDF keeps the fonts that fpdf2 embeds.

**Prompt templates.** The prompts of `promo` (`promo.pt.md`, `promo.en.md`), `training` and `slides` are Markdown templates with `{{variables}}`, packaged with Sentry. `sentry prompts eject <type>` copies one to `.sentry/prompts/`, where you edit it, and Sentry uses the project's file when it exists. `sentry check` rejects an unknown variable, a missing required one and an unknown file name. `{{brand}}`, `{{insumo}}` (the optional brief in `.sentry/promo.md`) and `{{estilo}}` are optional and carry their own line break.

**Text style.** Generic AI phrasing and long, multi-step sentences make the same text worse in the video, the manual and the slides, so `sentry check` warns, and never fails, about the scripts' lines and the hand-written text of manual sections and slides: filler words and phrases ("robusto", "vale ressaltar"), the "não é X, é Y" pattern, gerundismo, more than one em dash in a paragraph and the terms in `evitar`. In the scripts it also applies the procedure mode: sentences above `limite_palavras` and more than one action per sentence. The lists are in Portuguese and are skipped with `idioma: en`. The prompts carry the same rules in a `{{estilo}}` block: the `promo` gets only the part against generic text, and `training` and `slides` also get the procedure mode.

## Decision: every training script starts with login

Every process in the application starts with login, so login is essential in the training video and it is never cut, hidden or moved off camera. The reason is future audit: each video must show, from the first frame, who enters, how, and what they reach. In practice:

- The first steps of every `.sentry/training/<module>.json` log in, and the video records them.
- Those steps carry `"manual": false`: the manual does not repeat them in every section, and explains access once, in the introduction of the first section.
- The password is never shown: do not click the "show password" icon on camera, and do not write a real production password in the script.

## Decision: Sentry never stores or shows a password

Sentry must never be the source of a leaked password. Since every training script logs in (see above), the password is the most sensitive value in the project, and the rule is absolute:

- A password is never written in `.sentry/training/<module>.json`. The `valor` of a `digitar` step takes `${NAME}`, an environment variable read only at recording time: first from the process environment and, if missing, from the project's `.env`.
- `sentry check` (and every command that reads a script) **rejects** a literal value in a password field (a selector with `password`, `passwd` or `senha`). It only **warns** when the variable is not defined, because a CI that checks scripts may not hold the secret.
- `sentry training` stops before opening the browser if a variable is missing, and the error names the variable and the step, never a value.
- The value exists only in memory, while recording. The manual, the slides and the agent prompt keep reading `${NAME}`, and any error message shows `***` in place of a secret.

## Cost

Every report ends with a `## Custo` block: the tokens Sentry spent — **zero**, because no model is called to reach the verdict (the optional video commands hand their work to the agent and stay outside this block), which is what makes the same commit always produce the same verdict — and the size of what it summarized, in bytes: the diff it read and the report itself. The conversion to tokens is declared as an estimate at 4 characters per token, with no real tokenizer; it's an order of magnitude for sizing a context budget, not an exact count.

## Exit codes

Four distinguishable states, to separate "poorly tested code" from "my environment broke":

| Code | Meaning                              |
| ---- | ------------------------------------ |
| `0`  | approved                             |
| `1`  | approved with caveats                |
| `2`  | rejected                             |
| `3`  | inconclusive or infrastructure error |

An infrastructure error never produces an approved verdict: a suite that failed to run is different from a suite that failed.

`sentry check` keeps its own semantics: `0` valid structure, `1` structural errors, `2` couldn't resolve the spec.

## Skills

Generated for each configured agent; `AGENT-SENTRY.md` covers the rest.

| Workflow       | What the agent does                                                                                                                                                                                                                                |
| -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `sentry-cases` | Takes the free-text request, creates the spec, **asks before writing** anything ambiguous that would change a case, fills in `CASES.md`, links each case to a test with `# scenario:` and runs `check` until it closes clean. Never writes status. |

## Deterministic rules

Ten rules, with severity configurable per project.

| Rule                              | Default severity | Triggers when                                             |
| --------------------------------- | ---------------- | --------------------------------------------------------- |
| `test-failing`                    | critical         | the suite has a failing test                              |
| `case-spec-invalid`               | critical         | `CASES.md` has a structural error                         |
| `changed-code-uncovered`          | high             | changed code coverage is zero                             |
| `scenario-without-test`           | critical         | a declared case has no associated test                    |
| `scenario-test-not-run`           | critical         | the test of a declared case didn't run or was skipped     |
| `test-passed-before`              | critical         | the test of a new or changed case already passed before. Checked for pytest and Vitest, against the base in a temporary folder (for Vitest, with the project's `node_modules` linked); with another runner it stays "not verified". A Vitest file that fails to load for a reason other than its own imports is "not verified", never proof |
| `error-path-without-test`         | high             | a `raise`/`throw` on a changed line that no test executed |
| `missing-equivalence-class`       | high             | a class required by the catalog that no case covers       |
| `coverage-below-threshold`        | high             | changed code coverage below the declared threshold        |
| `requirement-without-scenario`    | medium           | a requirement with no matching scenario                   |
| `coverage-missing`                | medium           | changed code coverage couldn't be calculated              |
| `global-coverage-below-threshold` | medium           | global coverage below the declared threshold              |

Without a declared threshold, Sentry doesn't invent a minimum. The project decides what's "enough", and the report records the number applied.

## Equivalence class catalog

A fixed table of situations that need a test, **per field type**. It doesn't generate cases: it flags the ones the agent left undeclared.

Known types: `cpf`, `cnpj`, `email`, `senha` (password), `data` (date), `telefone` (phone), `cep` (postal code), `inteiro` (integer), `decimal`, `texto` (text), `rota` (route), `formulario` (form), `navegacao` (navigation), `responsivo` (responsive), `acessibilidade` (accessibility) — the last four are for `frontend`-layer cases verified by Playwright evidence, not line coverage.

A class that doesn't make sense for a field can be dismissed **with a justification**, instead of becoming an artificial case or an eternal complaint:

```markdown
## Classes não aplicáveis

- **exclude/tamanho-maximo-excedido**: it's a configuration parameter, not a form field
```

The dismissal removes the finding, but it stays recorded in the report — nothing disappears silently.

## Coverage dimensions

Each one reports `covered`, `partial`, `not covered` or `not applicable`, with evidence.

| Dimension                                        | Where the evidence comes from                               |
| ------------------------------------------------ | ----------------------------------------------------------- |
| requirements and business rules                  | spec scenarios with an associated test                      |
| APIs, persistence, transactions and integrations | `contract`/`integration`-type cases and `integration` layer |
| exceptions, resilience and recovery              | changed error paths executed by some test                   |
| security and authorization                       | `route`-type fields with all access classes covered         |
| interface and user flow                          | `frontend`-layer cases with e2e execution evidence          |

`not applicable` is distinct from `not covered`: a project with no routes isn't penalized on the security dimension.

## Configuration

`sentry.toml` at the root, versionable, with no secrets. Everything beyond what `init` already writes is optional.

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

[coverage]                # report generated by your own suite
path = "coverage/lcov.info"
format = "lcov"           # optional: detected by content when omitted

[e2e]                     # optional: second suite for frontend-layer cases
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
exclude = ["frontend/"]   # directories out of the analysis scope

[policy.thresholds]       # without this, no minimum is enforced
changed_coverage = 85
global_coverage = 90

[policy.severities]       # overrides the severity of any rule
coverage-missing = "high"

[catalog.fields]          # field types from your own domain
matricula = ["empty", "invalid-format", "valid"]

[dimensions]              # axes that don't apply to the project
disabled = []
```

`.sentry/` holds specs, runs, reports and the database. It stays out of Git, including the current report, `.sentry/reports/latest-<date>.md`; the commit hook doesn't add it either. To version the current report, write `!.sentry/reports/latest-*.md` in `.gitignore`: `sentry init` keeps that line. The name carries the date and time of the run, and there is only ever one: the previous one is replaced when a new run writes.

History is kept indefinitely, and grows with every run. To prune it:

```bash
sentry clear --keep-last 10        # shows what would be removed
sentry clear --keep-last 10 --yes  # removes it
```

Specs are never removed: they're declared intent, not generated evidence.

## Supported stacks

**Derivation** — from the request to the case matrix — is language-agnostic: `CASES.md` is markdown and the catalog reasons about data type, not code.

**Verification** depends on the exchange format your suite exports, not on the tool:

| Capability             | Support                                                                                                                               |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| Suite execution        | any command that exports **JUnit XML** — pytest, Jest, Vitest, `go test` (gotestsum), Surefire, `dotnet test`, RSpec, PHPUnit         |
| Coverage               | **lcov** (nyc, c8, Jest, simplecov), **Cobertura XML** (JaCoCo, coverlet), **coverage.py** (JSON) — detected by content. In lcov, a line with a branch (`BRDA`) that was never taken does not count as executed in the changed coverage, the error paths and the gaps; the global and per-file percentages stay per line |
| Case↔test traceability | `.py`, `.js`/`.jsx`/`.ts`/`.tsx`, `.go`, `.java`/`.kt`, `.cs`, `.rb`, `.php`, `.rs` — and the `scenario:` marker works in any comment |
| Error paths            | via AST in Python; via syntactic pattern (`throw`, `catch`, `panic`, `rescue`, `panic!`) in the rest                                  |
| Impact analysis        | 12 source-code extensions                                                                                                             |

Error path detection outside Python is less precise than AST, and the report records that difference as a limitation — it never hides it.

In Python, **pytest** is the only runner instrumented automatically: Sentry recognizes it as `pytest`, `python -m pytest`, and the venv's executable, wraps it in `coverage run` and collects the count on its own. In Django, prefer `command = "python -m pytest"` with `pytest-django` over `manage.py test`. Any other command — including `python -m unittest` — runs **exactly as declared**, with no flag injected: to measure it, declare the `junit_xml` your suite generates, otherwise the verdict comes out `not executed` for lack of evidence.

The `frontend` layer is verified by a second suite, declared under `[e2e]` — Playwright's JUnit reporter is a native fit. Its cases never get line coverage: status comes from **execution evidence** (the scenario ran and passed, trace/screenshot attached), never from a coverage number, which the report states as a declared limitation.

## Local-first

No telemetry, no external calls, no code or diff ever sent anywhere. All history stays on the machine.

## Development

```bash
python -m pip install -e .
python -m pytest
```

Sentry analyzes itself: `sentry run --spec all --run-tests` at the root of the repository matches the cases declared in `.sentry/specs/` against the real test functions and reports the five dimensions.

## License

MIT
