# Treasury AI Lab instructions

- Keep inputs synthetic and explicitly labeled; never connect bank accounts or execute trades.
- Prefer deterministic calculations for amounts, FX conversion, and policy checks. LLMs explain and evaluate evidence, not invent numbers.
- Start with FX exposures by currency and settlement date; no additional modules until the initial experiment is complete.
- Freeze fixtures, baseline, metrics and decision criteria before model evaluation. Preserve negative results.
- Run `python -m unittest discover -s tests` before committing changes. Keep dependencies minimal and never commit credentials.

## Working agreements

- Use GitHub issues as the canonical Codex work packages: objective, scope, deliverables, acceptance tests and stopping rule. Read the current issue and repository instructions before editing; inspect the working tree and preserve unrelated changes. Work on an issue-specific branch and open a pull request with results and tests; do not merge without authorization.
- Use uv for Python environment and dependency management when needed. Prefer the standard library. If project metadata is introduced, use a minimal `pyproject.toml`, commit `uv.lock` when generated, and run tests with `uv run python -m unittest discover -s tests`. Do not install unnecessary dependencies.
- Use Astro for the frontend, with original Apple-inspired design principles: clear hierarchy, generous whitespace, restrained colors, accessible typography, responsive layouts and minimal decoration. Build static pages from canonical research outputs; do not duplicate calculations in UI or present synthetic data as live. Use Node package management for Astro, commit its lockfile, and verify the build. No backend, paid services or deployment without separate authorization.
- Keep the frontend and experiments independently reviewable; presentation must not determine scientific outcomes. Never report an unexecuted experiment as a result.
