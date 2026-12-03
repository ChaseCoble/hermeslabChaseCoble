# INF601 - Advanced Programming in Python
# Chase Coble
# Hermes Lab

# rename.py - Task B: copy files to cleaned-up names and write manifest.csv.
# Human-supplied (the 8B model could not author a script through a tool call).
# Without --apply it only prints the plan. With --apply it copies and writes
# the manifest. It never changes or deletes anything in the input folder.
# Usage: python3 rename.py [--apply] [IN_DIR OUT_DIR]
import csv
import hashlib
import os
import re
import shutil
import sys

DEFAULT_IN = "/opt/data/tasks/b/in"
DEFAULT_OUT = "/opt/data/tasks/b/out"


def clean(name):
    """Return the cleaned-up name (before collision handling)."""
    stem, dot, ext = name.rpartition(".")
    stem = stem.lower().replace(" ", "_")
    stem = re.sub(r"[^a-z0-9_-]", "", stem)
    stem = re.sub(r"_+", "_", stem).strip("_")
    stem = re.sub(
        r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)",
        lambda m: "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3))),
        stem,
    )
    return stem + "." + ext.lower()


def plan(names):
    """Map each original to its new name; collisions get _2, _3 in sorted() order."""
    seen = {}
    result = []
    for original in sorted(names):
        new = clean(original)
        seen[new] = seen.get(new, 0) + 1
        if seen[new] > 1:
            stem, _, ext = new.rpartition(".")
            new = "%s_%d.%s" % (stem, seen[new], ext)
        result.append((original, new))
    return result


def main():
    argv = sys.argv[1:]
    apply = "--apply" in argv
    args = [a for a in argv if a != "--apply"]
    in_dir, out_dir = (args[0], args[1]) if len(args) == 2 else (DEFAULT_IN, DEFAULT_OUT)

    names = [n for n in os.listdir(in_dir) if os.path.isfile(os.path.join(in_dir, n)) and n != "rename.py"]
    rows = plan(names)

    if not apply:
        for original, new in rows:
            print("%s -> %s" % (original, new))
        print("plan: %d files (dry run, nothing changed)" % len(rows))
        return 0

    manifest = []
    for original, new in rows:
        src = os.path.join(in_dir, original)
        shutil.copyfile(src, os.path.join(out_dir, new))
        with open(src, "rb") as f:
            manifest.append([original, new, hashlib.sha256(f.read()).hexdigest()])
    with open(os.path.join(out_dir, "manifest.csv"), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["original", "new", "sha256"])
        writer.writerows(manifest)
    print("copied %d files, wrote manifest.csv with %d rows" % (len(rows), len(manifest)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
