# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

"""Write the synthetic task inputs and prompts into one tar file.

Usage: python3 make_inputs.py OUTPUT.tar

Extract it on the server with:
    mkdir -p /opt/data/tasks && tar -xf tasks_in.tar -C /opt/data/tasks
"""

import io
import sys
import tarfile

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


def main():
    if len(sys.argv) != 2:
        print("usage: make_inputs.py OUTPUT.tar", file=sys.stderr)
        return 2
    with tarfile.open(sys.argv[1], "w") as tar:
        for task in ("a", "b", "c"):
            add_dir(tar, task)
            add_dir(tar, f"{task}/in")
            add_dir(tar, f"{task}/out")
        add_file(tar, "a/in/auth.log", lib.make_auth_log().encode())
        for name, data in lib.b_files().items():
            add_file(tar, f"b/in/{name}", data)
        add_file(tar, "c/in/ticket_template.md", lib.C_TEMPLATE.encode())
        add_file(tar, "c/in/alerts.csv", lib.c_alerts_csv().encode())
        add_file(tar, "a/prompt.txt", lib.PROMPT_A.encode())
        add_file(tar, "b/prompt.txt", lib.PROMPT_B.encode())
        add_file(tar, "c/prompt.txt", lib.PROMPT_C.encode())
    print(f"wrote {sys.argv[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
