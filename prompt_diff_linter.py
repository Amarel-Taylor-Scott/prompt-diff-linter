"""Prompt Diff & Template Linter.

A small, dependency-free tool for comparing prompt templates:
  - lists added/removed placeholders
  - detects duplicate sections
  - flags templates that exceed a configurable token budget

Placeholders are detected in `{name}` or `{{name}}` style.
Token budget is estimated by whitespace splitting (configurable).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable


# Placeholders look like {name} or {{name}}.  We capture the inner name.
_PLACEHOLDER_RE = re.compile(r"\{+([A-Za-z_][A-Za-z0-9_]*)\}+")

# Normalise whitespace for duplicate detection.
_WHITESPACE_RE = re.compile(r"\s+")


def extract_placeholders(text: str) -> set[str]:
    """Return the set of placeholder names found in *text*."""
    return set(_PLACEHOLDER_RE.findall(text))


def diff_templates(old_text: str, new_text: str) -> dict:
    """Compare placeholders between two templates.

    Returns a dict with keys:
      - added: placeholders in new_text but not old_text
      - removed: placeholders in old_text but not new_text
      - common: placeholders present in both
      - old: all placeholders in old_text
      - new: all placeholders in new_text
    """
    old_vars = extract_placeholders(old_text)
    new_vars = extract_placeholders(new_text)
    return {
        "added": sorted(new_vars - old_vars),
        "removed": sorted(old_vars - new_vars),
        "common": sorted(old_vars & new_vars),
        "old": sorted(old_vars),
        "new": sorted(new_vars),
    }


def estimate_tokens(text: str) -> int:
    """Return a rough token count.

    Default estimator splits on whitespace.  This is intentionally simple and
    does not require any third-party tokeniser.
    """
    if not text:
        return 0
    return len(text.split())


def check_budget(text: str, budget: int | None) -> dict:
    """Check whether *text* exceeds the token *budget*.

    A *budget* of ``None`` means no limit.
    """
    usage = estimate_tokens(text)
    if budget is None:
        return {"ok": True, "budget": None, "usage": usage, "exceeded_by": 0}
    exceeded_by = max(0, usage - budget)
    return {
        "ok": exceeded_by == 0,
        "budget": budget,
        "usage": usage,
        "exceeded_by": exceeded_by,
    }


def _normalise_section(section: str) -> str:
    """Collapse whitespace and lower-case a section for comparison."""
    return _WHITESPACE_RE.sub(" ", section.strip().lower())


def find_duplicate_sections(
    text: str,
    min_lines: int = 2,
    ignore_case: bool = True,
    ignore_leading_blanks: bool = True,
) -> list[dict]:
    """Find repeated multi-line sections in *text*.

    A section is a contiguous block of *min_lines* non-empty lines.  The
    function returns every distinct repeated section once, with the line
    numbers of its first occurrence and all repeats.

    Result items contain:
      - section: the normalised text of the duplicate block
      - first_line: 1-based line number of the first occurrence
      - occurrences: list of 1-based starting line numbers
    """
    raw_lines = text.splitlines()
    if ignore_leading_blanks:
        lines = [line for line in raw_lines if line.strip()]
    else:
        lines = raw_lines

    if len(lines) < min_lines:
        return []

    seen: dict[str, dict] = {}
    for start in range(len(lines) - min_lines + 1):
        block = "\n".join(lines[start : start + min_lines])
        key = _normalise_section(block) if ignore_case else block.strip()
        if key not in seen:
            seen[key] = {
                "section": key,
                "first_line": start + 1,
                "occurrences": [start + 1],
            }
        else:
            seen[key]["occurrences"].append(start + 1)

    return [info for info in seen.values() if len(info["occurrences"]) > 1]


def lint_template(
    old_text: str,
    new_text: str,
    budget: int | None = None,
    min_duplicate_lines: int = 2,
) -> dict:
    """Run the full linter over a pair of templates.

    Returns a dict with:
      - diff: placeholder diff
      - new_budget: budget check for the new template
      - duplicates: duplicate sections in the new template
      - issues: human-readable summary strings
    """
    diff = diff_templates(old_text, new_text)
    new_budget = check_budget(new_text, budget)
    duplicates = find_duplicate_sections(new_text, min_lines=min_duplicate_lines)

    issues: list[str] = []
    if diff["added"]:
        issues.append(f"Added placeholders: {', '.join(diff['added'])}")
    if diff["removed"]:
        issues.append(f"Removed placeholders: {', '.join(diff['removed'])}")
    if not new_budget["ok"]:
        issues.append(
            f"Token budget exceeded by {new_budget['exceeded_by']} "
            f"(budget={new_budget['budget']}, usage={new_budget['usage']})"
        )
    for dup in duplicates:
        occurrences = ", ".join(str(o) for o in dup["occurrences"])
        issues.append(
            f"Duplicate {min_duplicate_lines}-line section at lines {occurrences}"
        )

    return {
        "diff": diff,
        "new_budget": new_budget,
        "duplicates": duplicates,
        "issues": issues,
    }


def lint_files(
    old_path: str | Path,
    new_path: str | Path,
    budget: int | None = None,
    min_duplicate_lines: int = 2,
) -> dict:
    """Lint a pair of template files."""
    old_path = Path(old_path)
    new_path = Path(new_path)
    return lint_template(
        old_path.read_text(encoding="utf-8"),
        new_path.read_text(encoding="utf-8"),
        budget=budget,
        min_duplicate_lines=min_duplicate_lines,
    )


def main(argv: list[str] | None = None) -> int:
    """Minimal CLI entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Diff and lint prompt templates."
    )
    parser.add_argument("old", help="Path to the older template file")
    parser.add_argument("new", help="Path to the newer template file")
    parser.add_argument(
        "--budget",
        type=int,
        default=None,
        help="Maximum allowed token budget for the new template",
    )
    parser.add_argument(
        "--min-duplicate-lines",
        type=int,
        default=2,
        help="Minimum line count to consider a duplicate section",
    )
    args = parser.parse_args(argv)

    report = lint_files(
        args.old,
        args.new,
        budget=args.budget,
        min_duplicate_lines=args.min_duplicate_lines,
    )

    if report["issues"]:
        print("Issues found:")
        for issue in report["issues"]:
            print(f"  - {issue}")
    else:
        print("No issues found.")

    print(f"\nPlaceholder diff: {report['diff']}")
    print(f"New template budget: {report['new_budget']}")
    print(f"Duplicate sections: {len(report['duplicates'])}")
    return 0 if not report["issues"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
