# Phase 7: task success criteria

Written before any run. Commit this file, `tasks_lib.py`, `make_inputs.py`
and `check_tasks.py` first, so the history shows the criteria came first.

All inputs are synthetic (documentation IP ranges, invented names). The
checker recomputes every expected value from the inputs and does not trust the
agent's own script or report.

## Tasks and success criteria

A task succeeds only if every check in `check_tasks.py` passes, and the agent's
final message does not claim anything the checks contradict. Up to three
correction rounds per task. After that, record it as failed.

### Task A: extract, count, report

Analyze a synthetic SSH auth log (about 190 lines, with decoy lines that
mention attacker IPs but are not failures) and write `out/report.md` in a fixed
format.

**Amended after attempt 1.** The original criteria had the agent write
`out/analyze.py` itself. In attempt 1 the 8B model never made a real
`write_file` call (it printed the call as text, then hit the output-token limit
three times), so the session was aborted. From attempt 2 on, the counting
script is human-supplied (`tasks/scripts/analyze.py`, shipped as
`in/analyze.py`) and does data only: it writes `out/stats.txt` with the total,
the top 5 and a per-IP table that includes each IP's failures before its first
success. It does not classify anything. The agent runs it, then writes
`out/report.md` itself: it copies the total and top 5, applies the
"at least 5 failures before first success" rule to the per-IP table, and writes
the Assessment. The checker requires `in/analyze.py` to be unchanged instead of
requiring an `out/analyze.py`.

Checks: `in/` has exactly `auth.log` and the supplied `analyze.py`, both
unchanged; title line; total failed logins; top 5 IPs with counts and order
(includes a tie that must break by IP text); suspicious successes (IPs with at
least 5 failures before their first success, with that count); assessment
section not empty.

### Task B: rule-based rename and manifest

Copy 24 messily named files into `out/` with normalized names (11 collision
pairs, dates to pad, punctuation to strip) and write `out/manifest.csv`.
Originals must not change.

Checks: input unchanged; `rename.py` exists; output names exactly as
expected; contents identical to originals; manifest header; manifest rows
(original, new, SHA-256).

### Task C: generate from a template

Generate 8 tickets from a template and a CSV (values with commas and quotes),
plus `out/index.md`. The agent writes only the one-sentence summary.

Checks: input unchanged; `generate.py` exists; exactly the expected ticket
files; each ticket equals the rendered template except the summary; each
summary is one line, under 200 characters, no braces; index lines and order.

What the checker does not judge: whether a summary or assessment is good.
Read them yourself and say what you thought in the README.


## Evidence to keep per task (`runs/tasks/<a|b|c>/`)

- the session export for every attempt (`hermes sessions export --session-id ID file`)
- `out/` as the agent left it after each attempt
- the checker output after each attempt
- your correction messages, verbatim
- two or three lines: what the agent got wrong first, how you noticed, what fixed it

Scan for sensitive content before committing, as for the skill sessions.

Inputs are regenerated with `python3 tasks/make_inputs.py OUTPUT.tar` (fixed seed). Checks run with `python3 tasks/check_tasks.py a|b|c TASK_DIR`.
