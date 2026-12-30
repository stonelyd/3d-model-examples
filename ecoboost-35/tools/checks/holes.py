"""Every `hole` feature of every part in the engine must have a fastener, stud, plug or dowel on its axis. Finds parts nobody bolted down.
--without PREFIX leaves out the fasteners whose path starts so (shows that the check can fail)."""
import os, sys, json, math, collections, re
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks")]
from interfaces import *
import order as OR
import numpy as np
IS = re.compile(r"^(bolt|stud|nut|plug|screw|dowel|.*-nut|.*-bolt|sensor|injector|spark|oil-filter|filter)")
def rot(z, x): z, x = np.array(z, float), np.array(x, float); return np.stack([x, np.cross(z, x), z], 1)
def num(v): return float(str(v).split()[0])
def holes(pid, seen={}):
    if pid in seen: return seen[pid]
    d = os.path.join(CAD, "parts", pid); out = []
    for f in json.load(open(os.path.join(d, "part.json")))["features"]:
        j = json.load(open(os.path.join(d, "features", f + ".json"), encoding="utf8"))
        if j["type"] != "hole": continue
        k = json.load(open(os.path.join(d, "features", j["sketch"] + ".json"), encoding="utf8")); pl = k["placement"]; M = rot(pl["z"], pl["x"]); o = np.array([num(c) for c in pl["origin"]])
        for n, e in k["entities"].items():
            if e["type"] == "point": out.append((f"{f}.{n}", o + M @ np.array([1000*e["m"][0], 1000*e["m"][1], 0]), M[:, 2], str(j.get("spec") or j.get("diameter"))))
    seen[pid] = out; return out
def run(L, without=()):
    F = [(np.array(o, float), np.array(z, float)) for p, (q, o, z, x) in L.items() if IS.match(q) and not any(p.startswith(w) for w in without)]; O = np.array([f[0] for f in F]); Z = np.array([f[1] for f in F]); bad = collections.defaultdict(list); n = 0
    for p, (q, o, z, x) in L.items():
        M = rot(z, x)
        for h, c, a, spec in holes(q):
            n += 1; c = np.array(o) + M @ c; a = M @ a; d = c - O; t = (d*Z).sum(1); off = np.linalg.norm(d - t[:, None]*Z, axis=1)
            if not ((off < .5) & (np.abs(Z @ a) > .99) & (np.abs(t) < 90)).any(): bad[(p, q)].append(f"{h} {spec} at ({c[0]:.1f}, {c[1]:.1f}, {c[2]:.1f})")
    return n, len(F), bad
if __name__ == "__main__":
    A = sys.argv[1:]; w = []
    while "--without" in A: i = A.index("--without"); w.append(A.pop(i + 1)); A.pop(i)
    L = OR.leaves(connect(), "eb35-0000"); n, m, bad = run(L, w)
    for (p, q), v in bad.items(): print(p, f"({q})", "; ".join(v))
    print(n, "holes,", m, "fasteners,", sum(map(len, bad.values())), "holes without one")
