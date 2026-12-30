"""Sealed-circuit check on tq-seal (engine at crank 0, valves shut, fluid volumes in place).

1. Intrusion: ryucad `interference` between every fluid volume and everything else. Nothing may share volume with a fluid.
2. Coverage: every point of a fluid's boundary, stepped 0.12 mm outward, must lie in a part or in the next segment of the
   same circuit. ryucad has no such check, so its own meshes of the parts are tested here. What is left bare is grouped
   into patches; each must be one of the circuit's designated openings.
python checks/seal.py [circuit ...] [--leak INSTANCE]     --leak leaves one part out, to show that the check can fail"""
import os, sys, time, json, collections, math
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks")]
from interfaces import *
import numpy as np, trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
from parts import fluid as FV, coolant as C, oil as O, turbo as T, exhaust as X, external as E, intake as I
ASM, STEP, OUT = "tq-seal", 2.0, 0.12
CIRC = {"coolant": ["coolant-"], "oil": ["oil-"], "exhaust": ["exhaust-"], "air": ["air-"], "vent": ["vent-"]}
HAIR = 0.025        # mm: a bare patch no wider than this around its own size is the annulus of a running or push fit (stem in guide 0.02 mm, hose on nipple 0.02 mm)
def circuit(iid): return next((c for c, p in CIRC.items() if any(iid.startswith("fv-" + q) for q in p)), None)
# designated openings: name -> (frame with z along the opening's axis, radius, half length of the zone)
def designated(c):
    s = SX = {"R": 1, "L": -1}; D = {}
    if c == "coolant":
        D["from the radiator (pump inlet neck)"] = (Frame((C.XN, 0, C.ZN + 37)), 13, 2); t = FV.pose("crossover/outlet")[1]; D["to the radiator (outlet elbow)"] = (t * Frame((52, 0, 32), (1, 0, 0)), 13, 2)
    if c == "oil":
        D["sump, strainer mouth"] = (Frame((O.PKX, O.SUC[0], O.PKZ)), 31.5, 2.5)
        for i, x in enumerate(MAINS): D[f"main bearing {i+1} feed"] = (Frame((x, 0, R_MB)), 5, 3)
        for b in "RL":
            D[f"turbo {b} bearings, feed"] = (Frame(FV.TF[b].pt((0, 0, 0)), (1, 0, 0)), T.BR + 1.5, 30); D[f"turbo {b} bearing drain into the centre housing"] = (Frame(FV.TF[b].pt((0, 0, 0)), (1, 0, 0)), 17.5, 9.5); D[f"turbo {b} drain to the crankcase"] = (Frame((DRN[0], s[b]*CASE_R, DRN[1]), (0, 1, 0)), 7, 2)
            for k in "ie": D[f"cam bearings {k}{b}"] = (Frame(HF_(b, k), (1, 0, 0)), cam_j_r + .6, 420)
    if c in ("air", "exhaust"):
        k = "i" if c == "air" else "e"
        for b in "RL":
            for cy, i, x in valves(b, k): D[f"valve throat {k}{cy}{i}"] = (head_frame(b) * vframe(b, k, x), VALVE[k]["d"]/2 + 1, 10)
            if c == "air": e = E.inlet_pts(b)[-1]; D[f"air filter, inlet {b}"] = (Frame(e, (0, 1, 0)), 22, 2); D[f"shaft clearance, compressor {b}"] = (Frame(FV.TF[b].pt((-34, 0, 0)), (1, 0, 0)), 6.5, 2)
            else: D[f"tailpipe {b}"] = (Frame(FV.TF[b].pt((T.XOUT + 95, 0, -150))), 25, 2); D[f"shaft clearance, turbine {b}"] = (Frame(FV.TF[b].pt((33, 0, 0)), (1, 0, 0)), 6.5, 2)
    if c == "air":
        D["crankcase vent joins at the plenum"] = (Frame((*I.NIP, I.PZ[1] - 4)), 6, 30); e = E.inlet_pts("R")[-1]; D["crankcase vent joins at the air inlet elbow"] = (Frame((e[0], e[1] - 24, e[2] + E.T_IN_R - 2)), 6, 5)
    if c == "vent":
        a = E.cover_pt("L", *E.PCV, 0); D["left cam cover"] = (Frame(a, head_frame("L").z), 10, 12); a = E.cover_pt("R", *E.BREATHER, -4); D["right cam cover"] = (Frame(a, head_frame("R").z), 6, 2)
        D["plenum"] = (Frame((*I.NIP, I.PZ[1] - 4)), 6, 2); e = E.inlet_pts("R")[-1]; D["air inlet elbow"] = (Frame((e[0], e[1] - 24, e[2] + E.T_IN_R - 2)), 6, 3)
    return D
def HF_(b, k): c = VALVE[k]["cam"]; return head_frame(b).pt((160, SGN[b]*c[0], c[1]))
def leaves(cad):
    out = {}
    def go(ins, pre):
        for i in ins:
            if i.get("copies"): go(i["copies"], pre); continue
            p = i.get("path") or pre + i["id"]
            if i.get("instances"): go(i["instances"], p + "/")
            elif "part" in i: q = i["pose"]; out[p] = (i["part"], Frame([1000*c for c in q["origin_m"]], q["z"], q["x"]))
    go(cad.call("assembly.tree", part=ASM)["instances"], ""); return out
_m = {}
def mesh(cad, pid):
    if pid not in _m:
        v = stl(cad, pid, chord="0.02 mm"); _m[pid] = v
    return _m[pid]
def place(v, fr): M = np.array([fr.x, fr.y, fr.z]); return v @ M + np.array(fr.o)
def samples(v):
    """Points spread over triangles at about STEP, each with its share of area and its outward normal."""
    P, N, A = [], [], []; n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); a = np.linalg.norm(n, axis=1)/2; ok = a > 1e-9; v, n, a = v[ok], n[ok], a[ok]; n = n/(2*a[:, None]); k = np.maximum(1, np.ceil(np.sqrt(a)/STEP*1.2)).astype(int); k = np.minimum(k, 400)
    L = np.max([np.linalg.norm(v[:, i] - v[:, (i+1) % 3], axis=1) for i in range(3)], axis=0); k = np.maximum(k, np.minimum(40, np.ceil(L/6))).astype(int)
    for m in np.unique(k):
        q = k == m; t = [((3*i + 1)/(3*m), (3*j + 1)/(3*m)) for i in range(m) for j in range(m - i)] + [((3*i + 2)/(3*m), (3*j + 2)/(3*m)) for i in range(m) for j in range(m - i - 1)]
        for u, w in t: P.append(v[q, 0]*(1 - u - w) + v[q, 1]*u + v[q, 2]*w); N.append(n[q]); A.append(a[q]/len(t))
    return np.concatenate(P), np.concatenate(N), np.concatenate(A)
DIRS = [np.array(unit(d)) for d in ((.3713, .5571, .7429), (-.6123, .3891, .6883), (.2211, -.8133, .5382))]
def inside(ray, pts):
    """Majority of three ray parities."""
    v = np.zeros(len(pts), int)
    for d in DIRS: v += np.bincount(ray.intersects_id(pts, np.tile(d, (len(pts), 1)), multiple_hits=True)[1], minlength=len(pts)) % 2
    return v >= 2
def coverage(cad, circ, leak=(), L=None, verbose=True):
    L = L or leaves(cad); L = {p: q for p, q in L.items() if not any(p == x or p.startswith(x + "/") for x in leak)}; mine = [p for p in L if circuit(p) == circ]
    F = []; 
    for p in mine: P, N, A = samples(place(mesh(cad, L[p][0]), L[p][1])); F.append((p, P, N, A))
    P = np.concatenate([f[1] for f in F]); N = np.concatenate([f[2] for f in F]); A = np.concatenate([f[3] for f in F]); own = np.concatenate([np.full(len(f[1]), i) for i, f in enumerate(F)]); Q = P + OUT*N; bare = np.ones(len(P), bool); fold = 0.0; lo, hi = Q.min(0), Q.max(0); touch = set()
    for p, (pid, fr) in L.items():
        if circuit(p) not in (None, circ): continue
        v = place(mesh(cad, pid), fr); a, b = v.min((0, 1)), v.max((0, 1))
        if (a > hi).any() or (b < lo).any(): continue
        c = bare & (Q > a).all(1) & (Q < b).all(1)
        me = own == mine.index(p) if p in mine else None
        c = np.flatnonzero(c)
        if not len(c): continue
        tm = trimesh.Trimesh(v.reshape(-1, 3), np.arange(3*len(v)).reshape(-1, 3), process=False); hit = inside(RayMeshIntersector(tm, scale_to_box=False), Q[c]); bare[c[hit]] = False
        if me is not None: fold += A[c[hit & me[c]]].sum()     # stepped back into its own segment: a concave corner
        if hit.any(): touch.add(p)
    D = designated(circ); left = bare.copy(); rep = []
    for nm, (fr, r, h) in D.items():
        q = P - np.array(fr.o); z = q @ np.array(fr.z); rr = np.linalg.norm(q - z[:, None]*np.array(fr.z), axis=1); m = left & (np.abs(z) <= h) & (rr <= r); rep.append((nm, A[m].sum())); left &= ~m
    tot = A.sum(); print(f"{circ}: {len(mine)} segments, wall {tot/100:.0f} cm2, {len(P)} points, bounded by {len([t for t in touch if t not in mine])} parts; bare inside designated openings {A[bare & ~left].sum():.1f} mm2; elsewhere {A[left].sum():.2f} mm2 (corner folds {fold:.1f} mm2)")
    if verbose:
        for nm, ar in rep: print(f"    opening: {nm}: {ar:.1f} mm2")
    # patches of what is left
    from scipy.spatial import cKDTree
    from scipy.sparse.csgraph import connected_components
    ix = np.flatnonzero(left); bad_ = 0.0
    if len(ix):
        t = cKDTree(P[ix]); n_, lab = connected_components(t.sparse_distance_matrix(t, 4.0), directed=False)
        for ar, k in sorted(((A[ix[lab == k]].sum(), k) for k in range(n_)), reverse=True)[:40]:
            i = ix[lab == k]; wd = ar/(math.pi*max(1.0, np.ptp(P[i], 0).max())); bad_ += ar if wd >= HAIR else 0; print(f"    {"LEAK" if wd >= HAIR else "fit clearance"} {ar:9.2f} mm2 at {P[i].min(0).round(1)} .. {P[i].max(0).round(1)} normal {N[i[0]].round(2)} of {sorted({mine[o] for o in own[i]})}")
    return bad_, rep
HANG = {"fv-air-intercooler"}      # against the hot tank, which the solved mates leave tilted by 2e-15, `interference` never returns
def at_rounded_poses(cad, L, seg):
    """A segment against every other part of the engine near it, in its own small assembly with the poses rounded to 1e-9."""
    import order as OR
    LP = OR.leaves(cad, ASM); rd = lambda q: (q[0], [round(c, 9) + 0.0 for c in q[1]], [round(c, 9) + 0.0 for c in q[2]], [round(c, 9) + 0.0 for c in q[3]])
    def box(p): pid, o, z, x = LP[p]; v = stl(cad, pid, chord="0.5 mm").reshape(-1, 3) @ np.array([x, cross(z, x), z]) + np.array(o); return v.min(0), v.max(0)
    a, b = box(seg); near = []
    for p in LP:
        if circuit(p): continue
        lo, hi = box(p)
        if (lo <= b + .5).all() and (hi >= a - .5).all(): near.append(p)
    r = cad.batch([{"method": "part.ensure", "params": {"part": "seg", "kind": "assembly", "features": [OR.ins(seg, rd(LP[seg]))] + [OR.ins(p, rd(LP[p])) for p in near]}}]); assert not failures(r), failures(r)[:2]
    q = cad.call("interference", part="seg", instances=[OR.nm(seg)]); bad = [((x.get("volume_m3") or 0)*1e9, x["a"], x["b"]) for x in q["interferences"]]
    print(f"    {seg} on its own at rounded poses: {q['pairs']} pairs with {len(near)} near parts, {len(bad)} share volume {bad[:4]}, {len(q['unchecked'])} unchecked", flush=True); return bad, q
def intrusion(cad, circ, L, mine=None):
    mine = mine or [p for p in L if circuit(p) == circ and p not in HANG]; r = cad.call("interference", part=ASM, instances=mine); bad = []
    for x in r["interferences"]:
        v = (x.get("volume_m3") or 0)*1e9; bad.append((v, x["a"], x["b"], [[round(1000*c, 1) for c in x["box"][k]] for k in ("min_m", "max_m")]))
    print(f"{circ}: ryucad interference {r['pairs']} pairs, {len(bad)} share volume, {len(r['unchecked'])} unchecked", json.dumps(r["unchecked"])[:300] if r["unchecked"] else ""); [print("    IN", f"{v:.3f} mm3", a, b, bx_) for v, a, b, bx_ in sorted(bad, reverse=True)[:12]]
    return bad, r
if __name__ == "__main__":
    A = sys.argv[1:]; leak = []
    while "--leak" in A: i = A.index("--leak"); leak.append(A[i+1]); del A[i:i+2]
    skip = "--mesh" in A; A = [x for x in A if x != "--mesh"]; one = "--segments" in A; only = A.pop(A.index("--only") + 1) if "--only" in A else None; A = [x for x in A if x not in ("--segments", "--only")]; fail = 0
    import check as CK       # each run in its own copy with its own daemon: a request that never ends then blocks nothing else
    d_ = CK.copy_project(80 + (list(CIRC).index(A[0]) if A else 9) + (5 if one else 0) + (10 if leak else 0), asm=ASM); cad = ryucad.connect(d_, as_="seal"); L = leaves(cad)
    if one:
        for p in [p for p in L if circuit(p) == A[0] and (not only or only in p)]: t = time.time(); print(p, flush=True); intrusion(cad, A[0], L, [p]); print(f"    {time.time()-t:.0f}s", flush=True)
        sys.exit()
    for c in A or list(CIRC):
        t = time.time(); a, _ = coverage(cad, c, leak, L); fail += a > 0
        if not skip and not leak: b, r = intrusion(cad, c, L); fail += bool([x for x in b if x[0] > .05] or r["unchecked"])
        if not skip and not leak:
            for seg in [p for p in L if circuit(p) == c and p in HANG]: b, r = at_rounded_poses(cad, L, seg); fail += bool([x for x in b if x[0] > .05] or r["unchecked"])
        print(f"    {time.time()-t:.0f}s", flush=True)
    import subprocess; subprocess.run([EXE, "-C", d_, "daemon", "stop"], capture_output=True)
    print("SEALED" if not fail else f"NOT SEALED ({fail} findings)"); sys.exit(1 if fail else 0)
