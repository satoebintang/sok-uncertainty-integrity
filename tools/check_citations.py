#!/usr/bin/env python3
r'''Checks that every \cite{...} key in manuscript/ exists in manuscript/references.bib.'''

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUSCRIPT_DIR = ROOT / "manuscript"
BIB_PATH = MANUSCRIPT_DIR / "references.bib"

def main():
    bib_keys = set(re.findall(r"@\w+\{([^,]+),", BIB_PATH.read_text(encoding="utf-8")))
    missing = []
    for tex_file in MANUSCRIPT_DIR.rglob("*.tex"):
        text = tex_file.read_text(encoding="utf-8")
        lines = [re.split(r"(?<!\\)%", line, maxsplit=1)[0] for line in text.splitlines()]
        clean = "\n".join(lines)
        for match in re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", clean):
            for key in [k.strip() for k in match.split(",")]:
                if key not in bib_keys:
                    missing.append((tex_file.relative_to(ROOT), key))
    if missing:
        print("MISSING CITATIONS:")
        for path, key in missing:
            print(f"  - {path}: '{key}' not in references.bib")
        sys.exit(1)
    print("OK: All active \\cite{} keys exist in references.bib.")

if __name__ == "__main__":
    main()
