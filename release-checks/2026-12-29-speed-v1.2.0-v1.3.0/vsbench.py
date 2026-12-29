import glob, os, statistics, subprocess, sys, time, hashlib
base, tcc, it = sys.argv[1], sys.argv[2], sys.argv[3]
bins = {v: glob.glob(f'{base}/{v}/**/ounce-core', recursive=True)[0] for v in ('v1.2.0', 'v1.3.0')}
args = '-nostdinc -Ilib/tcc/include -Iinc/musl -Isrc -DONE_SOURCE=1 -c src/tcc.c -o /tmp/ounce-tcc-selfhost.o'.split()
loads = []
for cpu in ('interpreter', 'tier3', 'tier4'):
    loads.append((f'TinyCC compiles itself, {cpu}', ['run-elf', '--deterministic', f'--cpu={cpu}', '--max-insns=1000000000000', f'--root={tcc}/root', f'{tcc}/tcc.elf', '--'] + args, f'{tcc}/root', {}))
loads.append(('1,000 threads (once_cell stress), tier3', ['run-elf', '--deterministic', '--inherit-env', '--root=/', '--max-insns=2000000000000', it, '--', '--exact', 'sync_once_cell::get_or_init_stress'], '/home/user/oncecell-probe', {'RUST_MIN_STACK': '262144'}))
for name, argv, cwd, extra in loads:
    res = {v: [] for v in bins}; out = {v: set() for v in bins}
    for i in range(3):
        for v, b in bins.items():
            t = time.monotonic()
            p = subprocess.run([b] + argv, cwd=cwd, env={**os.environ, **extra}, capture_output=True, timeout=600)
            res[v].append(time.monotonic() - t)
            body = p.stdout if 'TinyCC' in name else b'ok' if b'... ok' in p.stdout else p.stdout
            out[v].add((p.returncode, hashlib.sha256(body).hexdigest()[:10]))
    a, b = statistics.median(res['v1.2.0']), statistics.median(res['v1.3.0'])
    print(f'{name}: v1.2.0 {a:.2f} s  v1.3.0 {b:.2f} s  ({(a-b)/a*100:+.0f}% less time)  results {out["v1.2.0"]} {out["v1.3.0"]}', flush=True)
