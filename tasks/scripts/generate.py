# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

# generate.py - Task C: build ticket files and index.md from alerts.csv.
# Human-supplied (the 8B model could not author a script through a tool call).
# The agent supplies only the one-sentence summaries, in out/summaries.txt,
# one line per alert, in the form:  <id> | <summary>
# Usage: python3 generate.py [IN_DIR OUT_DIR]
import csv
import os
import re
import sys

DEFAULT_IN = "/opt/data/tasks/c/in"
DEFAULT_OUT = "/opt/data/tasks/c/out"


def read_summaries(path):
    summaries, problems = {}, []
    if not os.path.isfile(path):
        return summaries, ["summaries.txt does not exist in the out folder"]
    for number, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
        if not line.strip():
            continue
        if " | " not in line:
            problems.append("line %d has no ' | ' separator" % number)
            continue
        ticket_id, summary = line.split(" | ", 1)
        summaries[ticket_id.strip()] = summary.strip()
    return summaries, problems


def main():
    args = sys.argv[1:]
    in_dir, out_dir = (args[0], args[1]) if len(args) == 2 else (DEFAULT_IN, DEFAULT_OUT)

    with open(os.path.join(in_dir, "alerts.csv"), newline="", encoding="utf-8") as f:
        alerts = list(csv.DictReader(f))
    template = open(os.path.join(in_dir, "ticket_template.md"), encoding="utf-8").read()
    summaries, problems = read_summaries(os.path.join(out_dir, "summaries.txt"))

    ids = [a["id"] for a in alerts]
    for ticket_id in ids:
        if ticket_id not in summaries:
            problems.append("no summary for %s" % ticket_id)
    for ticket_id in summaries:
        if ticket_id not in ids:
            problems.append("summary for unknown id %s" % ticket_id)
    for ticket_id, summary in summaries.items():
        if "{" in summary or "}" in summary:
            problems.append("summary for %s contains a curly brace" % ticket_id)
        if len(summary) >= 200:
            problems.append("summary for %s is %d characters, the limit is under 200" % (ticket_id, len(summary)))
    if problems:
        print("ERROR: nothing written")
        for p in problems:
            print(" -", p)
        return 1

    for alert in alerts:
        values = dict(alert, summary=summaries[alert["id"]])
        text = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)
        with open(os.path.join(out_dir, "ticket_%s.md" % alert["id"]), "w", encoding="utf-8") as f:
            f.write(text)

    lines = ["# Ticket index", ""]
    for alert in sorted(alerts, key=lambda a: a["id"]):
        lines.append("- [%s](ticket_%s.md) - %s - %s" % (alert["id"], alert["id"], alert["severity"], alert["title"]))
    with open(os.path.join(out_dir, "index.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote %d tickets and index.md" % len(alerts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
