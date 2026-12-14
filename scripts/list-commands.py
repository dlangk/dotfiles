#!/usr/bin/env python3
"""SessionStart hook: print the custom /commands available in Daniel's setup.

Scans ~/.claude/skills/*/SKILL.md, pulls each skill's name + a one-line summary
(the first sentence of its description), and emits a Claude Code SessionStart
hook JSON payload so the list shows in the UI and is injected into context.
"""
import glob
import json
import os
import re

SKILLS_DIR = os.path.expanduser("~/.claude/skills")


def frontmatter(path):
    """Return (name, description) from a SKILL.md YAML frontmatter block."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return None, None
    block = m.group(1)
    name = re.search(r"^name:\s*(.+)$", block, re.MULTILINE)
    desc = re.search(r"^description:\s*(.+)$", block, re.MULTILINE)
    return (name.group(1).strip() if name else None,
            desc.group(1).strip() if desc else None)


def summarize(desc, limit=60):
    """First sentence, capped at `limit` chars on a word boundary."""
    desc = re.split(r"\s+(?:Verbs?|Targets?|Triggers?)\b", desc)[0]
    desc = re.split(r"(?<=[.!?])\s", desc)[0]
    desc = desc.rstrip(". ").strip()
    if len(desc) <= limit:
        return desc
    truncated = desc[:limit - 1]
    if " " in truncated:
        truncated = truncated[:truncated.rindex(" ")]
    return truncated.rstrip(",.;:— ") + "…"


def main():
    skills = []
    for path in sorted(glob.glob(os.path.join(SKILLS_DIR, "*", "SKILL.md"))):
        name, desc = frontmatter(path)
        if name and desc:
            skills.append((name, summarize(desc)))

    if not skills:
        return

    width = max(len(name) for name, _ in skills)
    lines = ["Available commands in ~/dotfiles:"]
    lines += [f"  /{name:<{width}}  — {desc}" for name, desc in skills]
    listing = "\n".join(lines)

    print(json.dumps({
        "systemMessage": listing,
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": listing,
        },
    }))


if __name__ == "__main__":
    main()
