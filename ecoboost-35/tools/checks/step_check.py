"""The exported STEP read back: python checks/step_check.py FOLDER, a ryucad project the file was imported into.
Counts parts, compares every position with the model and every part's mesh volume with the original's."""
import os, sys, collections
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks")]
from interfaces import *
import order as OR, numpy as np
def vol(c, p): v = stl(c, p, chord="0.05 mm"); return float(np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum()/6)
if __name__ == "__main__":
    a = connect(); b = ryucad.connect(sys.argv[1], as_="stepchk"); roots = [p["id"] if isinstance(p, dict) else p for p in b.call("part.list")["parts"]] if False else ["eb35-0000"]
    A, B = OR.leaves(a, "eb35-0000"), OR.leaves(b, sys.argv[2] if len(sys.argv) > 2 else "eb35-0000"); print("instances", len(A), "in the model,", len(B), "in the STEP file")
    key = lambda q: tuple(round(c, 2) + 0.0 for c in q[1]); ca, cb = collections.Counter(map(key, A.values())), collections.Counter(map(key, B.values())); print("positions in one and not the other (0.01 mm):", sum((ca - cb).values()), sum((cb - ca).values()))
    pa = {}
    for q in A.values(): pa.setdefault(key(q), []).append(q[0])
    mp = {}
    for q in B.values():
        k = pa.get(key(q), [])
        if len(set(k)) == 1: mp.setdefault(k[0], q[0])
    w = []; n = 0
    for p, q in sorted(mp.items()): va, vb = vol(a, p), vol(b, q); n += 1; w.append((abs(vb/va - 1), p, q, va, vb))
    w.sort(reverse=True); print(n, "part volumes compared; largest differences:", [(f"{100*x[0]:.4f} %", x[1]) for x in w[:4]])
