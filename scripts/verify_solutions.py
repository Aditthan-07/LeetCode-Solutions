"""Verify LeetCode-Solutions archive integrity, brace structure, and README links."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\[Code\]\(([^)]+)\)")


def check_balanced_braces(text: str, ext: str) -> bool:
    if ext not in {".cpp", ".java"}:
        return bool(text.strip())
    depth = 0
    in_str: str | None = None
    in_line_comment = False
    in_block_comment = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
        elif in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 1
        elif in_str:
            if ch == "\\":
                i += 1
            elif ch == in_str:
                in_str = None
        else:
            if ch == "/" and nxt == "/":
                in_line_comment = True
                i += 1
            elif ch == "/" and nxt == "*":
                in_block_comment = True
                i += 1
            elif ch in {'"', "'"}:
                in_str = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    return False
        i += 1
    return depth == 0


def main() -> int:
    errors: list[str] = []
    solution_files = [
        p
        for folder in ("cpp", "java", "mysql")
        for p in sorted((ROOT / folder).rglob("*"))
        if p.is_file()
    ]
    if not solution_files:
        print("ERROR: No solution files found under cpp/, java/, or mysql/.")
        return 1

    for path in solution_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            errors.append(f"{path.relative_to(ROOT)}: empty solution file")
            continue
        if not check_balanced_braces(text, path.suffix.lower()):
            errors.append(f"{path.relative_to(ROOT)}: unbalanced braces")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_links = LINK_RE.findall(readme)
    for rel in readme_links:
        if not (ROOT / rel).is_file():
            errors.append(f"README.md: broken link '{rel}'")

    if errors:
        for err in errors[:20]:
            print(f"ERROR: {err}")
        if len(errors) > 20:
            print(f"... and {len(errors) - 20} more errors")
        return 1

    print(
        f"Verified {len(solution_files)} solution files and {len(readme_links)} README index links cleanly."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
