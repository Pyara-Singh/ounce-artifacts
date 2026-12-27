import ctypes
libc = ctypes.CDLL(None, use_errno=True)
for name in ("setfsuid", "setfsgid"):          # setfs*id(-1) only reads: Linux returns the current id, never an error
    r = getattr(libc, name)(-1)
    print(name, r, ctypes.get_errno())
