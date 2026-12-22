#!/usr/bin/env python3
"""Text pipeline step 3: check texts against the don't-list in about-me/voice.md.

Usage: python3 check_text.py <file with the texts> [path to voice.md]
Prints each match with its line. Also counts "anxiety", "panic" and "stress":
these are allowed only where they are the reason (esc), once, so a person decides.
Exit code 1 if a don't-list phrase matched.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve()


def find_voice(arg):
    if arg:
        return pathlib.Path(arg)
    for parent in HERE.parents:
        cand = parent / "about-me" / "voice.md"
        if cand.exists():
            return cand
    sys.exit("voice.md not found: give its path as the second argument")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    voice = find_voice(sys.argv[2] if len(sys.argv) > 2 else None).read_text(encoding="utf-8")
    block = re.search(r"```dont-list\n(.*?)\n```", voice, re.S)
    if not block:
        sys.exit("no dont-list block in voice.md")
    dont = re.compile(block.group(1).strip(), re.I)
    watch = re.compile(r"\b(anxiety|anxious|panic|stress(ed|ful)?)\b", re.I)
    hits = 0
    for n, line in enumerate(text.splitlines(), 1):
        for m in dont.finditer(line):
            hits += 1
            print(f"L{n}: don't-list '{m.group(0)}': {line.strip()[:120]}")
        for m in watch.finditer(line):
            print(f"L{n}: limit word '{m.group(0)}' (only where it is the reason, once): {line.strip()[:120]}")
    print(f"{hits} don't-list match(es)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
