"""Pictures for renders/, all by ryucad. python build/renders.py [NAME ...] [--jobs N]"""
import os, sys
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks"), os.path.join(R_, "build")]
from interfaces import *
import check as CK, order as OR, sequence as SQ
from multiprocessing import Pool
OUT = os.path.join(os.path.dirname(R_), "images", "all"); E = "eb35-0000"; Q = "tq-engine"; F = "tq-seal"; BIG = (2000, 1500)
def cam(eye, tgt, up=(0, 0, 1), ortho=None): return {"eye": [mm(c) for c in eye], "target": [mm(c) for c in tgt], "up": list(map(float, up)), "projection": {"orthographic": {"height": mm(ortho)}} if ortho else {"perspective": {"fov_deg": 30.0}}}
C0 = (60, 0, 170); FRONT = {"hcold1", "hcold2", "cpcold", "iccore", "ictankc", "ictankh"}
# name: (assembly, crank, camera, section, what is hidden, explode, steps shown)
V = {
 "01-front-right": (E, 0, cam((-1480, 1330, 930), (0, 0, 130)), None, None),
 "02-rear-left": (E, 0, cam((1500, -1250, 850), C0), None, None),
 "03-front": (E, 0, cam((-2000, 0, 150), (0, 0, 150), ortho=950), None, None),
 "04-right-side": (E, 0, cam((60, 2000, 150), (0, 0, 150), ortho=950), None, None),
 "05-section-cylinder-1": (E, 40, cam((-1500, 0, 190), (60, 0, 190), ortho=880), [{"plane": "yz", "offset": mm(bx("R")[0]), "flip": True}], None),
 "06-section-along-crank": (E, 0, cam((0, 1500, 180), (0, 0, 180), ortho=960), [{"plane": "zx", "offset": "0 mm"}], None),
 "07-front-end-without-intercooler": (E, 0, cam((-1300, 500, 500), (0, 0, 130)), None, "ic"),
 "08-timing-drive": (Q, 30, cam((-1500, -330, 330), (0, 0, 175), ortho=640), None, "timing"),
 "09-moving-parts": (Q, 30, cam((-900, 1000, 700), (150, 0, 120), ortho=620), None, "gear"),
 "10-fluid-volumes": (F, 0, cam((-1480, 1330, 930), (0, 0, 130)), None, "solid"),
 "11-turbo-section": (E, 0, cam((250, 900, 500), (250, 230, 60), ortho=330), [{"plane": "zx", "offset": "232 mm"}], None),
}
ISO = (-0.62, 0.62, 0.42)
def xcam(tgt, h): return cam(tuple(t + 9000*c for t, c in zip(tgt, ISO)), tgt, ortho=h)
X = {"12-exploded-engine": ("assembly-order", xcam((-255, -255, -150), 4800), (3000, 3000)), "13-exploded-stage-1": ("stage-1-short-block", xcam((0, 0, -60), 2150), (2400, 2000)),
     "14-exploded-stage-2": ("stage-2-heads-and-valvetrain", xcam((0, 0, 405), 1200), (2400, 2000)), "15-exploded-stage-3": ("stage-3-timing-covers-ignition", xcam((-359, 141, 380), 1650), (2400, 2000)),
     "16-exploded-stage-4": ("stage-4-fuel-coolant-intake", xcam((184, 184, 440), 1420), (2400, 2000)), "17-exploded-stage-5": ("stage-5-exhaust-turbos-accessories", xcam((0, 0, -107), 2350), (2400, 2000))}
def exploded(cad, name):
    import json
    ex, cm, sz = X[name]; later = json.load(open(os.path.join(R_, "checks", "results", "explode-later-parts.json"))).get(ex, []); cad.call("param.set", scope="project", parameters={"crank": "0 deg"})
    d = cad.call("render", part=E, camera=cm, width=sz[0], height=sz[1], datums=False, edges=True, hidden=[f"{E}/{p}" for p in later], explode=ex, fraction=1.0).data; open(os.path.join(OUT, name + ".png"), "wb").write(d); print(name, len(d)//1024, "kB", flush=True)
def hide(cad, asm, h):
    import animate as AN
    if h is None: return []
    T = cad.call("assembly.tree", part=asm)["instances"]; top = {i["id"]: [c["path"] for c in i["copies"]] if i.get("copies") else [i["id"]] for i in T}
    if h == "ic": ids = [t for t in top if t in FRONT or t.startswith(("hcold", "iccore", "ictank", "cpcold"))]
    elif h == "solid": ids = [t for t in top if not t.startswith("fv-")]
    else: return AN.hidden(cad, h)
    return [p for t in ids for p in top[t]]
def one(cad, name):
    asm, c, cm, sec, h = V[name]; cad.call("param.set", scope="project", parameters={"crank": f"{c} deg"}); H = [f"{asm}/{p}" for p in hide(cad, asm, h)]
    k = dict(section=sec) if sec else {}
    d = cad.call("render", part=asm, camera=cm, width=BIG[0], height=BIG[1], datums=False, edges=True, hidden=H, **k).data; open(os.path.join(OUT, name + ".png"), "wb").write(d); print(name, len(d)//1024, "kB", flush=True)
def work(a):
    import subprocess
    k, names = a; d = CK.copy_project(75 + k); cad = ryucad.connect(d, as_="pics")
    for n in names:
        try: (exploded if n in X else one)(cad, n)
        except Exception as e: print(n, "FAILED", str(e)[:400], flush=True)
    subprocess.run([EXE, "-C", d, "daemon", "stop"], capture_output=True)
if __name__ == "__main__":
    A = sys.argv[1:]; J = int(A.pop(A.index("--jobs") + 1)) if "--jobs" in A else 3; A = [x for x in A if x != "--jobs"]; os.makedirs(OUT, exist_ok=True)
    N = [n for n in [*V, *X] if not A or any(n.startswith(a) for a in A)]
    with Pool(min(J, len(N))) as P: P.map(work, [(k, N[k::J]) for k in range(min(J, len(N)))])
