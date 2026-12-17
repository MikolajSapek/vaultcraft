#!/usr/bin/env bash
# Build antigravity/ = the Google Antigravity plugin (agy plugin install, Antigravity marketplace).
# Antigravity always scans a plugin's agents/ folder, and the Claude agents there use `tools: Read, Write, ...`
# (a string) where Antigravity expects a list, so `agy plugin validate` refuses the repo root. This build ships
# the skill, the logo and a native manifest only; without agents the skill runs its no-agent path (as in Codex).
# tests/manifest-test.sh fails when the folder is stale.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-${REPO_ROOT}/antigravity}"
cd "${REPO_ROOT}"
rm -rf "${out}"
mkdir -p "${out}/assets"
git ls-files skills/vaultcraft | rsync -a --files-from=- . "${out}/"
cp assets/logo.svg "${out}/assets/logo.svg"
cp LICENSE NOTICE "${out}/"
python3 - plugin.json "${out}/plugin.json" <<'PY'
import json, sys
src = json.load(open(sys.argv[1]))
manifest = {
    "name": src["name"],
    "displayName": "vaultcraft",
    "version": src["version"],
    "description": src["description"],
    "logo": "assets/logo.svg",
    "author": src["author"],
    "homepage": src["homepage"],
    "repository": src["repository"],
    "license": src["license"],
    "keywords": src["keywords"],
}
json.dump(manifest, open(sys.argv[2], "w"), indent=2, ensure_ascii=False)
open(sys.argv[2], "a").write("\n")
PY
cat > "${out}/README.md" <<'EOF'
# vaultcraft for Google Antigravity

Turns lecture slides, labs, meeting notes and papers into a linked Obsidian study vault.

This folder is generated from the main repository by `scripts/build-antigravity.sh`: the vaultcraft skill, its
references, templates and goal-check scripts, without the Claude Code helper agents. In Antigravity the build runs
in the main conversation.

Install: `agy plugin install https://github.com/MikolajSapek/vaultcraft/tree/main/antigravity`

Then ask "Build an Obsidian study vault from these lecture slides". Documentation, privacy and support:
<https://github.com/MikolajSapek/vaultcraft>
EOF
