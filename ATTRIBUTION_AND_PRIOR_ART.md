# Attribution and Prior Art

`prompt-diff-linter` is released under the [MIT License](LICENSE) by Amarel Taylor Scott.

## Technical Prior Art

- **Prompt Regression Testing & Contract Diffing**: Draws on software schema-compatibility testing (GraphQL/OpenAPI breaking-change linters) and LLM prompt-versioning practices (`promptfoo`, LangSmith prompt hubs), distilled into a zero-dependency single-file Python stdlib linter for CI pipelines.
- **Duplicate Block Detection**: Uses normalized contiguous-line hashing inspired by static code duplication detectors (`jscpd`, `PMD CPD`) scoped to multi-line system prompt instructions.

## Licensing

All code and documentation in this repository are original MIT-licensed work with zero runtime dependencies.
