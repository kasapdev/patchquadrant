"""PatchQuadrant: offline regression evidence for AI-assisted changes."""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CELLS = ("baseline", "replay", "compat", "candidate")
EXITS = {"SUPPORTED": 0, "BLOCK": 1, "ERROR": 2, "REVIEW": 3}
MAX_BYTES = 16 * 1024 * 1024


def tag(node):
    return node.tag.rsplit("}", 1)[-1]


def parse(raw):
    """Read the supported UTF-8 subset of JUnit XML. Ignore logs and messages."""
    if len(raw) > MAX_BYTES:
        raise ValueError("report exceeds 16 MiB")
    text = raw.decode("utf-8-sig")
    if "\x00" in text or "<!DOCTYPE" in text or "<!ENTITY" in text:
        raise ValueError("unsupported XML header")
    root = ET.fromstring(text)
    if tag(root) not in ("testsuites", "testsuite"):
        raise ValueError("expected a JUnit report")
    results = {}
    for node in root.iter():
        if tag(node) == "testsuite" and not any(tag(c) == "testcase" for c in node.iter()):
            raise ValueError("empty suite")
        if tag(node) != "testcase":
            continue
        name = node.get("name", "").strip()
        cls = node.get("classname", "").strip()
        if not name or any(not c.isprintable() for c in name + cls):
            raise ValueError("empty name or control characters in identifier")
        key = (cls, name)
        if key in results:
            raise ValueError("ambiguous test identity: duplicate classname and name")
        flags = [tag(c) for c in node if tag(c) not in ("system-out", "system-err", "properties")]
        if set(flags) - {"failure", "error", "skipped"} or len(set(flags)) > 1:
            raise ValueError("unsupported outcome or retry markup")
        for attr in ("failure", "error", "skipped"):
            if attr in node.attrib and attr not in flags:
                raise ValueError("attribute-only outcome requires normalization")
        if "result" in node.attrib and node.get("result") != "completed":
            raise ValueError("unsupported result attribute")
        if node.get("status", "run") not in ("run", "passed", "success"):
            raise ValueError("unsupported status attribute")
        outcome = flags[0] if flags else "pass"
        if node.get("status") in ("passed", "success") and flags:
            raise ValueError("conflicting outcome")
        results[key] = outcome
    if not results:
        raise ValueError("report contains no tests")
    for attr, value in [("tests", len(results)), ("failures", list(results.values()).count("failure")),
                        ("errors", list(results.values()).count("error"))]:
        if root.get(attr) is not None and int(root.get(attr)) != value:
            raise ValueError("inconsistent root " + attr + " count")
    if root.get("skipped") is not None and int(root.get("skipped")) != list(results.values()).count("skipped"):
        raise ValueError("inconsistent skipped count")
    return results


def combine(reports):
    """Combine full repeated runs of one cell. Missing observations are unstable."""
    if not reports:
        raise ValueError("missing report")
    result = {}
    for key in set().union(*reports):
        values = {r.get(key) for r in reports}
        result[key] = values.pop() if len(values) == 1 else "unstable"
    return result


def compare(cells, expected=()):
    b, r, c, h = (cells[name] for name in CELLS)
    if not all((b, r, c, h)):
        raise ValueError("all four cells must contain tests")
    findings = []
    for key in sorted(set(b) | set(r) | set(c) | set(h)):
        old, replay, compat, head = states = [x.get(key, "missing") for x in (b, r, c, h)]
        reasons = []
        if head in ("failure", "error"):
            reasons.append("candidate_failed")
        if old == "pass" and compat in ("failure", "error"):
            reasons.append("original_test_regressed")
        if old == "pass" and compat in ("missing", "skipped"):
            reasons.append("original_check_not_run")
        if old == "pass" and head in ("missing", "skipped"):
            reasons.append("lost_or_renamed_check")
        if "unstable" in states:
            reasons.append("inconsistent_repeats")
        if "error" in (old, replay, compat):
            reasons.append("noncandidate_error")
        if (old == "missing") != (compat == "missing") or (replay == "missing") != (head == "missing"):
            reasons.append("discovery_changed")
        if head == "skipped" and old != "skipped":
            reasons.append("new_skip")
        if replay == "failure" and head == "pass":
            reasons.append("failure_to_pass")
        elif old == "missing" and replay == head == "pass":
            reasons.append("new_test_passed_before_fix")
        if old == "failure" and head in ("missing", "skipped"):
            reasons.append("old_failure_not_exercised")
        if old == "failure" and compat == "failure":
            reasons.append("preexisting_failure")
        if reasons:
            findings.append(dict(classname=key[0], name=key[1], states=states, reasons=reasons))
    codes = {code for row in findings for code in row["reasons"]}
    evidence = sum("failure_to_pass" in row["reasons"] for row in findings)
    blockers = {"candidate_failed", "original_test_regressed"}
    neutral = {"failure_to_pass", "new_test_passed_before_fix"}
    if codes & blockers:
        status = "BLOCK"
    elif codes - neutral or not evidence:
        status = "REVIEW"
    else:
        status = "SUPPORTED"
    proven = {(f["classname"], f["name"]) for f in findings if "failure_to_pass" in f["reasons"]}
    unmet = sorted(set(expected) - proven)
    if unmet and status == "SUPPORTED":
        status = "REVIEW"
    return dict(status=status, transitions=evidence, unmet_expectations=unmet, cells=list(CELLS),
                test_counts={k: len(cells[k]) for k in CELLS}, findings=findings)


def demo():
    def suite(*pairs):
        xml = "<testsuite>" + "".join(
            f'<testcase name="{name}">{result}</testcase>' for name, result in pairs
        ) + "</testsuite>"
        return parse(xml.encode())
    common = ("valid_input", "")
    old = ("preserve_zero", "")
    fixed = ("empty_input", "")
    return compare(dict(baseline=suite(common, old),
                        replay=suite(common, ("empty_input", "<failure/>")),
                        compat=suite(common, ("preserve_zero", "<failure/>")),
                        candidate=suite(common, fixed)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="sample regression (exits 1)")
    parser.add_argument("--expect", action="append", nargs=2, metavar=("CLASS", "NAME"),
                        help="require this test to fail on old code and pass on new code")
    parser.add_argument("--json", action="store_true")
    for cell in CELLS:
        parser.add_argument("--" + cell, action="append", metavar="XML",
                            help="repeat for independent full runs, not shards")
    args = parser.parse_args()
    try:
        if args.demo:
            if args.expect or any(getattr(args, k) for k in CELLS):
                raise ValueError("use either --demo or four reports")
            result = demo()
        else:
            cells = {}
            for cell in CELLS:
                runs = []
                for file in getattr(args, cell) or []:
                    with Path(file).open("rb") as stream:
                        runs.append(parse(stream.read(MAX_BYTES + 1)))
                if not runs:
                    raise ValueError("missing --" + cell)
                cells[cell] = combine(runs)
            result = compare(cells, [tuple(e) for e in args.expect or []])
    except (OSError, ValueError, ET.ParseError, LookupError) as e:
        result = dict(status="ERROR", reason=str(e))
    if args.json:
        print(json.dumps(result, indent=2))
    elif result["status"] == "ERROR":
        print("ERROR:", result["reason"], file=sys.stderr)
    else:
        print(result["status"], "| failure-to-pass transitions:", result["transitions"])
        for row in result["findings"]:
            print(" -", json.dumps([row["classname"], row["name"]]), ", ".join(row["reasons"]))
        for pair in result["unmet_expectations"]:
            print("Missing required failure-to-pass:", json.dumps(pair))
        if not result["transitions"]:
            print("No candidate test showed failure before and pass after.")
    return EXITS[result["status"]]
