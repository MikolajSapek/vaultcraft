"""Replace every fenced code block in the Claude directory build with [begin X block] / [end block] markers.

Since vaultcraft is published, any update of a plugin that has code blocks is refused ("Text changed in a plugin with
commands", 0.6.11 and 0.6.12). The markers keep each template readable; SKILL.md tells the model to write them as real
fenced blocks in the notes.
"""
import re
import sys
from pathlib import Path

FENCE = re.compile(r"^(\s*(?:>\s?)*)(`{3,})([\w-]*)\s*$")
INLINE = re.compile(r"`+ ?```([\w-]+) ?`+")
NOTE_ANCHOR = "every note you write is a Markdown file.\n"
NOTE = ("every note you write is a Markdown file. A `[begin X block]` ... `[end block]` pair stands for a fenced code\n"
        "block in language X (three backticks, then X): write it as a real fenced block in the notes.\n")


def unfence(text: str) -> str:
    out, stack = [], []
    for line in text.split("\n"):
        m = FENCE.match(line)
        if m:
            prefix, ticks, lang = m.groups()
            if stack and not lang and len(ticks) >= stack[-1]:
                stack.pop()
                out.append(f"{prefix}[end block]")
            else:
                stack.append(len(ticks))
                out.append(f"{prefix}[begin {lang or 'plain'} block]")
            continue
        out.append(INLINE.sub(r"\1 block", line))
    if stack:
        raise SystemExit(f"unfence: unclosed fence ({len(stack)} open)")
    return "\n".join(out)


def main(root: Path) -> None:
    for f in sorted(root.rglob("*.md")):
        text = f.read_text(encoding="utf-8")
        new = unfence(text)
        if f.name == "SKILL.md":
            if new.count(NOTE_ANCHOR) != 1:
                raise SystemExit("unfence: SKILL.md anchor for the block note changed")
            new = new.replace(NOTE_ANCHOR, NOTE)
        if "```" in new:
            raise SystemExit(f"unfence: backtick fence left in {f}")
        if new != text:
            f.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
