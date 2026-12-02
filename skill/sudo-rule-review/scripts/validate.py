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


def quotes_in(line):
    """Return the text inside each pair of double quotes on a line."""
    return re.findall(r'"([^"]*)"', line)


def check_headings(lines, request):
    for heading in HEADINGS:
        if not any(line.startswith(heading) for line in lines):
            return f"missing heading: {heading}"
    return None


def check_verdict(lines, request):
    verdict = None
    for line in lines:
        if line.startswith("Verdict:"):
            verdict = line.removeprefix("Verdict:").strip()
    if verdict not in VERDICTS:
        return f"invalid verdict: {verdict!r}"
    return None


def check_quotes(lines, request):
    for line in reason_lines(lines):
        for quote in quotes_in(line):
            if quote == "":
                return f"empty quote in reason: {line}"
            if quote not in request:
                return f"fabricated quote: {quote!r} is not in the request"
    return None


def check_absent(lines, request):
    request_lines = request.splitlines()
    for line in reason_lines(lines):
        for match in re.findall(r"absent: ([^|]+)", line):
            field = match.strip()
            if any(r.startswith(f"{field}:") for r in request_lines):
                return f"false absent claim: {field!r} is in the request"
    return None


def main():
    request = Path(sys.argv[1]).read_text(encoding="utf-8")
    response = Path(sys.argv[2]).read_text(encoding="utf-8")
    lines = response.splitlines()

    # Headings run first so later checks can rely on them being present.
    for check in (check_headings, check_verdict, check_quotes, check_absent):
        error = check(lines, request)
        if error:
            print(error, file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
