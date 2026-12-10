# vaultcraft

vaultcraft turns lecture slides, lab sheets, meeting notes, project documents and research papers into a linked Obsidian
study vault. It writes atomic concept notes with hover-visible definitions, lecture notes that link to every concept they
introduce, embedded slides and figures, comparison tables, Mermaid diagrams and cross-course bridge notes, then checks the
vault until every source is covered, every link resolves and every note has a visual.

This is the instructions-only build of vaultcraft for the Claude plugin directory: one skill, its templates and its
references, all in Markdown. The full version, with the goal-check scripts, is on GitHub:
<https://github.com/MikolajSapek/vaultcraft>

## How to use

Add vaultcraft from the plugin directory, then ask Claude to build a vault, for example "use vaultcraft to make an
Obsidian vault from these lecture slides". vaultcraft asks a few intake questions (vault type, folder, language, depth),
extracts the named items from your files, writes the notes in batches and runs the checks in
`skills/vaultcraft/references/goal-checks.md` until they report nothing.

## What the plugin does on your machine

vaultcraft ships only Markdown instructions, a JSON manifest and its listing icon. It has no scripts and no telemetry. When you ask it to build a vault, Claude uses its own tools as follows:

- **Reads** the files and folders you point it at, plus the plugin's own templates.
- **Writes** notes, `.obsidian/` configuration, copies of your sources and extracted figures only inside the vault
  folder you choose. Scratch files go in `<vault>/.vaultcraft/tmp/` and are deleted at the end. vaultcraft does not
  direct Claude to delete or move files outside that folder. In the Claude apps it builds the vault in the sandbox and
  hands back a zip.
- **Converts and reads your files** (for example PDF text and figures, slides converted to PDF) with tools that are
  already installed. It asks you before installing anything.
- **Uses the web** with Claude's own web search and fetch tools, only to fill a gap your materials leave: search terms
  based on topics in your materials go out, and pages and openly licensed images come back into the vault, each with
  its source cited. Your files themselves are not uploaded. It contacts no server run by the author.
- **May call other skills you installed yourself** (for example the Obsidian skills or a docs lookup). They work under
  their own terms; vaultcraft does not need them.

[Privacy](https://github.com/MikolajSapek/vaultcraft/blob/main/PRIVACY.md) · License: Apache 2.0 (see LICENSE and NOTICE)
