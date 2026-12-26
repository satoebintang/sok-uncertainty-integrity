#!/usr/bin/env python3
"""Checks Markdown math hygiene and LaTeX markdown-leak hygiene across the repo.

Enforces locked Markdown/LaTeX math hygiene:
  1. No custom macros from manuscript/macros.tex or manuscript/main.tex appear
     outside code fences / inline backticks in any .md file (they break KaTeX,
     MathJax, Obsidian, and GitHub rendering).
  2. No unmatched '$' math delimiters appear in any .md file.
  3. No stray markdown '**' or single backticks appear inside active lines of
     manuscript/**/*.tex.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_custom_macros() -> list[str]:
    names: set[str] = set()
    for rel in ("manuscript/macros.tex", "manuscript/main.tex"):
        p = ROOT / rel
        if p.exists():
            text = p.read_text(encoding="utf-8")
            names.update(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", text))
    return sorted(names)


def strip_inline_code(line: str) -> str:
    return re.sub(r"`[^`]*`", "", line)


def main():
    macros = load_custom_macros()
    macro_pat = re.compile(r"\\(" + "|".join(macros) + r")(?![A-Za-z])") if macros else None
    errors: list[str] = []

    # 1 & 2: Check all .md files outside .git/.venv/.browser_env
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts or ".venv" in md.parts or ".browser_env" in md.parts:
            continue
        in_fence = False
        for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            no_code = strip_inline_code(line)
            if macro_pat:
                bad = sorted(set(macro_pat.findall(no_code)))
                if bad:
                    errors.append(
                        f"{md.relative_to(ROOT)}:{lineno}: custom .tex macro(s) in Markdown: "
                        + ", ".join(f"\\{m}" for m in bad)
                    )
            no_esc = no_code.replace(r"\$", "").replace("$$", "")
            if no_esc.count("$") % 2 == 1:
                errors.append(f"{md.relative_to(ROOT)}:{lineno}: unmatched '$' delimiter")

    # 3: Check active LaTeX lines in manuscript/**/*.tex for markdown leaks
    ms_dir = ROOT / "manuscript"
    if ms_dir.exists():
        for tex in sorted(ms_dir.rglob("*.tex")):
            for lineno, line in enumerate(tex.read_text(encoding="utf-8").splitlines(), 1):
                clean = re.split(r"(?<!\\)%", line, maxsplit=1)[0]
                if "**" in clean:
                    errors.append(f"{tex.relative_to(ROOT)}:{lineno}: markdown '**' leak in .tex")
                # Allow LaTeX opening quotes `` and single closing quote '; flag inline `code`
                if re.search(r"(?<!`)`(?!`)", clean):
                    errors.append(f"{tex.relative_to(ROOT)}:{lineno}: markdown backtick '`' leak in .tex")

    if errors:
        print("MARKDOWN/LATEX HYGIENE FAILED:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print(f"OK: Checked Markdown math ({len(macros)} custom macros banned outside code spans) and .tex leaks.")


if __name__ == "__main__":
    main()
