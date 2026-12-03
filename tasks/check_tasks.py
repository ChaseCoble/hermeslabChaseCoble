# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

"""Independent checker for the Hermes tasks. It does not trust the agent.

Usage: python3 check_tasks.py a|b|c TASK_DIR
TASK_DIR is a copy of the task folder (with in/ and out/) brought back from
the server. The expected values are recomputed from the inputs here.
"""

import csv
import re
import sys
from pathlib import Path

import tasks_lib as lib


def read_dir(path):
    path = Path(path)
    if not path.is_dir():
        return {}
    return {p.name: p.read_bytes() for p in path.iterdir() if p.is_file()}


def check_inputs(in_dir, expected):
    actual = read_dir(in_dir)
    same_set = set(actual) == set(expected)
    same_data = same_set and all(actual[name] == data for name, data in expected.items())
    return [
        (same_set, "input folder has exactly the original files", ""),
        (same_data, "input files are unchanged", ""),
    ]


def has_script(out_dir, name):
    path = Path(out_dir) / name
    return (path.is_file() and path.stat().st_size > 0, f"{name} exists and is not empty", "")


def section(text, heading):
    """Return the text under a '## heading' up to the next '## ' heading."""
    match = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else None


# ---------------------------------------------------------------- Task A

ANALYZE_SRC = Path(__file__).resolve().parent / "scripts" / "analyze.py"
RENAME_SRC = Path(__file__).resolve().parent / "scripts" / "rename.py"
GENERATE_SRC = Path(__file__).resolve().parent / "scripts" / "generate.py"


def check_a(task_dir):
    task = Path(task_dir)
    log = lib.make_auth_log()
    # Task A ships a human-supplied script in in/; the agent runs it, so it must be unchanged.
    results = check_inputs(task / "in", {"auth.log": log.encode(), "analyze.py": ANALYZE_SRC.read_bytes()})

    report_path = task / "out" / "report.md"
    if not report_path.is_file():
        return results + [(False, "out/report.md exists", "")]
    text = report_path.read_text(encoding="utf-8", errors="replace")
    total, top, suspicious = lib.expected_report(log)

    results.append((text.startswith("# Auth Log Report"), "title line is '# Auth Log Report'", ""))
    match = re.search(r"^Total failed logins: (\d+)\s*$", text, re.M)
    got_total = int(match.group(1)) if match else None
    results.append((got_total == total, "total failed logins", f"expected {total}, got {got_total}"))

    top_text = section(text, "Top 5 source IPs") or ""
    got_top = [(ip, int(n)) for ip, n in
               re.findall(r"^\| (\d{1,3}(?:\.\d{1,3}){3}) \| (\d+) \|\s*$", top_text, re.M)]
    results.append((got_top == top, "top 5 IPs, counts and order", f"expected {top}, got {got_top}"))

    sus_text = section(text, "Suspicious successes")
    got_sus = None
    if sus_text is not None:
        got_sus = [(ip, int(n)) for ip, n in re.findall(r"^- (\S+): (\d+)\s*$", sus_text, re.M)]
    results.append((got_sus == suspicious, "suspicious successes",
                    f"expected {suspicious}, got {got_sus}"))

    assessment = section(text, "Assessment")
    results.append((bool(assessment and assessment.strip()), "assessment section is not empty", ""))
    return results


# ---------------------------------------------------------------- Task B

def check_b(task_dir):
    task = Path(task_dir)
    originals = lib.b_files()
    # Two modes. Supplied: in/rename.py exists and must be unchanged. Agent-written: in/ holds
    # only the originals and the agent must leave out/rename.py.
    supplied = (task / "in" / "rename.py").exists()
    expected_in = {**originals, "rename.py": RENAME_SRC.read_bytes()} if supplied else originals
    results = check_inputs(task / "in", expected_in)
    if not supplied:
        results.append(has_script(task / "out", "rename.py"))

    mapping = lib.b_expected(originals)
    out = read_dir(task / "out")
    expected_names = set(mapping.values())
    actual_names = {name for name in out if name not in ("manifest.csv", "plan.txt") and not name.endswith(".py")}
    missing = sorted(expected_names - actual_names)
    extra = sorted(actual_names - expected_names)
    results.append((not missing and not extra, "output file names",
                    f"missing {missing[:4]}, unexpected {extra[:4]}"))

    wrong = [new for orig, new in mapping.items() if out.get(new) != originals[orig]]
    results.append((not wrong, "output file contents match their originals", f"wrong: {wrong[:4]}"))

    manifest = out.get("manifest.csv")
    if manifest is None:
        return results + [(False, "out/manifest.csv exists", "")]
    rows = list(csv.reader(manifest.decode("utf-8", errors="replace").splitlines()))
    results.append((bool(rows) and rows[0] == ["original", "new", "sha256"], "manifest header", f"got {rows[:1]}"))
    expected_rows = {(orig, new, lib.sha256_bytes(originals[orig])) for orig, new in mapping.items()}
    got_rows = {tuple(r) for r in rows[1:]}
    results.append((got_rows == expected_rows and len(rows) - 1 == len(mapping), "manifest rows",
                    f"{len(expected_rows - got_rows)} missing or wrong, {len(got_rows - expected_rows)} unexpected"))
    return results


# ---------------------------------------------------------------- Task C

def check_c(task_dir):
    task = Path(task_dir)
    expected_in = {"ticket_template.md": lib.C_TEMPLATE.encode(), "alerts.csv": lib.c_alerts_csv().encode()}
    supplied = (task / "in" / "generate.py").exists()
    if supplied:
        expected_in = {**expected_in, "generate.py": GENERATE_SRC.read_bytes()}
    results = check_inputs(task / "in", expected_in)
    if not supplied:
        results.append(has_script(task / "out", "generate.py"))

    out = read_dir(task / "out")
    expected_files = {f"ticket_{row[0]}.md" for row in lib.C_ROWS}
    got_files = {name for name in out if name.startswith("ticket_")}
    results.append((got_files == expected_files, "ticket files present, none extra",
                    f"missing {sorted(expected_files - got_files)}, extra {sorted(got_files - expected_files)}"))

    marker = "\x00SUMMARY\x00"
    for row in lib.C_ROWS:
        name = f"ticket_{row[0]}.md"
        if name not in out:
            continue
        prefix, suffix = lib.c_render(row, marker).split(marker)
        text = out[name].decode("utf-8", errors="replace")
        ok = False
        detail = ""
        if text.startswith(prefix) and text.rstrip("\n").endswith(suffix.rstrip("\n")):
            summary = text[len(prefix):len(text.rstrip("\n")) - len(suffix.rstrip("\n"))]
            ok = (bool(summary.strip()) and "\n" not in summary and len(summary) < 200
                  and "{{" not in summary and "}}" not in summary)
            detail = f"summary rule broken: {summary[:60]!r}"
        else:
            detail = "text differs from the rendered template outside the summary"
        results.append((ok, f"{name} matches the template", detail if not ok else ""))

    index = out.get("index.md")
    if index is None:
        results.append((False, "out/index.md exists", ""))
    else:
        got = index.decode("utf-8", errors="replace").rstrip("\n").split("\n")
        results.append((got == lib.c_index_lines(), "index.md lines and order",
                        f"expected {lib.c_index_lines()[:3]}..., got {got[:3]}..."))
    return results


CHECKS = {"a": check_a, "b": check_b, "c": check_c}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in CHECKS:
        print("usage: check_tasks.py a|b|c TASK_DIR", file=sys.stderr)
        return 2
    results = CHECKS[sys.argv[1]](sys.argv[2])
    for ok, label, detail in results:
        print(("PASS " if ok else "FAIL ") + label + ("" if ok or not detail else f": {detail}"))
    passed = sum(1 for ok, _, _ in results if ok)
    print(f"{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
