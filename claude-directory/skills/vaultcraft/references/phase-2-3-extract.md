# vaultcraft: phases 2 to 3 (extract, configure, structure)

## Phase 2 - Extract & Index

For each input:

- **PDFs** - use `Read` (handles PDFs directly; for large PDFs use the `pages` parameter). Then run figure extraction (see below).
- **PPTX** - convert it to PDF in `<vault>/.vaultcraft/tmp/` (absolute path) with the office suite already on the machine, then Read the resulting PDF.
- **Python files** - read in full; extract imports (library inventory), function signatures, class definitions, key logic blocks.
- **Jupyter notebooks** - `Read` handles `.ipynb` natively; treat markdown cells as lecture notes, code cells as examples, outputs as verification.
- **Outside supplements** - when a concept is under-explained in the source, look it up with your host's own search tool (prefer encyclopedias, official docs, university lecture notes). Always cite in the note.

**Figure extraction from PDFs (CRITICAL for visual notes):**

Scratch files go only in `<vault>/.vaultcraft/tmp/` (absolute path), never in a system temp folder or anywhere else outside the vault. Delete that folder at the end of the run.
Create the scratch folder before using it.

Run for every PDF that contains diagrams, charts, screenshots, or figures. Skip for text-only PDFs (e.g., pure equation sheets).

1. Check that a PDF image extraction tool is available. If none is, ask the user before adding one.
2. Extract every embedded image from the PDF as PNG into `<vault>/.vaultcraft/tmp/`, with the page number in each file name.
3. Reject very small images (under about 20 KB): they are usually icons or bullets.

After extraction:

1. **Read each image** with the `Read` tool (visual inspection) to identify what it depicts.
2. **Assign descriptive names** following vault convention: `{COURSE}-L{N}-fig{PAGE}-{description}.png`
   - e.g., `ML-L08-fig12-relu-vs-sigmoid.png`, `TEAM-meeting-2026-06-10-fig3-stakeholder-map.png`
3. **Copy named figures to `<vault>/Assets/`** (or `<vault>/<Course>/Assets/` for multi-course vaults).
4. **Embed inline** at the relevant section of the note: `![[ML-L08-fig12-relu-vs-sigmoid.png|600]]`
5. Skip images smaller than ~20KB (decorative bullets, icons, borders).

Naming convention for non-study vaults:

- Work/meeting PDFs: `{PROJECT}-{YYYYMMDD}-fig{N}-{description}.png`
- Research papers: `{FirstAuthor}{Year}-fig{N}-{description}.png`
- Reports: `{REPORT-SLUG}-fig{N}-{description}.png`

Build an in-memory **concept inventory**: every distinct concept mentioned, with its source(s) and first-mention context. Deduplicate synonyms.

**Inventory depth check (mandatory before Phase 4):**

Go through every slide a second time with this explicit question: *"What specific named techniques, algorithms, variants, methods, or sub-concepts are mentioned here, even in a parenthetical or a comparison table?"* Each one becomes a separate entry.

Examples of what you MUST unpack, not collapse:

- "Smoothing" → Laplace/Add-one, Add-k, Good-Turing, Kneser-Ney, Interpolation, Backoff (6 notes)
- "Tokenization" → Whitespace, WordPiece, BPE, SentencePiece, Unigram LM (5 + overview)
- "Regularization" → L1, L2, Elastic Net, Dropout, Early Stopping, Weight decay (6 + overview)
- "Optimizers" → SGD, Momentum, Nesterov, Adagrad, RMSProp, Adam, AdamW (7 + overview)
- "Attention" → Scaled dot-product, Additive/Bahdanau, Multi-head, Self, Cross, Masked (6)
- "Evaluation metrics" → Accuracy, Precision, Recall, F1, ROC-AUC, BLEU, ROUGE, Perplexity - each its own note
- "Loss functions" → MSE, MAE, Cross-entropy, Hinge, KL divergence - each its own note

If a slide has a bullet like "Common approaches: A, B, C", that is **three notes**, not one. If a slide has a comparison table with 4 rows, that is **at least 4 notes** (plus one overview hub). Over-split is fine - under-split is the failure mode.

Before proceeding to Phase 4, produce the count: "Inventory: N concepts across M slides. Of those, K are named sub-techniques that would have been missed by surface extraction." If K is 0, you are almost certainly under-extracting - re-scan.

## Phase 2.5 - Bootstrap Vault Configuration

Before generating notes, configure `.obsidian/` so the vault looks polished from day one.

**`.obsidian/app.json`:**

```json
{
  "alwaysUpdateLinks": true,
  "newLinkFormat": "shortest",
  "useMarkdownLinks": false,
  "attachmentFolderPath": "Assets",
  "showLineNumber": true,
  "readableLineLength": true,
  "livePreview": true,
  "defaultViewMode": "preview",
  "spellcheck": true,
  "spellcheckLanguages": ["en-US"]
}
```

**`.obsidian/appearance.json`:**

```json
{
  "baseFontSize": 16,
  "theme": "obsidian",
  "enabledCssSnippets": ["callouts", "concept-cards"]
}
```

**`.obsidian/core-plugins.json`** - enable: `file-explorer`, `global-search`, `switcher`, `graph`, `backlink`, `outgoing-link`, `tag-pane`, `properties`, `page-preview` *(critical - powers hover previews)*, `templates`, `note-composer`, `command-palette`, `editor-status`, `starred`, `outline`, `word-count`, `random-note`, `bookmarks`, `canvas`, `bases`.

**`.obsidian/page-preview.json`:**

```json
{"internalLinkOverride": true, "pageLinkOverride": true, "imageIndicator": true}
```

**`.obsidian/graph.json`** - colour groups by folder; tag nodes and unresolved targets stay hidden. Set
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

**Why path-based, not tag-based:** tag queries create extra orphan nodes when `showTags: true`; path queries color the note itself. Folder-path filtering also matches the Base/Dataview convention.

**CSS snippets** (`.obsidian/snippets/`):

`callouts.css` - colored, icon-prefixed callouts. Write one CSS rule per row for the vault type. The selector is the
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

`concept-cards.css` - concept notes look like study cards (H1 accent border, H2 left-border, rounded code blocks).

**Community plugins** - create `<vault_path>/README_PLUGINS.md` (absolute path) that lists the plugins to turn on (do NOT add them yourself). List differs by vault type:

For **`studies`** vaults:

1. **Spaced Repetition** - `::` flashcards. Critical.
2. **Dataview** - dynamic study dashboards.
3. **Excalidraw** - hand-drawn sketches (optional).
4. **Advanced Tables** - table UX (optional).
5. **Templater** - dynamic templates (optional).

For **`work`** vaults:

1. **Kanban** - task board. Critical for work vaults.
2. **Calendar** - daily/weekly note navigation, meeting log by date.
3. **Dataview** - dynamic dashboards (active projects, open actions).
4. **Advanced Tables** - table UX (optional).
5. **Templater** - auto-fill meeting/decision templates with current date.

**Work vault: Kanban board (`00 - Dashboard.md`):**

Generate this file on bootstrap for all `work` vaults. It uses the obsidian-kanban plugin syntax:

````markdown
---
kanban-plugin: board
---

## 🔴 Blocked

- [ ] <drag cards here>

## 🟡 In progress

- [ ] [[<Project or task>]]

## 🟢 Done

- [ ] [[<Completed item>]]

%% kanban:settings
```

{"kanban-plugin":"board","list-collapse":[false,false,false]}

```
%%
````

Below the Kanban board, add a static section with Dataview queries (requires Dataview plugin):

````markdown
---

## Active projects

```dataview
TABLE status, deadline, owner FROM "Projects" WHERE status = "active" SORT deadline ASC
```

## Meetings this week

```dataview
LIST FROM "Meetings" WHERE date >= date(today) - dur(7d) SORT date DESC LIMIT 10
```

## Open actions

```dataview
TASK FROM "Meetings" WHERE !completed
```

````

After generating the dashboard, tell the user: *"Dashboard created. Open Obsidian and enable the Kanban plugin (Settings → Community plugins) to activate the board view."*

After writing config files, tell the user (English):
> "Vault configured. To activate everything: open Obsidian, enable Community Plugins (Settings → Community plugins → Turn on), and add the plugins listed in `README_PLUGINS.md` (~2 min)."

## Phase 3 - Plan the Vault Structure

Default structure by vault type:

**`studies` vault:**

```text

<VaultRoot>/
├── 00 - Start Here.md            ← entry MOC
├── 01 - Course Map.canvas        ← optional visual map (low priority)
├── 02 - Study Dashboard.base     ← optional Base dashboard
├── Tables.md                      ← comparison tables for oral exam
├── README_PLUGINS.md              ← plugin guide
├── Concepts/                      ← atomic notes (one per concept)
├── Lectures/                      ← per-lecture summary notes
├── Labs/                          ← lab writeups with embedded Python
├── Examples/                      ← longer worked examples (optional)
├── Formulas/                      ← formula cheat sheets (optional)
├── Assets/                        ← images, diagrams, embedded PDFs
└──_Templates/                    ← note templates

```

**`work` vault:**

```text

<VaultRoot>/
├── 00 - Dashboard.md              ← Kanban board + active project references
├── README_PLUGINS.md
├── Projects/                      ← one note per project/initiative
├── Meetings/                      ← meeting notes (YYYY-MM-DD format)
├── Stakeholders/                  ← person and company profiles
│   ├── People/                    ← individual contacts
│   └── Companies/                 ← organisation profiles
├── Decisions/                     ← decision log
├── Concepts/                      ← domain knowledge notes
├── Documents/                     ← embedded PDFs, reports, contracts
│   └── <person-or-project>/       ← subfolder per stakeholder or project
└── Assets/                        ← extracted figures, logos, diagrams

```

Generate `Stakeholders/People/` and `Stakeholders/Companies/` folders on bootstrap. Ask the user in Phase 1 Batch C: *"List your key stakeholders (names / companies) — I'll create their profiles now so you can reference them from meetings and decisions."* Create a stub profile for each one provided.

Present the proposed structure only if it deviates substantially (e.g., math-heavy courses get a `Proofs/` folder).
