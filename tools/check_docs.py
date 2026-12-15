#!/usr/bin/env python3
"""Fail on broken relative links and on dashes used as punctuation in Markdown."""

import re
import sys
from pathlib import Path

LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
DASH = re.compile(chr(0x2013) + "|" + chr(0x2014))  # en and em dash


def main():
    problems = []
    for file in sorted(Path().rglob("*.md")):
        if ".git" in file.parts:
            continue
        text = file.read_text(encoding="utf-8")
        for number, line in enumerate(text.splitlines(), 1):
            if DASH.search(line):
                problems.append(f"{file}:{number}: en or em dash")
            for target in LINK.findall(line):
                if "://" not in target and not (file.parent / target).exists():
                    problems.append(f"{file}:{number}: broken link {target}")
    print("\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
