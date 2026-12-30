"""ryucad's own `check` on every part alone: failed features, features without effect, and walls or gaps under its 10 um limit.
Each part is checked in a small project of its own, because `check` in the full project takes minutes a part."""
import os, sys, json, collections, time, subprocess
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks")]
from kit import *
import check as CK, ryucad
def one(p):
    k = "chk-" + p; d = CK.copy_project(k, asm=p); 
    try:
        r = subprocess.run([EXE, "-C", d, "check", p], capture_output=True, text=True, encoding="utf8", timeout=240); j = json.loads(r.stdout); F = j["result"]["findings"] if j.get("ok") else j["error"].get("details", {}).get("findings") or [{"code": "error", "message": str(j)[:200]}]
    except Exception as e: F = [{"code": "error", "message": str(e)[:200]}]
    subprocess.run([EXE, "-C", d, "daemon", "stop"], capture_output=True)
    c = collections.Counter((f["code"], str(f.get("feature", "")), str(f.get("features", "")), str(f.get("distance", "")), str(f.get("at_value", ""))[:80] if "distance" in f else f.get("message", "")[:120]) for f in F); return p, c
if __name__ == "__main__":
    from multiprocessing.pool import ThreadPool
    t = time.time(); S = CAD; N = [p for p in sys.argv[1:] or sorted(os.listdir(os.path.join(S, "parts"))) if json.load(open(os.path.join(S, "parts", p, "part.json"))).get("part_kind") != "assembly" and not p.startswith(("tq-", "sa-", "ob", "og", "oc", "core-", "fluid-"))]
    with ThreadPool(4) as T:
        for p, c in T.imap_unordered(one, N):
            for k, v in c.items(): print(p, *k, f"x{v}", flush=True)
    print(len(N), "parts,", f"{time.time()-t:.0f}s")
