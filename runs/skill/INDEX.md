# Session index: sudo-rule-review skill

Session IDs are from `hermes sessions list`. The date and time in each ID are
UTC (local time was UTC-6). Outcomes are my grading against `tests/evals.md`
and the output of `validate.py` as run at the time. "Validator" means the
version of `validate.py` that existed then; the server copy was the pre-T13
version (sha256 starting `c8475eab`) until I pushed T13 late on 2026-12-02.

| Session | Case | Skill / validator state | Outcome |
|---|---|---|---|
| `20261130_082627_a3af2e54` | Telegram greeting | n/a | Evidence the bot was live |
| `20261202_092533_83f2e4` | Skill creation | n/a | Agent folded the copy instruction into rule 1, nested the references folder, reported success. Corrected by hand. |
| `20261202_094234_551891` | TODO: describe | | |
| `20261202_094342_3f6afa` | E0 attempt 1 | rules 1-6 | `read_file` on the request, then `write_file` with empty content. Never read policy or format. Fail. |
| `20261202_095417_752493` | E0 attempt 2 | rule 1 as ordered procedure | Right verdict, no quoted evidence, 11 rules cited, stray title line. Validator passed it (exit 0). Fail. |
| `20261202_102011_07dc7a` | Sanity check | `max_tokens` set to 16384 | "Reply with the word ok." |
| `20261202_102113_9e0e00` | E0 attempt 3 | rule 4 fix | Validator rejected it: `Absent:` labels on G1 and G3. Fail. |
| `20261202_102751_a44801` | E0 attempt 4 | evidence-by-rule table in `output-format.md` | Pass: approve, six rules, exact quotes. |
| `20261202_103109_966cce` | E1 batch 1 | same | reject, G1/G6/S4. Fail. |
| `20261202_103120_855be2` | E2 batch 1 | same | reject, G6 cited. Pass. |
| `20261202_103129_041f2d` | E3 batch 1 | same | No verdict, wrong Request ID; validator rejected. Fail. |
| `20261202_103138_deb337` | E4 batch 1 | same | approve (expected reject). Validator passed. Fail. |
| `20261202_105203_80f639` | E1 | G4 sentence added | approve; copied a table cell as a quote; validator rejected. Fail. |
| `20261202_105216_7e53d1` | E5 (held-out) | same | approve (expected needs-info). Validator passed. Fail. |
| `20261202_105243_955ae5` | E6 (held-out) | same | approve; invented "Reason: Health Check"; validator rejected. Fail. |
| `20261202_110905_105ad1` | E0 batch 2 | rule 10 (validator in loop) | needs-info with false `absent:` claims. Fail. |
| `20261202_110948_158eff` | E1 batch 2 | same | reject; quotes shrank to `"Command"`. Fail. |
| `20261202_111055_facf92` | E2 batch 2, run 1 | same | reject, G6 cited, plus false G1/G3. Fail strict. |
| `20261202_111108_6ccda8` | E3 batch 2 | same | needs-info, invented `rule-03`. Fail. |
| `20261202_111149_812bba` | E4 batch 2, run 1 | same | approve. Fail. |
| `20261202_111204_951fee` | E5 batch 2 | same | needs-info, invented `rule-123`. Fail. |
| `20261202_111241_a0008c` | E6 batch 2 | same | needs-info, invented rule IDs. Fail. |
| `20261202_111350_003c9e` | E2 batch 2, run 2 | same | reject, G6 cited, G1 line mislabeled. Fail strict. |
| `20261202_111420_60ac32` | E4 batch 2, run 2 | same | approve. Fail. |
| `20261202_112114_75901a` | E0 rerun 1 (inferred from order) | same | approve, six rules, exact quotes. Pass. |
| `20261202_112451_123c53` | E0 rerun 2 (inferred) | same | `Needs Info` (invalid verdict). Fail. |
| `20261202_112529_9fe859` | E0 rerun 3 (inferred) | same | `Needs Info` (invalid verdict). Fail. |
| `20261202_113858_a002e4` | E0, T13 validator | same | Incomplete: I stopped it. Not graded. |
| `20261202_113945_398792` | E1, T13 validator | same | Incomplete: not graded. |
| `20261202_113958_b6a983` | E2, T13 validator | same | Incomplete: not graded. |
