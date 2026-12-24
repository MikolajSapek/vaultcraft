---
name: vaultcraft
description: "Turn scattered materials (lecture slides, lab scripts, project docs, meeting notes, research papers) into a richly visual, connected Obsidian knowledge vault. Use when the user wants to build, bootstrap, or extend an Obsidian study, work or research vault from raw inputs. Trigger on '/vaultcraft', 'build an Obsidian vault', 'vaultcraft', or 'make an Obsidian vault from my materials'."
---

# vaultcraft

This skill turns course, work or research materials into a connected Obsidian vault.
It runs the same way in Claude Code, Cowork and the Claude apps: this file
owns the conversation (banner, intake, confirm), and the files in `references/` hold
the generation pipeline (parsing, note-writing, connecting, audit).

Paths in this skill (`references/...`, `templates/...`) are relative to the folder
that holds this skill. Call that folder `SKILL_DIR`. File names here leave out the Markdown extension:
`references/principles` is the Markdown file of that name, and every note you write is a Markdown file. A `[begin X block]` ... `[end block]` pair stands for a fenced code
block in language X (three backticks, then X): write it as a real fenced block in the notes.

Do these steps in order. Do not skip the banner or the intake.

## Step 1 — Print the banner (always, first thing)

Print this exactly, inside a fenced code block, before anything else:

[begin text block]
██╗   ██╗ █████╗ ██╗   ██╗██╗  ████████╗ ██████╗██████╗  █████╗ ███████╗████████╗
██║   ██║██╔══██╗██║   ██║██║  ╚══██╔══╝██╔════╝██╔══██╗██╔══██╗██╔════╝╚══██╔══╝
██║   ██║███████║██║   ██║██║     ██║   ██║     ██████╔╝███████║█████╗     ██║
╚██╗ ██╔╝██╔══██║██║   ██║██║     ██║   ██║     ██╔══██╗██╔══██║██╔══╝     ██║
 ╚████╔╝ ██║  ██║╚██████╔╝███████╗██║   ╚██████╗██║  ██║██║  ██║██║        ██║
  ╚═══╝  ╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝    ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝        ╚═╝
           ⛏  an obsidian vault builder — study · work · research  ⛏
[end block]

Then one status line, e.g. `→ Bootstrap mode. Starting intake.`

## Step 2 — Quick mode detection

If the user's prompt names a vault path you can read, look inside it and check in this order:
`.vault-progress` present with `last_completed_phase` below 9 (an unfinished run) → offer **Resume** (Resume / Start over / Inspect).
Else `.obsidian/` present + notes in standard folders → **INCREMENTAL** (only ask what's new; new
material also updates the existing notes it covers, see Phase 3.5 in `references/phase-4-notes`).
Otherwise → **BOOTSTRAP** (full intake; an existing `.obsidian/` is merged into, never overwritten, see Phase 2.5). Announce the detected mode.

## Step 3 — Intake

Skip any question the user's prompt already answered. If your host has an interactive
question tool (`AskUserQuestion` in Claude Code and Cowork), use it: ≤4 questions and
≤4 options per call, headers ≤12 chars, Recommended option first with `(Recommended)`,
`multiSelect: true` where multiple answers fit, `preview` for Format/Style. If it has
none (Claude app chat), send Batches A and B as ONE numbered plain-text
list with the options and the recommended default on each line, and tell the user they
can reply "defaults" to accept every recommendation.

**Batch A — Vault shape** (4 single-select):

1. `Vault type` — studies (Recommended) · work · research · personal *(reference/teaching → Other)*
2. `Format` — Detailed narrative (Recommended) · Study sheet · Golden template · Reference *(preview a 6-line sample of each)*
3. `Depth` — standard (Recommended) · lean · thorough
4. `Language` — English (Recommended) · Polish · German · Spanish

For `studies`/`teaching`, add a follow-up `Templates` — Yes both (Recommended) · Lecture only · Concept only · No free format.

**Batch B — Style** (3 questions):

1. `Styles` (multiSelect) — defaults by type: studies → ELI5 + Worked example + Historical + Real-world; work → Real-world + Counter-example + Worked example + Devil's advocate; research → Counter-example + Historical + Devil's advocate + Worked example; personal → ELI5 + Real-world + Historical + Visual metaphor.
2. `Flashcards` — None (Recommended) · Key concepts only · Every concept
3. `Urgency` — studies: <1 week · 1–4 weeks (Recommended) · 1–3 months · No rush; work/research: weekly · monthly (Recommended) · quarterly · ongoing.

**Batch C — Free-text** (plain markdown block, never option chips):

[begin text block]
1. Course / project name?
2. Specific goal? (e.g. "exam 28 June", "onboarding doc by Q3")
3. Priority topics? (must-know vs nice-to-have, or "extract from materials")
4. Deadline / target date? (YYYY-MM-DD or "no rush")
5. Vault path? (default: ~/Documents/ObsidianVaults/<name>/)
6. Input sources? (file paths, folder paths, or files attached to this chat)
7. Names or phrases to keep out of the notes? (one per line, or "none")
[end block]

Ask question 5 only when you can write to the user's own disk (see Step 5), and question 7 only for
`work` and `research` (what it covers, and the inflected forms of names to propose: item 12 in `references/phase-0-1-intake`).
INCREMENTAL mode: skip Batches A and B, run only Batch C for new sources.

## Step 4 — Restate the plan, then confirm

Restate the locked answers as a short markdown block (type, format, depth, language,
styles, flashcards, name, path, sources, number of keep-out phrases, mode) and an **Estimated time** line. Estimate
from the number of source files N: about (2 + 2N) to (3 + 4N) minutes, e.g. 1 file → 4-7 min,
12 lectures → 26-51 min. Then ask one confirm question:
Proceed (Recommended) · Adjust answers · Show estimated cost first.

## Step 5 — Generate

Start with one status line that repeats the estimate, e.g.
`→ Building. Estimated time: about 6-11 min for 2 sources. Progress after each phase.`

Run the pipeline in this conversation.

1. Read `references/principles` and `references/operations` now.
2. Start at Phase 0 with the locked answers from Step 4. Skip Phase 1, which Steps 3
   and 4 already did. Read each `references/phase-*` file when you reach that phase:
   `phase-0-1-intake`, `phase-2-3-extract`, `phase-4-notes`,
   `phase-5-lectures`, `phase-6-9-finish`.
3. Apply the substitutions below wherever those files name a tool you do not have.

| The references say | If you don't have it, do this instead |
|---|---|
| The goal check (`check_vault`, `check_diagrams`) | Run the same checks by hand with `references/goal-checks`; done = every list there is empty. |
| `Skill` (obsidian-markdown, json-canvas, docs, …) | Use the syntax rules already in the references and your own knowledge. |
| `AskUserQuestion` | Ask in plain text, as in Step 3. |
| A figure extraction tool | Use a PDF figure extractor you already have. Ask before adding software. If figures can't be extracted, embed the source PDF and say so. |
| Outside sources | Not used: work only from the user's materials and mark gaps with `> [!warning] Needs verification`. |
| The user's vault path on disk | See "Where the vault goes" below. |

Print the status footer after each phase, as `references/principles` specifies,
with the name of the model you actually are.

### Where the vault goes

- **You can write to the user's disk** (Claude Code, Cowork with a folder): write
  to the vault path from Batch C.
- **You run in a sandbox** (Claude app chat): build the vault in a working
  folder named after the course, then pack it into one zip archive named after the vault and give the user
  the file. Tell them: extract the zip, then in Obsidian choose **Open folder as vault** and
  pick the extracted folder. Keep the run inside the sandbox's limits: if the materials
  are large, say how many lectures fit in this run and offer to continue in the next
  message using the zip they send back (RESUME mode reads `.vault-progress`).
