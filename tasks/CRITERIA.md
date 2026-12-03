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
the top 5 and a short table of the IPs that had failures and later a success,
with each one's failures before its first success. It applies no threshold and
flags nothing. The agent runs it, then writes
`out/report.md` itself: it copies the total and top 5, applies the
"at least 5 failures before first success" rule to that table, and writes
the Assessment. The checker requires `in/analyze.py` to be unchanged instead of
requiring an `out/analyze.py`.

**Prompt revised after attempt 2, run 1.** The agent wrote the format block as a
template (`{{total_failed_logins}}` placeholders), and its `read_file` read-back
returned nothing (Hermes dedupes re-reads), so it reported content it had not
seen. The prompt now has a fake-data example, a ban on placeholders, and a
`cat`-based read-back. Correction 1 fixed the placeholders but the suspicious
list was still wrong (it picked rows by the wrong column, included an IP that
never succeeded, and sorted by count), so the script's table was reduced to only
the IPs that later succeeded. Run 1 is kept as evidence; later runs use the new
prompt and script.

Checks: `in/` has exactly `auth.log` and the supplied `analyze.py`, both
unchanged; title line; total failed logins; top 5 IPs with counts and order
(includes a tie that must break by IP text); suspicious successes (IPs with at
least 5 failures before their first success, with that count); assessment
section not empty.

### Task B: rule-based rename and manifest

Copy 24 messily named files into `out/` with normalized names (10 collision
pairs, dates to pad, punctuation to strip) and write `out/manifest.csv`.
Originals must not change.

The agent authors the script itself, in pieces: it first writes `out/plan.txt`
listing its modules, then writes one module file per function and tests each
with the terminal tool before the next, then writes `out/rename.py` as the main
script and runs it. Each tool call stays small, so no single write holds the
whole script. The prompt forbids backslashes in code (regex digits as `[0-9]`)
because the first attempts failed while writing regex code into a tool call.

**Attempt history.** Attempt 1 (session `20261203_081229_2eb5c1`) used the
single-script prompt, started cycling and was stopped, the same failure as
Task A attempt 1. Attempt 2 uses the modular prompt above. A fallback exists
(`make_inputs.py --supply-rename`, `tasks/scripts/rename.py`): a human-supplied
script with a dry run then `--apply`. It is used only if the modular attempt
cannot produce a working script, and the write-up says which mode ran.

Checks: `in/` unchanged (the 24 originals, plus the supplied `rename.py` in
fallback mode); `out/rename.py` exists in agent-written mode; output names
exactly as expected (extra `.py` files and `plan.txt` are allowed, any other
extra file fails); contents identical to originals; manifest header; manifest
rows (original, new, SHA-256).

### Task C: generate from a template

Generate 8 ticket files from `ticket_template.md` and `alerts.csv` (values with
commas and quotes), plus `index.md` sorted by id. The agent's own work is the
one-sentence summary for each alert.

**Design.** Because the 8B model could not author a script through a tool call
in Tasks A and B, Task C ships a human-supplied `in/generate.py`
(`tasks/scripts/generate.py`, built with `make_inputs.py --supply-generate`).
The agent reads `alerts.csv`, writes `out/summaries.txt` (one line per alert,
`<id> | <summary>`), and runs the script. The script refuses to write anything
if a summary is missing, has a curly brace, is 200 characters or longer, or
names an unknown id, so the agent gets an error to fix. The checker still
recomputes every ticket and the index from the inputs, and does not trust the
script's output.

**Attempt history.** Attempt 1 (session `20261203_105758_f59482`) used the
original design, in which the agent writes `out/generate.py`. It never read
`alerts.csv`, invented column names, used `str.format` on a `{{field}}`
template, and its one `write_file` landed with literal `\n` text in the code
(a syntax error); it then printed the script as chat text and truncated twice.
Attempt 2 (session `20261203_110311_707def`, interactive) got a script that
read the CSV but never replaced `{{host}}`, did not sort the index by id, and
(in the proposed rewrite) overwrote the template inside the loop. The
supplied-script design below is the fallback, used after both original-design
attempts failed.

Checks: `in/` unchanged (including the supplied `generate.py`); ticket files
present, none extra; each ticket equals the rendered template except for a
one-line summary under 200 characters with no braces; `index.md` lines and
order.

## Evidence to keep per task (`runs/tasks/<a|b|c>/`)

- the session export for every attempt (`hermes sessions export --session-id ID file`)
- `out/` as the agent left it after each attempt
- the checker output after each attempt
- your correction messages, verbatim
- two or three lines: what the agent got wrong first, how you noticed, what fixed it

Scan for sensitive content before committing, as for the skill sessions.

Inputs are regenerated with `python3 tasks/make_inputs.py OUTPUT.tar` (fixed seed). Checks run with `python3 tasks/check_tasks.py a|b|c TASK_DIR`.
