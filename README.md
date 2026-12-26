# PatchQuadrant

[![PyPI version](https://img.shields.io/pypi/v/patchquadrant.svg)](https://pypi.org/project/patchquadrant/)
[![PyPI downloads per month](https://img.shields.io/pypi/dm/patchquadrant.svg)](https://pypistats.org/packages/patchquadrant)
[![Tests](https://github.com/sandeepbandk/patchquadrant/actions/workflows/tests.yml/badge.svg)](https://github.com/sandeepbandk/patchquadrant/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://pypi.org/project/patchquadrant/)
[![License](https://img.shields.io/badge/license-MIT-087768.svg)](LICENSE)

**An AI agent changed the code and the tests. What would the original tests say?**

PatchQuadrant compares four JUnit XML reports to check whether a proposed fix reproduces the bug and preserves behavior covered by existing tests. It runs offline with Python 3.10+ and has no runtime dependencies.

[Quickstart](#quickstart) · [How it works](#how-it-works) · [Examples](examples/README.md) · [Release notes](CHANGELOG.md) · [First contributions](https://github.com/sandeepbandk/patchquadrant/labels/good%20first%20issue)

> Download statistics depend on PyPI Stats. A new package may show “package not found” until its first statistics are indexed.

## Quickstart

In a Python virtual environment, run these commands individually.

```sh
python -m pip install patchquadrant==0.1.0a1
patchquadrant --demo
```

The demo intentionally returns exit code **1**. The agent fixed empty input but turned a valid zero into 10. Its edited suite also dropped the test that protected zero.

```text
BLOCK | failure-to-pass transitions: 1
 - ["", "empty_input"] failure_to_pass
 - ["", "preserve_zero"] original_test_regressed, lost_or_renamed_check
```

The same issue can occur in a human-written patch. The analyzer evaluates test outcomes regardless of authorship.

## How it works

Your test runner produces four reports. Keep the environment, fixtures and selection of tests consistent within each suite.

| | Original tests | Proposed tests |
| --- | --- | --- |
| **Original code** | Baseline · 2 pass | Replay · empty input fails |
| **Proposed code** | Compatibility · zero fails | Candidate · 2 pass |

```mermaid
flowchart TD
    A["Original code"] --> B["Original tests"]
    A --> C["Proposed tests"]
    D["Proposed code"] --> E["Original tests"]
    D --> F["Proposed tests"]
    B -->|baseline.xml| G["PatchQuadrant"]
    C -->|replay.xml| G
    E -->|compat.xml| G
    F -->|candidate.xml| G
    G --> H["Findings and exit code"]
```

Compare baseline with compatibility to find regressions. Compare replay with candidate to see which proposed tests failed before the patch and passed afterward. PatchQuadrant consumes the reports. Your CI system prepares the checkouts and runs the tests.

### Run the corrected example

After installing the package, clone this repository to access the reports.

```sh
git clone https://github.com/sandeepbandk/patchquadrant.git
cd patchquadrant
patchquadrant --baseline examples/baseline.xml \
  --replay examples/good_replay.xml \
  --compat examples/good_compat.xml \
  --candidate examples/good_candidate.xml \
  --expect test empty_input --json
```

Expected result **SUPPORTED** with one transition and exit code 0. The corrected implementation preserves zero. Change the required name to `another_bug` and the verdict becomes **REVIEW**.

## Decision path

```mermaid
flowchart TD
    A["Read and validate XML"] --> B{"Usable reports?"}
    B -->|No| E["ERROR · 2"]
    B -->|Yes| C["Match test identities and compare runs"]
    C --> D{"Candidate failure or original regression?"}
    D -->|Yes| F["BLOCK · 1"]
    D -->|No| G{"Required transitions present and no warnings?"}
    G -->|No| H["REVIEW · 3"]
    G -->|Yes| I["SUPPORTED · 0"]
```

| Verdict | Reviewer action |
| --- | --- |
| SUPPORTED | Inspect the failing assertion and confirm that it matches the reported bug. |
| BLOCK | Investigate a failed candidate test or an original passing test that now fails or errors. |
| ERROR | Fix missing inputs, invalid XML, ambiguous identities or unsupported report formats. |
| REVIEW | Check missing coverage, skips, changed discovery, unstable runs or insufficient evidence. |

## Integrate with an AI coding workflow

1. Name the expected regression test before asking the agent to edit code. Preserve the original tests independently.
2. Ask for separable test and implementation changes. Use isolated CI jobs without production secrets. Capture reports even if replay fails.
3. Run the comparison with `--expect CLASS NAME` for each required reproducer. Use `""` for an absent classname. Repeat a report flag for independent full reruns of a cell, never for shards.
4. Use `--json` to store structured results. The states in each finding follow the order in `cells`. Keep normal CI and code review in place.

### Limits

- The alpha accepts a UTF-8 JUnit subset up to 16 MiB per file. Each trimmed classname and name pair must be unique within a report. Standard failure, error and skipped children are supported. Normalize unsupported extensions first.
- A changed name may look like a lost check. A transition alone cannot establish why an assertion failed. The tool cannot detect every weakened assertion, validate report provenance or prove correctness.
- Use trusted reports. Names and identifiers can contain sensitive data. Redact them before publishing any output.
- For inseparable code and test changes, flag the comparison as unavailable. Do not manufacture the missing reports.

## Contribute

Start with [the contributor guide](CONTRIBUTING.md) or open a [small, reproducible issue](https://github.com/sandeepbandk/patchquadrant/issues/new). The [test workflow](.github/workflows/tests.yml) checks the package on pushes and pull requests.

[MIT license](LICENSE) · Maintained by [Sandeep Bandakinddi](https://github.com/sandeepbandk)
