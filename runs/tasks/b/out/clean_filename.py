import os
import re

def clean_filename(filename):
    name, ext = os.path.splitext(filename)
    stem = re.sub(r'\s+', '_', name.lower())
    stem = ''.join([c for c in stem if c.isalnum() or c in ['_', '-']])
    stem = re.sub(r'_+', '_', stem)
    stem = stem.strip('_')
    # Corrected date handling step
    date_pattern = r'([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})'
    def format_date(match):
        month = int(match.group(2))
        day = int(match.group(3))
        return '{}-{:02d}-{:02d}'.format(match.group(1), month, day)
    stem = re.sub(date_pattern, format_date, stem)
    ext = ext.lower()
    return stem + ext