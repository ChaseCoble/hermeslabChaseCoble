import os
import shutil
from handle_collisions import handle_collisions
from generate_manifest import generate_manifest

IN = "/opt/data/tasks/b/in"
OUT = "/opt/data/tasks/b/out"

names = os.listdir(IN)
pairs = handle_collisions(names)
for original, new in pairs:
    shutil.copyfile(os.path.join(IN, original), os.path.join(OUT, new))
generate_manifest(pairs, IN, OUT)
print(f'Copied {len(pairs)} files.')