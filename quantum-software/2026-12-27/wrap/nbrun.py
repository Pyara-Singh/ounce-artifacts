"""Run a notebook's code cells, unchanged, in one namespace, printing each cell's last value as Jupyter would.

Lines that are notebook magics (! or %) become `pass`. A cell that contains any of the strings in NB_SKIP
(separated by '|') is not run. Stops at the first cell that raises.
"""
import ast, json, os, sys, traceback

path = sys.argv[1]
skip = [s for s in os.environ.get("NB_SKIP", "").split("|") if s]
cells = json.load(open(path, encoding="utf-8"))["cells"]
g = {"__name__": "__main__"}
n = 0
for index, cell in enumerate(cells):
    if cell["cell_type"] != "code":
        continue
    src = "".join(cell["source"])
    lines = [l[: len(l) - len(l.lstrip())] + "pass" if l.lstrip().startswith(("!", "%")) else l
             for l in src.split("\n")]
    src = "\n".join(lines)
    if any(s in src for s in skip):
        print(f"=== cell {index}: skipped", flush=True)
        continue
    print(f"=== cell {index}", flush=True)
    n += 1
    try:
        tree = ast.parse(src)
        last = None
        if tree.body and isinstance(tree.body[-1], ast.Expr) and not src.rstrip().endswith(";"):
            last = ast.Expression(tree.body.pop().value)
        exec(compile(tree, f"cell{index}", "exec"), g)
        if last is not None:
            value = eval(compile(last, f"cell{index}", "eval"), g)
            if value is not None:
                print(repr(value), flush=True)
    except Exception:
        traceback.print_exc()
        sys.exit(f"cell {index} raised")
print(f"=== ran {n} code cells", flush=True)
