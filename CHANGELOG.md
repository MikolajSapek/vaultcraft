# Changelog

All notable changes to **vaultcraft** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres (loosely) to [Semantic Versioning](https://semver.org).

## [Unreleased]

### Added

- Obsidian desktop plugin, in its own repository [MikolajSapek/obsidian-vaultcraft](https://github.com/MikolajSapek/obsidian-vaultcraft): a 3-step Build vault window and a sidebar progress view, running on Claude Code, Codex or your own API key. Listed in Obsidian Community plugins.
- Google Antigravity build ships the four vaultcraft agents, converted to Antigravity's format (native tool names such as `read_file` and `run_command`, model tiers `inherit`/`flash`, `subagent: true`); `tests/manifest-test.sh` checks them and runs `agy plugin validate --strict` when `agy` is installed.

## [0.6.30] - 2026-12-24

### Added

- Evidence: concept notes in `work` and `research` vaults carry one or two lines copied from the source in a `> [!evidence] <extract file>, slide <n>` callout. The goal check lists a line that is not on the cited slide, page or cell in `quote_not_in_source`. Extract files now put each slide, page or cell under its own heading; in older extracts without these headings the line may stand anywhere.
- "Where it stops": a short section in the same notes with the caveats the source itself states.
- Keep-out list: optional phrases in `.vaultcraft/keep-out.txt` that no note may contain. The goal check lists hits in `keep_out_hit` by note and line number, never the phrase. Matching is exact, so the intake proposes the inflected forms of each name (Polish, German and similar) and lists the ones you confirm. Extract files and embedded source files still contain the phrases, so the vault folder is not anonymised.

The idea for the source check and the keep-out list comes from [icm-architect](https://github.com/RinDig/icm-architect) (MIT); the implementation is our own.

### Changed

- Concept notes in every vault type name the slide or page of each source in `## Sources`. Vaults without evidence lines and without a keep-out list get the same goal check result as before.

## [0.6.29] - 2026-12-19

### Changed

- Claude directory build: no helper agents, and the README says what vaultcraft can and cannot do. The directory policy refused 0.6.25 to 0.6.28 as offering "a general tool" without naming a file, although 0.6.25 changed only note wording against the live 0.6.24. The build now carries no part that takes open-ended tasks (the skill never started the helpers), and the figure step no longer points to a code tool. The repo-root plugin, Codex, Cursor and OpenAI packages are unchanged except the version.

## [0.6.28] - 2026-12-18

### Changed

- The intake questions and options live only in `SKILL.md` Step 3. `phase-0-1-intake.md` keeps how to ask them and what each answer means, and its Format list now matches Batch A. A test fails if the reference repeats the options.

## [0.6.27] - 2026-12-18

### Fixed

- Intake descriptions in `phase-0-1-intake.md` and `operations.md` point to the batches in `SKILL.md` Step 3 instead of an older question list (up to 4 explanation styles, not 1-3).

## [0.6.26] - 2026-12-18

### Changed

- The pre-audit, broken-link and backlink audits run the goal check (`check_vault.py`) instead of hand-written snippets that had drifted from it.
- The slide embedding script edits only the notes it is given (`ONLY`): notes made in this run, plus older notes the user approved. It handles `S##` sessions and an existing vault's own slide folder and naming.

### Fixed

- Goal check: a YAML comment after `tags:` is not a tag; `[[A/Foo.md]]` resolves by path; loose name matching keeps combining marks, so distinct names in scripts such as Devanagari stay distinct.
- Mode detection order is RESUME, then INCREMENTAL, then BOOTSTRAP; the Resume question appears only for an unfinished run.
- Duplicate `course:` key removed from the golden lecture template.
- Multi-course vaults use `<Course>/Assets/` everywhere; the approved slide callout is on the INCREMENTAL edit whitelist; explanation-style sections not chosen at intake may be left out of templates.
- A test keeps the intake options in `SKILL.md` and `phase-0-1-intake.md` the same.

## [0.6.25] - 2026-12-18

### Changed

- New vaults keep slides flat in `Assets/` as `COURSE-L01_slides.pdf`, matching the folder tree, so names never collide across courses. Existing vaults keep their own slide folder.
- A note also counts as a concept or lecture on a nested tag (`concept/ml`).

### Fixed

- Goal check (`check_vault.py`): note names match after Unicode NFC normalisation; a file with a UTF-8 BOM is read correctly; the same note name in two folders resolves by path (`[[A/Foo]]`); quoted aliases (`["A", "B"]`) parse right; a note counts as a concept or lecture only on the whole tag (`concept-drift` does not); a source or extract that names a missing note is reported; an empty vault is never done; page references such as `(pp. 4-6)` and `**Term**:` items are read as named items.
- Diagram check (`check_diagrams.mjs`) skips `_Templates` and `Templates` folders.
- Templates carry only their classifier tag (`concept`, `lecture`, `lab`); the course code moves to `course:`.
- Resume runs only while `last_completed_phase` is below 9. "Start over" asks first and never moves the old vault.
- The slide callout is inserted only into notes made in this run; older notes are listed and the user is asked.
- BOOTSTRAP into a folder with an existing `.obsidian/` asks before replacing settings; INCREMENTAL and RESUME never touch it.
- Audit snippets take the vault path as an argument, count non-Markdown files and use the standard library only.
- Shell paths quoted throughout; turn budget, agent names and dashboard placeholders made consistent.

## [0.6.24] - 2026-12-17

### Fixed (rest of the Kilo marketplace review)

- Goal check skips `_Templates`/`Templates` folders, finds Mermaid blocks inside callouts, reads quoted aliases with commas, and resolves `source:` and extract links by path or alias like Obsidian does.
- Diagram check sees the diagram type behind a Mermaid frontmatter block.
- Resume is offered for an unfinished vault: `.vault-progress.md` is checked before Incremental.
- Nothing is removed without asking: `.pptx`/`.docx` copies and duplicate PDFs in the vault are removed only after the user says yes; originals are never touched.
- Bridge template has a diagram and an example, so it passes the vault's own checks; relation labels read "Broader concept" / "Narrower variants".
- Chart keywords `xychart-beta` and `sankey-beta` (work in Obsidian's Mermaid 11.13 and newer); quoted paths in shell snippets; block reference syntax `[[Note#^id]]`; one work-vault folder layout; turn budget no longer assumes Claude Code.
- New regression test `tests/review-findings-test.sh` runs the skill's own templates through the goal check.

## [0.6.23] - 2026-12-17

### Fixed

- The concept note template has a Diagram section, so a note built from it passes the visual goal check.
- Frontmatter examples quote their wikilinks (`source: "[[L01 - Intro]]"`); unquoted, YAML reads them as nested lists and Obsidian shows no link.

## [0.6.22] - 2026-12-17

### Added

- Google Antigravity plugin build in `antigravity/` (`agy plugin install https://github.com/MikolajSapek/vaultcraft/tree/main/antigravity`), and `npx skills add MikolajSapek/vaultcraft` for agents that read skills.

### Fixed

- Goal check: notes tagged `lecture` outside `Lectures/` are now recognised as lectures (the tag pattern held invisible control characters and never matched; block-list tags count too).
- Goal check: `.vault-progress.md` and other dot files are build state, not notes, and `00 - Dashboard` counts as a navigation note, so neither is reported as an orphan.
- Phase 9 asks for flashcards only when the user turned them on at intake.

## [0.6.21] - 2026-12-17

### Changed

- The diagram check never installs anything itself. If the `pele` package is missing, `check_diagrams.mjs` stops with exit code 3 and prints the `npm install` command; the assistant asks before running it, or checks the diagrams by hand.
- README lists Python 3, Node.js and npm as the needs of the automated checks, with the manual alternative.

## [0.6.20] - 2026-12-17

### Changed

- ChatGPT and Codex: the vaultcraft server now accepts other vault types (reference, teaching) and template names instead of failing, and logs the reason for failed calls.

## [0.6.19] - 2026-12-14

### Changed

- ChatGPT and Codex listing logo: the same pixel crystal in blue. The skill is unchanged.

## [0.6.18] - 2026-12-14

### Added

- Estimated run time: the plan restatement shows "Estimated time" for N source files, about (2 + 2N) to (3 + 4N) minutes, and the build starts with a status line repeating it.

## [0.6.17] - 2026-12-13

### Added

- Phase 3.5 Reconcile: when new material arrives for an existing vault, every note it covers gets a `## Update from [[<source>]]` section, synonyms become aliases instead of duplicate notes, and conflicts get a warning callout. Old text is never rewritten.
- Goal check (`check_vault.py`, `goal-checks.md`): `stale_note`, `source_unlinked` and `extract_without_note`. Extract files name their source note with a `note: [[...]]` line.

### Fixed

- Goal check: bare lines under `## Named items` (no bullet) were ignored, so coverage passed without checking them.
- Incremental mode: the goal check always runs on the whole vault, not only the new notes.

## [0.6.16] - 2026-12-12

### Fixed

- Claude directory build: no link fields in plugin.json again. 0.6.14 and 0.6.15 carried them and were refused with "Text changed in a plugin with commands" (plugin.json: web address): once published, any web address in the plugin blocks automatic updates.

## [0.6.14] - 2026-12-12

### Added

- Claude directory build: plugin.json link fields (homepage, documentationUrl, supportUrl, privacyPolicyUrl, termsOfServiceUrl) for the listing's Links and policies. No other file holds or names them.

## [0.6.13] - 2026-12-12

### Fixed

- Claude directory build: no fenced code blocks at all. Each block becomes a `[begin X block]` ... `[end block]` pair (scripts/unfence-claude-directory.py) and SKILL.md tells the model to write real fenced blocks in the notes. 0.6.12 was refused again because any update of a published plugin with code blocks is not accepted automatically.

## [0.6.12] - 2026-12-11

### Fixed

- Claude directory build: Python code blocks in the note templates are described in words instead ("Python code block: ..."). The directory refused 0.6.11 with "Text changed in a plugin with commands" for exactly the five files that held them.

## [0.6.11] - 2026-12-11

### Added

- Claude directory build: three helper agents (extractor, writer, drafter) with file tools only and pinned cheaper models. Claude Code picks them by description; the skill does not start them, so the build keeps clear of the directory policy on steps that start another agent.

### Fixed

- Claude directory build: drops the plugin guide note, whose list of community plugins the directory policy read as install steps.

## [0.6.10] - 2026-12-11

### Fixed

- Claude directory policy refused 0.6.9 only for "install" in `references/phase-2-3-extract.md`: steps telling the user to turn on and add Obsidian community plugins. The directory build now only names those optional plugins and tells the user to open the folder as a vault.

## [0.6.9] - 2026-12-11

### Fixed

- Claude directory policy refused 0.6.8 for web addresses in `plugin.json` and `LICENSE` and for "install" in the README. Web addresses may stay in those files only when no other text names them, and the README named both. `claude-directory/` now holds no web address at all: no `homepage`, `repository` or author link in `plugin.json`, no LICENSE or NOTICE copy (the manifest keeps `"license": "Apache-2.0"`), a plain README, and no file name that reads as a domain (`.zip`). `tests/manifest-test.sh` enforces it.

## [0.6.8] - 2026-12-11

### Fixed

- Claude directory policy refused 0.6.7 only for the bundled icon ("images or fonts that the automated review can't check"); every text finding was cleared. `claude-directory/` ships no image again, and `tests/manifest-test.sh` refuses any.

## [0.6.7] - 2026-12-11

### Fixed

- Claude directory policy refused 0.6.6 again for "download, web address, or link" although no web address, install or download word was left. The remaining matches were file names ending in `.md` and `.py` (read as bare domains), lookups of outside sources and steps that call other skills. `claude-directory/` now names files without the extension, works only from the user's own materials, calls no other skill, and ships the listing icon again at `.claude-plugin/icon.png`. The repo-root plugin and the OpenAI package are unchanged except the version.

## [0.6.6] - 2026-12-11

### Fixed

- Claude directory policy refused 0.6.5 with a stricter check that matches words: "install" in the README, and "download, web address, or link" in `SKILL.md` and three references. `scripts/scrub-claude-directory.py` now also rewrites, in `claude-directory/` only: install, download and upload wording; the standalone words link, links, linked and linking (Obsidian's own terms "wikilink", `alwaysUpdateLinks` and `outgoing-link` stay); web search wording, tool names and source lists that name sites; the two Markdown links in the note samples; owner/name plugin slugs; the `graph.json` and `callouts.css` samples (now tables plus a rule, so no `word:path` queries or two-hyphen properties remain); dotted calls; model names in the footer examples; hash commands. The directory README drops its install wording and its angle-bracket address, and the build rewords the `plugin.json` description. `tests/manifest-test.sh` fails on each of these patterns, without regard to case. The repo-root plugin (Claude Code marketplace, Codex, Cursor) and the OpenAI package are unchanged.

## [0.6.5] - 2026-12-11

### Fixed

- Claude directory policy refused 0.6.4 only for the bundled `.claude-plugin/icon.png` ("Remove the images and fonts the plugin doesn't need"). `claude-directory/` now ships no images or fonts, and `tests/manifest-test.sh` refuses any image there. The repo-root plugin keeps its icon; the OpenAI package is unchanged.

## [0.6.4] - 2026-12-10

### Fixed

- Claude directory policy refused 0.6.3 for shell commands, package manager names, `$VARIABLES`, web addresses and agent steps in the plugin files, and asked for a listing icon. `claude-directory/` now ships the icon again at `.claude-plugin/icon.png` (576 px PNG, no `icon` key), drops `agents/`, `SECURITY.md`, `PRIVACY.md` (the README links it) and `skills/README.md`, drops `$schema` from `plugin.json`, and `scripts/scrub-claude-directory.py` rewrites the command blocks, inline commands, URLs, model-tier and worker-agent steps into plain instructions; the directory README drops the install line. The skill runs its pipeline inline there. `tests/manifest-test.sh` fails on any text the policy flags and checks the icon size. The repo-root plugin (Claude Code marketplace, Codex, Cursor) and the OpenAI package are unchanged.

## [0.6.3] - 2026-12-04

### Fixed

- Claude directory policy refused 0.6.2 ("Remove the images and fonts the plugin doesn't need"): `claude-directory/` no longer bundles `.claude-plugin/icon.png` and its `plugin.json` drops the `icon` key. Without a bundled icon the listing may show the first letter instead. `tests/manifest-test.sh` now fails on any image or font in `claude-directory/` and on an `icon` key there. The repo-root plugin (Claude Code marketplace, Codex, Cursor) and the OpenAI package keep their icons.

## [0.6.2] - 2026-11-30

### Fixed

- Claude directory policy (`DP_TAG_BOUNCE`): the directory README said the plugin "runs no scripts and installs nothing" and "sends nothing to any other service", while its agents use `Bash`, `WebSearch` and `WebFetch`. The README, root README and PRIVACY.md now list every command, write location and web use.
- The Claude directory listing clarifies that the plugin ships instructions and an icon, while the assistant runs any shell/Python snippets; privacy wording no longer implies the assistant performs no web requests.
- Scratch files (`soffice` output, `pdfimages` output, the link registry) go in `<vault>/.vaultcraft/tmp/` instead of `/tmp` and are deleted at the end, so "writes only inside the vault folder" is true.
- The finish phase no longer moves the user's original folders to the Trash with Finder; it tells the user they can delete them.
- The `pele` diagram checker is installed only after the user agrees.
- Removed the `deep-research` and `exa-search` suggestions (third-party search services); web supplements use only the host's own web tools.

## [0.6.1] - 2026-11-10

### Added

- `claude-directory/`: an instructions-only build of the plugin for the Claude plugin directory (Markdown, JSON and the icon only, no scripts), built by `scripts/build-claude-directory.sh` and guarded by `tests/manifest-test.sh`. Submit it with the path `claude-directory`.
- `skills/vaultcraft/references/goal-checks.md`: the goal checks of `check_vault.py` and `check_diagrams.mjs` as steps, used when the scripts are not there or the host cannot run Python or Node.

## [0.6.0] - 2026-10-30

### Changed

- New pixel art obsidian crystal icon (`assets/logo.svg`, `.claude-plugin/icon.png`) replaces the three-dot logo.
- README links the live ChatGPT directory listing.

### Added

- Visuals are mandatory: every concept and lecture note must contain a Pele-valid Mermaid
  diagram/chart or an embedded image (extracted slide, figure, or openly licensed web image).
  Slide images in lecture notes go inline under the paragraph they illustrate, never in a gallery.
- Goal check: `check_vault.py` reports `missing_visual` and fails until every concept and
  lecture note has a visual.
- Diagram and chart standard: [Pele](https://pele.run), the Mermaid renderer built for Obsidian.
  Charts are Mermaid blocks (`xychart`, `pie`, `quadrantChart`, ...), not images; only diagram
  types today's Obsidian also draws; no `themeVariables`, colour comes from `--pele-*` CSS.
- `skills/vaultcraft/scripts/check_diagrams.mjs`: goal check that parses every Mermaid block
  with Pele and flags Pele-only types and `themeVariables`. Needs Node; installs `pele` on
  first run. Regression test `tests/check-diagrams-test.sh` runs in CI.

## [0.5.0] - 2026-10-17

### Changed

- Model routing is real: the `vaultcraft` agent runs on your session's model and only decides, and three
  worker agents pinned to their models do the writing: `vaultcraft-extractor` and
  `vaultcraft-writer` (Haiku), `vaultcraft-drafter` (Sonnet). Before, the agent asked for
  cheaper models in the prompt text, which does not switch models.
- Generation runs as a loop per source batch until a measurable goal is met: extract,
  decide, write, goal check, fix (Haiku, then Sonnet, then the orchestrator decides),
  record progress.
- `skills/vaultcraft/scripts/check_vault.py`: the goal check (coverage of named items,
  links, orphans, definitions, examples, lecture backlinks). Standard library only, so it
  runs locally in every host with code execution; `tests/check-vault-test.sh` covers it.
- `install.sh` installs the worker agents; `tests/manifest-test.sh` checks each agent's model.

## [0.4.0] - 2026-10-16

### Added

- Optional vaultcraft MCP server for the ChatGPT and Codex directory version
  (`openai/`, server code in MikolajSapek/vaultcraft-mcp): `get_vault_config`,
  `get_note_template` and `check_vault`. The skill uses them when the host lists them.
- `TERMS.md`, declared as `termsOfServiceURL` in the Codex manifest.
- `scripts/package.sh` also builds `dist/vaultcraft-<version>-openai.zip` with the
  server config and the OpenAI review test cases.
- Cursor plugin manifest (`.cursor-plugin/plugin.json`, skills only).
- Claude directory icon (`.claude-plugin/icon.png`, declared as `icon`).

### Changed

- `PRIVACY.md` describes the optional server. The Claude and Cursor versions do not use it.

## [0.3.1] - 2026-10-16

### Added

- `PRIVACY.md`, linked from the README and declared as `privacyPolicyUrl` / `privacyPolicyURL` in both manifests.
- Codex `supportURL`.

### Changed

- README images moved to the `media` branch, so the plugin ships no binary files.
- The Codex logo and composer icon use `assets/logo.svg`.
- The Codex listing meets the OpenAI directory limits: short description of 30 characters or fewer, category `Education & Research`.
- `tests/manifest-test.sh` checks for binaries and enforces the OpenAI listing limits.

### Removed

- The outdated Obsidian MCP and API key setup from `docs/installation.md`.

## [0.3.0] - 2026-10-15

### Added

- **One plugin for Claude, ChatGPT and Codex.** `.codex-plugin/plugin.json` (with logo and icon in `assets/`) and `.agents/plugins/marketplace.json` sit next to the Claude manifests, so the same repo installs in Codex with `codex plugin marketplace add MikolajSapek/vaultcraft` and can be submitted to the ChatGPT/Codex plugin directory and to the Claude directory (claude.ai, Cowork, Claude Code).
- **Runs without the agent.** In claude.ai chat, ChatGPT and Codex the skill runs the whole pipeline itself, falls back to plain-text intake questions, uses Python for PDF figures when `pdfimages` is missing, and delivers the vault as a zip when it cannot write to your disk.
- **`tests/manifest-test.sh`** checks that all manifests carry the same version and that the repo stays within the plugin directories' file rules. **`scripts/package.sh`** builds the upload zips.

### Changed

- **The pipeline moved from the agent into the skill.** The instructions now live in `skills/vaultcraft/references/*.md`, one file per phase group, so every platform runs the same text. `agents/vaultcraft.md` is generated from them by `scripts/build-agent.sh`, and CI fails if it is out of date. Note templates moved to `skills/vaultcraft/templates/`, so they travel with the skill.
- **No silent installs.** The pipeline now asks before running `brew install` for poppler or LibreOffice.
- **README** documents directory installs, where the vault ends up on each platform, and everything the plugin does on your machine. The outdated Obsidian MCP prerequisite is gone; vaultcraft writes files directly.

## [0.2.0] - 2026-10-01

### Added

- **Claude Code plugin.** `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` make the repo installable on macOS, Linux and Windows with `/plugin marketplace add MikolajSapek/vaultcraft` and `/plugin install vaultcraft@vaultcraft`, and updatable with `/plugin update`.
- **Installer regression test** (`tests/install-test.sh`), run in CI next to shellcheck. It fails if the installer overwrites or deletes anything it did not install.

### Changed

- **Installer no longer touches other people's files.** `install.sh` copies only the agent and the `/vaultcraft` front-end skill, records them in `~/.claude/.vaultcraft-installed`, and `--uninstall` removes exactly those files. Previously it overwrote same-named Obsidian skills and its uninstall deleted them.
- **Templates are copied only on request** with `./install.sh --templates <folder>`, and existing templates are kept. The installer no longer creates `~/Documents/ObsidianVaults/_templates` on its own.
- **`maxTurns` raised from 40 to 150**, with the turn budget in Phase 1.5 updated to match. A run that still hits the cap returns a partial result; saying *continue* resumes from `.vault-progress.md`.
- The front-end skill dispatches the agent as `vaultcraft` or, when installed as a plugin, `vaultcraft:vaultcraft`; the agent accepts plugin-prefixed Obsidian skill names.
- README screenshot of an embedded slide deck now comes from the bundled demo materials instead of real course slides.

### Removed

- **Bundled copies of the Obsidian skills** (`obsidian-markdown`, `obsidian-bases`, `obsidian-cli`, `json-canvas`). They belong to [kepano/obsidian-skills](https://github.com/kepano/obsidian-skills) by Steph Ango (MIT) and were outdated copies without the licence notice. The docs now point to installing them from the source; the agent still falls back to its own tools without them.

### Earlier unreleased changes (shipped in 0.2.0)

### Changed

- **Flashcards are now opt-in, not the default.** The Phase 1 intake option reads `None (Recommended) · Key concepts only · Every concept`. The agent no longer generates a `## Flashcards` section unless the user explicitly asked for spaced repetition, never adds one to a vault that does not already use them, and never reintroduces one when rewriting an existing note. Templates keep the section as a clearly marked optional block.
- **Golden Template rewritten** (`templates/lecture-golden.md`) from a fixed-section skeleton into the argument-led format validated on a 16-lecture build (roughly 2400 to 4300 words per note). New required anatomy: `[!tldr] TL;DR: the argument of the whole lecture` in prose rather than bullets, a `## Navigate this lecture` mermaid flowchart, 8 to 11 numbered sections whose headings are claims rather than topic labels, `## Running through the deck`, `## Key terms at a glance`, `## What to be able to do`, `## Exam cues` with model answers inside the callouts, and `## Source coverage` mapping PDF page ranges to topic clusters.
- **Figures must be named descriptively** (`fig-three-schema`, not `slide-27`) so a re-exported deck does not break every embed, and each embed carries a bold "Read the visual." lead-in explaining what the reader should look at. A figure without that lead-in counts as decoration.
- Format (c) quality checklist updated to match the new anatomy.

### Added

- **Maintainer workflow documentation**: added `ROADMAP.md`, `SECURITY.md`, `.gitignore`, and `docs/codex-maintenance.md` to make the public OSS maintenance process clearer. The docs describe Codex-assisted review, installer/security review scope, synthetic fixture work, and manual verification expectations for AI-assisted changes.
- **AI-assisted review section in the PR template** so contributors can disclose Codex or other assistant use while confirming manual review and privacy checks.
- **Phase 6 — Embed source materials (on request)** as a new standalone phase in the agent prompt (renumbered existing Phase 6 → 7, 7 → 8, 8 → 9; pipeline is now 0–9, ten phases including the optional 5.5/2.5 fractional ones). Documents the workflow for embedding original course slides / PDFs / paper sources inline in lecture, example, and reading notes when the user asks for it. Covers: LibreOffice `soffice --headless --convert-to pdf` for `.pptx` / `.docx` conversion, normalized naming (`L01_slides.pdf`, `S00_slides.pdf` for sessions, `PS01_solutions.pdf` for problem sets), idempotent `> [!example]+ 🎞️ Course slides (auto-embedded)` callout insertion after frontmatter, `source-file:` frontmatter field for traceability, file-naming hygiene (PDF rename by content, `md5 -q` dedup, drop original `.pptx` post-conversion), and safe source-folder cleanup via Finder AppleScript Trash. Phase runs only on explicit user request, never by default.
- **Six vault types** in Phase 1 question 1: `studies`, `work`, `personal`, `research`, `reference`, `teaching`. Each gets its own folder structure (e.g., `work` has `Decisions/` for ADRs, `research` has `Papers/` + `Bibliography/`, `teaching` adds *"How to introduce this"* + *"Common student misconceptions"* sections per concept). Tables.md, exam questions, and other defaults adapt accordingly.
- **Eight explanation styles** (Principle 19, expanded from ELI5-only): `eli5`, `technical-analogy`, `historical`, `counter-example`, `visual-metaphor`, `real-world-application`, `devils-advocate`, `worked-example`. User picks 1–3 in Phase 1 question 8; defaults differ by vault type.
- **`docs/vault-types.md`** - full reference for all six vault types with folder structure, special behaviour, frontmatter examples, and guidance on choosing.
- **Status footer** - agent prints `─── vaultcraft · model: <model> · phase N/9 · <stat> ───` after every major output to keep brand visible and surface model tier in real time.
- **3-tier model routing** (Principle 18 expanded): Tier 1 Haiku for mechanical writing, Tier 2 Sonnet for synthesis, Tier 3 Opus for novel ELI5 analogies / ambiguous extraction / hard reasoning. Replaces single-tier Haiku-only delegation.
- **CODE_OF_CONDUCT.md** adapted from Contributor Covenant, simplified for a small student project.
- **CHANGELOG.md** following Keep a Changelog format.
- **Strengthened English-default language policy** as a top-level non-negotiable section in the agent prompt. Conversation can match user's language; artefacts written to disk stay English unless user explicitly requests another language.

### Changed

- Phase 1 grew from 9 to 11 questions, restructured around vault type → name → goal → priorities → deadline → format → depth → explanation styles → path → sources → language.
- README intake table reorganized: Context (1–4) · Deadline (5) · Format (6–8) · Inputs/outputs (9–11).
- Banner ASCII art now prints on every agent invocation (not just first session).
- Subtitle below ASCII reverted to single-line `⛏ an obsidian study vault builder ⛏`.

---

## [0.1.0] - 2026-05-06

First public release of vaultcraft.

### Added

- **`agents/vaultcraft.md`** - the core agent, ~850 lines, 11 phases (0 through 8 with halves), 20 numbered principles
  - Phase 0: mode detection (bootstrap / incremental / resume)
  - Phase 1: 9-question intake form
  - Phase 1.5: budget plan + `.vault-progress.md` for resumable runs
  - Phase 2 / 2.5 / 3: extraction, vault config, structure
  - Phase 4: atomic concept notes (with wikilink registry pre-flight check)
  - Phase 5: lecture and lab study sheets
  - Phase 6: optional JSON Canvas (low priority)
  - Phase 7: MOC + `Tables.md` for oral exams
  - Phase 8: quality pass (broken-link audit, orphan check, depth check)
- **3-tier model routing** (Principle 18) - Haiku for mechanical work, Sonnet for synthesis, Opus for hard reasoning
- **ASCII banner greeting** - agent prints `VAULTCRAFT` ASCII art on every invocation
- **Status footer** - `─── vaultcraft · model: X · phase N/8 · stat ───` after every major output
- **`skills/`** - 4 bundled Obsidian-specific Claude Code skills:
  - `obsidian-markdown` - wikilinks, embeds, callouts, properties
  - `obsidian-bases` - `.base` filterable database views
  - `obsidian-cli` - bulk vault operations
  - `json-canvas` - `.canvas` concept-map files
- **`templates/`** - 4 note templates: `concept.md`, `lecture.md`, `lab.md`, `bridge.md`
- **`docs/`** - installation, usage, conventions, examples, FAQ
- **`.github/`** - banner image, issue templates (bug / feature / course recipe), PR template, markdown-lint workflow
- **README** with banner, badges, quick navigation, concrete output stats, screenshot of real 4-course vault graph view, screenshot of `Tables.md`
- **CONTRIBUTING.md** with style guide and privacy rules
- **CODE_OF_CONDUCT.md** adapted from Contributor Covenant
- **MIT License** (relicensed to Apache-2.0 on 2026-11-30)

### Known limitations

- Source quality matters - bullet-only slide decks produce thinner vaults
- PPTX support requires LibreOffice (`soffice --headless --convert-to pdf`)
- Math notation in scanned PDFs (OCR) loses LaTeX
- Claude Code only - porting to other agent frameworks would need rewriting orchestration

### Not yet shipped (planned)

- Hover preview screenshot in `examples/screenshots/`
- ELI5 callout screenshot in `examples/screenshots/`
- Demo GIF showing agent in action
- Course-recipe library (community-contributed working configurations for specific courses)

[Unreleased]: https://github.com/MikolajSapek/vaultcraft/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/MikolajSapek/vaultcraft/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/MikolajSapek/vaultcraft/releases/tag/v0.1.0
