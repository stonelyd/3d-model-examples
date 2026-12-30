"""Faults planted in private copies of the project: each must be caught by the harness, and only while it is there.
python checks/plant.py"""
import os, sys, subprocess, copy
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks")]
from interfaces import *
from fast import *
import check as CK
from assembly import engine as EN, shortblock as SB, heads as HD
def run(cad, a, angles, note):
    r = cad.batch([p.op() for p in extra] + [a.op()]); f = failures(r)
    if f: print("BUILD", f[:2])
    L = CK.leafs(cad, a.id); print(note)
    for c in angles:
        cad.call("param.set", scope="project", parameters={"crank": f"{c} deg"}); ok, bad, q = CK.interf(cad, a.id, L); lo = CK.loose(CK.leafs(cad, a.id), ok, a.id); w = {}
        for x in bad: w.setdefault((x["pa"], x["pb"], x["why"]), []).append(x["v"])
        print(f"   crank {c:5.0f}: intended {len(ok)}, unintended {len(bad)}, fasteners without thread {len(lo)} {sorted(set(x.split("/")[1] for x in lo))[:4]}", *[f"[{k[0]} / {k[1]}: {len(v)}x, max {max(v):.1f} mm3, {k[2]}]" for k, v in list(w.items())[:3]], flush=True)
if __name__ == "__main__":
    d = CK.copy_project(90, asm="tq-pv"); cad = ryucad.connect(d, as_="plant"); extra = []
    base = EN.tq_pv(); run(cad, base, (0, 360), "No fault (short block, heads and valves):")
    a = copy.deepcopy(base)
    for f in a.F:
        if f["id"] == "m-valve-i11": f["distance"] = f["distance"].replace("0 mm - ", "0 mm - 6 mm - ", 1)
    run(cad, a, (0, 120, 240, 360, 480), "Fault 1, intake valve i11 held 6 mm further open (must hit piston 1 near its top centres only):")
    run(cad, base, (360,), "Fault 1 taken out:")
    s = SB.sa_block(); sb = bolt(10, 40); extra = [sb]
    for f in s.F:
        if f["id"] == "mbi2": f["of"] = sb.id
    s.id = "sa-block"; run(cad, s, (0,), "Fault 2, main bolts of cap 2 M10x40 instead of M10x90 (reach short of the block's thread):")
    extra = []; s = SB.sa_block()
    for f in s.F:
        if f["id"] == "m-sbR": f["a_offset"] = {"origin": ["2 mm", "0 mm", "0 mm"]}
    run(cad, s, (0,), "Fault 3, side bolt row moved 2 mm off its holes:")
    run(cad, SB.sa_block(), (0,), "Faults taken out:")
    subprocess.run([EXE, "-C", d, "daemon", "stop"], capture_output=True)
