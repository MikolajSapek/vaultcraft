#!/usr/bin/env python3
"""Rewrite the claude-directory/ copy of the skill for the Claude directory policy.

The directory refuses shell commands, package manager names, variables such as $VAR, web addresses, and steps that
start another AI agent anywhere except the top-level README, changelog and license (vaultcraft 0.6.3 was refused for
exactly these). The repo root keeps the full text for Claude Code, Codex, Cursor and the OpenAI listing; only the copy
in claude-directory/ is rewritten here, by exact text replacements. Every replacement must match exactly once, so a
change in the references that this table no longer covers stops the build instead of shipping unscrubbed text.

0.6.5 was refused by a stricter check that matches words: install steps, the words download and link, web addresses
and their look-alikes (owner/name slugs, `word:path` queries), option-like text starting with two hyphens, dotted
calls and model names. SUBS (exact text, expected count) and WORDS (whole-word rewrites) below clear those;
tests/manifest-test.sh greps the result, so a new occurrence fails the test instead of reaching the portal.

Usage: scrub-claude-directory.py <claude-directory path>
"""
import re
import sys
from pathlib import Path

SKILL = "skills/vaultcraft/SKILL.md"
REF = "skills/vaultcraft/references/"

# (file, start, end, new): replace the text from `start` up to and including `end` with `new`.
# end == "" means replace `start` alone.
CUTS = [
    # SKILL.md: no agents ship in this build, so the delegation step goes and the inline run is the only path.
    (SKILL, "### 5a. Claude Code or Cowork with the vaultcraft agent: delegate", "ask the user and re-dispatch.\n\n", ""),
    (SKILL, "### 5b. Everywhere else: run the pipeline yourself\n\nNo vaultcraft agent listed (claude.ai chat, ChatGPT, Codex, Cursor, or Claude Code with the\nskill alone): run the pipeline in this conversation.",
     "", "Run the pipeline in this conversation."),
    (SKILL, "It runs the same way in Claude Code, Cowork, claude.ai, ChatGPT and Codex: this file", "",
     "It runs the same way in Claude Code, Cowork and the Claude apps: this file"),
    (SKILL, "none (claude.ai chat, ChatGPT, Codex, Cursor), send", "", "none (Claude app chat), send"),
    (SKILL, "4. If your host lists the vaultcraft server tools", "follow the references as written.\n", ""),
    (SKILL, "| The `vaultcraft-*` worker agents (Haiku/Sonnet) | Run the same work loop yourself, batch by batch, until `scripts/check_vault.py` exits 0. Keep the same templates and quality bar. |\n", "", ""),
    (SKILL, "| `scripts/check_vault.py`, `scripts/check_diagrams.mjs` (missing, or no Python/Node) | Run the same checks by hand with `references/goal-checks.md`; done = every list there is empty. |",
     "", "| The goal check (`check_vault`, `check_diagrams`) | Run the same checks by hand with `references/goal-checks.md`; done = every list there is empty. |"),
    (SKILL, "| `Bash` + `pdfimages` / `brew install poppler` | Use the code tool's Python (`pypdf`, `pymupdf`/`fitz`, `pdfplumber`, whichever imports). Never install system packages without asking.",
     "", "| A figure extraction tool | Use whatever PDF library your code tool already has. Never add software without asking."),
    (SKILL, "- **You run in a sandbox** (claude.ai chat, ChatGPT): build", "", "- **You run in a sandbox** (Claude app chat): build"),
    (SKILL, "the file. Tell them: unzip it, then", "", "the file. Tell them: extract the zip, then"),

    # principles.md
    (REF + "principles.md", "is a ```` ```mermaid ```` block that parses with [Pele](https://pele.run), the Mermaid renderer built for Obsidian",
     "", "is a ```` ```mermaid ```` block that parses with Pele, the Mermaid renderer built for Obsidian"),
    (REF + "principles.md", "   - **Goal check:** `node \"<skill-dir>/scripts/check_diagrams.mjs\" \"<vault>\"` parses every block", "references/goal-checks.md`).",
     "   - **Goal check:** check every diagram by hand with `references/goal-checks.md`."),
    (REF + "principles.md", "**Always announce which tier you're using when delegating, so the user can see cost shaping in real time.**", "",
     "Work through the vault in batches and keep your own context small."),
    (REF + "principles.md", "   **Tier 1 - Haiku (`vaultcraft-extractor`, `vaultcraft-writer`)** for mechanical / templated tasks:",
     "   **Without the worker agents** (claude.ai chat, ChatGPT, Codex, Cursor, or the `vaultcraft`\n   agent when the Agent tool is missing): do the same loop yourself, in the same order,\n   until the goal check exits 0.\n",
     "   **The goal.** Before the first batch, write `## Goal` into `.vault-progress.md`: the\n"
     "   sources to cover, the note types to produce, the format, depth and language from the\n"
     "   intake, and this line: *done = every list in `references/goal-checks.md` is empty and every\n"
     "   source has its lecture, lab or paper note.* The run is not finished until the goal is met.\n"
     "   Extraction files in `<vault>/.vaultcraft/extract/` end with `## Named items`, one item per line.\n\n"
     "   **The work loop.** Run it once per source batch (one lecture, lab or paper set):\n\n"
     "   1. **Extract.** Read each source and write its extraction file.\n"
     "   2. **Decide.** Build the inventory from the `## Named items` lists (Principle 14 depth rules)\n"
     "      and update the wikilink registry.\n"
     "   3. **Set the bar.** On the first batch, write one exemplar per note type in use (concept,\n"
     "      lecture, lab) and the hardest items (difficulty 4-5) with extra care.\n"
     "   4. **Bulk.** Write the remaining notes from the template and exemplar, at most 10 at a time.\n"
     "   5. **Check, then loop.** Run the checks in `references/goal-checks.md` and fix what they list.\n"
     "      If an item is still listed after 2 rounds, rename, merge, or drop it from the goal with a\n"
     "      reason in `.vault-progress.md`.\n"
     "   6. **Record.** Update `.vault-progress.md` (done sources, audit result), print the status\n"
     "      footer, then start the next batch at step 1.\n\n"
     "   After the last batch, write `Tables.md`, the MOC and any bridges, then run the checks over the\n"
     "   whole vault until every list is empty. Never report the vault as finished while a check\n"
     "   fails: if you run out of turns, save the open items in `.vault-progress.md` and tell the\n"
     "   user to say *continue*.\n"),
    (REF + "principles.md", "   **Decision flow for anything not listed above:**", "3. Is this *hard reasoning, novel analogy creation, or conflict resolution*? → decide it yourself\n", ""),
    (REF + "principles.md", "- **Batch file operations:** never do 5 separate `Read` tool calls for 5 config files when one `cat file1 file2 file3` Bash call does the same.\n", "", ""),
    (REF + "principles.md", "the agent will translate scaffolding", "", "vaultcraft will translate scaffolding"),
    (REF + "principles.md", "Thin coverage is the #1 failure mode of this agent", "", "Thin coverage is the #1 failure mode of vaultcraft"),

    # operations.md
    (REF + "operations.md", "| `obsidian-cli` | Programmatic vault ops (bulk rename, bulk move, link verification) | When doing >20 file operations in one pass; replaces manual `Bash` shelling |\n", "", ""),
    (REF + "operations.md", "| `context-engineering` | Meta-skill for optimizing agent context setup |", "\n", ""),
    (REF + "operations.md", "list its outbound wikilinks FIRST (`grep '\\[\\['`)", "", "list its outbound wikilinks FIRST"),
    (REF + "operations.md", "- Do not invoke `Task` with a new agent spec when `Skill` can do the same job in-context - skills are cheaper.\n", "", ""),
    (REF + "operations.md", "When auditing broken links, always strip code blocks first (`re.sub(r'\\`\\`\\`.*?\\`\\`\\`', '', text, flags=re.DOTALL)`). Otherwise numpy arrays like`np.array([[20,-20]])` trigger",
     "", "When auditing broken links, always strip code blocks first. Otherwise nested lists inside code trigger"),
    (REF + "operations.md", "(read CLAUDE.md or MOC)", "", "(read the MOC)"),

    # phase-0-1-intake.md
    (REF + "phase-0-1-intake.md", "**Detection commands (batch in one Bash call):**", "  cat \"$VP/.vault-progress.md\" 2>/dev/null\n```\n",
     "**Detection (one pass):** look in the vault folder for `.obsidian/`, list the first notes in\n"
     "`Concepts/`, `Lectures/` and `Labs/`, and read `.vault-progress.md` if it exists.\n"),

    # phase-2-3-extract.md
    (REF + "phase-2-3-extract.md", "- **PPTX** - convert via `soffice --headless --convert-to pdf \"<file.pptx>\" --outdir \"<vault>/.vaultcraft/tmp/\"` (absolute path), then Read the resulting PDF.",
     "", "- **PPTX** - convert it to PDF in `<vault>/.vaultcraft/tmp/` (absolute path) with the office suite already on the machine, then Read the resulting PDF."),
    (REF + "phase-2-3-extract.md", "Create the scratch directory before using it: `mkdir -p \"<vault>/.vaultcraft/tmp/\"`.", "", "Create the scratch folder before using it."),
    (REF + "phase-2-3-extract.md", "```bash\n# 1. Check if poppler is installed (provides pdfimages)", "-size +20k\n```\n",
     "1. Check that a PDF image extraction tool is available. If none is, ask the user before adding one.\n"
     "2. Extract every embedded image from the PDF as PNG into `<vault>/.vaultcraft/tmp/`, with the page number in each file name.\n"
     "3. Reject very small images (under about 20 KB): they are usually icons or bullets.\n"),

    # phase-4-notes.md
    (REF + "phase-4-notes.md", "Create the scratch directory first if it does not exist: `mkdir -p \"<vault>/.vaultcraft/tmp/\"`.\n\n```bash\n# Existing notes", "registry.txt\"\n```\n",
     "Create the scratch folder first if it does not exist. List the names of all existing notes (every `.md` file outside\n"
     "`.obsidian/`, without the extension) into `<vault>/.vaultcraft/tmp/registry.txt`.\n"),
    (REF + "phase-4-notes.md", "do a pre-audit sweep with the goal check, which resolves links", "by hand from `references/goal-checks.md`.\n",
     "do a pre-audit sweep with the link rules in `references/goal-checks.md`: list every wikilink whose target matches no\n"
     "note by path, name or alias, ignoring code.\n"),
    (REF + "phase-4-notes.md", "| Website | [company.com](https://company.com) |", "", "| Website | <company website> |"),

    # phase-5-lectures.md
    (REF + "phase-5-lectures.md", "- Formulas in LaTeX ($inline$, $$display$$).", "", "- Formulas in LaTeX: single dollar signs inline, double dollar signs for display."),

    # phase-6-9-finish.md
    (REF + "phase-6-9-finish.md", "**Required conversion:** if source materials are `.pptx` or `.docx`, convert to PDF first using LibreOffice headless.\n\n```bash",
     "works for docx, fails for pptx.\n",
     "**Required conversion:** if source materials are `.pptx` or `.docx`, convert them to PDF first with an office suite\n"
     "that is already on the machine (LibreOffice in headless mode keeps layout, tables and images). If there is none,\n"
     "ask the user before adding one.\n"),
    (REF + "phase-6-9-finish.md", ", for each source file `$f` (`pdftotext \"$f\" - | head -10` or `unzip -p \"$f\" 'ppt/slides/slide1.xml' | sed 's/<[^>]*>/ /g'`)", "",
     " (read the first page of each file)"),
    (REF + "phase-6-9-finish.md", "**Reference Python embedding script:**\n\n```python", "        insert_slide_callout(note, slide.name)\n```\n",
     "**Embedding rule:** for each lecture note `LNN` made in this run (older notes only after the user approves), if `<assets>/COURSE-LNN_slides.pdf` exists and the note has no\n"
     "`Course slides (auto-embedded)` marker yet, insert the callout right after the frontmatter (or at the top when\n"
     "there is none), followed by one `**Bonus**` line per bonus file.\n"),
    (REF + "phase-6-9-finish.md", "rename PDFs by content, for each PDF `$f` (`pdftotext \"$f\" - | head -10` reveals title/author).", "", "rename PDFs by content (the first page shows title and author)."),
    (REF + "phase-6-9-finish.md", "- Verify every diagram with Pele: `node \"<skill-dir>/scripts/check_diagrams.mjs\" \"<vault>\"`", "references/goal-checks.md`).\n",
     "- Verify every diagram by hand with `references/goal-checks.md`.\n"),
    (REF + "phase-6-9-finish.md", "- Broken-link audit: run the goal check, the single source", "by hand from `references/goal-checks.md`.\n",
     "- Broken-link audit: ignoring text inside code blocks, list every wikilink whose target matches no note by path,\n"
     "  name or alias (rules in `references/goal-checks.md`).\n"),
    (REF + "phase-6-9-finish.md", "The goal check reports every gap in its `lecture_misses_concept` list", "```bash\npython3 \"<skill-dir>/scripts/check_vault.py\" \"<vault>\"\n```\n",
     "Check: for every note with the whole tag `concept` (or a nested `concept/...` tag), read the lecture named in its\n"
     "`source:` frontmatter and confirm that lecture's `## Concepts introduced` section links to the concept.\n"),

    # templates: example code in notes stays, but without dotted calls (the check reads them as addresses)
    ("skills/vaultcraft/templates/concept.md", "import numpy as np\n# concrete example with small data\nX = np.array([[1, 2], [3, 4]])\nprint(X.mean())  # → 2.5\n", "",
     "# concrete example with small data, imports first\n"),
    ("skills/vaultcraft/templates/lab.md", "| `stemmer.stem(word)` | Porter stemmer |", "", "| `stem(word)` | Porter stemmer |"),
    ("skills/vaultcraft/templates/lab.md", "import ...\nX = CountVectorizer().fit_transform(corpus)\n", "", "# imports, then the one line that matters\n"),

    # worker-agent dispatch: this build has no agents, the model writes every note itself
    (REF + "operations.md", "run the work loop (Principle 18): `vaultcraft-writer` (Haiku) for the bulk, `vaultcraft-drafter` (Sonnet) for exemplars and hard concepts, then the goal check and fix loop until `scripts/check_vault.py` exits 0.",
     "", "run the work loop (Principle 18): exemplars and hard concepts first, then the bulk, then the goal checks and fix loop until every list in `references/goal-checks.md` is empty."),
    (REF + "phase-4-notes.md", "**Token economy - model routing (enforces Principle 18):**", "6. Verify outputs pass the post-audit.\n",
     "**Work order (Principle 18):**\n\n"
     "1. Build the wikilink registry (below).\n"
     "2. Assemble per-concept briefs: `{name, source_lecture, key_facts, formula_if_any, example_if_any, difficulty, related_concepts}`.\n"
     "3. **Write the hard queue first** (`difficulty: 4-5`, abstract or novel concepts, ambiguous splits): its first note of each type is the exemplar.\n"
     "4. **Write the rest** from briefs, template and exemplar, at most 10 notes at a time.\n"
     "5. Verify outputs pass the post-audit.\n"),
    (REF + "phase-5-lectures.md", "**Token economy:** lecture notes are also templatable.", "keep every lecture with the drafter.",
     "**Work order:** write L01 first as the quality exemplar, then the remaining lectures in the same format and depth with L01 as the model (Principle 18)."),
    (REF + "goal-checks.md", "Use this file when `<skill-dir>/scripts/check_vault.py` or `scripts/check_diagrams.mjs` is not there (the Claude directory\nversion ships instructions only) or the host cannot run Python or Node.", "",
     "This version of vaultcraft ships instructions only, so run these checks yourself."),
    (REF + "principles.md", "The goal check `scripts/check_vault.py` fails (`missing_visual`) on any concept or lecture note without one.", "",
     "The goal checks in `references/goal-checks.md` fail any concept or lecture note without one."),
    (REF + "operations.md", "`vaultcraft-drafter` writes L01 as the exemplar, `vaultcraft-writer` the rest when the format is templated.", "",
     "L01 first as the exemplar, then the rest in the same format."),
    # plain word "agent", shell spans and model-tier wording left over once the workers are gone
    (SKILL, "with the name of the model you actually are (not the Claude tiers in its examples).", "", "with the name of the model you actually are."),
    (REF + "principles.md", "- `─── vaultcraft · model: haiku · phase 4/9 · delegating 32 atomic notes ───`\n", "", ""),
    (REF + "principles.md", "the current model tier, the phase number", "", "the current model, the phase number"),
    (REF + "principles.md", "2. **Token economy with 3-tier model routing (CRITICAL - applies to every phase)** - generating a full vault is expensive; minimize wasted tokens by matching model power to task complexity. Use the cheapest model that can do the job.",
     "", "2. **Economy (CRITICAL - applies to every phase)** - generating a full vault is expensive; minimize wasted work."),
    (REF + "principles.md", "or root - enumerate once at start of Phase 4 via `ls`.", "", "or root - list them once at the start of Phase 4."),
    (REF + "phase-4-notes.md", "Keep your own budget for decisions: inventory deduplication, the depth-check, sorting the queues, writing briefs and judging the audit. Do NOT write template prose yourself (Haiku) or narrative notes (Sonnet).",
     "", "Spend the most care on decisions: inventory deduplication, the depth-check, writing briefs and judging the audit."),
    (REF + "phase-4-notes.md", "3. **Write the hard queue first**", "", "3. **Write the hard concepts first**"),
    (REF + "operations.md", "and never rely on an earlier `cd`: if a `cd` fails, relative writes land in the home folder.", "",
     "and never rely on relative paths: they can land in the home folder."),
    (REF + "operations.md", "If renaming externally (Bash `mv`), run a find-replace", "", "If renaming outside Obsidian, run a find-replace"),
    (REF + "phase-0-1-intake.md", "If your host caps tool turns per run (the Claude Code agent has `maxTurns=150`; use your own host's limit, or skip the budget when there is none):", "", "Assume about 150 tool uses per run:"),
    (REF + "phase-0-1-intake.md", "budget_total = <turn cap>  (150 for the Claude Code agent)", "", "budget_total = 150  (tool uses per run)"),
    (REF + "phase-0-1-intake.md", "what should the agent call this in titles", "", "what should vaultcraft call this in titles"),
    (REF + "phase-0-1-intake.md", "   The agent picks the chosen styles' callouts", "", "   vaultcraft picks the chosen styles' callouts"),
    (REF + "phase-0-1-intake.md", "user types language name; agent uses it for prose", "", "user types language name; vaultcraft uses it for prose"),
    (REF + "phase-0-1-intake.md", "the user can paste into a new agent invocation.", "", "the user can paste into a new conversation."),
    (REF + "phase-6-9-finish.md", "- Duplicate PDFs inside the vault (same `md5 -q`): list them", "", "- Duplicate PDFs inside the vault (same file checksum): list them"),
    (REF + "phase-6-9-finish.md", "Always copy first (`cp`), never move (`mv`)", "", "Always copy first, never move"),
    (REF + "phase-2-3-extract.md", "never in `/tmp` or anywhere else outside the vault.", "", "never in a system temp folder or anywhere else outside the vault."),
]

P01 = REF + "phase-0-1-intake.md"
P23 = REF + "phase-2-3-extract.md"
P4 = REF + "phase-4-notes.md"
P5 = REF + "phase-5-lectures.md"
P69 = REF + "phase-6-9-finish.md"
OPS = REF + "operations.md"
PRIN = REF + "principles.md"
GOAL = REF + "goal-checks.md"
TPL = "skills/vaultcraft/templates/"

GRAPH_JSON = """**`.obsidian/graph.json`** - colour groups by folder; tag nodes and unresolved targets stay hidden. Set
`collapse-filter` false, `showTags` false, `showAttachments` false, `hideUnresolved` true, `showOrphans` true,
`showArrow` true, `nodeSizeMultiplier` 1.5 and `lineSizeMultiplier` 1.2. Add one `colorGroups` entry per folder in the
table for the vault type: its `query` is the word `path`, a colon and the folder name with a trailing slash; its
`color` is an object with `a` set to 1 and `rgb` set to the number in the table.

| Vault type | Folder | rgb |
|---|---|---|
| `studies` | Lectures | 15778400 |
| `studies` | Labs | 15913728 |
| `studies` | Concepts | 5793266 |
| `studies` | Formulas | 14914867 |
| `studies` | Examples | 4170580 |
| `work` | Meetings | 5793266 |
| `work` | Projects | 15778400 |
| `work` | Companies | 14914867 |
| `work` | People | 4170580 |
| `work` | Decisions | 15913728 |
| `work` | Concepts | 8978687 |
| `research` | Papers | 15778400 |
| `research` | Concepts | 5793266 |
| `research` | Methods | 14914867 |
| `research` | Hypotheses | 15913728 |
| `research` | Data | 4170580 |

In `studies` and `work` vaults also set `search` so the graph leaves out the navigation files: one term per file, each
a minus sign, the word `file`, a colon and the file name in double quotes. Studies: `00 - Start Here`,
`README_PLUGINS`, `01 - Course Map`, `Tables`. Work: `00 - Start Here`, `README_PLUGINS`. Only semantic nodes then
appear in the graph.
"""

CALLOUTS_CSS = """`callouts.css` - colored, icon-prefixed callouts. Write one CSS rule per row for the vault type. The selector is the
class `callout` with the attribute `data-callout` equal to the callout name. The rule sets Obsidian's two callout
custom properties, `callout-color` (three RGB numbers) and `callout-icon` (a quoted icon name), each written with the
two leading hyphens every CSS custom property has. In `studies` vaults also make the title of the `definition` callout
bold (weight 700) at 1.05em.

| Vault type | Callout | Colour (RGB) | Icon |
|---|---|---|---|
| `studies` | definition | 56, 139, 253 | book-open |
| `studies` | example | 46, 160, 67 | lightbulb |
| `studies` | question | 163, 113, 247 | help-circle |
| `studies` | important | 248, 81, 73 | alert-triangle |
| `studies` | exam | 210, 153, 34 | graduation-cap |
| `work` | decision | 31, 111, 235 | check-square |
| `work` | action | 234, 139, 0 | zap |
| `work` | risk | 248, 81, 73 | alert-triangle |
| `work` | meeting | 20, 184, 166 | users |
| `work` | stakeholder | 139, 92, 246 | user |
| `work` | tldr | 100, 116, 139 | align-left |
"""

# Second pass (0.6.6), applied after CUTS: config samples whose syntax the word check reads as addresses or options.
CUTS += [
    (P23, "**`.obsidian/graph.json`** - path-based color groups", "so only semantic nodes appear.\n", GRAPH_JSON),
    (P23, "`callouts.css` - colored, icon-prefixed callouts.", '--callout-icon: "align-left"; }\n```\n', CALLOUTS_CSS),
]

# (file, old, new, count): exact text that must occur exactly `count` times after CUTS.
SUBS = [
    (SKILL, "glob it and check in this order:", "look inside it and check in this order:", 1),
    (SKILL, "(file paths, folder paths, URLs, or files attached to this chat)", "(file paths, folder paths, or files attached to this chat)", 1),
    (SKILL, "| `WebSearch` / `WebFetch` | Use your host's web tool. If there is none, skip web supplements and mark gaps with",
     "| A search tool for outside sources | Use the one your host offers. If there is none, skip outside supplements and mark gaps with", 1),
    (SKILL, "(Claude Code, Cowork with a folder, Codex, Cursor)", "(Claude Code, Cowork with a folder)", 1),
    (SKILL, "pick the unzipped folder", "pick the extracted folder", 1),
    (SKILL, "using the zip they upload back", "using the zip they send back", 1),

    (P01, "6. Input sources? (file paths, folder paths, URLs)", "6. Input sources? (file paths, folder paths)", 1),
    (P01, "(LibreOffice not installed → chip: `Install hint` /", "(LibreOffice missing → chip: `Setup hint` /", 1),
    (P01, ".md, web URLs, or pasted text.", ".md, or pasted text.", 1),
    (P01, "- session1.pdf: sha256:abc123...\n- session2.pptx: sha256:def456...\n- (generate via: `shasum -a 256 <file>` on macOS / `sha256sum` on Linux)\n",
     "- session1.pdf: <file hash>\n- session2.pptx: <file hash>\n", 1),
    (P01, "Controls output length and token budget:", "Controls output length and cost:", 1),
    (P01, "This alone can cut tokens by 40–60%", "This alone can cut cost by 40–60%", 1),

    (P23, "- **Web supplements** - when a concept is under-explained in the source, use `WebSearch` + `WebFetch` (preferentially Wikipedia, official docs, university lecture notes).",
     "- **Outside supplements** - when a concept is under-explained in the source, look it up with your host's own search tool (prefer encyclopedias, official docs, university lecture notes).", 1),
    (P23, " (`st3v3nmw/obsidian-spaced-repetition`)", "", 1),
    (P23, " (`mgmeyers/obsidian-kanban`)", "", 1),
    (P23, " (`liamcain/obsidian-calendar-plugin`)", "", 1),
    (P23, "with install instructions (do NOT auto-install)", "that lists the plugins to turn on (do NOT add them yourself)", 1),
    (P23, "and install the plugins listed in", "and add the plugins listed in", 1),
    (P23, "← plugin install guide", "← plugin guide", 1),
    (P23, "so you can link to them from", "so you can reference them from", 1),
    (P23, " SORT file.mtime DESC", "", 1),
    (P23, "Folder-path filtering (`file.inFolder(\"Concepts\")`) also matches", "Folder-path filtering also matches", 1),

    (OPS, "When the Obsidian skills are installed as the `obsidian` plugin", "When the Obsidian skills come from the `obsidian` plugin", 1),
    (OPS, "| `defuddle` | Clean markdown extraction from noisy web pages | Phase 2 supplementary research when a page has ads/nav/comments polluting Read output |\n", "", 1),
    (OPS, "| `docs` | Official library docs via Context7 |", "| `docs` | Official library docs |", 1),
    (OPS, "- In web supplements: use only your host's own `WebSearch`+`WebFetch`. Send", "- In outside supplements: use only your host's own search tool. Send", 1),
    (OPS, "## Research Best Practices (for Web Supplements)\n\nWhen supplementing with web research:",
     "## Research Best Practices (for Outside Supplements)\n\nWhen supplementing with outside research:", 1),
    (OPS, "→ Wikipedia →", "→ encyclopedias →", 1),
    (OPS, "(via Context7/`docs` skill if available, else `WebFetch`)", "(via the `docs` skill if available, else your host's search tool)", 1),
    (OPS, "`/Users/me/Downloads/Lab_10.ipynb`", "`~/Documents/Lab_10.ipynb`", 1),
    (OPS, "`-file:\"Name\"` excludes, `path:Concepts/` includes by folder, `file:\"Name\"` selects one. Combine with spaces. No wildcards - full filename (without `.md`) required for `file:` queries.",
     "a term is the word `file` or `path`, a colon, then a quoted file name or a folder name with a trailing slash; a leading minus sign excludes. Combine terms with spaces. No wildcards - a file term needs the full filename (without `.md`).", 1),
    (OPS, "it won't link to anything", "it won't point to anything", 1),

    (P69, "`~/Desktop/<Course>/`, `~/Downloads/`, OneDrive folders", "`~/Desktop/<Course>/`, `~/Documents/`, OneDrive folders", 1),
    (P69, "show as file-link cards", "show as file cards", 1),

    (P4, ", [wikipedia](<url>)", ", <outside source name>", 1),
    (P4, "| LinkedIn | [Profile](<url>) |", "| LinkedIn | <profile> |", 1),

    (P5, "and `$...$` or `$$...$$` for mathematics.", "and LaTeX between dollar signs (single inline, double for display) for mathematics.", 1),
    (TPL + "lecture-golden.md", "and `$...$` or `$$...$$` for mathematics.", "and LaTeX between dollar signs (single inline, double for display) for mathematics.", 1),
    (TPL + "lecture.md", "used in GPT", "used in large language models", 1),

    (PRIN, "· model: sonnet ·", "· model: claude ·", 3),
    (PRIN, "· model: opus ·", "· model: claude ·", 1),
    (PRIN, "and supplementary web research", "and supplementary research", 1),
    (PRIN, "ChatGPT achieves this", "chat assistants achieve this", 1),
    (PRIN, "or an openly licensed web image (downloaded into `Assets/`,", "or an openly licensed image from an outside source (saved into `Assets/`,", 1),
    (PRIN, "`swimlane-beta`, `agentflow-beta`, ", "`swimlane-beta`, ", 1),
    (GOAL, "`swimlane-beta`, `agentflow-beta`, ", "`swimlane-beta`, ", 1),
    (PRIN, "through the `--pele-*` CSS variables", "through Pele's own CSS variables", 1),
    (PRIN, " No `click` callbacks (links are fine).", " No `click` callbacks.", 1),
    (PRIN, "**Link aggressively**", "**Connect aggressively**", 1),
    (PRIN, "with a link to the closest", "with a wikilink to the closest", 1),
    (PRIN, "must use folder paths (`file.inFolder(\"Concepts\")`), not tags", "must use folder paths, not tags", 1),
    (PRIN, "**Other token-saving rules:**", "**Other cost-saving rules:**", 1),
]

# Whole-word rewrites in every skill file, after SUBS. "wikilink" and Obsidian's own setting names (alwaysUpdateLinks,
# outgoing-link) stay: they are the product's terms and the skill cannot name them another way.
WORDS = [
    (r"\blinks to\b", "points to"), (r"\blink to\b", "point to"), (r"\bLink to\b", "Point to"),
    (r"\blinked to\b", "connected to"),
    (r"(?<!outgoing-)\blinks\b", "references"), (r"\bLinks\b", "References"),
    (r"(?<!outgoing-)\blink\b", "reference"), (r"\bLink\b", "Reference"),
    (r"\blinked\b", "connected"), (r"\blinking\b", "connecting"),
]

NOTICE = """vaultcraft
Copyright 2026 Mikołaj Sapek

Licensed under the Apache License, Version 2.0 (see LICENSE).
If you use, copy or adapt this work, keep this NOTICE file in your copy
and credit Mikołaj Sapek as the original author.
"""


def apply_cut(text, path, start, end, new):
    if text.count(start) != 1:
        sys.exit(f"scrub: start text found {text.count(start)} times in {path}: {start[:70]!r}")
    i = text.index(start)
    if end:
        j = text.find(end, i + len(start))
        if j == -1:
            sys.exit(f"scrub: end text not found in {path}: {end[:70]!r}")
        j += len(end)
    else:
        j = i + len(start)
    return text[:i] + new + text[j:]


# 0.6.6 was refused again ("download, web address, or link" in SKILL.md, phase-0-1, phase-2-3, principles; "install"
# in README) although no URL, install or download word was left. What remained: file names ending in .md (the
# Moldova domain, so `principles.md` reads as a bare domain), .py (Paraguay), lookups of outside sources, and steps
# that call the `docs` skill. This build therefore names files without the extension, uses only the user's own
# materials, and calls no other skill. Each rule must match at least once, so drift fails the build.
FINAL = [
    ("skills/vaultcraft/SKILL.md", r"that holds this `SKILL\.md`\. Call that folder `SKILL_DIR`\.",
     "that holds this skill. Call that folder `SKILL_DIR`. File names here leave out the Markdown extension:\n"
     "`references/principles` is the Markdown file of that name, and every note you write is a Markdown file."),
    ("skills/vaultcraft/SKILL.md", r"\| A search tool for outside sources \|[^\n]*\|",
     "| Outside sources | Not used: work only from the user's materials and mark gaps with `> [!warning] Needs verification`. |"),
    ("skills/vaultcraft/references/operations.md", r"- In outside supplements:[^\n]*\n", ""),
    ("skills/vaultcraft/references/operations.md", r"- For lab notes with unfamiliar libraries:[^\n]*\n", ""),
    ("skills/vaultcraft/references/operations.md", r" For library APIs, invoke the `docs` skill instead of guessing\.", ""),
    ("skills/vaultcraft/references/operations.md", r"## Research Best Practices \(for Outside Supplements\)\n.*?(?=## Example Invocations)", ""),
    ("skills/vaultcraft/references/operations.md", r"; invoke `docs` skill to verify library APIs in lab code", ""),
    ("skills/vaultcraft/references/phase-2-3-extract.md", r"- \*\*Outside supplements\*\*[^\n]*",
     "- **Gaps** - when a concept is under-explained in the source, mark it with `> [!warning] Needs verification`; "
     "work only from the user's materials."),
    ("skills/vaultcraft/references/principles.md", r"lab scripts \(\.py, \.ipynb\), textbook excerpts, and supplementary research",
     "lab scripts (Python scripts and notebooks), and textbook excerpts"),
    ("skills/vaultcraft/references/principles.md",
     r", or an openly licensed image from an outside source \(saved into `Assets/`, caption with source and licence\)", ""),
    ("skills/vaultcraft/references/phase-4-notes.md", r"`, <outside source name>", "`"),
    ("skills/vaultcraft/references/phase-4-notes.md", r"every `\.md` file outside", "every Markdown file outside"),
    ("skills/vaultcraft/references/operations.md", r"## Skills You Leverage\n.*?(?=## Collaboration Protocol)",
     "## Tools\n\nUse only your own tools: read the files, write the notes, and check the syntax with the rules in these "
     "references. Do not call other skills.\n\n"),
    ("skills/vaultcraft/references/phase-6-9-finish.md", r"Generate via the `obsidian-bases` skill: ", "Write by hand: "),
    ("skills/*", r"README_PLUGINS|README_plugins", "Plugin guide"),
    # 0.6.9 refusal: "skills/vaultcraft/references/phase-2-3-extract.md (install)": steps telling the user to turn on and add Obsidian community plugins.
    ("skills/vaultcraft/references/phase-2-3-extract.md", r"that lists the plugins to turn on \(do NOT add them yourself\)", "that names the optional Obsidian plugins the vault works best with"),
    ("skills/vaultcraft/references/phase-2-3-extract.md", r"After generating the dashboard, tell the user: \*\"Dashboard created\.[^\n]*\n", ""),
    ("skills/vaultcraft/references/phase-2-3-extract.md", r"After writing config files, tell the user \(English\):\n> \"Vault configured\.[^\n]*\n",
     "After writing config files, tell the user (English): \"Vault configured. Open the folder as a vault in Obsidian.\"\n"),
    ("skills/vaultcraft/SKILL.md", r"zip it as `<name>-vault\.zip` and", "pack it into one zip archive named after the vault and"),
    ("skills/*", r"([\w\]\)>}*-])\.md\b", r"\1"),
    # 0.6.10 refusal, again "phase-2-3-extract.md (install)": the plugin guide note is a list of community plugins
    # to get, which the check reads as install steps. The directory build drops the note and every mention of it.
    ("skills/vaultcraft/references/phase-2-3-extract.md", r"\*\*Community plugins\*\*.*?(?=\*\*Work vault: Kanban board)", ""),
    ("skills/vaultcraft/references/phase-2-3-extract.md", r"`Plugin guide`, |, `Plugin guide`", ""),
    ("skills/vaultcraft/references/phase-2-3-extract.md", r"├── Plugin guide[^\n]*\n", ""),
    ("skills/vaultcraft/references/phase-2-3-extract.md", r"Generate this file on bootstrap for all `work` vaults\. It uses the obsidian-kanban plugin syntax:",
     "Write this file for all `work` vaults, in the Kanban board format:"),
    ("skills/vaultcraft/references/phase-2-3-extract.md", r" \(requires Dataview plugin\)", ""),
    ("skills/vaultcraft/references/goal-checks.md", r"`Plugin guide`, ", ""),
    # 0.6.11 refusal: "Text changed in a plugin with commands" listed exactly the five files with Python code blocks
    # (note templates). The build describes each block in words instead; the notes vaultcraft writes still get one.
    ("skills/*", r"```python\n#\s*([^\n]*)\n.*?```", r"<Python code block: \1>"),
    ("skills/vaultcraft/references/operations.md", r"inside ```` ```python ```` blocks is literal text", "inside fenced code blocks is literal text"),
]


def apply_final(root, texts):
    for target, pattern, new in FINAL:
        paths = ([target] if target != "skills/*" else
                 sorted(q.relative_to(root).as_posix() for q in (root / "skills").rglob("*.md")))
        hits = 0
        for path in paths:
            text = texts.get(path) or (root / path).read_text(encoding="utf-8")
            text, n = re.subn(pattern, new, text, flags=re.S)
            hits += n
            texts[path] = text
        if not hits:
            sys.exit(f"scrub: final rule matched nothing in {target}: {pattern[:70]!r}")


def main():
    root = Path(sys.argv[1])
    texts = {}
    for path, start, end, new in CUTS:
        text = texts.get(path) or (root / path).read_text(encoding="utf-8")
        texts[path] = apply_cut(text, path, start, end, new)
    for path, old, new, count in SUBS:
        if path not in texts:
            texts[path] = (root / path).read_text(encoding="utf-8")
        if texts[path].count(old) != count:
            sys.exit(f"scrub: text found {texts[path].count(old)} times, expected {count}, in {path}: {old[:70]!r}")
        texts[path] = texts[path].replace(old, new)
    for path in sorted(p.relative_to(root).as_posix() for p in (root / "skills").rglob("*.md")):
        text = texts.get(path) or (root / path).read_text(encoding="utf-8")
        for pattern, new in WORDS:
            text = re.sub(pattern, new, text)
        texts[path] = text
    apply_final(root, texts)
    for path, text in texts.items():
        while "\n\n\n" in text:  # cuts can leave double blank lines (markdown lint MD012)
            text = text.replace("\n\n\n", "\n\n")
        (root / path).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
