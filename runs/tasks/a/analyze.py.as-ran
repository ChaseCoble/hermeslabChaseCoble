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
# IPs that had failures and later a successful login, sorted by IP as text.
later_ok = sorted(ip for ip in fails if ip in accepted)

out = ["Total failed logins: %d" % sum(fails.values()), "",
       "Top 5 source IPs (failures, highest first; ties by IP text):", "",
       "| IP | Failures |", "|----|----------|"]
out += ["| %s | %d |" % kv for kv in top]
out += ["", "IPs that had failed logins and also had a successful login (Accepted password).",
        "Failures before first success = that IP's failed logins before its first success.",
        "Sorted by IP as text.", "",
        "| IP | Failures before first success |", "|----|-------------------------------|"]
out += ["| %s | %d |" % (ip, before.get(ip, 0)) for ip in later_ok]
open(OUT, "w").write("\n".join(out) + "\n")
print("wrote", OUT, "-", sum(fails.values()), "failed logins,", len(later_ok), "IPs with a later success")

