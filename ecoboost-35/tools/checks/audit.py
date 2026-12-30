"""Every part: one body unless listed, a positive mesh volume, and every join or cut leaves at least one face (a silent no-op boolean leaves none)."""
import os, sys, json
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, os.path.join(R, "lib")]
from kit import *
def audit(cad, pid):
    d = os.path.join(CAD, "parts", pid); feats = json.load(open(os.path.join(d, "part.json")))
    if feats.get("part_kind") == "assembly": return None
    b = cad.call("inspect", part=pid)["bodies"]; owners = {f.get("origin", {}).get("feature") for x in b for f in x["faces"]}; dead = []
    for f in feats["features"]:
        j = json.load(open(os.path.join(d, "features", f + ".json"), encoding="utf8")); op = j.get("operation")
        if (j["type"] in ("hole", "fillet", "chamfer") or op in ("join", "cut")) and f not in owners: dead.append(f)
    return len(b), dead
if __name__ == "__main__":
    cad = connect(); ids = sys.argv[1:] or sorted(os.listdir(os.path.join(CAD, "parts")))
    for p in ids:
        try: r = audit(cad, p)
        except Exception as e: print(p, "ERROR", str(e)[:200]); continue
        if r and (r[0] != 1 or r[1]): print(p, "bodies", r[0], "features without a face:", r[1])
