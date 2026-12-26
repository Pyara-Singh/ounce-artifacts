"""Extract only the named files of the named experiments from the archive.

usage: extract.py ZIP DEST EXPERIMENT_LIST FILE [FILE...]
"""
import os
import re
import sys
import zipfile

zpath, dest, list_path, wanted = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
with open(list_path) as f:
    experiments = f.read().split()
ok = re.compile(r"[a-z0-9_A-Z]+\Z")
with zipfile.ZipFile(zpath) as z:
    present = set(z.namelist())
    n = 0
    for e in experiments:
        if not ok.match(e):
            raise SystemExit("unexpected experiment name: " + repr(e))
        os.makedirs(os.path.join(dest, e), exist_ok=True)
        for w in wanted:
            member = e + "/" + w
            if member not in present:
                continue
            with open(os.path.join(dest, e, w), "wb") as out:
                out.write(z.read(member))
            n += 1
print("extracted", n, "files")
