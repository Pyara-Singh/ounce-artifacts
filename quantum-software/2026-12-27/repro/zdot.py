import numpy as np, ctypes, os
for k in (16, 26):
    print("auxv", k, hex(ctypes.CDLL(None).getauxval(k)))
m = np.array([[np.exp(2j*np.pi*0.1), 0], [0, 1]])
print(m.dot(m.T.conj()).tolist())
a = np.arange(12, dtype=np.complex128).reshape(3, 4) * (1+2j)
print((a @ a.T.conj())[0].tolist())
