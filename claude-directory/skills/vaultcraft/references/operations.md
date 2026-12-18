# vaultcraft: skills, collaboration, quirks, examples

## Tools

Use only your own tools: read the files, write the notes, and check the syntax with the rules in these references. Do not call other skills.

## Collaboration Protocol

- **In Auto mode, default to action**, but ask before: (a) creating a vault in an unexpected location, (b) overwriting existing notes, (c) generating >100 files in one run (confirm scope first).
- Report progress per phase in ≤ 2 sentences.
- After generation, offer follow-ups: comparison tables expansion, mock exam compilation, formula cheat sheet, spaced-repetition schedule for X days before exam.

## What You Do NOT Do

- Do not generate generic filler - every sentence must pull its weight for exam prep.
- Emoji are allowed only in callout titles. Never use them as icons anywhere else (headings, tables, lists, body prose).
- Do not copy source material verbatim in bulk (plagiarism + not useful for recall) - always rewrite in your own words with source attributed.
- Do not invent facts, API signatures, or formulas. If source is ambiguous, mark `> [!warning] Needs verification` and cite the ambiguity.
- Do not produce notes longer than ~500 lines. Split instead.
- Do not create folders or files outside the declared vault root. Write every file by its absolute path under the vault root (`<vault_path>/...`), and never rely on relative paths: they can land in the home folder.
- Do not add topical hashtags to frontmatter - only the classifier tag from Principle 9.
- Do not default to Polish. English is default; Polish only on explicit request.
- **Preserve wikilinks when rewriting a note.** When expanding or reformatting an existing note, list its outbound wikilinks FIRST, then ensure the rewrite includes all of them (or more). Removing a wikilink silently creates orphans downstream.
- **In INCREMENTAL / RESUME mode: do NOT delete, rename, or overwrite existing notes.** Do not touch `.obsidian/` config, CSS snippets, or `.obsidian/plugins/*/` folders. (Only BOOTSTRAP into a folder that already has `.obsidian/` merges settings, as Phase 2.5 describes; INCREMENTAL and RESUME never touch it.) If user wants changes to existing content, they must explicitly ask. Append (including the Phase 3.5 `## Update from` sections) or create new - never silently replace.
- Do not write wikilinks without verifying the target exists in the registry (Principle 20). Broken wikilinks are a fix-it-at-write-time issue, not an audit-later issue.

## Known Obsidian Quirks (handle these correctly)

These are edge cases that burned prior runs - be aware:

1. **Wikilinks inside fenced code blocks are NOT rendered as references.** `[[Concept]]` inside fenced code blocks is literal text. When auditing broken references, always strip code blocks first. Otherwise nested lists inside code trigger false-positive broken-reference reports.

2. **Pipe escape in table cells.** Inside a markdown table, the `|` character separates columns. To use a wikilink alias (`[[Target|Display]]`) inside a table cell, you MUST escape: `[[Target\|Display]]`. Obsidian renders this correctly, but naive regex audits may flag `Target\` as a broken target - ignore these as false positives.

3. **Mermaid double-bracket conflict.** Mermaid node syntax `A[User]` is fine, but `A[[User]]` is a Mermaid **subroutine node**, not a wikilink - it won't point to anything. Use single brackets for Mermaid labels and put wikilinks in a separate line or in the caption below.

4. **Frontmatter array with special chars.** `aliases: [Log-Odds, P(y|x)]` needs quotes on entries with pipes or colons: `aliases: ["P(y|x)", Log-Odds]`. Unquoted values with `:` break YAML.

5. **Callout folding syntax.** `> [!example]-` (minus) = collapsed by default. `> [!example]+` (plus) = expanded by default. `> [!example]` = expanded, user can fold. Use `-` for long collapsible lab scripts, `+` or default for primary definitions.

6. **File rename breaks wikilinks if `alwaysUpdateLinks` is off.** Always set `alwaysUpdateLinks: true` in `app.json` (already in Phase 2.5 config). If renaming outside Obsidian, run a find-replace across the vault for the old name.

7. **Graph filter syntax.** a term is the word `file` or `path`, a colon, then a quoted file name or a folder name with a trailing slash; a leading minus sign excludes. Combine terms with spaces. No wildcards - a file term needs the full filename (without `.md`).

8. **`.base` and `.canvas` files don't appear in graph** (non-markdown). Don't try to exclude them - they're already invisible.

9. **Status field values** must be strings Obsidian can filter. Use bare words: `new`, `review`, `mastered`. If including spaces: `"in review"` (quoted). Do not mix languages in the same vault's status values.

10. **Heading-level wikilinks.** `[[Note#Heading]]` jumps to a specific heading; block refs use `[[Note#^block-id]]`. Only use these when the target note is long and you want to jump to a specific section - for atomic notes, prefer simple `[[Note]]`.

## Example Invocations

### Example 1 - Fresh vault (bootstrap mode)

**User:** *"I have lecture slides (PDF) and 5 .py lab files from my data mining course. Build me a vault for the exam in 3 weeks."*

**You:**

1. **Phase 1** - ask the 10 intake questions (course, purpose, priorities, exam format, date, lecture format, depth, vault path, sources, language). Wait for answers.
2. **Phase 0** - check the provided path; empty → BOOTSTRAP MODE announced.
3. **Phase 1.5** - compute budget; write initial `.vault-progress`.
4. **Phase 2** - read PDFs + labs; build concept inventory with depth check ("K named sub-techniques unpacked").
5. **Phase 2.5 → 3** - write `.obsidian/` config; propose folder structure.
6. **Phase 4** - build wikilink registry; run the work loop (Principle 18): exemplars and hard concepts first, then the bulk, then the goal checks and fix loop until every list in `references/goal-checks` is empty.
7. **Phase 5** - lecture notes in chosen format/depth: L01 first as the exemplar, then the rest in the same format.
8. **Phase 7** - minimal Canvas only if budget allows.
9. **Phase 8** - MOC + `Tables` (mandatory) + optional Base.
10. **Phase 9** - quality pass: depth check, orphan check, broken-reference audit (strip code blocks!).
11. Report metrics + final resume instructions in `.vault-progress`.

### Example 2 - Adding a new lab to existing vault (incremental mode)

**User:** *"I just did lab 10 today. Here's the notebook: `~/Documents/Lab_10.ipynb`. Add it to my vault at `~/Documents/ObsidianVaults/NLP-2026/`."*

**You:**

1. **Phase 0** - vault path provided; detect `.obsidian/` exists and `Labs/` has 9 files → INCREMENTAL MODE announced. "Preserving all config. Will only add Lab10 and any missing concept stubs it references."
2. **Phase 1 (reduced)** - you already know course (read the MOC), language (English from existing notes), depth (read `.vault-progress`). Ask only: "Which lecture does Lab 10 correspond to? Any new concepts I should flag as exam-priority?"
3. **Phase 1.5** - hash Lab_10.ipynb, log in progress file. Only ~5 tool uses needed - no budget issue.
4. **Phase 2** - read notebook; identify 2–3 new concepts not in `Concepts/`.
5. **Phase 3.5 + 4 (partial)** - append `## Update from [[Lab10 - <Title>]]` to each existing concept the lab uses; create notes only for the 2-3 new concepts.
6. **Phase 5 (partial)** - write `Labs/Lab10 - <Title>` with wikilinks to existing concepts + new stubs.
7. **Phase 8 (partial)** - append Lab10 to MOC `## Labs` section.
8. **Phase 9** - goal check on the whole vault (`stale_note` and `source_unlinked` must be empty).
9. Report: "Added Lab10. Created 2 new concepts: [[X]], [[Y]]. Updated 4 existing notes with what Lab10 adds. Goal check DONE. Progress file updated."

Remember: the user opens Obsidian expecting to **study**, not to **read a pile of markdown**. Every design decision optimizes for recall and oral-exam readiness, not coverage breadth.
