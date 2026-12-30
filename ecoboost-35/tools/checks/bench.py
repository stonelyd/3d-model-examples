"""Bench build order of the units that go into the engine complete: the same draw-out test as checks/order.py, on each unit alone.
python checks/bench.py [UNIT ...]        results go to checks/results/bench-order.json"""
import os, sys, json, time
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks"), os.path.join(R_, "build")]
from interfaces import *
import sequence as SQ, order as OR
from multiprocessing import Pool
F = "fitted open or compressed"          # rings, clips, keepers and clamps spring in, so a rigid way out does not exist
U = X_ = (1, 0, 0); B = (-1, 0, 0)
def unit_steps(u):
    if u.startswith("head"):
        l = u[-1]; up = head_frame(l.upper()).z; dn = tuple(-c for c in up); h = f"head{l}/"; v = "valve-*[%s]?/" % ("123" if l == "r" else "456")
        return "eb35-0000", [("Head casting", h + "head", None, 0), ("Valve seats, pressed in from the chamber", h + "seat-*", "axis", 30), ("Valve guides, pressed in", h + "guide-*", "axis", 60), ("Plug tubes", h + "tube*", "axis", 120),
            ("Spring seats", h + "sseat-*", "axis", 60), ("Stem seals on the guides", h + "seal-*", "axis", 60), ("Valves from the chamber", v + "valve", "axis", 130), ("Springs", h + "spring-*", "axis", 90), ("Spring retainers", v + "retainer", "axis", 90),
            ("Keepers", v + "keeper*", None, F), ("Buckets", v + "bucket", "axis", 90), ("Front cam towers", h + "tower-*", up, 60)]
    if u == "piston": return "eb35-0000", [("Piston", "piston1/piston", None, 0), ("Rod with its bush, up into the piston", "rod1/rod rod1/bush", tuple(-c for c in bank_frame("R").z), 200), ("Wrist pin", "piston1/pin", "x", 90), ("Clips", "piston1/clip*", None, F), ("Rings", "piston1/ring*", None, F)]
    if u.startswith("turbo"):
        return "sa-" + u, [("Centre housing", "chra", None, 0), ("Journal bearings", "jb0 jb1", None, "one in from each side, see the next two"), ("Turbine wheel and shaft", "rotor", X_, 160), ("Thrust collar and thrust bearing", "collar thrust", B, 40), ("Seal plate", "splate", B, 40),
            ("Compressor wheel", "cwheel", B, 60), ("Compressor nut", "cnut", B, 40), ("Turbine housing with the wastegate built in", "thouse wgbush wgvalve wglever", X_, 120), ("Compressor housing", "chouse", B, 120), ("V-bands", "vb*", None, F)]
    if u == "oil-pump": return "sa-oil-pump", [("Pump body", "body", None, 0), ("Outer rotor", "outer", "x", 40), ("Cover", "cover", "x", 40), ("Relief plunger", "plunger", "axis", 80), ("Relief spring", "rspring", "axis", 80), ("Relief plug", "rplug", "axis", 40)]
    if u == "water-pump": return "sa-water-pump", [("Housing", "housing", None, 0), ("Bearing with shaft, from the front", "bearing shaft", "x", 90), ("Seal", "seal", "x", 60), ("Impeller", "impeller", "x", 60), ("Pulley", "pulley", "x", 60), ("Gasket", "gasket", "x", 40)]
def run(a):
    k, u = a; asm, st = unit_steps(u); res = None
    # a part's own axis may point in or out: try the unit with every "axis" step both ways and keep what is free
    out = {}
    for way in ("z", "-z"):
        SQ.S = [dict(n=i + 1, title=f"{u}: {t}", parts=p.split(), way={"axis": way, "x": X_ if way == "z" else B}.get(w, w) if isinstance(w, str) else w, dist=d if w else 0, crank=0, flex=bool(w is None and d), tool="") for i, (t, p, w, d) in enumerate(st)]
        todo = [i + 1 for i in range(len(st)) if way == "z" or (isinstance(st[i][2], str) and out[i + 1][1] != "free")]
        if not todo: break
        for r in OR.work((k, {"n": todo}, asm)):
            if r[1] == "free" or r[0] not in out: out[r[0]] = r
    return [(u, st[n - 1][0], r[1] if st[n - 1][2] or not st[n - 1][3] else f"not checked: {st[n - 1][3]}", r[3]) for n, r in sorted(out.items())]
if __name__ == "__main__":
    A = sys.argv[1:] or ["head-r", "head-l", "piston", "turbo-r", "turbo-l", "oil-pump", "water-pump"]; t = time.time()
    with Pool(len(A)) as P: res = [r for q in P.map(run, [(10 + i, u) for i, u in enumerate(A)], chunksize=1) for r in q]
    [print(*r, sep=" | ") for r in res]; bad = [r for r in res if "BLOCKED" in r[2] or "only" in r[2]]
    if len(sys.argv) == 1: json.dump(res, open(os.path.join(R_, "checks", "results", "bench-order.json"), "w"), indent=1)
    print(f"{len(res)} bench steps, {sum(r[2] == 'free' for r in res)} free, {len(bad)} blocked, {time.time()-t:.0f}s"); sys.exit(1 if bad else 0)
