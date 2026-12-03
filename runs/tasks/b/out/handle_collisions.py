from clean_filename import clean_filename
import os

def handle_collisions(names):
    cleaned_names_count = {}
    collisions = []
    for original_name in sorted(names):
        cleaned_name = clean_filename(original_name)
        if cleaned_name in cleaned_names_count:
            count = cleaned_names_count[cleaned_name]
            if count == 1:
                base, ext = os.path.splitext(cleaned_name)
                new_name = f'{base}_2{ext}'
            elif count == 2:
                base, ext = os.path.splitext(cleaned_name)
                new_name = f'{base}_3{ext}'
            else:
                base, ext = os.path.splitext(cleaned_name)
                new_name = f'{base}_{count+1}{ext}'
            collisions.append((original_name, new_name))
            cleaned_names_count[cleaned_name] += 1
        else:
            collisions.append((original_name, cleaned_name))
            cleaned_names_count[cleaned_name] = 1
    return collisions