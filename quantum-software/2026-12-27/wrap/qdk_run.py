"""Run one Q# sample (a .qs file or a project directory) unchanged, with the simulator seeds fixed."""
import collections, os, sys
os.environ["QDK_PYTHON_TELEMETRY"] = "none"   # also set by the caller; qdk reads it at import
from qdk import qsharp

SEED = int(os.environ.get("QSEED", "1234"))
SHOTS = int(os.environ.get("QSHOTS", "100"))
path = sys.argv[1]
project = os.path.isdir(path)
if project:
    qsharp.init(project_root=path)
qsharp.set_quantum_seed(SEED)
qsharp.set_classical_seed(SEED)
if not project:
    with open(path, encoding="utf-8") as f:
        qsharp.eval(f.read())
entry = "Main.Main()" if project else "Main()"
print("--- one run", flush=True)
print("result:", repr(qsharp.eval(entry)), flush=True)
print(f"--- {SHOTS} shots", flush=True)
results = qsharp.run(entry, shots=SHOTS, seed=SEED, save_events=True)
for key, count in sorted(collections.Counter(repr(r["result"]) for r in results).items()):
    print(count, key)
print("messages/dumps of shot 0:", results[0]["messages"], [str(d) for d in results[0]["dumps"]])
