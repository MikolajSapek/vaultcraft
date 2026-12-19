# vaultcraft

vaultcraft turns lecture slides, lab sheets, meeting notes, project documents and research papers into a connected Obsidian
study vault. It writes atomic concept notes with hover-visible definitions, lecture notes that point to every concept they
introduce, embedded slides and figures, comparison tables, Mermaid diagrams and cross-course bridge notes, then checks the
vault until every source is covered, every reference resolves and every note has a visual.

## How to use

Ask Claude to build a vault, for example "use vaultcraft to make an Obsidian vault from these lecture slides". vaultcraft
asks a few intake questions (vault type, folder, language, depth), extracts the named items from your files, writes the
notes in batches and runs its own goal checks until they report nothing.

## What it does on your machine

vaultcraft is a set of Markdown instructions. It has no scripts, collects no data and contacts no server. When you ask it
to build a vault, Claude uses its own tools as follows:

- **Reads** the files and folders you point it at, plus the skill's own templates.
- **Writes** notes, Obsidian settings, copies of your sources and extracted figures only inside the vault folder you
  choose. Scratch files go in a hidden folder inside the vault and are deleted at the end. vaultcraft does not direct
  Claude to delete or move files outside that folder.
- **Converts and reads your files** (for example PDF text and figures) with Claude's own tools, using only your own
  materials.

## What it can and cannot do

vaultcraft has one job: building and updating an Obsidian vault from the files you give it. It ships no commands, helpers,
scripts or servers. It does not take open-ended tasks, open pages on the internet or act in other apps. To read your
slides it may convert your own PowerPoint or Word files to PDF and pull figures from your PDFs, and it asks before adding
any software for that. It writes only inside the vault folder you choose.

License: Apache 2.0. Author: Mikołaj Sapek.
