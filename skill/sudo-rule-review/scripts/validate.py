# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

import re
import sys
from pathlib import Path

VERDICTS = {"approve", "reject", "needs-info"}
HEADINGS = [
    "Request ID:",
    "Verdict:",
    "Reasons:",
    "Missing information:",
    "Limitations:",
]


def reason_lines(lines):
    """Return the lines between the Reasons and Missing information headings."""
    reasons = []
    inside = False
    for line in lines:
        if line.startswith("Missing information:"):
            break
        if inside:
            reasons.append(line)
        if line.startswith("Reasons:"):
            inside = True
    return reasons


def main():
    response = Path(sys.argv[2]).read_text(encoding="utf-8")
    lines = response.splitlines()

    for heading in HEADINGS:
        if not any(line.startswith(heading) for line in lines):
            print(f"missing heading: {heading}", file=sys.stderr)
            return 1

    verdict = None
    for line in lines:
        if line.startswith("Verdict:"):
            verdict = line.removeprefix("Verdict:").strip()

    if verdict not in VERDICTS:
        print(f"invalid verdict: {verdict!r}", file=sys.stderr)
        return 1

    for line in reason_lines(lines):
        if "" in re.findall(r'"([^"]*)"', line):
            print(f"empty quote in reason: {line}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
