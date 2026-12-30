"""Proves the build order in ryucad: for every step of build/sequence.py the parts of that step are drawn back out along their
way, with everything of the earlier steps in place, and `interference` must find nothing but threads and listed press fits.
If the way written in the sequence is blocked, the other main directions are tried and the free one is reported.
python checks/order.py [step ...] [--jobs N] [--swap A B]     --swap changes two steps round, to show that the check can fail"""
import os, sys, json, time, subprocess, fnmatch
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks"), os.path.join(R_, "build")]
from interfaces import *
import check as CK, sequence as SQ
from multiprocessing import Pool
def leaves(cad, asm):
    out = {}
    def go(ins, pre):
        for i in ins:
            if i.get("copies"): go(i["copies"], pre); continue
            p = i.get("path") or pre + i["id"]
            if i.get("instances"): go(i["instances"], p + "/")
            elif "part" in i: q = i["pose"]; out[p] = (i["part"], [1000*c for c in q["origin_m"]], q["z"], q["x"])
    go(cad.call("assembly.tree", part=asm)["instances"], ""); return out
nm = lambda p: "p" + "".join(c if c.isalnum() else "-" for c in p.lower())
def ins(p, q, d=(0, 0, 0)): return {"id": nm(p), "type": "instance", "of": q[0], "placement": Frame(add(q[1], d), q[2], q[3]).json(), "fixed": True}
def allowed(x, L):
    pa, pb = CK.part_of(x["a"], L), CK.part_of(x["b"], L)
    if CK.FAST.match(pa) or CK.FAST.match(pb):
        k = "a" if CK.FAST.match(pa) else "b"; o = CK.off_axis(x[k], L, x.get("box")); sl = any(fnmatch.fnmatch(u, s) and fnmatch.fnmatch(v, t) for s, t in CK.SLANT for u, v in ((pa, pb), (pb, pa))); return o <= (9 if sl else 0.6)
    return any(fnmatch.fnmatch(u, a) and fnmatch.fnmatch(v, b) for a, b, *_ in CK.INTENDED for u, v in ((pa, pb), (pb, pa)))
def work(a):
    k, steps, asm = a; d = CK.copy_project(60 + k, asm=asm); cad = ryucad.connect(d, as_="order"); L0 = leaves(cad, asm); G, miss, twice = SQ.match(list(L0)); T = {0: L0}; out = []
    order = [s["n"] for s in SQ.S]
    if "swap" in steps: a_, b_ = steps["swap"]; i_, j_ = order.index(a_), order.index(b_); order[i_], order[j_] = b_, a_
    for n_ in steps["n"]:
        s = SQ.S[n_-1]; t = time.time(); c = s["crank"]
        if c not in T: cad.call("param.set", scope="project", parameters={"crank": f"{c} deg"}); T[c] = leaves(cad, asm); cad.call("param.set", scope="project", parameters={"crank": "0 deg"})
        L = T[c]; before = [p for m in order[:order.index(n_)] for p in G[m]]
        if s["way"] is None or not before: out.append((n_, "not checked: " + ("flexible" if s["flex"] else "first part"), None, len(G[n_]), 0)); continue
        dist = [q for q in (1, 5, 15, 30, 60, 110, 180) if q < s["dist"]] + [s["dist"]]; pts = isinstance(s["way"], list); dist = list(range(len(s["way"]))) if pts else dist; ways = [s["way"]] if pts else [s["way"]] + ([w for w in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)) if w != s["way"]] if s["way"] not in ("z", "-z") else [])
        base = ryucad.op("part.ensure", part=f"ob{k}", kind="assembly", features=[ins(p, L[p]) for p in before], props={"number": "EB35-T901", "name": "Installed so far"}); first = True; res = None
        for w in ways:
            hit = None
            for q in dist:
                v = lambda p: w[q] if pts else mul(L[p][2], q if w == "z" else -q) if isinstance(w, str) else mul(unit(w), q)
                grp = ryucad.op("part.ensure", part=f"og{k}", kind="assembly", features=[ins(p, L[p], v(p)) for p in G[n_]], props={"number": "EB35-T902", "name": "Being fitted"}); I_ = {"origin": ["0 mm", "0 mm", "0 mm"]}
                top = ryucad.op("part.ensure", part=f"oc{k}", kind="assembly", features=[{"id": "base", "type": "instance", "of": f"ob{k}", "placement": Frame((0, 0, 0)).json(), "fixed": True}, {"id": "grp", "type": "instance", "of": f"og{k}", "placement": Frame((0, 0, 0)).json(), "fixed": True}], props={"number": "EB35-T903", "name": "Build order check"})
                cad.batch(([base] if first else []) + [grp] + ([top] if first else [])); first = False
                r = cad.call("interference", part=f"oc{k}", instances=["grp"]); LL = CK.leafs(cad, f"oc{k}")
                bad = [((x.get("volume_m3") or 0)*1e9, CK.part_of(x["a"], LL), CK.part_of(x["b"], LL), x["a"].split("/", 1)[1]) for x in r["interferences"] if not (x["a"].split("/")[1] == x["b"].split("/")[1]) and not allowed(x, LL)]
                bad = [b for b in bad if b[0] > .05]
                if bad or r["unchecked"]: hit = (w[q] if pts else q, max(bad)[:3] if bad else "unchecked", len(bad)); break
            if not hit: res = (n_, "free", w, len(G[n_]), time.time() - t); break
            if w == s["way"]: h0 = hit
        if not res: res = (n_, f"BLOCKED at {h0[0]} mm: {h0[1]} ({h0[2]} overlaps)", s["way"], len(G[n_]), time.time() - t)
        elif res[2] != s["way"]: res = (n_, f"free only along {res[2]}; the written way is blocked at {h0[0]} mm by {h0[1]}", res[2], res[3], res[4])
        out.append(res); print(res[0], SQ.S[n_-1]["title"], "|", res[1], f"{res[4]:.0f}s", flush=True)
    subprocess.run([EXE, "-C", d, "daemon", "stop"], capture_output=True); return out
if __name__ == "__main__":
    A = sys.argv[1:]; J = int(A.pop(A.index("--jobs") + 1)) if "--jobs" in A else 4; swap = None
    if "--swap" in A: i = A.index("--swap"); swap = (int(A[i+1]), int(A[i+2])); del A[i:i+3]
    A = [x for x in A if x != "--jobs"]; todo = [int(x) for x in A] or [s["n"] for s in SQ.S]; t = time.time(); mk = lambda k: {"n": todo[k::J], **({"swap": swap} if swap else {})}
    with Pool(J) as P: res = sorted(r for q in P.map(work, [(k, mk(k), "eb35-0000") for k in range(J) if todo[k::J]]) for r in q)
    free = [r for r in res if r[1] == "free"]; bad = [r for r in res if r[1] != "free" and not r[1].startswith("not")]
    if not swap and not A: json.dump(res, open(os.path.join(R_, "checks", "results", "build-order.json"), "w"), indent=1)
    print(f"{len(res)} steps: {len(free)} free along the written way, {len(bad)} not, {len(res) - len(free) - len(bad)} not checked, {time.time()-t:.0f}s"); [print("  ", *r[:3]) for r in bad]; sys.exit(1 if bad else 0)
