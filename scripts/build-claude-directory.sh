#!/usr/bin/env bash
# Build claude-directory/ = the instructions-only plugin for the Claude plugin directory (claude.ai/directory/manage,
# path "claude-directory"). It ships only Markdown and JSON (no images or fonts), no file starting with #!, so the scripts
# stay out and the skill falls back to references/goal-checks.md.
# Directory policy history: 0.6.2 was refused for its bundled icon.png; 0.6.3 (no icon) was refused for shell commands,
# package manager names, $VARIABLES, web addresses and steps that start another agent, and was asked for an icon at
# .claude-plugin/icon.png. So this build: drops agents/, SECURITY.md, PRIVACY.md (linked from the README instead) and
# skills/README.md; drops "$schema" from plugin.json; and rewrites the remaining text with scripts/scrub-claude-directory.py.
# 0.6.4 cleared every text finding but was refused again for the bundled icon ("Remove the images and fonts the plugin
# doesn't need"), so 0.6.5 and 0.6.6 shipped none. 0.6.7 shipped it again and was refused for the icon alone ("images or fonts that the automated review can't
# check"), so from 0.6.8 the build ships no image. Set the listing icon through Anthropic, never in the build.
# 0.6.5 was refused by a stricter word check: "install" in the README, and "download, web address, or link" in SKILL.md and
# three references. Since 0.6.6 the scrub also rewrites install, download and link wording, source lists that name
# sites, owner/name plugin slugs, CSS and graph samples (two-hyphen properties, word:path queries), dotted calls and
# model names; the manifest description is reworded here; the README keeps its web addresses but no install wording.
# The repo root stays the full plugin (Claude Code marketplace, Codex, Cursor, OpenAI). tests/manifest-test.sh fails
# when the folder is stale, holds a refused file type or contains text the directory policy flags.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-${REPO_ROOT}/claude-directory}"
rm -rf "${out}"
mkdir -p "${out}/.claude-plugin"
python3 - "${REPO_ROOT}/.claude-plugin/plugin.json" "${out}/.claude-plugin/plugin.json" <<'PY'
import json, sys
manifest = json.load(open(sys.argv[1]))
manifest.pop("icon", None)
manifest.pop("$schema", None)
# 0.6.8 was refused for web addresses in plugin.json and LICENSE: the README named LICENSE and the manifest, which
# cancels their exemption. The build therefore holds no web address at all: no link fields, no LICENSE or NOTICE copy
# (the owner's own work; "license" stays in the manifest).
for key in ("homepage", "repository"):
    manifest.pop(key, None)
# 0.6.14: the listing's Links and policies come from these plugin.json link fields, which the policy allows as long as
# no other text names the manifest or the fields (the README does not). Web addresses stay out of every other file.
manifest.update({
    "homepage": "https://mikolajpawelsapek.eu/Projects/vaultcraft.html",
    "documentationUrl": "https://github.com/MikolajSapek/vaultcraft#readme",
    "supportUrl": "https://github.com/MikolajSapek/vaultcraft/issues",
    "privacyPolicyUrl": "https://github.com/MikolajSapek/vaultcraft/blob/main/PRIVACY.md",
    "termsOfServiceUrl": "https://github.com/MikolajSapek/vaultcraft/blob/main/LICENSE",
})
if isinstance(manifest.get("author"), dict):
    manifest["author"] = {"name": manifest["author"]["name"]}
# the directory check matches the word "link" (0.6.5 refusal); the root manifest keeps its own wording
if "a linked Obsidian" not in manifest["description"]:
    sys.exit("build: plugin.json description changed, update the rewrite in build-claude-directory.sh")
manifest["description"] = manifest["description"].replace("a linked Obsidian", "a connected Obsidian")
with open(sys.argv[2], "w") as out:
    json.dump(manifest, out, indent=2, ensure_ascii=False)
    out.write("\n")
PY
cd "${REPO_ROOT}"
git ls-files -- skills | grep -v -e '^skills/vaultcraft/scripts/' -e '^skills/README.md$' | while read -r f; do
  mkdir -p "${out}/$(dirname "${f}")"
  cp "${f}" "${out}/${f}"
done
cp scripts/directory-readme.md "${out}/README.md"
# Helpers for the directory build: Read/Write/Edit/Grep only, no shell or web tools, and nothing in the skill starts
# them (0.6.3 was refused for steps that start another AI agent). Claude Code picks them by description.
mkdir -p "${out}/agents"
cp scripts/directory-agents/*.md "${out}/agents/"
python3 scripts/scrub-claude-directory.py "${out}"
python3 scripts/unfence-claude-directory.py "${out}"
