"""Cam covers, plugs, coils, injectors on a head assembly."""
from interfaces import *
from fast import *
from parts import topend as E
def sa_cover(b):
    a = Asm(f"sa-cam-cover-{b.lower()}", f"EB35-033{'RL'.index(b)+1}", f"Cam cover assembly, {b}H"); cv = E.cam_cover(b); a.fix("cover", cv); a.add("gasket", E.cover_gasket(b), "top", "cover", "rail")
    ts, cl, b6 = E.tube_seal(), E.coil(), bolt(6, 16)
    for i in range(3):
        c = (1 if b == "R" else 4) + i; a.add(f"seal{c}", ts, "s", "cover", f"seal{c}")
        a.add(f"coil{c}", cl, "s", "cover", f"coil{c}"); a.add(f"cb{c}", b6, "seat", f"coil{c}", "b-cs")
    a.add("b", bolt(6, 18), "seat", "cover", "b-cs"); a.follow("bp", "b", "cover", "b")
    if b == "R": a.add("cap", E.filler_cap(), "s", "cover", "filler"); a.cs("pump", "cover")
    else: a.add("pcv", E.pcv_valve(), "s", "cover", "pcv"); a.cs("pcv-out", "pcv", "out")
    a.cs("bot", "gasket"); return a
def topend(a):
    pl = E.spark_plug()
    for b in "RL":
        for i in range(3): c = (1 if b == "R" else 4) + i; a.add(f"plug{c}", pl, "seat", f"head{b}", f"plug{c}")
        a.add(f"cover{b}", sa_cover(b), "bot", f"head{b}", "rail")
