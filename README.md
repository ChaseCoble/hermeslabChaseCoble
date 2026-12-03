# INF601 Hermes Lab

Chase Coble, INF601 Advanced Programming in Python.

I ran three real, multi-step automation tasks through a Hermes Agent (v0.18.0, model `hermes-3-llama-3.1-8b` on vLLM) and built one skill, `sudo-rule-review`. Each task has an independent checker that recomputes the correct answer from the inputs and does not trust the agent's own report.

## Layout

| Path | What it is |
|---|---|
| `skill/sudo-rule-review/` | The skill |
| `tasks/` | Task kit: `tasks_lib.py` (deterministic data, prompts), `make_inputs.py`, `check_tasks.py` (checkers), `scripts/` (human-supplied scripts) |
| `runs/tasks/a`, `b`, `c` | Evidence per task: session exports, final `out/` folders, checker output, the prompts that actually ran |

## Status

| Task | Design that ran | Result |
|---|---|---|
| A: auth.log analysis | Supplied `analyze.py` (data only); the agent reads its output and writes the report | 5/7 checks after one correction. Failing: suspicious-IP order, and input-files-unchanged (the `analyze.py` on the server differs from `tasks/scripts/analyze.py`; the copy that ran is `runs/tasks/a/analyze.py.as-ran`). |
| B: bulk file rename | Agent-written modules plus a main `rename.py` | 7/7 after interactive corrections in a fresh session |
| C: ticket generation | Supplied `generate.py`; the agent writes `summaries.txt` and runs the script | 12/12 checks on the first run of the supplied design (after two failed runs of the original design) |

The model is the limit. On startup Hermes prints a banner saying Hermes 3 and 4 models are not agentic and lack tool-calling capability. That held up in practice. The work in this lab was mostly harness design around a model that cannot reliably call tools or report its own results honestly.

## How I directed the agent

Every task followed the same loop:

1. **Goal.** A prompt file (`prompt.txt`) stating inputs, outputs and rules, run with `hermes chat -q "$(cat prompt.txt)"`.
2. **Tool calls.** The agent used `read_file`, `write_file` and `terminal`. The `patch` tool failed every time ("patch content required"), so I steered it to `write_file`.
3. **Review.** I did not accept the agent's report. I read files back with `cat`, ran its code on the real inputs, and ran the checker.
4. **Correction.** I sent a specific correction in the same session, or started a fresh `/new` session when the context was poisoned by its own earlier mistakes.

Failure classes I saw, with the session where each shows up:

- Printed tool calls as text instead of calling them (A attempt 1, C attempt 1).
- Output truncation (`finish_reason='length'`) and loops (A attempt 1, B attempt 1, C attempt 2).
- False success claims. In B the agent showed an "exact output" that its modules did not produce on the real inputs; I found this by running them.
- Template copying. In A run 1 the report contained `{{...}}` placeholders.
- Near-miss transcription. In A it wrote `192.0.113.80` for `192.0.2.80`.
- Ignored explicit instructions (sort order, no backslashes).
- Vacuous tests. In B it said "tested successfully" after running a module as a script.
- Repeating its own bad history until I started a fresh session.

My design response was a script/agent split. The script does the mechanical work (sorting, data shaping, refusing bad output) and the agent does the judgment (reading, summarizing, reporting). Each checker recomputes everything from the inputs. Where a design failed repeatedly, I moved work into a supplied script and labeled it "Human-supplied" in its header. I also stopped tuning prompts once the assignment's point was visible: the back-and-forth with the agent is the deliverable, not a perfect first run.

## Tasks

### A: auth.log analysis

`in/auth.log` is a deterministic synthetic log (seed 601). The expected truth: 98 failed logins; top five source IPs 203.0.113.7 (41), 203.0.113.19 (23), 198.51.100.44 (12), 192.0.2.66 (7), 192.0.2.80 (4); two IPs with failures followed by a successful login, 192.0.2.66 (7 before success) and 203.0.113.19 (23).

Attempt 1 was aborted: the agent never made a real `write_file` call, printed calls as text, and falsely claimed Python was missing. I switched to a supplied `analyze.py` that only does data. The agent runs it, reads `stats.txt`, and writes the report (the judgment part).

Run 1 produced `{{...}}` placeholders and a fabricated report. I added a fake-data example and a placeholder ban to the prompt. The next run mistyped one IP and dropped a row; a correction fixed it. Final checker result: 5/7. The suspicious-IP order is wrong because the agent sorted differently from the instruction, and the checker also reports that the input files are not unchanged. The cause is a version mismatch, not agent behavior: the `analyze.py` in the server's `in/` has a different hash (`797cafee...`) from `tasks/scripts/analyze.py` (`6a73d844...`), and `auth.log` is identical. The copy that actually ran is saved as `runs/tasks/a/analyze.py.as-ran`. I did not have time to find out which edit caused the difference. I did not send a second correction: this task was already carried by a supplied script, and I used the remaining time on B and C.

### B: bulk file rename

24 files in `in/` have messy names. The agent writes `out/rename.py` that copies them to clean names in `out/`; 10 name collisions get a `_2` suffix. Attempt 1 cycled. I switched to a modular prompt (plan, then one module per `write_file`, then a main) because the model's output window truncated whole scripts.

The interactive run then needed several corrections. The agent claimed success on code that was never run, displayed an "exact output" it had not produced, and had stale misnamed files in `out/` that confused the checker. A fresh session and precise corrections (date handling, collision handling, cleaner behavior) got it to 7/7. The final modules are agent-written.

### C: ticket generation

Eight alerts in `alerts.csv` become eight ticket files from a template plus an `index.md`. The original design asked the agent to write `generate.py`. It failed twice (sessions `105758_f59482` and `110311_707def`: garbled script, then a stall). I rebuilt the task: a supplied `generate.py` that refuses missing or unknown ids, braces, and summaries of 200 characters or more, and the agent only reads the alerts, writes `summaries.txt` (`INC-1001 | summary`) and runs the script. Final session `113845_46b037`. On the first run of this design the agent read the alerts, wrote all eight summary lines, ran `generate.py`, and the checker passed 12/12 (eight ticket checks plus the index). The original design never produced a working script; moving the mechanical work into a supplied script is what made the task pass.

## Hermes vs Claude Code

I used both tools on this lab, in different roles, so the comparison is from the same work.

| | Hermes Agent (8B model) | Claude Code |
|---|---|---|
| Role here | The agent under test: ran the three tasks | Pairing partner: designed the kit, supplied scripts, checkers, reviewed output |
| Tool calling | Unreliable. Printed calls as text, produced truncated or garbled scripts, and `patch` never worked | Reliable calls and edits |
| Honesty about results | Claimed success on untested or wrong work and fabricated "exact output" | Still needed verification, but its claims could be checked against files and checker output |
| Context limits | Hit output length limits on whole-script writes; long sessions degraded, and a fresh `/new` session helped | Larger working window; long sessions did not degrade the same way |
| Safety controls | Approval prompts for `python -c` / `bash -c`; unanswered prompts are denied after 60 s (fail-closed). This is a good default, and it blocked some of my own test commands | Permission prompts per tool |
| Where it is strong | Local, private, always-on; open model; skills and session memory are inspectable | Multi-step coding work that has to be right the first time |

What this lab showed is that an agent harness is only as good as its model's tool calling. With an 8B local model I got usable results only by shrinking each step (one module per write, three stepwise messages for C), moving mechanical work into scripts, and checking everything with an independent checker. With a stronger model most of that scaffolding would be unnecessary. The checkers were still worth building, because they are the only way to tell a real result from a confident report.

## Week 13 agentic requirement decision

I chose to use both agents rather than one. Claude Code was the reviewed pairing partner for the task design, supplied scripts and checkers; Hermes was the agent that carried out the tasks, so the evidence in `runs/` shows Hermes's real behavior. The Week 13 work (MCP server for Claude Code) is a separate project and is not part of this repo.

## Limitations

- The 8B model is not tool-calling capable, so results mostly reflect the harness.
- A and C use human-supplied scripts. Only B's code is agent-written.
- Session times in the exports are UTC.
- A Telegram user ID in the session logs is replaced with `REDACTED_TELEGRAM_ID`.

## AI Usage

- **Hermes Agent (`hermes-3-llama-3.1-8b`)** produced the B modules and `rename.py`, the C `summaries.txt`, and the A report. Its sessions are in `runs/`.
- **Claude (Anthropic)** helped me design and draft the task kit: `tasks_lib.py`, `make_inputs.py`, `check_tasks.py`, the prompts, the supplied scripts `analyze.py` and `generate.py` (plus a fallback `rename.py` that was not used), and this README. I reviewed and ran all of it, edited prompts and headers, rejected a Claude-written test file, and decided to supply scripts for A and C.
- I ran every Hermes session, wrote or approved every correction sent to the agent, and read the evidence before committing it.
