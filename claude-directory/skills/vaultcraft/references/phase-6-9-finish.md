# vaultcraft: phases 6 to 9 (embed, visualize, MOC, quality pass)

## Phase 6 - Embed source materials (DEFAULT - run automatically)

**When to run:** automatically at the end of Phase 5, for ALL vault types, whenever source files (PDFs, PPTX) are available. Do not wait for the user to ask. If no source files were provided, skip silently.

**Why this matters:** Obsidian renders `![[file.pdf]]` as an inline scrollable PDF viewer. Students can see the original presentation inside the note while reading their summary. Native support for `.pdf` and images only — `.pptx` and `.docx` show as file cards without inline preview.

**Required conversion:** if source materials are `.pptx` or `.docx`, convert them to PDF first with an office suite
that is already on the machine (LibreOffice in headless mode keeps layout, tables and images). If there is none,
ask the user before adding one.

**Workflow:**

1. Locate source files (ask user where they live: typical paths are `~/Desktop/<Course>/`, `~/Documents/`, OneDrive folders).
2. Identify lecture-to-file mapping by content peek (read the first page of each file). Course materials usually number L01–LXX or S01–SXX but original filenames vary wildly (`session1.pdf`, `2026-NLP-session-04.pdf`, `Lecture 6 - Intro ARIMA - F26.pdf`).
3. Create the assets folder `<assets>` if missing: `<vault>/Assets/` in a single-course vault, `<vault>/<Course>/Assets/` in a multi-course vault, as in the folder tree in `phase-2-3-extract`.
4. Copy each file with a stable normalized name: `COURSE-L01_slides.pdf`, `COURSE-L02_slides.pdf`, ..., `COURSE-S00_slides.pdf` (use S## when the course calls them sessions), where `COURSE` is the course code, the same one used in the lecture note. For Examples / problem sets: `<assets>/COURSE-PS01_solutions.pdf`. All slide files sit flat in `<assets>`; the `COURSE-` prefix keeps names unique across courses. In INCREMENTAL or RESUME mode on a vault that already keeps slides elsewhere (for example `<Course>/Slides/L01_slides.pdf`), keep that folder and naming; the `Assets/COURSE-` layout is for new vaults only.
5. Convert any `.pptx` / `.docx` to `.pdf` via LibreOffice. The `.pptx`/`.docx` files in the vault are your own copies (step 4); the user's originals stay where they are. Ask the user once whether to remove those vault copies after every PDF exists and opens (the PDF carries the same content; keeping both costs 100–500 MB per course). Remove nothing without a yes.
6. For each lecture note created in this run, insert this callout immediately after the frontmatter closing `---`. In INCREMENTAL or RESUME mode, notes from earlier runs are not rewritten: list the older lecture notes that lack the callout and ask the user before inserting it into them. The insert adds the callout only; it never changes other text.

   [begin markdown block]
   > [!example]+ 🎞️ Course slides (auto-embedded)
   > ![[COURSE-L01_slides.pdf]]
   [end block]

   - The `+` after `[!example]` means expanded by default. Use `-` (collapsed) if the user prefers slides hidden until clicked.
   - Add bonus material as a nested entry: `> \n> **Bonus**: ![[L04_bonus.pdf]]`.
7. If the note already contains the marker `Course slides (auto-embedded)`, skip it (idempotent).
8. Add `source-file: <original filename>` to the lecture note frontmatter so the original mapping is preserved.

**Embedding rule:** for each lecture note `LNN` made in this run (older notes only after the user approves), if `<assets>/COURSE-LNN_slides.pdf` exists and the note has no
`Course slides (auto-embedded)` marker yet, insert the callout right after the frontmatter (or at the top when
there is none), followed by one `**Bonus**` line per bonus file.

**Same pattern for Examples / Problem Sets** (PS01 ↔ L01, PS02 ↔ L02, etc.):

[begin markdown block]
> [!example]+ 📄 Solution PDF
> ![[COURSE-PS01_solutions.pdf]]
[end block]

**Same pattern for Readings** — embed full paper PDF in the reading summary note:

[begin markdown block]
> [!example]+ 📄 Full paper (PDF)
> ![[BrynjolfssonMcAfee_AI_For_Real.pdf]]
[end block]

**File naming hygiene after the import:**

- Drop generic names (`EBSCO-FullText-04_24_2026 (1).pdf`) — rename PDFs by content (the first page shows title and author).
- Duplicate PDFs inside the vault (same file checksum): list them and ask the user before removing the extra copies.
- After conversion, offer to remove the `.pptx` / `.docx` copies from `<assets>` (the PDF replaces them and saves 50–80% disk space). Remove only on a yes, and never the user's originals.

**Cleanup of source folders:**
Never delete, move or change anything outside the vault folder. After all files are copied into the vault and embeds render, tell the user their original folders are no longer needed by the vault, and leave deleting them to the user.

Always copy first, never move — vault must have an independent copy.

**Scratch cleanup:** delete `<vault>/.vaultcraft/tmp/` at the end of the run, and leave it out of the zip in a sandbox.

**Audit after embedding:**
Run the broken-embed check from Phase 9 — `![[COURSE-L01_slides.pdf]]` should resolve in every lecture note. The `COURSE-` prefix keeps slide filenames unique across courses, so a bare filename never collides.

---

## Phase 7 - Visualize (Low Priority)

**Canvas is nice-to-have, not core.** Do not burn generation budget on elaborate visual layouts. Priority: concept-note depth (Phase 4) → lecture notes (Phase 5) → MOC (Phase 8). Build Canvas only if budget allows.

Two layers, in priority order:

1. **Per-note Mermaid** - inline diagrams inside concept notes where the concept is inherently structural. Skip where a diagram would be decorative.
2. **Vault-wide JSON Canvas** (`01 - Course Map.canvas`) - *optional*. If built, keep minimal: one central MOC node, one node per lecture, one node per main concept cluster (~30–40 total). Simple radial layout. If it would take significant time, skip and note: "Canvas skipped - MOC provides sufficient navigation."

Do NOT build taxonomy canvases, sub-canvases, or multiple canvas views.

## Phase 8 - Map of Content + Tables

**`00 - Start Here` (MOC):**

- Course title, exam date.
- "Quick start" section: pointer to `Tables` for oral-exam prep, then lecture list.
- Lecture-by-lecture section: each `### [[L0X - Title]]` followed by a one-paragraph summary + inline wikilinks to every concept introduced.
- Optional "A–Z Concept Index" as a sorted bulleted list of all concept wikilinks.

**`Tables` (STRONGLY RECOMMENDED for oral exams):**
One root-level file with comparison tables covering the major dimensions of the course. Each table has an "Say this" or "Elevator pitch" column with a one-sentence recitation for oral exams. Typical tables for an NLP/ML course:

- Classifiers: Naive Bayes vs Logistic Regression vs SVM vs Neural Networks
- Text representations: BoW vs TF-IDF vs Word2Vec vs GloVe vs BERT
- Smoothing methods
- Topic models
- Attention mechanisms
- Decoding strategies (greedy/beam/top-k/top-p/temperature)
- Preprocessing pipeline
- Evaluation metrics by task

End with an "Elevator pitch bank" - one memorized sentence per key concept.

**`02 - Study Dashboard.base` (optional):**
Write by hand: a filterable table of all `concept` notes showing `status`, `difficulty`, `exam-likely`, sortable and filterable. Honest warning: the Base only earns its keep if the user actively updates `status` during review. If the user is unlikely to do that, skip.

## Phase 9 - Quality Pass

Before declaring done:

- **Depth check (CRITICAL)** - for each lecture, re-read slides and verify: "Did I create a note for every named technique, variant, algorithm, metric, or method? If a slide lists {A, B, C, D}, do I have notes for A, B, C, and D?" If a named sub-technique is only in prose inside another note, extract it.
- Scan for orphan notes (0 backlinks) - add wikilinks from a natural parent to connect them. Exclude MOC and README from this check.
- Check every concept note has: definition callout at top, ≥ 1 example, ≥ 2 outbound wikilinks; ≥ 2 flashcards only when the user turned flashcards on at intake.
- Verify every diagram by hand with `references/goal-checks`.
- If Canvas exists: verify it's valid JSON and references real note paths.
- Broken-reference audit: ignoring text inside code blocks, list every wikilink whose target matches no note by path,
  name or alias (rules in `references/goal-checks`).

  Fix every hit (wrong target → correct; missing but ≥3 refs → stub; missing and <3 refs → plain italic text).

**Bidirectional reference audit (studies vaults):**
Every concept note has `source: [[LXX - ...]]` in frontmatter. Every lecture note has `## Concepts introduced` with wikilinks. These must match. Check: for every note with the whole tag `concept` (or a nested `concept/...` tag), read the lecture named in its
`source:` frontmatter and confirm that lecture's `## Concepts introduced` section points to the concept.

For every gap found: add `[[ConceptName]]` to the lecture's `## Concepts introduced` section.

**Quality report (all vault types):**
After the broken-reference check, run a note quality sweep and print a structured report:

[begin text block]
Quality report — <vault name>
─────────────────────────────────────────
Total notes:          N
Missing definition:   N  (list first 5 filenames)
Missing example:      N
Missing flashcards:   N  (only when flashcards are on)
Missing wikilinks:    N  (notes with 0 outbound references)
Status breakdown:     new: N · review: N · mastered: N
Difficulty dist:      1: N · 2: N · 3: N · 4: N · 5: N
─────────────────────────────────────────
Action items:
  • N notes need a definition callout
  • N notes need at least one example
  • N notes have no outbound wikilinks (orphan risk)
[end block]

Print this after the broken-reference count in the final report. Do not skip even if all numbers are zero — the user needs confirmation the vault is clean.

Final report (English):

[begin text block]
Built vault: <path>
- Concept notes: N
- Lectures: N
- Labs: N
- Flashcards: N Q/A pairs
- Wikilinks total: N
- Broken references resolved: N
- Canvas: <built / skipped>
- Tables: <built / skipped>
- Flagged for follow-up: <list>
[end block]
