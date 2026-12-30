"""Build parts an assembly uses that changed, then the assemblies: python build/asm.py module:function ..."""
import os, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, os.path.join(R, "lib")]
from interfaces import *
import importlib, fast
def tree(a, seen):
    for p in a.parts.values():
        if p.id in seen: continue
        if isinstance(p, Asm): tree(p, seen)
        seen[p.id] = p
def build(a, force=False):
    seen = {}; tree(a, seen); seen[a.id] = a; cad = connect()
    try: cad.call("param.set", scope="project", parameters={k: "0 deg" for k in ("crank", "turbo", "throttle", "wastegate")})
    except Exception as e: print("param", e)
    for p in seen.values():
        t = time.time(); r = cad.batch([p.op()]); f = failures(r); st = r["parts"][p.id]["status"]
        w = [x for x in (r.get("warnings") or [])]
        if f or st != "unchanged" or w: print(p.id, st, f"{time.time()-t:.1f}s", json.dumps(w)[:500] if w else "", "FAIL " + "; ".join(f)[:1200] if f else "", flush=True)
if __name__ == "__main__":
    for nm in sys.argv[1:]:
        m, f = nm.split(":"); build(getattr(importlib.import_module("assembly." + m), f)())
