# Contributing to PatchQuadrant

Pick a [good first issue](https://github.com/sandeepbandk/patchquadrant/labels/good%20first%20issue) and comment with your approach. A small documentation fix or a single synthetic test case is welcome.

## Local setup

Use Python 3.10 or later. From the repository root on macOS or Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
```

On Windows use `py -m venv .venv` and activate with `.venv\Scripts\Activate.ps1` in PowerShell.

## Submit a change

1. Fork the repository and work on a short-lived branch. Link the issue in your pull request.
2. For behavior changes, add a failing example first. State the observed and expected verdict, runner version and reproduction command.
3. Keep report parsing offline. Avoid new runtime dependencies. Preserve CLI exit codes or document any proposed breaking change.
4. Run the tests and the relevant [examples](examples/README.md). Describe false positives, edge cases and limitations.
5. Use synthetic identifiers. Do not submit proprietary code, real test logs, credentials or customer data. Check XML attributes and failure messages for private paths.

By contributing, you agree to license the contribution under the [MIT license](LICENSE).
