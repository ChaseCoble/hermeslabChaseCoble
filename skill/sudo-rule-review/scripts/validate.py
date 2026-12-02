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
# Every rule ID defined in policy.md.
POLICY_RULES = {"G1", "G2", "G3", "G4", "G5", "G6", "S1", "S2", "S3", "S4", "S5"}
# From the "Which rules to cite" table in output-format.md.
APPROVE_RULES = ["S5", "G1", "S1", "S3", "S4", "G3"]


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


def check_headings(lines):
    for heading in HEADINGS:
        count = sum(line.startswith(heading) for line in lines)
        if count == 0:
            return f"missing heading: {heading}"
        if count > 1:
            return f"duplicate heading: {heading}"
    return None


def check_outside(lines):
    if not lines[0].startswith("Request ID:"):
        return f"text outside the block before Request ID: {lines[0]}"
    # After the Limitations heading, only "- " limitation lines belong.
    start = next(i for i, line in enumerate(lines) if line.startswith("Limitations:"))
    for line in lines[start + 1:]:
        if not line.startswith("- "):
            return f"text outside the block after Limitations: {line}"
    return None


def get_verdict(lines):
    """Return the value after the first "Verdict:" heading, or None."""
    return next((line.removeprefix("Verdict:").strip()
                 for line in lines if line.startswith("Verdict:")), None)


def check_verdict(lines):
    verdict = get_verdict(lines)
    if verdict not in VERDICTS:
        return f"invalid verdict: {verdict!r}"
    return None


def check_evidence(lines):
    for line in reason_lines(lines):
        # Evidence is the second field of "rule ID | evidence | explanation".
        parts = line.split("|")
        evidence = parts[1] if len(parts) > 1 else ""
        if '"' not in evidence and "absent:" not in evidence:
            return f"no evidence in reason: {line}"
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


def rule_id(line):
    """Return the rule ID, the first field: "- S5 | ..." gives "S5"."""
    return line.split("|")[0].removeprefix("-").strip()


def check_rule_ids(lines):
    for line in reason_lines(lines):
        rule = rule_id(line)
        if rule not in POLICY_RULES:
            return f"unknown rule ID: {rule!r} is not in the policy"
    return None


def check_rules(lines):
    if get_verdict(lines) != "approve":
        return None
    cited = [rule_id(line) for line in reason_lines(lines)]
    # Sorting ignores order but still catches missing, extra or repeated IDs.
    if sorted(cited) != sorted(APPROVE_RULES):
        return f"wrong rules for approve: cited {cited}, expected {APPROVE_RULES}"
    return None


def main():
    request = Path(sys.argv[1]).read_text(encoding="utf-8")
    response = Path(sys.argv[2]).read_text(encoding="utf-8")
    lines = response.splitlines()

    # `or` stops at the first check that returns an error message.
    # Headings run first so later checks can rely on them being present.
    error = (
        check_headings(lines)
        or check_outside(lines)
        or check_verdict(lines)
        or check_evidence(lines)
        or check_quotes(lines, request)
        or check_absent(lines, request)
        or check_rule_ids(lines)
        or check_rules(lines)
    )
    if error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
