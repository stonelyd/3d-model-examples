"""Function, read from ryucad's solved poses and distances in private copies of the project.
python checks/function.py timing          piston, valve and cam positions over 720 deg: ratio, valve events, firing order
python checks/function.py pv A B STEP     piston-to-valve distance from ryucad `clearance` at those crank angles"""
import os, sys, json, time, subprocess
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks")]
from interfaces import *
import check as CK
from multiprocessing import Pool
ASM = "tq-pv"
def top(cad):
    return {i["id"]: Frame([1000*c for c in i["pose"]["origin_m"]], i["pose"]["z"], i["pose"]["x"]) for i in cad.call("assembly.tree", part=ASM)["instances"] if "pose" in i}
def work(a):
    k, mode, angs = a; d = CK.copy_project(k, asm=ASM); cad = ryucad.connect(d, as_="fn"); out = []
    for c in angs:
        cad.call("param.set", scope="project", parameters={"crank": f"{c} deg"}); T = top(cad); r = dict(crank=c)
        r["z"] = {i: T[i].o for i in T if i.startswith(("valve-", "piston"))}; r["x"] = {i: T[i].z for i in T if i.startswith(("cam-", "crank"))}
        if mode == "pv":
            # piston and valves of cylinders 1 and 4, put where ryucad solved them, in an assembly of their own: `clearance` on the whole engine takes minutes an angle
            m = {}
            for cy, sh in ((1, 0), (4, 120)):
                if sh: cad.call("param.set", scope="project", parameters={"crank": f"{c + sh} deg"}); T = top(cad)
                F = [{"id": i.replace("-", ""), "type": "instance", "of": "piston" if i[0] == "p" else f"valve-{i[6]}", "placement": T[i].json(), "fixed": True} for i in (f"piston{cy}", *[f"valve-{k_}{cy}{n_}" for k_ in "ie" for n_ in "12"])]
                cad.batch([ryucad.op("part.ensure", part="tq-pvx", kind="assembly", features=F, props={"number": "EB35-T211", "name": "Piston and valves"})])
                for x in cad.call("clearance", part="tq-pvx", instances=[f"piston{cy}"], below="60 mm")["clearances"]: m[x["b"].split("/")[1] if "piston" in x["a"] else x["a"].split("/")[1]] = 1000*x["distance"]["m"]
            r["pv"] = m
        out.append(r); print(c, flush=True)
    subprocess.run([EXE, "-C", d, "daemon", "stop"], capture_output=True); return out
if __name__ == "__main__":
    mode = sys.argv[1]; ang = [5.0*i for i in range(144)] if mode == "timing" else [float(sys.argv[2]) + float(sys.argv[4])*i for i in range(int(round((float(sys.argv[3]) - float(sys.argv[2]))/float(sys.argv[4]))) + 1)]
    J = 4
    with Pool(J) as P: res = sorted((r for q in P.map(work, [(50 + k, mode, ang[k::J]) for k in range(J)]) for r in q), key=lambda r: r["crank"])
    json.dump(res, open(os.path.join(R_, "checks", "results", f"function-{mode}.json"), "w"))
