# Release notes

## [0.1.0a1](https://pypi.org/project/patchquadrant/0.1.0a1/) · 2026-12-26 UTC

First public alpha. Install with `python -m pip install patchquadrant==0.1.0a1`.

- Compare original and proposed test suites against original and proposed implementations.
- Identify original-test regressions, failing candidates, changed discovery, suspicious skips and missing or renamed checks.
- Require specific failure-to-pass transitions with `--expect`. Combine repeated runs and inspect results with `--json`.
- Run the offline demo with `patchquadrant --demo`. It intentionally returns BLOCK.
- Python 3.10+ with no external runtime dependencies. MIT licensed.

The alpha reads existing JUnit reports. It does not create checkouts or execute the code being reviewed. A supported result is evidence for review, not a guarantee of correctness.

The repository includes additional documentation and CLI tests beyond the published archive. The release implementation is unchanged.
