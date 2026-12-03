import os
from pathlib import Path
from shutil import copy2
from handle_collisions import handle_collisions
from clean_filename import clean_filename


def copy_files(in_dir, out_dir):
    files = os.listdir(in_dir)
    new_names = handle_collisions(files)
    for original_name in sorted(files):
        clean_name = clean_filename(original_name)
        if clean_name in new_names:
            new_name = new_names[clean_name]
        else:
            new_name = clean_name

        in_path = Path(in_dir) / original_name
        out_path = Path(out_dir) / new_name
        copy2(str(in_path), str(out_path))