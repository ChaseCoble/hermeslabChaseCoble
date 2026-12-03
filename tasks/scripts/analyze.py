# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

# analyze.py - Task A: count failed SSH logins per source IP.
# Human-supplied (the 8B model could not author this via a tool call).
# Data only: no classification, no report. The agent decides what is suspicious.
# Usage: python3 analyze.py [LOG] [STATS]
import sys

LOG = sys.argv[1] if len(sys.argv) > 1 else "/opt/data/tasks/a/in/auth.log"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/opt/data/tasks/a/out/stats.txt"

fails = {}        # ip -> total "Failed password" lines
before = {}       # ip -> failures before that ip's first "Accepted password"
accepted = set()  # ips that have had an "Accepted password" line
for line in open(LOG):
    words = line.split()
    if "from" not in words:
        continue
    ip = words[words.index("from") + 1]
    if "Failed password" in line:
        fails[ip] = fails.get(ip, 0) + 1
        if ip not in accepted:
            before[ip] = before.get(ip, 0) + 1
    elif "Accepted password" in line:
        accepted.add(ip)

top = sorted(fails.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
rows = sorted(fails)

out = ["Total failed logins: %d" % sum(fails.values()), "",
       "Top 5 source IPs (failures, highest first; ties by IP text):", "",
       "| IP | Failures |", "|----|----------|"]
out += ["| %s | %d |" % kv for kv in top]
out += ["", "Per-IP data, every IP with at least one failure, sorted by IP as text.",
        "Before first success = failures before that IP's first Accepted password;",
        "'-' means that IP never had an Accepted password.", "",
        "| IP | Failures | Before first success |", "|----|----------|----------------------|"]
out += ["| %s | %d | %s |" % (ip, fails[ip], before.get(ip, 0) if ip in accepted else "-") for ip in rows]
open(OUT, "w").write("\n".join(out) + "\n")
print("wrote", OUT, "-", sum(fails.values()), "failed logins,", len(rows), "source IPs")
