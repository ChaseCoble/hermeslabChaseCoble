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


def check_headings(lines):
    for heading in HEADINGS:
        if not any(line.startswith(heading) for line in lines):
            return f"missing heading: {heading}"
    return None


def check_verdict(lines):
    verdict = None
    for line in lines:
        if line.startswith("Verdict:"):
            verdict = line.removeprefix("Verdict:").strip()
    if verdict not in VERDICTS:
        return f"invalid verdict: {verdict!r}"
    return None


def check_quotes(lines):
    for line in reason_lines(lines):
        if "" in re.findall(r'"([^"]*)"', line):
            return f"empty quote in reason: {line}"
    return None


def main():
    response = Path(sys.argv[2]).read_text(encoding="utf-8")
    lines = response.splitlines()

    # Headings run first so later checks can rely on them being present.
    for check in (check_headings, check_verdict, check_quotes):
        error = check(lines)
        if error:
            print(error, file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
