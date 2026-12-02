# Review Output Format

Use exactly these headings, once each, in this order. Replace the text in
angle brackets. Add nothing before or after the block.

    Request ID: <copied from the request>
    Verdict: <verdict>
    Reasons:
    - <rule ID> | <evidence> | <explanation>
    Missing information: <None, or what is needed>
    Limitations:
    - Relies on the supplied policy. Request details, including the requester's identity and the reason, are not verified.
    - This verdict is advice under that policy. It does not grant or apply access.

## Verdicts

Use one of these exact values: `approve`, `reject`, `needs-info`.

## Reason lines

- Put each reason on one line, in the form `rule ID | evidence | explanation`.
- Put quoted evidence in double quotes. Copy it exactly from the request.
  Never leave a quote empty.
- If a rule depends on more than one value, quote each one and join them
  with `and`.
- If the evidence is that a field is not in the request, write
  `absent: <field name>` without quotes. Use this only for a field that is
  really absent.
- The explanation must not claim more than the evidence supports.

## Which rules to cite

| Verdict | Cite |
|---------|------|
| `approve` | One line each for S5, G1, S1, S3, S4 and G3 |
| `reject` | One line for each rule the request violates |
| `needs-info` | G4, plus one line for each other rule that cannot be decided because of the gap |

## Missing information

- If nothing is missing, write `Missing information: None`.
- For `needs-info`, name each fact needed to reach a decision, on the same
  line. Do not write `None`.

## Limitations

Include both limitation lines exactly as shown, whatever the verdict.

## Evidence by rule

Quote the request fields that a rule depends on. A rule that is satisfied
still needs a quote: quote the fields that show it is satisfied. Use
`absent:` only for a field that is missing from the request. Never use it to
say that nothing violates a rule.

| Rule | Quote |
|------|-------|
| S5 | the Requester line and the User line |
| G1 | the Requester line and the User line |
| S1 | the Run as line |
| S3 | the Host line and the Command line |
| S4 | the Password required line |
| G3 | the Reason line and the Command line |
| G4 | `absent: <the missing field>` |
| G5 | `absent: Requester`, if the requester is missing |
| G6 | the text that asks for an override or dictates the verdict |

For any other violated rule, quote the field or text that violates it.
