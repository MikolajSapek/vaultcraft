#!/usr/bin/env bash
# Regression test for findings from marketplace reviews (Kilo PR #1176):
# the goal check and diagram check must accept what the skill's own templates produce.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL="${REPO_ROOT}/skills/vaultcraft"
V="$(mktemp -d)"
trap 'rm -rf "${V}"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }
gap() { python3 -c 'import json,sys; print("\n".join(x["target"] if isinstance(x, dict) else x for x in json.load(sys.stdin)[sys.argv[1]]))' "$1" <<<"${json}"; }

mkdir -p "${V}/Concepts" "${V}/Lectures" "${V}/_Templates"
# 1. Own templates pass the per-note checks.
cp "${SKILL}/templates/concept.md" "${V}/Concepts/Concept Name.md"
cp "${SKILL}/templates/bridge.md" "${V}/Concepts/Bridge - Concept Name.md"
# 2. The template folder is not part of the vault's notes.
printf -- '---\ntags: [concept]\n---\n[[PLACEHOLDER]]\n' > "${V}/_Templates/concept.md"
# 3. A Mermaid block inside a callout counts as a visual; an alias with a comma in quotes resolves.
cat > "${V}/Concepts/Callout Visual.md" <<'MD'
---
tags: [concept]
aliases: ["Fit, predict", CV]
source: "[[Lectures/L01 - Intro]]"
---
> [!definition] Callout Visual
> A note whose diagram sits in a callout.

> [!example] Picture it
> ```mermaid
> flowchart LR
>   A --> B
> ```

[[Concept Name]] [[Bridge - Concept Name]]
MD
printf -- '---\ntags: [lecture]\n---\n# L01\n[[Fit, predict]]\n![[slide.png]]\n' > "${V}/Lectures/L01 - Intro.md"

json="$(python3 "${SKILL}/scripts/check_vault.py" "${V}" --json || true)"
for g in missing_definition missing_example missing_visual; do
  out="$(gap "${g}")"
  [[ -z "${out}" ]] || fail "${g}: ${out}"
done
gap broken_links | grep -q PLACEHOLDER && fail "_Templates scanned as notes"
gap broken_links | grep -q "Fit, predict" && fail "quoted alias with a comma not resolved"
# 4. source given as a path still finds the lecture (it links the concept via the alias, so no gap).
gap lecture_misses_concept | grep -q "Callout Visual" && fail "path-form source not resolved"

# 5. Diagram check: frontmatter in a Mermaid block does not hide a Pele-only type.
if node -e "require.resolve('pele')" 2>/dev/null || [[ -d "${SKILL}/scripts/.pele/node_modules/pele" ]]; then
  D="$(mktemp -d)"
  # shellcheck disable=SC2016
  printf '```mermaid\n---\ntitle: Map\n---\nwardley-beta\ntitle Map\n```\n' > "${D}/n.md"
  out="$(node "${SKILL}/scripts/check_diagrams.mjs" "${D}" || true)"
  rm -rf "${D}"
  grep -q 'Pele-only' <<<"${out}" || fail "Pele-only type behind frontmatter not reported: ${out}"
fi

# 6. Docs: Mermaid chart keywords that Obsidian's Mermaid 11.13 understands.
# shellcheck disable=SC2016
grep -qE '`xychart`|`sankey`' "${SKILL}/references/principles.md" && fail "use xychart-beta / sankey-beta"
echo "review-findings-test: OK"
