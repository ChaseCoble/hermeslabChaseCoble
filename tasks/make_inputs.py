# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

"""Write the synthetic task inputs and prompts into one tar file.

Usage: python3 make_inputs.py OUTPUT.tar [--supply-rename] [--supply-generate]

Task A gets a human-supplied script, copied from scripts/analyze.py to
a/in/analyze.py, because the 8B model could not write one through a tool call.
The agent runs it; it does not author it.

Task B: by default the agent writes its own script in modules. With
--supply-rename the fallback scripts/rename.py is shipped as b/in/rename.py
(with the matching dry-run prompt) instead.

Task C: with --supply-generate, scripts/generate.py is shipped as c/in/generate.py
(with the matching prompt). The agent writes only out/summaries.txt and runs it.

Extract it on the server with:
    mkdir -p /opt/data/tasks && tar -xf tasks_in.tar -C /opt/data/tasks
"""

import io
import sys
import tarfile
from pathlib import Path

import tasks_lib as lib


def add_file(tar, name, data):
    info = tarfile.TarInfo(name)
    info.size = len(data)
    info.mode = 0o644
    info.mtime = 1796083200
    tar.addfile(info, io.BytesIO(data))


def add_dir(tar, name):
    info = tarfile.TarInfo(name)
    info.type = tarfile.DIRTYPE
    info.mode = 0o755
    info.mtime = 1796083200
    tar.addfile(info)


SCRIPTS = Path(__file__).resolve().parent / "scripts"
ANALYZE_SRC = SCRIPTS / "analyze.py"
RENAME_SRC = SCRIPTS / "rename.py"
GENERATE_SRC = SCRIPTS / "generate.py"


def main():
    flags = ("--supply-rename", "--supply-generate")
    args = [a for a in sys.argv[1:] if a not in flags]
    supply = "--supply-rename" in sys.argv[1:]
    supply_c = "--supply-generate" in sys.argv[1:]
    if len(args) != 1:
        print("usage: make_inputs.py OUTPUT.tar [--supply-rename] [--supply-generate]", file=sys.stderr)
        return 2
    needed = (ANALYZE_SRC,) + ((RENAME_SRC,) if supply else ()) + ((GENERATE_SRC,) if supply_c else ())
    for src in needed:
        if not src.is_file():
            print(f"missing {src}", file=sys.stderr)
            return 1
    with tarfile.open(args[0], "w") as tar:
        for task in ("a", "b", "c"):
            add_dir(tar, task)
            add_dir(tar, f"{task}/in")
            add_dir(tar, f"{task}/out")
        add_file(tar, "a/in/auth.log", lib.make_auth_log().encode())
        for name, data in lib.b_files().items():
            add_file(tar, f"b/in/{name}", data)
        add_file(tar, "c/in/ticket_template.md", lib.C_TEMPLATE.encode())
        add_file(tar, "c/in/alerts.csv", lib.c_alerts_csv().encode())
        if supply_c:
            add_file(tar, "c/in/generate.py", GENERATE_SRC.read_bytes())
        add_file(tar, "a/in/analyze.py", ANALYZE_SRC.read_bytes())
        if supply:
            add_file(tar, "b/in/rename.py", RENAME_SRC.read_bytes())
        add_file(tar, "a/prompt.txt", lib.PROMPT_A.encode())
        add_file(tar, "b/prompt.txt", (lib.PROMPT_B_SUPPLIED if supply else lib.PROMPT_B).encode())
        add_file(tar, "c/prompt.txt", (lib.PROMPT_C_SUPPLIED if supply_c else lib.PROMPT_C).encode())
    print(f"wrote {args[0]}" + (" (with supplied rename.py)" if supply else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
