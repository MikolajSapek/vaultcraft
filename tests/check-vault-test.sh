#!/usr/bin/env bash
# Goal-check regression test: builds a tiny vault and checks every rule of
# skills/vaultcraft/scripts/check_vault.py, then fixes it and expects DONE.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHECK="${REPO_ROOT}/skills/vaultcraft/scripts/check_vault.py"
V="$(mktemp -d)"
W="$(mktemp -d)"
trap 'rm -rf "${V}" "${W}"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }

mkdir -p "${V}/Concepts" "${V}/Lectures" "${V}/.vaultcraft/extract" "${V}/Assets"
cat > "${V}/.vaultcraft/extract/L01.md" <<'MD'
# L01
note: [[L01 - Intro]]
## Named items
- TF-IDF (slide 4)
- Bag of Words (slide 2)
- Zipf's law (slide 9)
MD
cat > "${V}/Concepts/TF-IDF.md" <<'MD'
---
tags: [concept]
source: "[[L01 - Intro]]"
---
> [!definition] TF-IDF
> Weights a word by how rare it is.

Builds on [[Bag of Word]]. `[[Ignored]]`
MD
cat > "${V}/Concepts/Bag of Words.md" <<'MD'
---
tags: [concept]
aliases: [BoW]
---
> [!definition] Bag of Words
> Counts words.

> [!example] Example
> two words

See [[tf-idf]] and [[L01 - Intro]]. | [[TF-IDF\|weights]] | ![[slides.pdf#page=2]]
MD
echo "First lecture. [[BoW]]" > "${V}/Lectures/L01 - Intro.md"
touch "${V}/Assets/slides.pdf"

out="$(python3 "${CHECK}" "${V}" --json || true)"
get() { python3 -c "import json,sys; print(json.dumps(json.loads(sys.argv[1])[sys.argv[2]]))" "${out}" "$1"; }
[ "$(get done)" = false ] || fail "unfinished vault reported done"
[ "$(get broken_links)" = '[{"note": "Concepts/TF-IDF.md", "target": "Bag of Word"}]' ] || fail "broken links: $(get broken_links)"
[ "$(get coverage_missing)" = '["Zipf'"'"'s law (L01.md)"]' ] || fail "coverage: $(get coverage_missing)"
[ "$(get missing_example)" = '["TF-IDF"]' ] || fail "missing example: $(get missing_example)"
[ "$(get lecture_misses_concept)" = '["L01 - Intro -> TF-IDF"]' ] || fail "lecture backlinks: $(get lecture_misses_concept)"
[ "$(get extract_without_note)" = '[]' ] || fail "extract without note: $(get extract_without_note)"
[ "$(get missing_visual)" = '["Bag of Words", "TF-IDF", "L01 - Intro"]' ] || fail "missing visual: $(get missing_visual)"
python3 "${CHECK}" "${V}" >/dev/null && fail "exit code 0 for an unfinished vault"

# Fix everything; the goal must now be met.
printf -- '---\ntags: [concept]\nsource: "[[L01 - Intro]]"\n---\n> [!definition] TF-IDF\n> Weights a word by how rare it is.\n\n> [!example] Example\n> rare words\n\n```mermaid\npie\n  "rare" : 1\n  "common" : 9\n```\n\nBuilds on [[Bag of Words]] and [[Zipf'"'"'s law]].\n' > "${V}/Concepts/TF-IDF.md"
printf -- '---\ntags: [concept]\nsource: "[[L01 - Intro]]"\n---\n> [!definition] Zipf'"'"'s law\n> Word frequency falls with rank.\n\n> [!example] Example\n> the, of\n\n![[zipf.svg]]\n\n[[TF-IDF]] [[BoW]]\n' > "${V}/Concepts/Zipf's law.md"
printf 'First lecture. [[BoW]] [[TF-IDF]] [[Zipf'"'"'s law]]\n\n![[l01-p04.png|560]]\n' > "${V}/Lectures/L01 - Intro.md"
touch "${V}/Assets/l01-p04.png" "${V}/Assets/zipf.svg"
printf '\n```mermaid\nflowchart LR\n  A[Words] --> B[Counts]\n```\n' >> "${V}/Concepts/Bag of Words.md"
python3 "${CHECK}" "${V}" >/dev/null || { python3 "${CHECK}" "${V}"; fail "fixed vault not reported done"; }

# Incremental run: a second source names an item that already has a note.
# Rule A: a source note needs an inbound link from a non-navigation note.
# Rule B: each existing note named by a source's extract must link to that source's note.
cat > "${V}/.vaultcraft/extract/L02.md" <<'MD'
# L02
note: [[L02 - Ngrams]]
## Named items
- TF-IDF (slide 3)
- N-gram (slide 5)
MD
printf 'Second lecture. [[TF-IDF]] [[N-gram]]\n\n![[l02-p05.png]]\n' > "${V}/Lectures/L02 - Ngrams.md"
touch "${V}/Assets/l02-p05.png"
printf -- '---\ntags: [concept]\n---\n> [!definition] N-gram\n> A run of n words.\n\n> [!example] Example\n> "of the"\n\n```mermaid\nflowchart LR\n  A[of] --> B[the]\n```\n\n[[TF-IDF]] [[BoW]]\n' > "${V}/Concepts/N-gram.md"
printf '[[L01 - Intro]] [[L02 - Ngrams]]\n' > "${V}/00 - Start here.md"
out="$(python3 "${CHECK}" "${V}" --json || true)"
[ "$(get done)" = false ] || fail "unreconciled vault reported done"
[ "$(get source_unlinked)" = '["L02 - Ngrams"]' ] || fail "source unlinked: $(get source_unlinked)"
[ "$(get stale_note)" = '["N-gram -> L02 - Ngrams", "TF-IDF -> L02 - Ngrams"]' ] || fail "stale notes: $(get stale_note)"

# Reconcile: update section in the old note, source link in the new one.
printf '\n## Update from [[L02 - Ngrams]]\nUsed as a feature weight for n-grams.\n' >> "${V}/Concepts/TF-IDF.md"
perl -0pi -e 's/^tags: \[concept\]\n/tags: [concept]\nsource: "[[L02 - Ngrams]]"\n/m' "${V}/Concepts/N-gram.md"
python3 "${CHECK}" "${V}" >/dev/null || { python3 "${CHECK}" "${V}"; fail "reconciled vault not reported done"; }

# An extract file without its note: line is a finding.
printf '# L03\n## Named items\nTF-IDF (slide 1)\n\nGlove (slide 2)\n' > "${V}/.vaultcraft/extract/L03.md"
out="$(python3 "${CHECK}" "${V}" --json || true)"
[ "$(get extract_without_note)" = '["L03.md"]' ] || fail "extract without note: $(get extract_without_note)"
[ "$(get coverage_missing)" = '["Glove (L03.md)"]' ] || fail "bare named items: $(get coverage_missing)"

# Kilo review 2026-12-17: the resume file and the work-vault dashboard are not orphans,
# and a lecture tagged `lecture` outside Lectures/ needs a visual like any lecture.
printf '# progress\nlast_completed_phase: 4\n' > "${V}/.vault-progress.md"
printf '# Dashboard\n' > "${V}/00 - Dashboard.md"
printf -- '---\ntags: [lecture]\n---\n# Week 3\n[[TF-IDF]] [[Bag of Words]]\n' > "${V}/Week 3.md"
printf -- '---\ntags:\n  - lecture\n---\n# Week 4\n[[TF-IDF]] [[Week 3]]\n' > "${V}/Week 4.md"
printf '[[Week 4]]\n' >> "${V}/Concepts/TF-IDF.md"
out="$(python3 "${CHECK}" "${V}" --json || true)"
orph="$(get orphan_notes)"
case "${orph}" in *vault-progress*|*Dashboard*) fail "resume file or dashboard reported as orphan: ${orph}" ;; esac
case "$(get missing_visual)" in *"Week 3"*) ;; *) fail "tagged lecture without visual not found: $(get missing_visual)" ;; esac
case "$(get missing_visual)" in *"Week 4"*) ;; *) fail "block-list tagged lecture without visual not found: $(get missing_visual)" ;; esac

# A concept note copied from the template already passes the visual check.
cp "skills/vaultcraft/templates/concept.md" "${V}/Concepts/From Template.md"
out="$(python3 "${CHECK}" "${V}" --json || true)"
case "$(get missing_visual)" in *"From Template"*) fail "concept template has no visual" ;; esac

# Frontmatter wikilinks in the references are quoted, or YAML reads them as nested lists.
if grep -nE '^[a-z_-]+: \[\[' skills/vaultcraft/references/*.md skills/vaultcraft/templates/*.md; then
  fail "unquoted [[link]] in a frontmatter example"
fi

# Evidence and keep-out list, in a vault of their own. Without either feature both lists are empty.
[ "$(get quote_not_in_source)" = '[]' ] || fail "vault without evidence: $(get quote_not_in_source)"
[ "$(get keep_out_hit)" = '[]' ] || fail "vault without keep-out.txt: $(get keep_out_hit)"

mkdir -p "${W}/Concepts" "${W}/.vaultcraft/extract"
cat > "${W}/.vaultcraft/extract/Plan 2026.md" <<'MD'
# Plan 2026
note: [[Churn]]
## Slide 1
Churn is not driven by price. The team’s “north star” is retention.
### A heading of the source itself
Growth was 5.7% in state-of-
the-art regions, with bet-
   ter infor-
mation.
## Slide 2
Zażółć gęślą jaźń w każdym kwartale.
Results are ineffective in small samples.
## Slide 12: Outlook
Costs fall in the second year.
## Named items
- Churn (slide 1)
MD
printf '# Old\nnote: [[Churn]]\nSlide 3\nRetention beats acquisition in year two.\n## Named items\n- Churn (slide 3)\n' > "${W}/.vaultcraft/extract/Old.md"
printf 'See [[Churn]].\n' | tee "${W}/Concepts/Other.md" > "${W}/Concepts/Third.md"

# evidence <citation> <line...>: a note with one cited line; prints the findings.
evidence() {
  { printf -- '---\ntags: [concept]\n---\n> [!definition] Churn\n> Customers who leave.\n\n> [!example] Example\n> 5 of 100\n\n```mermaid\npie\n  "a" : 1\n```\n\n[[Other]] [[Third]]\n\n## Sources\n\n> [!evidence] %s\n' "$1"
    shift; printf '> %s\n' "$@"; } > "${W}/Concepts/Churn.md"
  out="$(python3 "${CHECK}" "${W}" --json || true)"
  get quote_not_in_source
}
found() { local r; r="$(evidence "$@")"; [ "${r}" = '[]' ] || fail "evidence wrongly refused ($*): ${r}"; }
refused() { local r; r="$(evidence "$@")"; case "${r}" in '["Churn -> '*) ;; *) fail "evidence wrongly accepted ($*): ${r}" ;; esac; }

found   'Plan 2026, slide 1' 'Churn is not driven by price.'
found   'plan 2026.md, Slide 1' "The team's \"north star\" is" '  retention.'       # quotes, whitespace, key spelling
found   'Plan 2026, slide 1' 'Growth was 5.7% in state-of-the-art regions, with better information.'
found   'Plan 2026, slide 2' 'Zażółć gęślą jaźń'
found   'Plan 2026, slide 2' "$(python3 -c 'import unicodedata; print(unicodedata.normalize("NFD", "Zażółć gęślą jaźń"))')"
found   'Plan 2026, slide 12' 'Costs fall in the second year.'                     # titled position heading
found   'Old, slide 3' 'Retention beats acquisition'                               # older extract: anywhere in it
found   'Old' 'Retention beats acquisition'                                        # source without positions
refused 'Plan 2026, slide 2' 'Churn is not driven by price.'                       # wrong slide
refused 'Plan 2026, slide 9' 'Churn is not driven by price.'                       # no such slide
refused 'Plan 2026, page 1' 'Churn is not driven by price.'                        # slides, not pages
refused 'Plan 2026' 'Churn is not driven by price.'                                # position left out
refused 'Plan 2026, slide 1' 'Churn is not caused by price.'                       # altered word
refused 'Plan 2026, slide 1' 'Churn is driven by price.'                           # dropped negation
refused 'Plan 2026, slide 2' 'Results are effective in small samples.'
refused 'Plan 2026, slide 2' 'effective in small samples.'                         # cut inside a word
refused 'Plan 2026, slide 1' 'Growth was 5'                                        # cut inside a number
refused 'Plan 2026, slide 2' 'Zazolc gesla jazn'                                   # lost diacritics
refused 'Plan 2027, slide 1' 'Churn is not driven by price.'                       # unknown source
refused 'Old, slide 3' 'Retention beats price'
refused 'Plan 2026, slide 1' ''                                                    # no line at all

# Two callouts in a row are two citations; the historical callout and code samples are not evidence.
found   'Plan 2026, slide 1' 'Churn is not driven by price.' '[!evidence] Old' 'Retention beats acquisition'
printf '\n> [!quote] Historical context\n> Invented in 1990.\n\n```markdown\n> [!evidence] Nowhere, slide 1\n> Sample.\n```\n' >> "${W}/Concepts/Churn.md"
python3 "${CHECK}" "${W}" >/dev/null || { python3 "${CHECK}" "${W}"; fail "vault with sound evidence not reported done"; }

# Keep-out list: whole words, any case, front matter and file names included; the phrase is never printed.
printf 'Łódź Works\n\nBob\nice\nBob Stone\nStone Works\n' > "${W}/.vaultcraft/keep-out.txt"
printf -- '---\nclient: "ŁÓDŹ works"\n---\nMet bob\n> stone; the price is a Łódź Workshop.\n[[Churn]] [[Other]]\n' > "${W}/Concepts/Meeting.md"
printf 'See [[Churn]] and [[Meeting]] and [[Plan_Bob Stone Works_v2]].\n' > "${W}/Concepts/Other.md"
printf 'Nothing here. [[Other]]\n' > "${W}/Concepts/Plan_Bob Stone Works_v2.md"
out="$(python3 "${CHECK}" "${W}" --json || true)"
[ "$(get keep_out_hit)" = '["Concepts/Meeting.md (keep-out.txt line 1)", "Concepts/Meeting.md (keep-out.txt line 3)", "Concepts/Meeting.md (keep-out.txt line 5)", "Concepts/Other.md (keep-out.txt line 3)", "Concepts/Other.md (keep-out.txt line 5)", "Concepts/Other.md (keep-out.txt line 6)", "Concepts/Plan_***_v2.md (keep-out.txt line 3)", "Concepts/Plan_***_v2.md (keep-out.txt line 5)", "Concepts/Plan_***_v2.md (keep-out.txt line 6)"]' ] \
  || fail "keep-out hits: $(get keep_out_hit)"
[ "$(get done)" = false ] || fail "keep-out hit reported done"
for mode in --json --text; do
  # Capture first: the checker exits 1 here, which pipefail would turn into "nothing found".
  printed="$(python3 "${CHECK}" "${W}" "${mode}" || true)"
  python3 -c 'import sys; t = sys.argv[1].casefold(); sys.exit(not t or any(p in t for p in ("łódź", "bob", "stone")))' "${printed}" \
    || fail "${mode} report prints a keep-out phrase"
done

# Near misses only: longer words around the phrase are no hit.
printf 'The price of a Łódź Workshop, bobstone. [[Churn]] [[Other]]\n' > "${W}/Concepts/Meeting.md"
rm "${W}/Concepts/Plan_Bob Stone Works_v2.md"
printf 'See [[Churn]] and [[Meeting]].\n' > "${W}/Concepts/Other.md"
python3 "${CHECK}" "${W}" >/dev/null || { python3 "${CHECK}" "${W}"; fail "near miss reported as a keep-out hit"; }

# Matching is exact: an inflected form is caught only when it is listed on its own line.
printf 'We met with Janem Żółwiem. [[Churn]] [[Other]]\n' > "${W}/Concepts/Meeting.md"
printf 'Jan Żółw\n' > "${W}/.vaultcraft/keep-out.txt"
out="$(python3 "${CHECK}" "${W}" --json || true)"
[ "$(get keep_out_hit)" = '[]' ] || fail "unlisted inflected form: $(get keep_out_hit)"
printf 'Janem Żółwiem\n' >> "${W}/.vaultcraft/keep-out.txt"
out="$(python3 "${CHECK}" "${W}" --json || true)"
[ "$(get keep_out_hit)" = '["Concepts/Meeting.md (keep-out.txt line 2)"]' ] || fail "listed inflected form: $(get keep_out_hit)"

echo "check_vault.py: all checks passed"
