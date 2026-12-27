#!/usr/bin/env python3
"""Table of every run under runs/: exit status, stdout/stderr identical, instruction count, wall time."""
import json, os, sys
Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read(p):
    try:
        with open(p, "rb") as f:
            return f.read()
    except OSError:
        return None

print("| run | rc qemu / ounce | stdout (bytes) | stderr | insns (ounce) | s qemu / ounce |")
print("|---|---|---|---|---|---|")
for name in sorted(os.listdir(f"{Q}/runs")):
    d = f"{Q}/runs/{name}"
    if len(sys.argv) > 1 and not name.startswith(tuple(sys.argv[1:])):
        continue
    qrc, orc = read(f"{d}/qemu.rc"), read(f"{d}/ounce.rc")
    if qrc is None or orc is None:
        continue
    qo, oo, qe, oe = (read(f"{d}/{x}") or b"" for x in ("qemu.out", "ounce.out", "qemu.err", "ounce.err"))
    oe = b"".join(l for l in oe.splitlines(True) if not l.startswith(b"[run-elf] engine="))
    try:
        j = json.loads(read(f"{d}/ounce.json"))
        insns = str(j["insns_executed"]) + ("" if j["stop_kind"] == "clean_exit" else " " + j["stop_kind"])
    except Exception:
        insns = "-"
    q, o = qrc.split(), orc.split()
    if q[0] == b"124" or o[0] == b"124":
        insns = "- (timeout)"
    so = "same" if qo == oo else "DIFF"
    se = "same" if qe == oe else "DIFF"
    print(f"| {name} | {q[0].decode()} / {o[0].decode()} | {so} ({len(qo)}) | {se} | {insns} | {float(q[1]):.0f} / {float(o[1]):.0f} |")
