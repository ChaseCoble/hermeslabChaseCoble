import csv
import hashlib

def generate_manifest(pairs, in_dir, out_dir):
    with open(out_dir + '/manifest.csv', 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['original', 'new', 'sha256'])
        for original, new in pairs:
            with open(in_dir + '/' + original, 'rb') as infile:
                sha256 = hashlib.sha256()
                while chunk := infile.read(4096):
                    sha256.update(chunk)
            writer.writerow([original, new, sha256.hexdigest()])