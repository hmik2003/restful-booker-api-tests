"""Compares the JMeter results with the limits below and fails the build when one is broken.

Usage: python scripts/check_load.py results.jtl
"""

import csv
import os
import sys
from collections import defaultdict
from statistics import median, quantiles

MAX_P95_MS = 300
MAX_ERROR_RATE = 0.01
MIN_REQUESTS = 1000  # fewer than this means the load never arrived


def main(path: str) -> int:
    times, errors, starts = defaultdict(list), defaultdict(int), []
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            times[row["label"]].append(int(row["elapsed"]))
            errors[row["label"]] += row["success"] != "true"
            starts.append(int(row["timeStamp"]))

    total = len(starts)
    if total < MIN_REQUESTS:
        print(f"Only {total} requests were sent, expected at least {MIN_REQUESTS}")
        return 1

    broken = False
    lines = ["| Request | Sent | Errors | Median | 95% within | Result |", "| --- | --- | --- | --- | --- | --- |"]
    for label, values in times.items():
        p95 = quantiles(values, n=20)[-1]
        good = p95 <= MAX_P95_MS and errors[label] / len(values) <= MAX_ERROR_RATE
        broken |= not good
        mark = "✅" if good else "❌"
        lines.append(f"| {label} | {len(values)} | {errors[label]} | {median(values):.0f} ms | {p95:.0f} ms | {mark} |")
    seconds = (max(starts) - min(starts)) / 1000
    lines += ["", f"{total / seconds:.0f} requests per second."]
    lines += [f"Limits: 95% within {MAX_P95_MS} ms, at most {MAX_ERROR_RATE:.0%} errors."]

    text = "\n".join(lines) + "\n"
    print(text)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as file:
            file.write("## Load test\n\n" + text)
    return int(broken)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
