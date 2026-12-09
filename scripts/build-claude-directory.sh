#!/usr/bin/env bash
# Build claude-directory/ = the instructions-only plugin for the Claude plugin directory (claude.ai/directory/manage,
# path "claude-directory"). It ships only Markdown, text, JSON and YAML, no file starting with #!, so the scripts stay out
# and the skill falls back to references/goal-checks.md. No images or fonts either: the directory policy refused 0.6.2
# for its bundled icon.png, so the icon file and the "icon" key are dropped.
# The repo root stays the full plugin (Claude Code marketplace, Codex, Cursor). tests/manifest-test.sh fails when the
# folder is stale or holds a file type the directory refuses.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-${REPO_ROOT}/claude-directory}"
rm -rf "${out}"
mkdir -p "${out}/.claude-plugin"
python3 - "${REPO_ROOT}/.claude-plugin/plugin.json" "${out}/.claude-plugin/plugin.json" <<'PY'
import json, sys
manifest = json.load(open(sys.argv[1]))
manifest.pop("icon", None)
with open(sys.argv[2], "w") as out:
    json.dump(manifest, out, indent=2, ensure_ascii=False)
    out.write("\n")
PY
cd "${REPO_ROOT}"
git ls-files -- skills agents | grep -v '^skills/vaultcraft/scripts/' | while read -r f; do
  mkdir -p "${out}/$(dirname "${f}")"
  cp "${f}" "${out}/${f}"
done
cp LICENSE NOTICE PRIVACY.md SECURITY.md "${out}/"
cp scripts/directory-readme.md "${out}/README.md"
