---
name: prompt-diff-linter
description: Pure-stdlib Python CLI and library comparing prompt template versions for added/removed placeholders, duplicate multi-line sections, and token budget overruns, calibrated on 0-100 analog confidence (70% default usable floor).
---

# prompt-diff-linter

Use this skill during prompt engineering reviews and CI pull requests to detect silent placeholder schema breaks (`{name}` / `{{name}}`), copy-pasted duplicate prompt blocks, and token budget regressions with zero third-party dependencies.

## Core Symbols & CLI

- `extract_placeholders(text)` & `diff_templates(old_text, new_text)`: Computes `added`, `removed`, `common`, `old`, and `new` placeholder sets.
- `find_duplicate_sections(text, min_lines=2, ...)`: Flags repeated contiguous non-empty blocks with 1-based line offsets.
- `estimate_tokens(text)` & `check_budget(text, budget)`: Checks template word-count budget compliance.
- `lint_template(old_text, new_text, budget=None, ...)`: Runs full regression audit returning structured `issues`, `placeholder_diff`, `budget`, and `duplicates`.
- CLI usage:
  - `python3 prompt_diff_linter.py old.txt new.txt --budget 200 --min-duplicate-lines 3`

## 0-100 Analog Confidence Calibration

Express prompt-revision regression risk on continuous `0-100` analog levels (`confidence_0_100`, `signal_strength_0_100`, `contention_0_100`) calibrated against the **`70%` (`70/100`) Default Usable Confidence** floor:

- Revisions with preserved placeholder contracts (`0` added/removed mismatches), `0` duplicate blocks, and compliant token budgets stay above `70/100` release confidence.
- Removed required placeholders or budget overruns elevate `contention_0_100` and pull deployment confidence below `70/100` until callers confirm schema updates.

## Verification Workflow

```bash
python3 -m py_compile prompt_diff_linter.py test_prompt_diff_linter.py
python3 -m pytest -q test_prompt_diff_linter.py
```

## Related Ecosystem

- Free Zero-API Computer-Use Onboarding & Pre-Click 70% Confidence Co-Pilot: https://teleionlabs.com/computer-use
- Local documentation index: [README.md](README.md), [llms.txt](llms.txt), [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
