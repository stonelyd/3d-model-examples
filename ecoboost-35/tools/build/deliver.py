"""Deliverables from the finished assembly. python build/deliver.py [bom] [sequence] [explode] [step]"""
import os, sys, json, csv, subprocess, collections, math
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks"), os.path.join(R_, "build")]
from interfaces import *
import sequence as SQ, order as OR, numpy as np
from materials import rule
D = os.path.join(os.path.dirname(R_), "export"); os.makedirs(D, exist_ok=True); ASM = "eb35-0000"; RES = os.path.join(R_, "checks", "results")
def cli(*a, t=600):
    r = subprocess.run([EXE, "-C", CAD, *a], capture_output=True, text=True, encoding="utf8", timeout=t)
    if r.returncode: print("FAILED", a[:3], r.stdout[:600], r.stderr[:300])
    return r.stdout
def meshes(cad, L):
    """Volume (mm3) and vertices of each part from ryucad's STL, kept in results/volumes.json for the masses."""
    out = {}
    for p in sorted({q[0] for q in L.values()}): v = stl(cad, p, chord="0.05 mm"); out[p] = (float(np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum()/6), v)
    return out
def props():
    """number, name, material from the project; process and make or buy from the part scripts."""
    from assembly import engine as EN; import kit; reg = {}; init = kit.Part.__init__
    def keep(s, *a, **k): init(s, *a, **k); reg[s.id] = s
    kit.Part.__init__ = keep
    try: EN.engine()
    finally: kit.Part.__init__ = init
    out = {}
    for d in os.listdir(os.path.join(CAD, "parts")):
        f = os.path.join(CAD, "parts", d, "properties.json")
        if os.path.exists(f): out[d] = json.load(open(f, encoding="utf8")); q = reg.get(d); out[d].update(process=getattr(q, "process", ""), source=getattr(q, "make", ""))
    return out
def bom(cad, L):
    cli("bom", ASM, "--out", os.path.join(D, "bom-indented.csv")); cli("bom", ASM, "--flat", "--out", os.path.join(D, "bom-flat-ryucad.csv"))
    P = props(); M = meshes(cad, L); q = collections.Counter(v[0] for v in L.values()); rows = []; tot = 0
    for p in sorted(q, key=lambda p: P[p]["number"]):
        a = P[p]; r = rule(a.get("material", "")); m = M[p][0]*1e-9*(r[1] if r else 0); tot += m*q[p]; rows.append([a["number"], a["name"], p, q[p], a.get("material", ""), a.get("process", ""), a.get("source", ""), round(M[p][0]/1000, 3), round(m*1000, 1), round(m*q[p]*1000, 1)])
    with open(os.path.join(D, "bom-flat-mass.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["#", "Part number", "Name", "ryucad part", "Quantity", "Material", "Process", "Make or buy", "Volume cm3", "Mass each g", "Mass total g"]); [w.writerow([i + 1, *r]) for i, r in enumerate(rows)]
    n_f = sum(v for p, v in q.items() if p.split("-")[0] in ("bolt", "nut", "stud") or p in ("rod-bolt",)); json.dump(dict(parts=sum(q.values()), kinds=len(q), fasteners=n_f, mass_kg=tot), open(os.path.join(RES, "bom.json"), "w")); print(f"{len(q)} different parts, {sum(q.values())} in all, {n_f} fasteners, mass {tot:.1f} kg")
def sequence(L):
    G, miss, tw = SQ.match(list(L)); assert not miss and not tw, (miss[:5], tw); P = props(); chk = {r[0]: r[1] for r in json.load(open(os.path.join(RES, "build-order.json")))} if os.path.exists(os.path.join(RES, "build-order.json")) else {}; w = {(1, 0, 0): "from the rear", (-1, 0, 0): "from the front", (0, 0, 1): "from above", (0, 0, -1): "from below", (0, 1, 0): "from the right", (0, -1, 0): "from the left"}
    def way(s):
        if s["way"] is None: return ""
        if isinstance(s["way"], str): return "along its own axis"
        if isinstance(s["way"], list): return "from below, then sideways onto its pad"
        v = unit(s["way"])
        for b in "RL":
            if dot(v, bank_frame(b).z) > .999: return f"square to the {b}H deck"
        return w.get(tuple(round(x) for x in v), "square to its joint face") if max(map(abs, v)) > .999 else "square to its joint face"
    lines = ["# Assembly sequence, EB35-0000 EcoBoost 3.5 V6", "", f"{len(SQ.S)} steps, {len(L)} parts. Each part of the engine is in exactly one step. The last column is the result of `checks/order.py`: the step's parts were drawn back out along the stated way in ryucad with everything from the earlier steps in place, and nothing but threads and listed press fits touched.", "", "| # | Fit | Parts (quantity x number) | Way in | Drawn-out check |", "|---|-----|---------------------------|--------|-----------------|"]
    for s in SQ.S:
        c = collections.Counter(P[L[p][0]]["number"] + " " + P[L[p][0]]["name"] for p in G[s["n"]]); lst = "; ".join(f"{k} x {v}" for v, k in sorted(c.items())); r = chk.get(s["n"], ""); r = "clear" if r == "free" else r.replace("not checked: ", "not checked, ").replace("flexible", "part flexes or opens to fit")
        lines.append(f"| {s['n']} | {s['title']}{' (' + s['tool'] + ')' if s['tool'] else ''} | {lst} | {way(s)} | {r} |")
    f = os.path.join(RES, "bench-order.json")
    if os.path.exists(f):
        lines += ["", "## Units built up on the bench first", "", "Checked the same way by `checks/bench.py`.", "", "| # | Unit | Step | Parts | Checked in ryucad |", "|---|------|------|-------|-------------------|"]
        for i, (u, t, r, k) in enumerate(json.load(open(f)), 1): lines.append(f"| {i} | {u} | {t} | {k} | {'clear' if r == 'free' else r} |")
    open(os.path.join(D, "assembly-sequence.md"), "w", encoding="utf8").write("\n".join(lines) + "\n"); print("sequence", len(SQ.S), "steps")
LANES = {"front": (-1, 0, 0), "rear": (1, 0, 0), "up": (0, 0, 1), "down": (0, 0, -1), "right": (0, 1, 0), "left": (0, -1, 0), "bankR": bank_frame("R").z, "bankL": bank_frame("L").z}
STAGES = [("stage-1-short-block", 2, 24), ("stage-2-heads-and-valvetrain", 25, 36), ("stage-3-timing-covers-ignition", 37, 68), ("stage-4-fuel-coolant-intake", 69, 86), ("stage-5-exhaust-turbos-accessories", 87, 126)]
def explode(cad, L):
    """Each step moves out along the lane nearest its way in, far enough to clear what went in before it on that lane. One explode of the
    whole engine, and one a stage in which everything fitted earlier stays together."""
    G, *_ = SQ.match(list(L)); V = meshes(cad, L); GAP = 26; box = {}
    for p, (pid, o, z, x) in L.items(): v = V[pid][1].reshape(-1, 3); y = cross(z, x); box[p] = v @ np.array([x, y, z]) + np.array(o)
    assert STAGES[-1][2] == len(SQ.S), "stages do not cover the sequence"
    for name, n0, n1 in [("assembly-order", 2, len(SQ.S))] + STAGES:
        steps = []; reach = {}; base = [p for s in SQ.S if s["n"] < n0 for p in G[s["n"]]]
        for s in SQ.S[n0-1:n1]:
            by = collections.defaultdict(list)
            for p in G[s["n"]]:
                d = s["way"][0] if isinstance(s["way"], list) else s["way"] if isinstance(s["way"], tuple) else (L[p][2] if s["way"] == "z" else s.get("lane") or lane_of_flex(L, p))
                by[max(LANES, key=lambda k: dot(LANES[k], unit(d)))].append(p)
            for ln, ps in by.items():
                d = np.array(LANES[ln]); lo = min((box[p] @ d).min() for p in ps); hi = max((box[p] @ d).max() for p in ps); r = reach.get(ln)
                if r is None: r = max((box[p] @ d).max() for p in base)
                t = max(0.0, r + GAP - lo); reach[ln] = hi + t; steps.append({"instances": sorted(ps), "translate": [mm(round(float(t*c), 1)) for c in d]})
        cad.call("explode.save", part=ASM, explode=name, steps=steps); print("explode", name, len(steps), "moves", {k: round(float(v)) for k, v in reach.items()})
    json.dump({n: [p for s in SQ.S if s["n"] > n1 for p in G[s["n"]]] for n, n0, n1 in STAGES}, open(os.path.join(RES, "explode-later-parts.json"), "w"))
def lane_of_flex(L, p): return (-1, 0, 0)
def step_export():
    f = os.path.join(D, "EB35-0000.step"); print(cli("export", ASM, "--format", "step", "--out", f, t=1500)[:500]); print(os.path.getsize(f)//2**20, "MB")
if __name__ == "__main__":
    A = sys.argv[1:] or ["bom", "sequence", "explode", "step"]; cad = connect(); L = OR.leaves(cad, ASM)
    if "bom" in A: bom(cad, L)
    if "sequence" in A: sequence(L)
    if "explode" in A: explode(cad, L)
    if "step" in A: step_export()
