# Prompt Diff & Template Linter

A tiny, dependency-free Python tool for comparing prompt templates. It detects
added/removed placeholders, repeated sections, and templates that exceed a
configurable token budget.

## Features

- **Placeholder diff** - compares `{name}` / `{{name}}` placeholders between
  two templates.
- **Duplicate section detection** - flags repeated multi-line blocks.
- **Token budget check** - warns when a template exceeds a configurable word
  budget.
- **Standard library only** - no third-party dependencies.

## Install

No installation required. Just clone/copy the directory and run:

```bash
python3 prompt_diff_linter.py old.txt new.txt
```

## Usage

### As a CLI

```bash
python3 prompt_diff_linter.py old_system_prompt.txt new_system_prompt.txt
python3 prompt_diff_linter.py old.txt new.txt --budget 200
python3 prompt_diff_linter.py old.txt new.txt --min-duplicate-lines 3
```

### As a library

```python
import prompt_diff_linter as pdl

old = "You are {role}. Respond to {user}."
new = "You are {role}. Respond to {customer} with {tone}."

report = pdl.lint_template(old, new, budget=20)
for issue in report["issues"]:
    print(issue)
```

## Example output

```text
Issues found:
  - Added placeholders: customer, tone
  - Removed placeholders: user
  - Token budget exceeded by 5 (budget=20, usage=25)

Placeholder diff: {...}
New template budget: {...}
Duplicate sections: 0
```

## Tests

```bash
python3 -m pytest -q
python3 -m unittest discover
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Related Free Teleion Labs Ecosystem

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator): Pure-stdlib MIT Analog `0-100` Epistemic Org Brain generator (`70%` default usable confidence floor) with `44` CLI subcommands, `15` STDIO/HTTP `/mcp/v1` tools, and Zero-API Computer-Use onboarding.
- [Teleion Labs 0-100 Analog Confidence & Contention Grader](https://teleionlabs.com/grader): Free continuous `0-100` epistemic confidence and contention evaluator.
- [SKILL.md](SKILL.md) | [llms.txt](llms.txt) | [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)

