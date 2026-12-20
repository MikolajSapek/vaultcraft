#!/usr/bin/env bash
# Manifest and directory-rule checks: versions agree across the Claude and Codex
# manifests, every file the skill points to exists, and the repo stays inside the
# limits the Claude and OpenAI plugin directories enforce.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"
fail() { echo "FAIL: $*" >&2; exit 1; }
json() { python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(eval(sys.argv[2]))" "$@"; }

v_claude="$(json .claude-plugin/plugin.json 'd["version"]')"
v_market="$(json .claude-plugin/marketplace.json 'd["plugins"][0]["version"]')"
v_codex="$(json .codex-plugin/plugin.json 'd["version"]')"
v_cursor="$(json .cursor-plugin/plugin.json 'd["version"]')"
v_agent="$(json plugin.json 'd["version"]')"
[ "${v_claude}" = "${v_market}" ] && [ "${v_claude}" = "${v_codex}" ] && [ "${v_claude}" = "${v_cursor}" ] && [ "${v_claude}" = "${v_agent}" ] \
  || fail "versions differ: claude ${v_claude}, marketplace ${v_market}, codex ${v_codex}, cursor ${v_cursor}, agent-plugins ${v_agent}"
[ -f "$(json .cursor-plugin/plugin.json 'd["logo"]')" ] || fail "cursor logo missing"
grep -q "^## \[${v_claude}\]" CHANGELOG.md || fail "CHANGELOG has no entry for ${v_claude}"

for field in logo composerIcon; do
  f="$(json .codex-plugin/plugin.json "d['interface']['${field}']")"
  [ -f "${f}" ] || fail "codex ${field} ${f} missing"
done
python3 - <<'EOF' || fail "codex listing breaks OpenAI directory limits"
import json, re, sys
i = json.load(open(".codex-plugin/plugin.json"))["interface"]
cats = {"Productivity", "Creativity", "Developer Tools", "Business & Operations",
        "Data & Analytics", "Communication", "Education & Research", "Security",
        "Finance", "Healthcare", "Travel", "Entertainment", "Other"}
errs = []
for k, n in (("displayName", 30), ("shortDescription", 30), ("developerName", 80), ("longDescription", 4000)):
    if not i.get(k) or len(i[k]) > n: errs.append(f"{k} missing or over {n}")
if i.get("category") not in cats: errs.append(f"category {i.get('category')!r} unsupported")
p = i.get("defaultPrompt", [])
if len(p) > 3 or any(len(x) > 128 for x in p): errs.append("defaultPrompt: max 3, 128 chars each")
for k in ("websiteURL", "privacyPolicyURL", "supportURL", "termsOfServiceURL"):
    if k in i and not i[k].startswith("https://"): errs.append(f"{k} not https")
for k in ("logo", "composerIcon"):
    m = re.search(r'viewBox="0 0 (\d+) (\d+)"', open(i[k]).read())
    if not m or m[1] != m[2] or int(m[1]) < 48: errs.append(f"{k} needs a square numeric viewBox >= 48")
print("\n".join(errs), file=sys.stderr); sys.exit(bool(errs))
EOF
json .agents/plugins/marketplace.json 'd["plugins"][0]["name"]' | grep -qx vaultcraft || fail "codex marketplace entry missing"

# The MCP server ships only in the OpenAI zip: Claude and Cursor would auto-load a root .mcp.json.
[ ! -e .mcp.json ] || fail "root .mcp.json would add the server to Claude and Cursor installs"
python3 - <<'EOF' || fail "openai/ overlay breaks the OpenAI MCP review requirements"
import json, sys
o = json.load(open("openai/codex-overlay.json"))
servers = json.load(open("openai/mcp.json"))["mcpServers"]
i = json.load(open(".codex-plugin/plugin.json"))["interface"]
errs = []
if o.get("mcpServers") != "./.mcp.json": errs.append("overlay mcpServers must be ./.mcp.json")
if len(servers) != 1 or not all(s.get("url", "").startswith("https://") for s in servers.values()):
    errs.append("exactly one https MCP server")
for k in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
    if not i.get(k, "").startswith("https://"): errs.append(f"{k} required for MCP review")
cases = o["extensions"]["com.openai"]["review"]["test_cases"]
if len(cases["positive"]) != 5 or len(cases["negative"]) != 3: errs.append("need 5 positive and 3 negative cases")
for c in cases["positive"]:
    if not all(c.get(k) for k in ("description", "prompt", "tools_triggered", "expected_behavior")): errs.append(f"incomplete case {c.get('description')}")
if not o["extensions"]["com.openai"]["review"].get("demo_recording_url", "").startswith("https://"): errs.append("demo_recording_url required for MCP review")
for c in cases["negative"]:
    if not all(c.get(k) for k in ("description", "prompt")): errs.append("incomplete negative case")
print("\n".join(errs), file=sys.stderr); sys.exit(bool(errs))
EOF

skill=skills/vaultcraft
while IFS= read -r ref; do
  [ -f "${skill}/${ref}" ] || fail "SKILL.md points to missing ${ref}"
done < <(grep -o -E '(references|templates)/[a-z0-9.-]+\.md' "${skill}/SKILL.md" "${skill}"/references/*.md | cut -d: -f2 | sort -u)

desc="$(sed -n 's/^description: //p' "${skill}/SKILL.md")"
case "${desc}" in *"<"*|*">"*) fail "SKILL.md description contains angle brackets" ;; esac
[ "${#desc}" -le 1024 ] || fail "SKILL.md description over 1024 characters"

[ -z "$(git ls-files | grep -E '(^|/)(\.DS_Store|Thumbs\.db|desktop\.ini|__MACOSX)')" ] || fail "OS junk files tracked"
# The whole repo is the plugin, and the Claude scan holds any image a file names.
# README images live on the media branch; the only image is the root plugin icon.
binaries="$(git ls-files | grep -iE '\.(png|jpe?g|gif|webp|ico|pdf|zip)$' | grep -vx -e '.claude-plugin/icon.png' || true)"
[ -z "${binaries}" ] || fail "binary files tracked (move them to the media branch): ${binaries}"
while IFS= read -r f; do
  [ "$(wc -c < "${f}")" -le 262144 ] || fail "${f} is over 256 KiB"
done < <(git ls-files)
[ "$(git ls-files | wc -l)" -le 512 ] || fail "more than 512 files"

# Model routing is real only when each agent pins its model; workers must not spawn agents.
model_of() { sed -n 's/^model: //p' "agents/$1.md"; }
[ "$(model_of vaultcraft)" = inherit ] || fail "vaultcraft orchestrator must inherit the session model"
grep -q '^tools:.*\bAgent\b' agents/vaultcraft.md || fail "vaultcraft orchestrator needs the Agent tool"
for w in vaultcraft-extractor:haiku vaultcraft-writer:haiku vaultcraft-drafter:sonnet; do
  [ "$(model_of "${w%%:*}")" = "${w##*:}" ] || fail "${w%%:*} must run on ${w##*:}"
  ! grep -q '^tools:.*\bAgent\b' "agents/${w%%:*}.md" || fail "${w%%:*} must not spawn agents"
  grep -q "${w%%:*}" skills/vaultcraft/references/principles.md || fail "${w%%:*} missing from the work loop"
done
! grep -rq "Using model:" skills agents || fail "prompt-prefix model routing does not switch models; use the worker agents"

tmp_agent="$(mktemp)"; trap 'rm -f "${tmp_agent}"' EXIT
./scripts/build-agent.sh "${tmp_agent}"
cmp -s "${tmp_agent}" agents/vaultcraft.md || fail "agents/vaultcraft.md is stale: run ./scripts/build-agent.sh"

echo "manifests: all checks passed (version ${v_claude})"

# Claude directory build: fresh and only the file types an unverified organisation may ship
tmp_dir="$(mktemp -d)"; trap 'rm -rf "${tmp_dir}"' EXIT
bash scripts/build-claude-directory.sh "${tmp_dir}/cd"
diff -r -x .DS_Store "${tmp_dir}/cd" claude-directory >/dev/null || fail "claude-directory/ is stale: run scripts/build-claude-directory.sh"
bash scripts/build-antigravity.sh "${tmp_dir}/ag"
diff -r -x .DS_Store "${tmp_dir}/ag" antigravity >/dev/null || fail "antigravity/ is stale: run scripts/build-antigravity.sh"
for ag_agent in vaultcraft vaultcraft-extractor vaultcraft-drafter vaultcraft-writer; do
  [ -f "antigravity/agents/${ag_agent}.md" ] || fail "antigravity/agents/${ag_agent}.md missing"
  grep -q '^tools: \[' "antigravity/agents/${ag_agent}.md" || fail "antigravity/agents/${ag_agent}.md tools must be a YAML/JSON list"
  ! grep -qE '^tools: .*"(Read|Write|Edit|MultiEdit|Glob|Grep|Bash|WebSearch|WebFetch|Agent|Skill|AskUserQuestion)"' "antigravity/agents/${ag_agent}.md" \
    || fail "antigravity/agents/${ag_agent}.md tools must use Antigravity native names (read_file, write_file, ...)"
  grep -q '^subagent: true$' "antigravity/agents/${ag_agent}.md" || fail "antigravity/agents/${ag_agent}.md must set subagent: true"
  grep -qE '^model: (inherit|pro|flash|flash_lite)$' "antigravity/agents/${ag_agent}.md" || fail "antigravity/agents/${ag_agent}.md has invalid Antigravity model tier"
done
if command -v agy >/dev/null 2>&1; then
  agy plugin validate "${tmp_dir}/ag" --strict >/dev/null || fail "antigravity/ failed agy plugin validate --strict"
fi
while IFS= read -r f; do
  case "${f}" in
    */LICENSE|*/NOTICE) ;;
    *.md|*.txt|*.json|*.yaml|*.yml) ;;
    *) fail "claude-directory holds a refused file type (no images or fonts: directory policy): ${f}" ;;
  esac
  [ "$(head -c2 "${f}")" = '#!' ] && fail "claude-directory file starts with #!: ${f}"
  python3 -c "import sys; b=open(sys.argv[1],'rb').read(); b.decode('utf-8'); sys.exit(b'\\0' in b)" "${f}" || fail "not UTF-8 or NUL byte in ${f}"
done < <(find claude-directory -type f)
python3 -c "import json,sys; m=json.load(open('claude-directory/.claude-plugin/plugin.json')); sys.exit('icon' in m or '\$schema' in m)" || fail "claude-directory plugin.json declares icon or \$schema (no icon in the directory build; \$schema is a non-link URL)"
# 0.6.8 refusal: no web address anywhere in the build, no LICENSE/NOTICE copy, no link fields in plugin.json.
# No web address anywhere, link fields included (0.6.8 refusal; 0.6.14 and 0.6.15: any web address blocks updates).
! grep -rqiE 'https?://|www\.|@[a-z0-9-]+\.' claude-directory || fail "claude-directory holds a web address"
[ ! -e claude-directory/LICENSE ] && [ ! -e claude-directory/NOTICE ] || fail "claude-directory must not ship LICENSE or NOTICE"
! grep -rqiE 'plugin\.json|manifest|homepage|documentationUrl|supportUrl|privacyPolicyUrl|termsOfServiceUrl' claude-directory --include='*.md' || fail "claude-directory text names the manifest or its link fields"
# Directory policy (0.6.3 refusal): no shell commands, install steps, package managers, $VARIABLES, character codes,
# agent/settings/credential file names or agent steps in ANY file (README included); web addresses only in the
# top-level README, LICENSE, NOTICE and the link fields of plugin.json.
policy_re='\$[A-Za-z_{(]|&#[0-9a-zA-Z]+;|^\s*```(bash|sh|shell|zsh|console)\b|\b(npm|npx|pnpm|yarn|pip3?|pipx|brew|curl|wget|uvx?|apt-get|conda|python3|soffice|pdftotext|pdfimages|mkdir|textutil)\b|`(cd|cp|mv|ls|md5|find|grep|cat)[ `]|/plugin install|--marketplace|\bnode <|CLAUDE\.md|AGENTS\.md|settings\.json|\.mcp\.json|\.env\b|SessionStart|PreToolUse|PostToolUse|[Ss]ubagent|\bagents?\b|Agent tool|\bTask\b|\bhooks?\b|maxTurns|\b(Haiku|Sonnet)\b|vaultcraft-(writer|drafter|extractor)|check_vault\.py|check_diagrams\.mjs|[Cc]redential|API key|allowedTools|user_config|CLAUDE_PLUGIN|\b[a-zA-Z_]+\.(stem|mean|fit_transform|walk|read_text|write_text|sub|match|findall|search|path|join|array|top)\b'
url_re='https?://|www\.|\b[a-z0-9-]+\.(com|org|io|eu|net|run|ai|pl|dev|app)\b'
policy_hits="$(grep -rnE "${policy_re}" claude-directory --include='*.md' --include='*.json' --include=LICENSE --include=NOTICE | grep -v '^claude-directory/LICENSE:' || true)"
url_hits="$(grep -rnE "${url_re}" claude-directory --include='*.md' --include='*.json' \
  | grep -vE '^claude-directory/(README\.md|LICENSE|NOTICE):' \
  | grep -vE '^claude-directory/\.claude-plugin/plugin\.json:[0-9]+: *"(url|homepage|repository|documentationUrl|supportUrl|privacyPolicyUrl|termsOfServiceUrl)": "https://' || true)"
# 0.6.5 refusal (the check matches words): install, download and link wording, web words, link syntax, look-alike
# addresses (owner/name slugs, word:path queries), two-hyphen options, dotted calls, model and tool names. These are
# matched without regard to case, in every file but LICENSE; the README may keep web addresses and its Privacy link,
# nothing else. Obsidian's own names stay allowed: "wikilink", alwaysUpdateLinks and the outgoing-link core plugin.
word_hits="$(python3 tests/directory-words.py claude-directory)"
[ -z "${policy_hits}${url_hits}${word_hits}" ] || fail "claude-directory has text the directory policy flags (fix scripts/scrub-claude-directory.py):
${policy_hits}
${url_hits}
${word_hits}"
echo "claude-directory ok"
