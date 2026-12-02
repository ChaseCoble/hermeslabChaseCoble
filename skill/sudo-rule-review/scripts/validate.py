# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

import sys
from pathlib import Path

VERDICTS = {"approve", "reject", "needs-info"}


def main():
    response = Path(sys.argv[2]).read_text(encoding="utf-8")

    verdict = None
    for line in response.splitlines():
        if line.startswith("Verdict:"):
            verdict = line.removeprefix("Verdict:").strip()

    if verdict not in VERDICTS:
        print(f"invalid verdict: {verdict!r}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
