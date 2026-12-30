"""Build the fluid volumes: python build/fluids.py [circuit ...]; reports solids and volume of each."""
import os, sys, time
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from interfaces import *
from parts import fluid as F
for c in sys.argv[1:] or list(F.CIRCUITS):
    for p in F.CIRCUITS[c.split(":")[0]]():
        if ":" in c and c.split(":")[1] not in p.id: continue
        try: p.push("cad", quiet=True); b = connect().call("inspect", part=p.id)["bodies"]; print(f"{p.id}: {len(b)} solids {[x.get('solid') for x in b][:8]} {mesh_volume(connect(), p.id, chord='0.1 mm')/1000:.2f} mL", flush=True)
        except SystemExit as e: print("FAIL", str(e)[:420], flush=True)
        except ryucad.Error as e: print("ERR", p.id, str(e)[:420], flush=True)
