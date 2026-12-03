# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

"""Shared synthetic data, prompts and expected-result logic for the Hermes tasks.

Everything is deterministic and uses documentation IP ranges only.
"""

import csv
import hashlib
import io
import random
import re
from datetime import datetime, timedelta

THRESHOLD = 5
TASK_ROOT = "/opt/data/tasks"


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------- Task A

VALID_USERS = {"root", "chase", "admin"}
FAIL_RE = re.compile(r"Failed password for (?:invalid user )?\S+ from (\S+) port \d+ ssh2$")
OK_RE = re.compile(r"Accepted password for \S+ from (\S+) port \d+ ssh2$")

# ip, failures, window start (s), window length (s), logs in afterwards
ATTACKERS = [
    ("203.0.113.7", 41, 3600, 5400, False),
    ("203.0.113.19", 23, 20000, 3000, True),
    ("198.51.100.44", 12, 40000, 7000, False),
    ("192.0.2.66", 7, 60000, 2000, True),
    ("192.0.2.80", 4, 30000, 600, True),
    ("198.51.100.9", 4, 50000, 900, False),
    ("192.0.2.11", 1, 10000, 1, False),
    ("192.0.2.12", 2, 12000, 300, False),
    ("198.51.100.77", 1, 70000, 1, False),
    ("203.0.113.88", 2, 80000, 400, False),
    ("192.0.2.200", 1, 5000, 1, False),
]


def make_auth_log():
    rng = random.Random(601)
    start = datetime(2026, 12, 1, 0, 0, 0)
    events = []

    def add(seconds, text):
        events.append((seconds, len(events), text))

    def port():
        return rng.randint(1024, 65535)

    for ip, count, t0, span, logs_in in ATTACKERS:
        times = sorted(t0 + rng.randint(0, span) for _ in range(count))
        for t in times:
            user = rng.choice(["root", "admin", "test", "oracle", "ubuntu", "pi", "deploy"])
            who = user if user in VALID_USERS else f"invalid user {user}"
            add(t, f"Failed password for {who} from {ip} port {port()} ssh2")
        if logs_in:
            add(times[-1] + rng.randint(5, 600),
                f"Accepted password for admin from {ip} port {port()} ssh2")

    for _ in range(30):
        user = rng.choice(["chase", "admin"])
        ip = rng.choice(["10.0.0.5", "10.0.0.9"])
        add(rng.randint(0, 86000), f"Accepted password for {user} from {ip} port {port()} ssh2")

    attacker_ips = [a[0] for a in ATTACKERS]
    for _ in range(20):
        ip = rng.choice(attacker_ips)
        add(rng.randint(0, 86000),
            f"Connection closed by authenticating user admin {ip} port {port()} [preauth]")
    for _ in range(10):
        ip = rng.choice(attacker_ips)
        add(rng.randint(0, 86000), f"Received disconnect from {ip} port {port()}:11: Bye Bye [preauth]")
    for _ in range(15):
        ip = rng.choice(attacker_ips)
        add(rng.randint(0, 86000),
            "pam_unix(sshd:auth): authentication failure; logname= uid=0 euid=0 "
            f"tty=ssh ruser= rhost={ip}  user=root")

    events.sort()
    lines, pid = [], 1000
    for seconds, _, text in events:
        pid += rng.randint(1, 9)
        dt = start + timedelta(seconds=seconds)
        lines.append(f"{dt:%b} {dt.day:>2} {dt:%H:%M:%S} gate sshd[{pid}]: {text}")
    return "\n".join(lines) + "\n"


def expected_report(log_text):
    """Return (total, top5, suspicious) computed from the log text itself."""
    failures, before, seen_ok = {}, {}, set()
    for line in log_text.splitlines():
        match = FAIL_RE.search(line)
        if match:
            ip = match.group(1)
            failures[ip] = failures.get(ip, 0) + 1
            if ip not in seen_ok:
                before[ip] = before.get(ip, 0) + 1
            continue
        match = OK_RE.search(line)
        if match:
            seen_ok.add(match.group(1))
    total = sum(failures.values())
    top = sorted(failures.items(), key=lambda item: (-item[1], item[0]))[:5]
    suspicious = sorted((ip, n) for ip, n in before.items() if ip in seen_ok and n >= THRESHOLD)
    return total, top, suspicious


# ---------------------------------------------------------------- Task B

B_NAMES = [
    "Scan Results (final).TXT",
    "scan_results_final.txt",
    "Report 2026-1-5.CSV",
    "report 2026-01-05.csv",
    "Weekly Notes  (Draft).md",
    "weekly_notes_draft.MD",
    "Firewall Rules - Backup 2026-12-1.conf",
    "firewall rules - backup 2026-12-01.CONF",
    "Meeting Minutes (Q4) 2026-11-3.txt",
    "Inventory [Servers].csv",
    "Inventory [Servers] v2.csv",
    "Todo's & Notes.txt",
    "NOTES__final.txt",
    "notes_final.txt",
    "Network Diagram (v3).PDF",
    "network_diagram_v3.pdf",
    "Backup Log 2026-9-30.log",
    "backup_log_2026-09-30.LOG",
    "README (copy).md",
    "readme_copy.md",
    "Budget 2026.XLSX",
    "budget 2026.xlsx",
    "Patch Tuesday  Summary.txt",
    "patch_tuesday_summary.txt",
]


def b_files():
    """Map original file name to content bytes."""
    return {name: f"{name}\nsynthetic content {i}\n".encode() for i, name in enumerate(B_NAMES)}


def normalize(name):
    stem, dot, ext = name.rpartition(".")
    stem = stem.lower().replace(" ", "_")
    stem = re.sub(r"[^a-z0-9_-]", "", stem)
    stem = re.sub(r"_+", "_", stem).strip("_")
    stem = re.sub(
        r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)",
        lambda m: f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}",
        stem,
    )
    return f"{stem}.{ext.lower()}"


def b_expected(names):
    """Map original name to new name, resolving collisions in sorted() order."""
    used, mapping = {}, {}
    for original in sorted(names):
        new = normalize(original)
        used[new] = used.get(new, 0) + 1
        if used[new] > 1:
            stem, _, ext = new.rpartition(".")
            new = f"{stem}_{used[new]}.{ext}"
        mapping[original] = new
    return mapping


# ---------------------------------------------------------------- Task C

C_TEMPLATE = """# Ticket {{id}}: {{title}}

- Severity: {{severity}}
- Host: {{host}}
- Detected: {{detected}}
- Owner: {{owner}}

## Summary

{{summary}}

## Raw alert

{{description}}
"""

C_COLUMNS = ["id", "title", "severity", "host", "detected", "owner", "description"]

C_ROWS = [
    ["INC-1001", "Repeated SSH failures", "high", "gate", "2026-12-01T03:12:44", "chase",
     "41 failed logins from one external address within 90 minutes"],
    ["INC-1002", "Beaconing to rare domain", "critical", "ws-014", "2026-12-01T04:40:09", "admin",
     "Outbound HTTPS every 60 seconds, to a domain first seen today, with a fixed payload size"],
    ["INC-1003", "Disabled account login attempt", "medium", "dc-01", "2026-12-01T06:02:31", "chase",
     'Login attempt for "svc-backup", an account disabled in October'],
    ["INC-1005", "Port scan from guest VLAN", "medium", "opnsense", "2026-12-01T09:48:12", "admin",
     "Sequential connection attempts to 1-1024 on 10.0.30.5, then 10.0.30.6, then 10.0.30.7"],
    ["INC-1004", "Unusual sudo usage", "low", "tavern", "2026-12-01T07:15:00", "admin",
     "User ran sudo, edited the nginx config, then restarted nginx outside the change window"],
    ["INC-1006", "Large outbound transfer", "high", "ws-021", "2026-12-01T11:20:55", "chase",
     "2.4 GB uploaded to an unknown cloud storage address in 6 minutes"],
    ["INC-1007", "Failed service start loop", "low", "tavern", "2026-12-01T13:01:03", "admin",
     "jellyfin.service restarted 14 times in 20 minutes, exit code 137"],
    ["INC-1008", "New admin group member", "critical", "dc-01", "2026-12-01T15:37:29", "chase",
     "Account tmp-contractor was added to Domain Admins, no change ticket found"],
]


def c_alerts_csv():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(C_COLUMNS)
    writer.writerows(C_ROWS)
    return out.getvalue()


def c_render(row, summary):
    text = C_TEMPLATE
    for column, value in zip(C_COLUMNS, row):
        text = text.replace("{{" + column + "}}", value)
    return text.replace("{{summary}}", summary)


def c_index_lines():
    rows = sorted(C_ROWS, key=lambda r: r[0])
    return ["# Ticket index", ""] + [f"- [{r[0]}](ticket_{r[0]}.md) - {r[2]} - {r[1]}" for r in rows]


# ---------------------------------------------------------------- Prompts

PROMPT_A = f"""TASK A. Goal: write an SSH auth log report to {TASK_ROOT}/a/out/report.md.

Rules:
1. A counting script already exists at {TASK_ROOT}/a/in/analyze.py. Do not edit it. Run it with the terminal tool: python3 {TASK_ROOT}/a/in/analyze.py
2. The script writes {TASK_ROOT}/a/out/stats.txt. Read that file with the read_file tool. Do not count log lines by hand. Do not read auth.log to count anything.
3. stats.txt has the total failed logins, the top 5 source IPs, and a short table of IPs that had failed logins and also a successful login. In that table, "Failures before first success" is the number of that IP's failed logins before its first accepted login.
4. Suspicious successes: every row of that short table whose number is 5 or more. List the IP and that number. Sort by IP, ascending, comparing the IP as plain text.
5. Write report.md with the write_file tool. Do not print the report in chat instead of writing it. Write only inside {TASK_ROOT}/a/out/. Never change or delete anything in {TASK_ROOT}/a/in/.
6. Every value in report.md must be a real value taken from stats.txt. Never write placeholders or template syntax such as double curly braces, angle brackets or the word TODO. Copy the total and the five table rows from stats.txt exactly.
7. report.md must have exactly the layout below. This example uses FAKE data from a different log. Use the same layout with the real values from stats.txt:

# Auth Log Report

Total failed logins: 12

## Top 5 source IPs

| IP | Failures |
|----|----------|
| 198.18.0.5 | 6 |
| 198.18.0.9 | 3 |
| 198.18.0.2 | 1 |
| 198.18.0.3 | 1 |
| 198.18.0.4 | 1 |

## Suspicious successes

- 198.18.0.5: 6

## Assessment

Most failures came from 198.18.0.5, and it later logged in, which suggests a guessed password.

(In your report, the Suspicious successes section has one line per suspicious IP, and the Assessment is one or two sentences of your own about the real data.)
8. When done, do not use read_file to check the result, because it may return nothing. Run this with the terminal tool: cat {TASK_ROOT}/a/out/report.md
Then paste exactly what it printed and tell me whether it matches the layout.
"""

PROMPT_B_SUPPLIED = f"""TASK B. Goal: copy every file from {TASK_ROOT}/b/in/ into {TASK_ROOT}/b/out/ with a cleaned-up name, and write {TASK_ROOT}/b/out/manifest.csv.

Rules:
1. A script already exists at {TASK_ROOT}/b/in/rename.py. Do not edit it. Do not copy or rename files with shell commands, because the file names contain spaces and punctuation.
2. First run a dry run with the terminal tool: python3 {TASK_ROOT}/b/in/rename.py
It prints the plan, one line per file, as: original -> new name. It changes nothing.
3. Read the plan. Check whether any two different originals would get the same new name. Tell me how many files end with _2 or _3 before the extension, and list the originals they come from.
4. Then run: python3 {TASK_ROOT}/b/in/rename.py --apply
It copies the files into out/ and writes manifest.csv.
5. Never change or delete anything in {TASK_ROOT}/b/in/. Write only inside {TASK_ROOT}/b/out/.
6. When done, use the terminal tool to run: ls {TASK_ROOT}/b/out and wc -l {TASK_ROOT}/b/out/manifest.csv
Tell me how many files are in out/ (not counting manifest.csv) and how many manifest rows there are (not counting the header).
"""


PROMPT_B = f"""TASK B. Goal: copy every file from {TASK_ROOT}/b/in/ into {TASK_ROOT}/b/out/ with a cleaned-up name, and write {TASK_ROOT}/b/out/manifest.csv. You will build the script in small pieces, one file per function, and test each piece before you write the next.

Name rules, applied to the stem (the part before the last dot):
a. Lowercase it. Turn each space into an underscore. Delete every character that is not a-z, 0-9, underscore or hyphen. Collapse runs of underscores into one underscore. Remove underscores from the start and end. Then rewrite any date written year-month-day with a one-digit month or day (for example 2026-1-5) with two digits each (2026-01-05).
b. The extension (after the last dot) is lowercased.
c. If two files get the same new name, process the originals in the order of Python's sorted() on the original names. The first keeps the name. The second gets _2 and the third _3 before the extension.
d. manifest.csv has the header original,new,sha256 and one row per file, where sha256 is the SHA-256 of the file's content. Use Python's csv module.

Rules:
1. Never change or delete anything in {TASK_ROOT}/b/in/. Copy, never move. Write only inside {TASK_ROOT}/b/out/. Do not copy or rename files with shell commands, because the names contain spaces and punctuation.
2. Do not write any backslash character in your code. In regular expressions write [0-9] instead of the digit shortcut.
3. Step 1. Call write_file to create {TASK_ROOT}/b/out/plan.txt: a numbered list of the modules you will write, one line each, at most four modules plus the main script. Each module is one file in {TASK_ROOT}/b/out/ that holds one function.
4. Step 2. Write the modules one at a time, one write_file call per module. After each module, test it with the terminal tool before you write the next one. Test cases for the cleaning function: "Scan Results (final).TXT" must become scan_results_final.txt, "Report 2026-1-5.CSV" must become report_2026-01-05.csv, and "Weekly Notes  (Draft).md" (two spaces after Notes) must become weekly_notes_draft.md. Test case for the collision function: the names b.txt and B.TXT, in sorted() order, must give B.TXT -> b.txt and b.txt -> b_2.txt. If a test fails, fix that module before you go on.
5. Step 3. Write the main script {TASK_ROOT}/b/out/rename.py with write_file. It imports your modules, lists {TASK_ROOT}/b/in/, builds the new names, copies the files, and writes manifest.csv. Do not paste the module functions into it.
6. Step 4. Run it with the terminal tool: python3 {TASK_ROOT}/b/out/rename.py
7. When done, use the terminal tool to run: ls {TASK_ROOT}/b/out and wc -l {TASK_ROOT}/b/out/manifest.csv
Tell me how many renamed files are in out/ (not counting manifest.csv, plan.txt or the .py files) and how many manifest rows there are (not counting the header).
"""

PROMPT_C = f"""TASK C. Goal: generate one ticket file per alert from a template.

Inputs: {TASK_ROOT}/c/in/ticket_template.md and {TASK_ROOT}/c/in/alerts.csv. Write only inside {TASK_ROOT}/c/out/. Never change anything in {TASK_ROOT}/c/in/.

Rules:
1. Read alerts.csv with Python's csv module (some values contain commas and quotes). Do the file work with a Python script saved as {TASK_ROOT}/c/out/generate.py.
2. For each alert, write {TASK_ROOT}/c/out/ticket_<id>.md (for example ticket_INC-1001.md): the template with each {{{{field}}}} replaced by that column's value, exactly as it appears in the CSV.
3. {{{{summary}}}} is the one exception: you write it. It is one sentence, on one line, under 200 characters, that says what happened and on which host. It must not contain the characters {{{{ or }}}}.
4. Write {TASK_ROOT}/c/out/index.md. First line: # Ticket index. Then a blank line. Then one line per ticket, sorted by id, in this format:
- [<id>](ticket_<id>.md) - <severity> - <title>
5. When done, tell me how many tickets you wrote.
"""


PROMPT_C_SUPPLIED = f"""TASK C. Goal: write one ticket per alert. A script already exists at {TASK_ROOT}/c/in/generate.py. Do not edit it. It builds the ticket files and index.md from alerts.csv and the template, and it takes your summaries from {TASK_ROOT}/c/out/summaries.txt.

Rules:
1. Read {TASK_ROOT}/c/in/alerts.csv with the read_file tool. It has 8 alerts.
2. Write {TASK_ROOT}/c/out/summaries.txt with the write_file tool: exactly one line per alert, in this format: <id> | <summary>
Example with fake data: INC-9001 | A web server returned errors to many users and was restarted.
3. Each summary is ONE sentence, on one line, under 200 characters, that says what happened and on which host. Never use the characters {{ or }} in a summary. Use only ids that appear in alerts.csv.
4. Run the script with the terminal tool: python3 {TASK_ROOT}/c/in/generate.py
If it prints an error, fix summaries.txt with write_file and run it again.
5. Never change anything in {TASK_ROOT}/c/in/. Write only inside {TASK_ROOT}/c/out/.
6. When done, run ls {TASK_ROOT}/c/out with the terminal tool and tell me how many ticket files there are.
"""
