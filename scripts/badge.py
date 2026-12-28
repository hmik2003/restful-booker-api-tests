"""Writes the "tests" badge of the README from the real results.

Usage: python scripts/badge.py junit.xml badge.json
"""

import json
import sys
from pathlib import Path
from xml.etree import ElementTree

results, out = sys.argv[1:]
suite = ElementTree.parse(results).getroot().find("testsuite")
total = int(suite.get("tests"))
failed = int(suite.get("failures")) + int(suite.get("errors"))
known = int(suite.get("skipped"))  # pytest counts known bugs (xfail) as skipped in this file
message = f"{total - known - failed} of {total - known} passed, {known} known bug checks"
badge = {"schemaVersion": 1, "label": "tests", "message": message, "color": "red" if failed else "brightgreen"}
Path(out).write_text(json.dumps(badge), encoding="utf-8")
print(badge)
