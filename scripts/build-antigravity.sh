#!/usr/bin/env bash
# Build antigravity/ = the Google Antigravity plugin (agy plugin install, Antigravity marketplace).
# Antigravity agents need `tools: [...]` with Antigravity's native tool names, model tiers in
# {inherit, pro, flash, flash_lite} and `subagent: true` / `mainAgent: false` to stay subagents, whereas Claude
# agents use a comma-separated `tools:` with Claude tool names and Claude tiers (haiku/sonnet/opus). The tool map
# follows Antigravity's own Claude importer (`agy plugin import claude`); `agy plugin validate` checks the tier
# but not the tool names. This build ships the skill, the logo, a native manifest and the converted agents.
# tests/manifest-test.sh fails when the folder is stale.
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${1:-${REPO_ROOT}/antigravity}"
cd "${REPO_ROOT}"
rm -rf "${out}"
mkdir -p "${out}/assets" "${out}/agents"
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
python3 - "${REPO_ROOT}/agents" "${out}/agents" <<'PY'
import glob, json, os, pathlib, re, sys

TIER_MAP = {
    "opus": "pro",
    "sonnet": "inherit",
    "haiku": "flash",
    "inherit": "inherit",
}

# Claude tool -> Antigravity native tools; an empty list drops a grant with no equivalent.
TOOL_MAP = {
    "Read": ["read_file"],
    "Glob": ["read_file"],
    "Grep": ["read_file"],
    "Edit": ["edit_file"],
    "MultiEdit": ["edit_file"],
    "Write": ["write_file"],
    "Bash": ["run_command", "manage_task"],
    "WebSearch": ["search_web"],
    "WebFetch": ["search_web"],
    "Agent": ["invoke_subagent"],
    "AskUserQuestion": ["ask_question"],
    "Skill": [],
}

src_dir, dst_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
for src in sorted(glob.glob(str(src_dir / "vaultcraft*.md"))):
    text = pathlib.Path(src).read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise SystemExit(f"Missing YAML frontmatter in {src}")
    fm, body = m.groups()
    out_lines = []
    for line in fm.splitlines():
        tm = re.match(r"^tools:\s*(.+)$", line)
        mm = re.match(r"^model:\s*(.+)$", line)
        if tm:
            val = tm.group(1).strip().strip("[]")
            tools = []
            for item in (x.strip().strip("\"'") for x in val.split(",") if x.strip()):
                if item not in TOOL_MAP:
                    raise SystemExit(f"{src}: no Antigravity mapping for tool {item!r}")
                tools += [t for t in TOOL_MAP[item] if t not in tools]
            line = "tools: " + json.dumps(tools)
        elif mm:
            val = mm.group(1).strip().strip("\"'")
            if val not in TIER_MAP:
                raise SystemExit(f"{src}: no Antigravity tier for model {val!r}")
            line = f"model: {TIER_MAP[val]}"
        out_lines.append(line)
    out_lines += ["subagent: true", "mainAgent: false"]
    (dst_dir / os.path.basename(src)).write_text(
        "---\n" + "\n".join(out_lines) + "\n---\n" + body, encoding="utf-8"
    )
PY
cat > "${out}/README.md" <<'EOF'
# vaultcraft for Google Antigravity

Turns lecture slides, labs, meeting notes and papers into a linked Obsidian study vault.

This folder is generated from the main repository by `scripts/build-antigravity.sh`: the vaultcraft skill, its
references, templates, goal-check scripts, and the four Antigravity-formatted agents (`vaultcraft`,
`vaultcraft-extractor`, `vaultcraft-drafter`, `vaultcraft-writer`).

Install: `agy plugin install https://github.com/MikolajSapek/vaultcraft/tree/main/antigravity`

Then ask "Build an Obsidian study vault from these lecture slides". Documentation, privacy and support:
<https://github.com/MikolajSapek/vaultcraft>
EOF
