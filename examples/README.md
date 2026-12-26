# Reproduce the zero-input regression

Run these commands from the repository root with PatchQuadrant installed. The XML files are included, so neither Node.js nor pytest is required to compare them.

| Input | Original | Broken fix | Correct fix |
| --- | --- | --- | --- |
| Empty string | Invalid | 10 | 10 |
| "0" | 0 | 10 | 0 |
| "42" | 42 | 42 | 42 |

## Node.js reports

```sh
patchquadrant --baseline examples/baseline.xml --replay examples/replay.xml --compat examples/compat.xml --candidate examples/candidate.xml
```

Expected **BLOCK**, exit 1. The proposed tests pass while the original zero test regresses.

```sh
patchquadrant --baseline examples/baseline.xml --replay examples/good_replay.xml --compat examples/good_compat.xml --candidate examples/good_candidate.xml --expect test empty_input --json
```

Expected **SUPPORTED**, exit 0. Try replacing `empty_input` with `another_bug` for **REVIEW**, exit 3.

## Python unittest reports

```sh
patchquadrant --baseline examples/python_baseline.xml --replay examples/python_replay.xml --compat examples/python_compat.xml --candidate examples/python_candidate.xml --json
```

Expected **BLOCK**, exit 1. The Python demonstration uses a minimal XML writer around unittest.

## Regenerate locally

Run `python examples/python_demo.py` or, with Node.js 24 available, `python examples/node_demo.py`. These overwrite the corresponding XML fixtures. Node timings and stack traces can vary by runtime. Inspect generated data before committing it.
