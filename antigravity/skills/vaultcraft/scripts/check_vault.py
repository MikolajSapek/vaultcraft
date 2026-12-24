#!/usr/bin/env python3
"""vaultcraft goal check: is the vault done?

Runs locally (Claude Code, Codex, Cursor, the ChatGPT and claude.ai sandboxes) with the
standard library only. It checks the vault the way Obsidian resolves links and measures
the goal written at the start of a run:

  coverage  every named item in .vaultcraft/extract/*.md has a note (by name or alias)
  links     no broken [[wikilinks]], no orphan notes
  concepts  each concept note has a definition callout (<= 200 chars) and an example,
            and links to at least 2 other notes
  lectures  each lecture lists the concepts that name it as their source
  visuals   every concept and lecture note has a visual: a ```mermaid block (Pele) or an
            embedded image (extracted slide/figure)
  sources   each lecture, lab or paper note is linked from a note that is not navigation;
            each extract file names its source note (`note: [[...]]`), and every note for
            one of its named items links back to that note (reconciled on later runs)
  evidence  each line in a `> [!evidence] <extract file>, slide <n>` callout is in that
            extract, word for word, under that slide, page or cell
  keep-out  no note holds a phrase from .vaultcraft/keep-out.txt (one per line)

Usage:  python3 check_vault.py <vault> [--json]
Exit code 0 when the goal is met, 1 when something is left to do.
"""
import json
import os
import re
import sys
import unicodedata

NAV_NOTES = {"00 - start here", "00 - dashboard", "readme_plugins", "01 - course map", "tables"}
DEFINITION_MAX = 200
LIST_CAP = 50
SKIP_DIRS = {".obsidian", ".vaultcraft", ".trash", ".git", "_templates", "templates"}

VISUAL_RE = re.compile(r"^(?:\s*>)*\s*(?:```|~~~)\s*mermaid|!\[\[[^\]]+\.(?:png|jpe?g|gif|svg|webp)(?:\|[^\]]*)?\]\]|!\[[^\]]*\]\([^)]+\.(?:png|jpe?g|gif|svg|webp)\)", re.M | re.I)
POSITION_RE = re.compile(r"^## (?:(slide|page|cell) (\d+)\b|Named items)", re.M | re.I)
CITATION_RE = re.compile(r"(.+?),\s*(slide|page|cell) (\d+)", re.I)
EVIDENCE_RE = re.compile(r"\s*\[!evidence\][+-]?(.*)", re.I)
LINE_BREAK_HYPHEN = "\0"
LINK_RE = re.compile(r"(!?)\[\[([^\]|#^]+)(?:[|#^][^\]]*)?\]\]")


def key(name):
    # NFC: macOS writes file names decomposed (NFD), links are usually composed.
    return unicodedata.normalize("NFC", name).strip().lower()


def base_name(path):
    name = os.path.basename(path)
    return name[:-3] if name.lower().endswith(".md") else name


def strip_code(text):
    return re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", text, flags=re.S))


def frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    return m.group(1) if m else ""


def aliases(fm):
    m = re.search(r"^aliases:\s*\[(.*?)\]", fm, re.M)
    if m:
        # Split on commas outside quotes: ["Fit, predict", CV] is two aliases.
        parts = re.findall(r'\s*(?:"([^"]*)"|\'([^\']*)\'|([^,]*?))\s*(?:,|$)', m.group(1))
        return [next((x for x in t if x), "").strip() for t in parts if any(x.strip() for x in t)]
    block = re.search(r"^aliases:\s*\n((?:\s*-\s*.+\n?)+)", fm, re.M)
    return [a.strip().lstrip("-").strip().strip("\"'") for a in block.group(1).splitlines()] if block else []


def tags(fm):
    """Whole tags from `tags: [a, b]`, `tags: a` or a block list; `course/concept-drift` is one tag."""
    m = re.search(r"^tags:[ \t]*(.*)$", fm, re.M)
    if not m:
        return set()
    inline = re.sub(r"(?:^|\s+)#.*$", "", m.group(1)).strip()  # YAML comment: "#" at the start or after a space
    if inline:
        return {t.strip().strip("\"'#").lower() for t in inline.strip("[]").split(",") if t.strip()}
    block = re.match(r"((?:[ \t]*-[ \t]*.+\n?)+)", fm[m.end() + 1:])
    if not block:
        return set()
    items = (re.sub(r"\s+#.*$", "", t).strip().lstrip("-").strip().strip("\"'#").lower() for t in block.group(1).splitlines())
    return {t for t in items if t}


def has_tag(fm, name):
    """Whole tag or an Obsidian nested child of it (`concept/ml`), never a longer word (`concept-drift`)."""
    return any(t == name or t.startswith(name + "/") for t in tags(fm))


def is_concept(fm):
    return has_tag(fm, "concept")


def definition(text):
    m = re.search(r"^>\s*\[!definition\][^\n]*\n((?:>[^\n]*\n?)+)", text, re.M | re.I)
    return re.sub(r"^>\s?", "", m.group(1), flags=re.M).strip() if m else None


def is_lecture(path, fm):
    return "Lectures" in path.replace(os.sep, "/").split("/")[:-1] or has_tag(fm, "lecture")


def has_example(text):
    return bool(re.search(r"^>\s*\[!example\]", text, re.M | re.I) or re.search(r"^#{2,4}\s+.*example", text, re.M | re.I))


def read_vault(root):
    notes, files = {}, set()
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x.lower() not in SKIP_DIRS]
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), root)
            files.add(key(f))
            files.add(key(os.path.splitext(f)[0]))
            files.add(key(rel))
            if f.lower().endswith(".md") and not f.startswith("."):  # .vault-progress.md is state, not a note
                with open(os.path.join(d, f), encoding="utf-8-sig", errors="replace") as fh:
                    notes[rel] = fh.read()
    return notes, files


def source_notes(root):
    """Extract file name -> the note it declares with a 'note: [[...]]' line."""
    out = {}
    folder = os.path.join(root, ".vaultcraft", "extract")
    if not os.path.isdir(folder):
        return out
    for f in sorted(os.listdir(folder)):
        if f.endswith(".md"):
            with open(os.path.join(folder, f), encoding="utf-8-sig", errors="replace") as fh:
                m = re.search(r"^note:\s*\[\[([^\]|#]+)", fh.read(), re.M)
            if m:
                out[f] = m.group(1).strip()
    return out


def named_items(root):
    """Items listed under '## Named items' in the extraction files."""
    items = []
    folder = os.path.join(root, ".vaultcraft", "extract")
    if not os.path.isdir(folder):
        return items
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".md"):
            continue
        with open(os.path.join(folder, f), encoding="utf-8-sig", errors="replace") as fh:
            section = re.search(r"^## Named items\s*\n(.*?)(?=^## |\Z)", fh.read(), re.M | re.S)
        for line in (section.group(1).splitlines() if section else []):
            # Bulleted or bare lines both count; headings and blank lines do not.
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            bold = re.match(r"\s*(?:[-*]\s+)?\*\*(.+?)\*\*", line)  # "- **Term**: explanation"
            m = bold or re.match(r"\s*(?:[-*]\s+)?(.+?)(?:\s+[(—-]\s*(?:slides?\b|pages?\b|pp?\.|cells?\b).*)?$", line, re.I)
            if m:
                items.append((m.group(1).strip().strip("*`"), f))
    return items


def plain(text):
    """Unicode, quote-mark and whitespace differences removed; a hyphen at a line break becomes a marker,
    because only the reader knows whether it splits a word or belongs to a compound."""
    text = unicodedata.normalize("NFC", text)
    text = re.sub("[\u201c\u201d\u201e\u201f]", '"', re.sub("[\u2018\u2019\u201a\u201b]", "'", text))
    text = re.sub(r"(?<=[^\W\d_])[-\u00ad][ \t]*\r?\n\s*(?=[^\W\d_])", LINE_BREAK_HYPHEN, text)
    return re.sub(r"\s+", " ", text).strip()


def in_source(quote, source):
    """The quote is in the source, and does not start or end inside a word, compound or number."""
    hyphens = {LINE_BREAK_HYPHEN: f"[-{LINE_BREAK_HYPHEN}]?", "-": f"[-{LINE_BREAK_HYPHEN}]"}
    body = f"{LINE_BREAK_HYPHEN}?".join(hyphens.get(c, re.escape(c)) for c in quote)
    head = r"(?<![\w\0-])(?<!\d[.,])" if quote[0].isalnum() else ""
    tail = r"(?![\w\0]|-\w|[.,]\d)" if quote[-1].isalnum() else ""
    return bool(re.search(head + body + tail, source))


def extracts(root):
    """Extract key -> (whole text, {(kind, number): text}); no positions when it has no position headings."""
    out = {}
    folder = os.path.join(root, ".vaultcraft", "extract")
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not f.endswith(".md"):
            continue
        with open(os.path.join(folder, f), encoding="utf-8-sig", errors="replace") as fh:
            text = fh.read()
        marks = list(POSITION_RE.finditer(text))
        parts = {}
        for m, end in zip(marks, [n.start() for n in marks[1:]] + [len(text)]):
            if m.group(1):
                at = (m.group(1).lower(), int(m.group(2)))
                parts[at] = f"{parts.get(at, '')} {plain(text[m.end():end])}"
        out[key(base_name(f))] = (plain(text), parts)
    return out


def evidence(text):
    """(citation, quoted text) of every `> [!evidence]` callout outside code blocks."""
    out, inside = [], False
    for line in re.sub(r"^```.*?^```", "", text, flags=re.M | re.S).splitlines():
        m = re.match(r"\s*>(.*)", line)
        title = EVIDENCE_RE.match(m.group(1)) if m else None
        if title:
            out.append((title.group(1).strip(), []))
        elif m and inside:
            out[-1][1].append(m.group(1))
        inside = bool(title or (m and inside))
    return [(cited, plain("\n".join(lines))) for cited, lines in out]


def evidence_problem(cited, quote, sources):
    m = CITATION_RE.fullmatch(cited)
    whole = sources.get(key(base_name(cited)))  # a file name may itself end in ", page 3"
    text, parts = whole or (sources.get(key(base_name(m.group(1)))) if m else None) or (None, None)
    if text is None:
        return "no such extract file"
    if parts:
        if whole or not m:
            return "slide, page or cell missing"
        text = parts.get((m.group(2).lower(), int(m.group(3))))
        if text is None:
            return "no such slide, page or cell in the extract"
    return None if quote and in_source(quote, text) else "text not found there"


def keep_out(root):
    """(line number, pattern) for each phrase in .vaultcraft/keep-out.txt; `_` and line breaks end a word."""
    path = os.path.join(root, ".vaultcraft", "keep-out.txt")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        phrases = [unicodedata.normalize("NFC", line).split() for line in fh]
    return [(n, re.compile(r"(?<![^\W_])" + r"[\s>]+".join(map(re.escape, words)) + r"(?![^\W_])", re.I))
            for n, words in enumerate(phrases, 1) if words]


def masked(name, phrases):
    """The name with every phrase as ***; overlapping phrases are hidden as one, so no part is left over."""
    hidden = {i for _, pattern in phrases for m in pattern.finditer(name) for i in range(*m.span())}
    return "".join("***" if i in hidden and i - 1 not in hidden else c for i, c in enumerate(name)
                   if i not in hidden or i - 1 not in hidden)


def keep_out_hits(root, notes):
    """Note and line number only: the phrase is never printed, so it is masked in file names too."""
    phrases, hits = keep_out(root), []
    for path in sorted(notes):
        name, text = (unicodedata.normalize("NFC", x) for x in (path, notes[path]))
        hits += [f"{masked(name, phrases)} (keep-out.txt line {n})"
                 for n, pattern in phrases if pattern.search(name) or pattern.search(text)]
    return hits


def check(root):
    notes, files = read_vault(root)
    paths = sorted(notes)
    # Two notes can share a name in different folders; both checks resolve to the first path.
    by_key, alias_keys, path_keys = {}, {}, {}
    for p in paths:
        by_key.setdefault(key(base_name(p)), p)
        path_keys[key(p[:-3].replace(os.sep, "/"))] = p
    for p in paths:
        for a in aliases(frontmatter(notes[p])):
            alias_keys.setdefault(key(a), p)

    # Letters, marks and digits of every script stay; punctuation, symbols and spaces drop out.
    norm = lambda s: "".join(c for c in key(s) if unicodedata.category(c)[0] in "LMN")
    norm_keys = {}
    for k, p in list(by_key.items()) + list(alias_keys.items()):
        if norm(k):
            norm_keys.setdefault(norm(k), p)

    def resolve(raw, loose=False):
        """Find a note the way Obsidian does: by name, path or alias.
        loose also ignores punctuation; only for names copied from extracts, never for links."""
        raw = raw.rstrip("\\").strip()
        hit = path_keys.get(key(re.sub(r"\.md$", "", raw, flags=re.I))) or by_key.get(key(base_name(raw))) or alias_keys.get(key(raw))
        return hit or (norm_keys.get(norm(base_name(raw))) if loose and norm(base_name(raw)) else None)

    inbound = {p: 0 for p in paths}
    inbound_from = {p: set() for p in paths}
    outbound = {}
    broken = []
    for path in paths:
        linked, seen = set(), set()
        for embed, raw in LINK_RE.findall(strip_code(notes[path])):
            raw = raw.rstrip("\\").strip()
            target = resolve(raw)
            if target:
                if target != path:
                    linked.add(target)
            elif key(raw) not in files and key(os.path.basename(raw)) not in files and raw not in seen:
                seen.add(raw)
                broken.append({"note": path, "target": raw})
        outbound[path] = linked
        for t in linked:
            inbound[t] += 1
            inbound_from[t].add(path)

    orphans = [base_name(p) for p, c in inbound.items() if c == 0 and key(base_name(p)) not in NAV_NOTES]
    gaps = {"missing_definition": [], "long_definition": [], "missing_example": [], "under_2_links": [], "lecture_misses_concept": [], "missing_visual": []}
    for path in paths:
        text = notes[path]
        fm = frontmatter(text)
        if (is_concept(fm) or is_lecture(path, fm)) and not VISUAL_RE.search(text):
            gaps["missing_visual"].append(base_name(path))
        if not is_concept(fm):
            continue
        name = base_name(path)
        d = definition(text)
        if d is None:
            gaps["missing_definition"].append(name)
        elif len(d) > DEFINITION_MAX:
            gaps["long_definition"].append(name)
        if not has_example(text):
            gaps["missing_example"].append(name)
        if len(outbound[path]) < 2:
            gaps["under_2_links"].append(name)
        m = re.search(r"^source:\s*[\"']?\[\[([^\]|#]+)", fm, re.M)
        lecture = resolve(m.group(1)) if m else None
        if lecture and path not in outbound.get(lecture, set()):
            gaps["lecture_misses_concept"].append(f"{base_name(lecture)} -> {name}")

    known = set(by_key) | set(alias_keys)
    known_norm = {norm(k) for k in known} - {""}
    uncovered = [f"{item} ({src})" for item, src in named_items(root)
                 if key(item) not in known and (not norm(item) or norm(item) not in known_norm)]

    # Sources: a lecture/lab/paper note needs a real (non-navigation) inbound link, and
    # every note an extract names must link back to that extract's source note.
    declared = source_notes(root)
    source_paths = {resolve(n, loose=True) for n in declared.values()} - {None}
    # A folder note ("Lectures/Lectures.md") is an index, not a source note.
    source_paths |= {p for p in paths if is_lecture(p, frontmatter(notes[p]))
                     and key(base_name(p)) != key(os.path.basename(os.path.dirname(p)))}
    is_nav = lambda p: key(base_name(p)) in NAV_NOTES
    source_unlinked = [base_name(p) for p in sorted(source_paths)
                       if not any(not is_nav(q) for q in inbound_from[p])]
    extract_files = sorted({src for _, src in named_items(root)})
    without_note = [f for f in extract_files if f not in declared]
    # An extract that names a note which does not exist is not reconciled either.
    without_note += [f"{f} -> [[{n}]] (note missing)" for f, n in sorted(declared.items()) if not resolve(n, loose=True)]
    stale = set()
    for item, src in named_items(root):
        target = declared.get(src)
        s_path = resolve(target, loose=True) if target else None
        n_path = resolve(item, loose=True)
        if s_path and n_path and n_path != s_path and s_path not in outbound[n_path]:
            stale.add(f"{base_name(n_path)} -> {base_name(s_path)}")

    sources = extracts(root)
    unproven = []
    for p in paths:
        for cited, quote in evidence(notes[p]):
            problem = evidence_problem(cited, quote, sources)
            if problem:
                unproven.append(f"{base_name(p)} -> {cited or '(no source)'}: {problem}")

    result = {
        "notes": len(notes),
        "coverage_missing": uncovered,
        "broken_links": broken,
        "orphan_notes": orphans,
        **gaps,
        "source_unlinked": source_unlinked,
        "extract_without_note": without_note,
        "stale_note": sorted(stale),
        "quote_not_in_source": unproven,
        "keep_out_hit": keep_out_hits(root, notes),
    }
    result["no_notes"] = [] if notes else ["the vault has no notes yet"]
    result["done"] = not any(v for k, v in result.items() if isinstance(v, list))
    return result


def report(r):
    rows = [(k, len(v)) for k, v in r.items() if isinstance(v, list)]
    lines = [f"Goal check: {r['notes']} notes - {'DONE' if r['done'] else 'NOT DONE'}"]
    lines += [f"  {k.replace('_', ' '):<24}{n}" for k, n in rows]
    for k, v in r.items():
        if isinstance(v, list) and v:
            lines.append(f"{k}:")
            lines += [f"  - {json.dumps(x, ensure_ascii=False) if isinstance(x, dict) else x}" for x in v[:LIST_CAP]]
    return "\n".join(lines)


def main(argv):
    if len(argv) < 2 or not os.path.isdir(argv[1]):
        print("usage: check_vault.py <vault> [--json]", file=sys.stderr)
        return 2
    r = check(argv[1])
    print(json.dumps(r, ensure_ascii=False, indent=1) if "--json" in argv else report(r))
    return 0 if r["done"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
