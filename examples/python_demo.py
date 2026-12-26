"""Create four JUnit-style reports from four fixed, local unittest suites."""
import io
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


def run(name, patched, updated):
    # An AI-style change swaps out one test for another while changing a default.
    def limit(value):
        if patched:
            return int(value or "10") or 10
        return int(value) if value else None

    class Limit(unittest.TestCase):
        def test_valid(self):
            self.assertEqual(limit("42"), 42)

        def test_zero(self):
            self.assertEqual(limit("0"), 0)

        def test_empty(self):
            self.assertEqual(limit(""), 10)

    suite = ET.Element("testsuite")
    for key in ["test_valid", "test_empty" if updated else "test_zero"]:
        outcome = unittest.TextTestRunner(stream=io.StringIO()).run(Limit(key))
        node = ET.SubElement(suite, "testcase", classname="Limit", name=key)
        if not outcome.wasSuccessful():
            ET.SubElement(node, "error" if outcome.errors else "failure")
    ET.ElementTree(suite).write(Path(__file__).with_name(name + ".xml"), encoding="utf-8")


if __name__ == "__main__":
    for cell, patch, updates in [("baseline",False,False), ("replay",False,True),
                                  ("compat",True,False), ("candidate",True,True)]:
        run("python_" + cell, patch, updates)
