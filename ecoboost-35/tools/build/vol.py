"""Mesh volume, bodies and box of named parts."""
import sys; sys.path[:0] = [__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))]
from interfaces import *
cad = connect()
for p in sys.argv[1:]:
    try:
        b = cad.call("inspect", part=p)["bodies"]; v = stl(cad, p, "0.1 mm"); q = v.reshape(-1, 3)
        print(p, "bodies", [(x.get("solid") or x.get("name"), len(x["faces"])) for x in b], "vol %.0f" % mesh_volume(cad, p, chord="0.1 mm"), "box", q.min(0).round(2).tolist(), q.max(0).round(2).tolist())
    except Exception as e: print(p, str(e)[:300])
