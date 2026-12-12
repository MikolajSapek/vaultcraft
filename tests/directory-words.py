"""Print every line of the Claude directory build that the directory word check would flag (see manifest-test.sh)."""
import re, sys
from pathlib import Path
root = Path(sys.argv[1])
everywhere = r"""\binstall|\bdownload|\bupload|(?<!outgoing-)\blink(s|ed|ing)?\b|\bweb\b|websearch|webfetch|\bfetch|\bbrows(e|er|ing)\b
|\btokens?\b|\b(opus|sonnet|haiku|chatgpt|gpt|codex|cursor|context7|defuddle|wikipedia)\b|\bagent|\bsha(sum|256)|\bunzip|\bglob\b
|(^|[\s`(])--[a-z]|\bfile\.(mtime|ctime|name|folder|infolder|path|size|tags)\b|\b[a-z_]+\.[a-z_]+\(|[a-z0-9]+/obsidian-|\b(file|path):["a-z]|\$\.\.\.|password|secret"""
outside_readme = r"\]\(|<https?:|@|\bhttp|\burls?\b"
hits = []
for f in sorted(root.rglob("*")):
    rel = f.relative_to(root).as_posix()
    if not f.is_file() or rel in ("LICENSE", ".claude-plugin/icon.png"):
        continue
    link_field = re.compile(r'^\s*"(url|homepage|repository|documentationUrl|supportUrl|privacyPolicyUrl|termsOfServiceUrl)": "https://')
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if rel.startswith("agents/") and re.fullmatch(r"model: (haiku|sonnet)", line):
            continue  # the helpers' model field, not prose
        pats = [everywhere.replace("\n", "")]
        if rel == "README.md":
            pats.append(r"<https?:")
        elif not (rel == ".claude-plugin/plugin.json" and link_field.match(line)):
            pats.append(outside_readme)
        for pat in pats:
            m = re.search(pat, line, re.I)
            if m:
                hits.append(f"{root}/{rel}:{n}: [{m.group(0).strip()}] {line.strip()[:120]}")
print("\n".join(hits))
