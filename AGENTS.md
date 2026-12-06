# AGENTS.md

## YAML
- Lines in YAML files must not exceed 160 characters (ansible-lint `yaml[line-length]`).
- Wrap long strings with a folded block scalar (`>-`) instead of one long quoted line.
- Before finishing, run `uv run ansible-lint` and fix all findings.
