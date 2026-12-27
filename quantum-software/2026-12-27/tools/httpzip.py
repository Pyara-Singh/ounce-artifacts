"""List or extract members of a remote zip with HTTP range requests (TLS verification on)."""
import hashlib, io, os, sys, time, urllib.request, zipfile

class HttpFile(io.RawIOBase):
    def __init__(self, url):
        self.url, self.pos = url, 0
        self.cache_start, self.cache = 0, b""
        with self._get("bytes=-1") as r:
            self.size = int(r.headers["content-range"].split("/")[1])
    def _get(self, rng):
        for attempt in range(10):
            try:
                req = urllib.request.Request(self.url, headers={"Range": rng, "User-Agent": "generic-client"})
                r = urllib.request.urlopen(req, timeout=120)
                assert r.status == 206, r.status
                return r
            except urllib.error.HTTPError as e:
                if e.code != 429 and e.code < 500: raise
                time.sleep(int(e.headers.get("retry-after", "30")) + 1 if e.code == 429 else 5 * (attempt + 1))
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                time.sleep(5 * (attempt + 1))
        raise RuntimeError("giving up on " + rng)
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos
    def read(self, n=-1):
        if n < 0: n = self.size - self.pos
        n = min(n, self.size - self.pos)
        if n <= 0: return b""
        lo, hi = self.pos - self.cache_start, self.pos - self.cache_start + n
        if not (0 <= lo and hi <= len(self.cache)):
            want = max(n, int(os.environ.get('CHUNK', str(1 << 20))))
            end = min(self.size, self.pos + want)
            start = max(0, end - want) if end == self.size else self.pos
            with self._get(f"bytes={start}-{end-1}") as r:
                self.cache, self.cache_start = r.read(), start
            lo = self.pos - self.cache_start
        out = self.cache[lo:lo+n]
        self.pos += len(out)
        return out

if __name__ == "__main__":
    cmd, url = sys.argv[1], sys.argv[2]
    z = zipfile.ZipFile(HttpFile(url))
    if cmd == "list":
        for i in z.infolist():
            print(i.file_size, i.compress_size, i.filename)
    else:
        import concurrent.futures, threading
        out = sys.argv[3]
        tl = threading.local()
        def one(name):
            parts = name.split("/")
            assert ".." not in parts and not name.startswith("/")
            dest = os.path.join(out, name)
            if not hasattr(tl, "z"):
                tl.z = zipfile.ZipFile(HttpFile(url))
            info = tl.z.getinfo(name)
            if os.path.exists(dest) and os.path.getsize(dest) == info.file_size:
                data = open(dest, "rb").read()
            else:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                data = tl.z.read(name)
                with open(dest + ".part", "wb") as f:
                    f.write(data)
                os.replace(dest + ".part", dest)
            return f"{hashlib.sha256(data).hexdigest()} {len(data)} {name}"
        names = sys.stdin.read().splitlines()
        with concurrent.futures.ThreadPoolExecutor(6) as ex:
            for line in ex.map(one, names):
                print(line, flush=True)
