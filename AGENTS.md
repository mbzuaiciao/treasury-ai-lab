# Treasury AI Lab instructions

- Keep inputs synthetic and explicitly labeled; never connect bank accounts or execute trades.
- Prefer deterministic calculations for amounts, FX conversion, and policy checks. LLMs explain and evaluate evidence, not invent numbers.
- Start with FX exposures by currency and settlement date; no additional modules until the initial experiment is complete.
- Freeze fixtures, baseline, metrics and decision criteria before model evaluation. Preserve negative results.
- Run `python -m unittest discover -s tests` before committing changes. Keep dependencies minimal and never commit credentials.
