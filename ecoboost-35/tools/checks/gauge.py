"""Alignment gauge: in a private copy every bolt's shank is thinned to 0.05 mm under its tap drill. A bolt on the axis of its clearance
and tapped holes then overlaps nothing at all, so ryucad's interference shows any bolt that is off its holes or whose head is buried.
python checks/gauge.py [ASM] [--shift INSTANCE]      --shift moves one bolt 0.3 mm, to show that the gauge can fail"""
import os, sys, subprocess
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks")]
import fast; fast.THIN = True
from interfaces import *
import check as CK
from assembly import engine as EN
if __name__ == "__main__":
    A = sys.argv[1:]; sh = A.pop(A.index("--shift") + 1) if "--shift" in A else None; A = [x for x in A if x != "--shift"]; asm = A[0] if A else "eb35-0000"
    a = EN.engine(); d = CK.copy_project(91, asm=asm); cad = ryucad.connect(d, as_="gauge"); ops = [p.op() for p in fast.REG.values() if os.path.isdir(os.path.join(d, "parts", p.id))]
    if sh and "/" not in sh:
        for f in a.F:
            if f["id"] == "m-" + sh: f["a_offset"] = {"origin": ["0.3 mm", "0 mm", "0 mm"]}
        ops.append(a.op())
    r = cad.batch(ops); f = failures(r); print(len(ops), "ops", "FAILED" if f else "", str(f)[:300] if f else ""); L = CK.leafs(cad, asm); q = cad.call("interference", part=asm); bad = []
    for x in q["interferences"]:
        pa, pb = CK.part_of(x["a"], L), CK.part_of(x["b"], L)
        if pa.startswith("bolt-") or pb.startswith("bolt-"): bad.append(((x.get("volume_m3") or 0)*1e9, pa, pb, x["a"], x["b"]))
    n_ = sum(p.startswith("bolt-") for p in L.values()); print(f"{asm}{' with ' + sh + ' moved 0.3 mm' if sh else ''}: {n_} bolts, {q['pairs']} pairs, bolts that overlap anything: {len(bad)}, unchecked {len(q['unchecked'])}")
    for b in sorted(bad, reverse=True)[:30]: print("   ", f"{b[0]:.2f} mm3", *b[1:])
    subprocess.run([EXE, "-C", d, "daemon", "stop"], capture_output=True); sys.exit(1 if bad or q["unchecked"] or f else 0)
