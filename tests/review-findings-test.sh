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

# 4b. Inline alias lists: quotes stripped on every entry, commas inside quotes kept.
python3 - "${SKILL}/scripts" <<'PYT' || fail "inline alias parsing"
import sys; sys.path.insert(0, sys.argv[1]); import check_vault as c
assert c.aliases('aliases: ["A", "B"]') == ["A", "B"], c.aliases('aliases: ["A", "B"]')
assert c.aliases('aliases: [CV, "Fit, predict"]') == ["CV", "Fit, predict"], c.aliases('aliases: [CV, "Fit, predict"]')
assert c.aliases("aliases: [ 'x' , y ]") == ["x", "y"]
PYT
# 4c. An extract that declares a missing source note is reported, not skipped.
W="$(mktemp -d)"; mkdir -p "${W}/.vaultcraft/extract"
printf '# L09\nnote: [[L09 - Missing]]\n## Named items\n- Thing\n' > "${W}/.vaultcraft/extract/L09.md"
w_out="$(python3 "${SKILL}/scripts/check_vault.py" "${W}" --json || true)"
grep -q 'L09 - Missing' <<<"${w_out}" || fail "missing declared source note not reported"
rm -rf "${W}"

# 4d. Edge cases from an independent review (Unicode, BOM, same names, tags, empty vault).
E="$(mktemp -d)"
python3 - "${E}" <<'PYT'
import os, sys, unicodedata
r = sys.argv[1]
os.makedirs(f"{r}/A"); os.makedirs(f"{r}/B"); os.makedirs(f"{r}/.vaultcraft/extract")
nfd = unicodedata.normalize("NFD", "Łąka żółć")
open(f"{r}/{nfd}.md", "w").write("[[Hub]]\n")
open(f"{r}/A/Foo.md", "w").write("x\n"); open(f"{r}/B/Foo.md", "w").write("x\n")
open(f"{r}/Hub.md", "w").write("[[Łąka żółć]] [[B/Foo]] [[A/Foo]] [[Lab Note]] [[Bom]]\n")
open(f"{r}/Lab Note.md", "w").write("---\ntags: [lab, course/concept-drift]\n---\n[[Hub]]\n")
open(f"{r}/Bom.md", "w", encoding="utf-8-sig").write("---\ntags: [concept]\n---\nno definition\n")
open(f"{r}/.vaultcraft/extract/L1.md", "w").write("# L1\n## Named items\n- 数据\n- Foo (pp. 4-6)\n- **Hub**: the start\n")
PYT
e_out="$(python3 "${SKILL}/scripts/check_vault.py" "${E}" --json || true)"
python3 -c '
import json, sys
d = json.load(sys.stdin)
assert not d["broken_links"], d["broken_links"]
assert "Foo" not in d["orphan_notes"], d["orphan_notes"]
assert "Lab Note" not in d["missing_definition"], "course/concept-drift read as concept"
assert "Bom" in d["missing_definition"], "BOM frontmatter skipped"
miss = " ".join(d["coverage_missing"])
assert "数据" in miss, "non-Latin item dropped"
assert "pp." not in miss and "**" not in miss, miss
' <<<"${e_out}" || fail "edge cases"
rm -rf "${E}"
Z="$(mktemp -d)"
python3 "${SKILL}/scripts/check_vault.py" "${Z}" >/dev/null && fail "empty vault reported done"
rm -rf "${Z}"

# 5. Diagram check: frontmatter in a Mermaid block does not hide a Pele-only type.
if node -e "require.resolve('pele')" 2>/dev/null || [[ -d "${SKILL}/scripts/.pele/node_modules/pele" ]]; then
  D="$(mktemp -d)"
  # shellcheck disable=SC2016
  printf '```mermaid\n---\ntitle: Map\n---\nwardley-beta\ntitle Map\n```\n' > "${D}/n.md"
  out="$(node "${SKILL}/scripts/check_diagrams.mjs" "${D}" || true)"
  grep -q 'Pele-only' <<<"${out}" || fail "Pele-only type behind frontmatter not reported: ${out}"
  # Template folders are skipped by the diagram check too.
  mkdir -p "${D}/_Templates"; rm "${D}/n.md"
  # shellcheck disable=SC2016
  printf '```mermaid\nwardley-beta\n```\n' > "${D}/_Templates/t.md"
  node "${SKILL}/scripts/check_diagrams.mjs" "${D}" | grep -q 'DONE: 0' || fail "_Templates diagrams checked"
  rm -rf "${D}"
fi

# 6. Docs: Mermaid chart keywords that Obsidian's Mermaid 11.13 understands.
# shellcheck disable=SC2016
grep -qE '`xychart`|`sankey`' "${SKILL}/references/principles.md" && fail "use xychart-beta / sankey-beta"
# Tag classifier: '#', case and nested children count; longer words do not.
python3 - "${SKILL}/scripts/check_vault.py" <<'PY' || fail "tag classifier"
import importlib.util, sys
spec = importlib.util.spec_from_file_location("cv", sys.argv[1])
cv = importlib.util.module_from_spec(spec); spec.loader.exec_module(cv)
assert cv.is_concept("tags: [\"#concept\"]")
assert cv.is_concept("tags: [Concept]")
assert cv.is_concept("tags:\n  - concept/ml\n")
assert not cv.is_concept("tags: [course/concept-drift, concepts]")
assert cv.is_concept("tags: [concept] # main topic")
assert cv.is_concept("tags:  # list below\n  - concept # c\n")
assert not cv.is_concept("tags:\n  - lecture\n  - #concept\n")
PY

# Path links with .md, and loose matching keeps combining marks (two Hindi names stay distinct).
P="$(mktemp -d)"; trap 'rm -rf "${V}" "${P}"' EXIT
python3 - "${P}" <<'PY'
import os, sys
p = sys.argv[1]
w = lambda rel, text: (os.makedirs(os.path.dirname(os.path.join(p, rel)), exist_ok=True), open(os.path.join(p, rel), "w", encoding="utf-8").write(text))
w("A/Topic.md", "---\ntags: [concept]\n---\n[[B/Topic.md]]\n")
w("B/Topic.md", "---\ntags: [concept]\n---\n[[A/Topic.md]] [[\u0915\u0924\u093e\u092c]]\n")
w(".vaultcraft/extract/x.md", "# x\nnote: [[A/Topic]]\n\n## Named items\n- \u0915\u093f\u0924\u093e\u092c\n")
w("\u0915\u0924\u093e\u092c.md", "[[A/Topic]]\n")
PY
json="$(python3 "${SKILL}/scripts/check_vault.py" "${P}" --json || true)"
[ -z "$(gap broken_links)" ] || fail "path link with .md reported broken: $(gap broken_links)"
[ -z "$(gap orphan_notes)" ] || fail "[[B/Topic.md]] resolved to the wrong note: orphans $(gap orphan_notes)"
[ -n "$(gap coverage_missing)" ] || fail "loose match collapsed distinct names with combining marks"

# Intake options live only in SKILL.md (Step 3); references/phase-0-1-intake.md must not repeat them.
python3 - "${SKILL}" <<'PY' || fail "intake options are not in SKILL.md only"
import sys
d = sys.argv[1]
a, b = (open(f"{d}/{f}", encoding="utf-8").read() for f in ("SKILL.md", "references/phase-0-1-intake.md"))
must = ["studies (Recommended) · work · research · personal",
        "Detailed narrative (Recommended) · Study sheet · Golden template · Reference",
        "standard (Recommended) · lean · thorough", "English (Recommended) · Polish · German · Spanish",
        "None (Recommended) · Key concepts only · Every concept",
        "<1 week · 1–4 weeks (Recommended) · 1–3 months · No rush", "weekly · monthly (Recommended) · quarterly · ongoing",
        "ELI5 + Worked example + Historical + Real-world", "Real-world + Counter-example + Worked example + Devil's advocate",
        "Counter-example + Historical + Devil's advocate + Worked example", "ELI5 + Real-world + Historical + Visual metaphor"]
missing = [(m, "SKILL.md") for m in must if m not in a]
missing += [(m, "phase-0-1-intake.md repeats it") for m in must if m in b]
print(*missing, sep="\n", file=sys.stderr)
sys.exit(1 if missing else 0)
PY

echo "review-findings-test: OK"

