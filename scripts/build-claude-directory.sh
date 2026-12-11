#!/usr/bin/env bash
# Build claude-directory/ = the instructions-only plugin for the Claude plugin directory (claude.ai/directory/manage,
# path "claude-directory"). It ships only Markdown and JSON (no images or fonts), no file starting with #!, so the scripts
# stay out and the skill falls back to references/goal-checks.md.
# Directory policy history: 0.6.2 was refused for its bundled icon.png; 0.6.3 (no icon) was refused for shell commands,
# package manager names, $VARIABLES, web addresses and steps that start another agent, and was asked for an icon at
# .claude-plugin/icon.png. So this build: drops agents/, SECURITY.md, PRIVACY.md (linked from the README instead) and
# skills/README.md; drops "$schema" from plugin.json; and rewrites the remaining text with scripts/scrub-claude-directory.py.
# 0.6.4 cleared every text finding but was refused again for the bundled icon ("Remove the images and fonts the plugin
# doesn't need"), so since 0.6.5 the build ships no icon; the listing icon can be added later in the portal.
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
with open(sys.argv[2], "w") as out:
    json.dump(manifest, out, indent=2, ensure_ascii=False)
    out.write("\n")
PY
cd "${REPO_ROOT}"
git ls-files -- skills | grep -v -e '^skills/vaultcraft/scripts/' -e '^skills/README.md$' | while read -r f; do
  mkdir -p "${out}/$(dirname "${f}")"
  cp "${f}" "${out}/${f}"
done
cp LICENSE NOTICE "${out}/"
cp scripts/directory-readme.md "${out}/README.md"
python3 scripts/scrub-claude-directory.py "${out}"
