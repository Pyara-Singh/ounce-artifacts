"""Seed random, numpy and Cirq's default generator, then run a script unchanged as __main__.

Also copies the prebuilt matplotlib font cache to /tmp, because ounce-core mounts --root read-only.
"""
import os, random, runpy, shutil, sys

os.makedirs("/tmp/qsw-mpl", exist_ok=True)
# copyfile, not copytree: qemu -L does not remap the xattr calls that copystat makes
shutil.copyfile("/home/quantumsw/mplconfig/fontlist-v3.11.0.json", "/tmp/qsw-mpl/fontlist-v3.11.0.json")
os.environ["MPLCONFIGDIR"] = "/tmp/qsw-mpl"
import numpy
import cirq

SEED = int(os.environ.get("QSEED", "1234"))
_seed = random.seed
def _seeded(a=None, version=2):   # quantum_teleportation.py calls random.seed(None), which would reseed from the OS
    _seed(SEED if a is None else a, version)
random.seed = _seeded
random.seed(SEED)
numpy.random.seed(SEED)
_default_rng = numpy.random.default_rng
def _rng(seed=None):   # SciPy's ARPACK asks default_rng(None) for its start vector, i.e. OS entropy
    return _default_rng(SEED if seed is None else seed)
numpy.random.default_rng = _rng
cirq.value.reseed_default_prng(SEED)   # Cirq >= 1.8 draws from its own OS-seeded generator
try:
    os.chdir("/home/quantumsw/work")   # the emulator starts in "/"; qemu is started in this directory
except OSError:
    pass
script = sys.argv[1]
sys.argv = sys.argv[1:]
sys.path[0] = os.path.dirname(script)
runpy.run_path(script, run_name="__main__")
if os.environ.get("QFIGS"):   # examples that only plot: print the plotted numbers and a hash of the rendered pixels
    import hashlib
    import matplotlib.pyplot as plt
    for n in plt.get_fignums():
        fig = plt.figure(n)
        fig.canvas.draw()
        print("figure", n, "rgba_sha256", hashlib.sha256(bytes(fig.canvas.buffer_rgba())).hexdigest())
        for ax in fig.axes:
            for line in ax.lines:
                print(" line", numpy.asarray(line.get_ydata()).tolist())
            for p in ax.patches:
                if hasattr(p, "get_height"):
                    print(" bar", p.get_height())
            for c in ax.collections:
                if c.get_array() is not None:
                    print(" collection", hashlib.sha256(numpy.ma.asarray(c.get_array()).astype("<f8").tobytes()).hexdigest())
