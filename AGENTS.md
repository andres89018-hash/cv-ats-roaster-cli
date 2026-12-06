# AGENTS.md

- **Stack**: Python >=3.9, stdlib only (0 external deps).
- **Layout**: `src/cvroast/` (`auditor.py`, `prompt_builder.py`, `cli.py`, `__main__.py`), `tests/test_cvroast.py`, `examples/`.
- **CLI**: `cvroast audit --cv <file> --jd <file> [--json] [--fail-below <score>]` | `cvroast prompt --cv <file> --jd <file>`.
- **Tests**: `PYTHONPATH=src python -m unittest discover -s tests -v`
- **Rules**: Keep 0 external dependencies; enforce anti-fabrication rules in prompt output (never invent experience or metrics).
