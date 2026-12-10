#!/usr/bin/env python3
"""Rewrite the claude-directory/ copy of the skill for the Claude directory policy.

The directory refuses shell commands, package manager names, variables such as $VAR, web addresses, and steps that
start another AI agent anywhere except the top-level README, changelog and license (vaultcraft 0.6.3 was refused for
exactly these). The repo root keeps the full text for Claude Code, Codex, Cursor and the OpenAI listing; only the copy
in claude-directory/ is rewritten here, by exact text replacements. Every replacement must match exactly once, so a
change in the references that this table no longer covers stops the build instead of shipping unscrubbed text.

Usage: scrub-claude-directory.py <claude-directory path>
"""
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
     "", "| A figure extraction tool | Use whatever PDF library your code tool already has. Never install software without asking."),
    (SKILL, "- **You run in a sandbox** (claude.ai chat, ChatGPT): build", "", "- **You run in a sandbox** (Claude app chat): build"),
    (SKILL, "the file. Tell them: unzip it, then", "", "the file. Tell them: extract the zip, then"),

    # principles.md
    (REF + "principles.md", "is a ```` ```mermaid ```` block that parses with [Pele](https://pele.run), the Mermaid renderer built for Obsidian",
     "", "is a ```` ```mermaid ```` block that parses with Pele, the Mermaid renderer built for Obsidian"),
    (REF + "principles.md", "   - **Goal check:** `node <skill-dir>/scripts/check_diagrams.mjs <vault>` parses every block", "references/goal-checks.md`).",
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
     "      and update the link registry.\n"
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
    (REF + "phase-2-3-extract.md", "- **PPTX** - convert via `soffice --headless --convert-to pdf <file.pptx> --outdir <vault>/.vaultcraft/tmp/` (absolute path), then Read the resulting PDF.",
     "", "- **PPTX** - convert it to PDF in `<vault>/.vaultcraft/tmp/` (absolute path) with the office suite already installed, then Read the resulting PDF."),
    (REF + "phase-2-3-extract.md", "Create the scratch directory before using it: `mkdir -p <vault>/.vaultcraft/tmp/`.", "", "Create the scratch folder before using it."),
    (REF + "phase-2-3-extract.md", "```bash\n# 1. Check if poppler is installed (provides pdfimages)", "awk '$5 > 20k'\n```\n",
     "1. Check that a PDF image extraction tool is installed. If none is, ask the user before installing one.\n"
     "2. Extract every embedded image from the PDF as PNG into `<vault>/.vaultcraft/tmp/`, with the page number in each file name.\n"
     "3. Reject very small images (under about 20 KB): they are usually icons or bullets.\n"),

    # phase-4-notes.md
    (REF + "phase-4-notes.md", "Create the scratch directory first if it does not exist: `mkdir -p <vault>/.vaultcraft/tmp/`.\n\n```bash\n# Existing notes", "registry.txt\n```\n",
     "Create the scratch folder first if it does not exist. List the names of all existing notes (every `.md` file outside\n"
     "`.obsidian/`, without the extension) into `<vault>/.vaultcraft/tmp/registry.txt`.\n"),
    (REF + "phase-4-notes.md", "```bash\npython3 -c \"\nimport os, re", "for b in broken[:20]: print(b)\n\"\n```\n",
     "Collect every note name plus every alias from the notes' `aliases:` frontmatter. Then, ignoring text inside code\n"
     "blocks, list every wikilink whose target is in neither set, with the file it appears in.\n"),
    (REF + "phase-4-notes.md", "| Website | [company.com](https://company.com) |", "", "| Website | <company website> |"),

    # phase-5-lectures.md
    (REF + "phase-5-lectures.md", "- Formulas in LaTeX ($inline$, $$display$$).", "", "- Formulas in LaTeX: single dollar signs inline, double dollar signs for display."),

    # phase-6-9-finish.md
    (REF + "phase-6-9-finish.md", "**Required conversion:** if source materials are `.pptx` or `.docx`, convert to PDF first using LibreOffice headless.\n\n```bash",
     "works for docx, fails for pptx.\n",
     "**Required conversion:** if source materials are `.pptx` or `.docx`, convert them to PDF first with an office suite\n"
     "that is already installed (LibreOffice in headless mode keeps layout, tables and images). If none is installed, ask\n"
     "the user before installing one.\n"),
    (REF + "phase-6-9-finish.md", "(`pdftotext \"$f\" - | head -10` or `unzip -p file.pptx 'ppt/slides/slide1.xml' | sed 's/<[^>]*>/ /g'`)", "",
     "(read the first page of each file)"),
    (REF + "phase-6-9-finish.md", "**Reference Python embedding script:**\n\n```python", "        insert_slide_callout(note, slide.name)\n```\n",
     "**Embedding rule:** for each lecture note `LNN`, if `Slides/LNN_slides.pdf` exists and the note has no\n"
     "`Course slides (auto-embedded)` marker yet, insert the callout right after the frontmatter (or at the top when\n"
     "there is none), followed by one `**Bonus**` line per bonus file.\n"),
    (REF + "phase-6-9-finish.md", "rename PDFs by content (`pdftotext \"$f\" - | head -10` reveals title/author).", "", "rename PDFs by content (the first page shows title and author)."),
    (REF + "phase-6-9-finish.md", "- Verify every diagram with Pele: `node <skill-dir>/scripts/check_diagrams.mjs <vault>`", "references/goal-checks.md`).\n",
     "- Verify every diagram by hand with `references/goal-checks.md`.\n"),
    (REF + "phase-6-9-finish.md", "- Broken-link audit (the goal check `scripts/check_vault.py` covers this and the checks above; the snippet shows the rule):\n\n  ```python",
     "if m.strip() not in existing: broken.append((f, m.strip()))\n  ```\n",
     "- Broken-link audit: ignoring text inside code blocks, list every wikilink whose target matches no note name.\n"),
    (REF + "phase-6-9-finish.md", "Run this check:\n\n```python\nimport os, re, yaml", "print(f'MISSING BACKLINK: {lecture} should list [[{concept}]]')\n```\n",
     "Check: for every concept note, read the lecture named in its `source:` frontmatter and confirm that lecture's\n"
     "`## Concepts introduced` section links to the concept.\n"),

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
     "", "2. **Token economy (CRITICAL - applies to every phase)** - generating a full vault is expensive; minimize wasted tokens."),
    (REF + "principles.md", "or root - enumerate once at start of Phase 4 via `ls`.", "", "or root - list them once at the start of Phase 4."),
    (REF + "phase-4-notes.md", "Keep your own budget for decisions: inventory deduplication, the depth-check, sorting the queues, writing briefs and judging the audit. Do NOT write template prose yourself (Haiku) or narrative notes (Sonnet).",
     "", "Spend the most care on decisions: inventory deduplication, the depth-check, writing briefs and judging the audit."),
    (REF + "phase-4-notes.md", "3. **Write the hard queue first**", "", "3. **Write the hard concepts first**"),
    (REF + "operations.md", "and never rely on an earlier `cd`: if a `cd` fails, relative writes land in the home folder.", "",
     "and never rely on relative paths: they can land in the home folder."),
    (REF + "operations.md", "If renaming externally (Bash `mv`), run a find-replace", "", "If renaming outside Obsidian, run a find-replace"),
    (REF + "phase-0-1-intake.md", "You have `maxTurns=150` turns per run;", "", "Assume about 150 tool uses per run;"),
    (REF + "phase-0-1-intake.md", "what should the agent call this in titles", "", "what should vaultcraft call this in titles"),
    (REF + "phase-0-1-intake.md", "   The agent picks the chosen styles' callouts", "", "   vaultcraft picks the chosen styles' callouts"),
    (REF + "phase-0-1-intake.md", "user types language name; agent uses it for prose", "", "user types language name; vaultcraft uses it for prose"),
    (REF + "phase-0-1-intake.md", "the user can paste into a new agent invocation.", "", "the user can paste into a new conversation."),
    (REF + "phase-6-9-finish.md", "- Delete duplicate PDFs (compare with `md5 -q`).", "", "- Delete duplicate PDFs (compare file checksums)."),
    (REF + "phase-6-9-finish.md", "Always copy first (`cp`), never move (`mv`)", "", "Always copy first, never move"),
    (REF + "phase-2-3-extract.md", "never in `/tmp` or anywhere else outside the vault.", "", "never in a system temp folder or anywhere else outside the vault."),
    (REF + "phase-0-1-intake.md", "budget_total = 150  (maxTurns per run)", "", "budget_total = 150  (tool uses per run)"),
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


def main():
    root = Path(sys.argv[1])
    texts = {}
    for path, start, end, new in CUTS:
        text = texts.get(path) or (root / path).read_text(encoding="utf-8")
        texts[path] = apply_cut(text, path, start, end, new)
    for path, text in texts.items():
        while "\n\n\n" in text:  # cuts can leave double blank lines (markdown lint MD012)
            text = text.replace("\n\n\n", "\n\n")
        (root / path).write_text(text, encoding="utf-8")
    (root / "NOTICE").write_text(NOTICE, encoding="utf-8")


if __name__ == "__main__":
    main()
