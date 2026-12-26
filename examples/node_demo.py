"""Generate real reports for a toy implementation using Node.js 24. No network."""
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

reports = Path(__file__).resolve().parent
before = "module.exports = x => x === '' ? NaN : Number(x);"
after = "module.exports = x => Number(x) || 10;"
good = "module.exports = x => x === '' ? 10 : Number(x);"
shared = """const test = require('node:test');
const assert = require('node:assert/strict');
const limit = require('./limit.cjs');
test('valid_input', () => assert.equal(limit('42'),42));
"""
old = "test('preserve_zero', () => assert.equal(limit('0'),0));"
new = "test('empty_input', () => assert.equal(limit(''),10));"
with TemporaryDirectory() as temp:
    root = Path(temp)
    for cell, code, tests, expected in [
        ("baseline", before, old, 0), ("replay", before, new, 1),
        ("compat", after, old, 1), ("candidate", after, new, 0),
        ("good_replay", before, old + new, 1), ("good_compat", good, old, 0),
        ("good_candidate", good, old + new, 0)
    ]:
        (root / 'limit.cjs').write_text(code, encoding='utf-8')
        (root / 'limit.test.cjs').write_text(shared + tests, encoding='utf-8')
        run = subprocess.run(['node', '--test', '--test-reporter=junit', 'limit.test.cjs'],
                             cwd=root, stdout=subprocess.PIPE, timeout=30)
        if run.returncode != expected:
            raise RuntimeError(cell)
        (reports / (cell + '.xml')).write_bytes(run.stdout.replace(str(root).encode(), b'example'))
