"""Cam covers and what bolts into the head from outside: plugs, coils, injectors, rails, pump (EB35-33xx, 34xx)."""
from interfaces import *
from fast import *
from parts.head import prof, N
CV_G, CV_TOP = 1.5, 157.0                       # cover gasket thickness, roof height above the head face
COIL_B = 24.0                                   # coil bolt, x off the plug axis
def _boss(b): return [(x, q) for x, q in COVER_BOLTS[b]]
def cover_gasket(b):
    p = Part(f"cam-cover-gasket-{b.lower()}", f"EB35-331{N[b]}", f"Cam cover gasket, {b}H", "Silicone rubber", "moulded", "buy"); s = SGN[b]
    q = lambda v: s*v; o = [(XF, -95), (XH, -95), (XH, 90), (XF, 90), (XF, 78.5), (343.5, 78.5), (343.5, -83.5), (XF, -83.5)]
    p.ext("body", [[(x, q(y)) for x, y in (o if s > 0 else o[::-1])]] + [("C", x, q(y), 3.4) for x, y in COVER_BOLTS[b]], CV_G); p.cs("bot", ID); p.cs("top", Frame((0, 0, CV_G))); return p
def cam_cover(b):
    """Datum `rail` at the rail height, head axes."""
    p = Part(f"cam-cover-{b.lower()}", f"EB35-330{N[b]}", f"Cam cover, {b}H", "PA66-GF30", "injection moulded, 1.5 deg draft"); s = SGN[b]; z0 = 0.0; top = CV_TOP - H_RAIL - CV_G
    Y = lambda q0, q1: (min(s*q0, s*q1), abs(q1 - q0))
    y, w = Y(-87.6, 82.4); p.box("body", (XH - XF - 6, w, top), (XF, y, 0))
    f = p.faces(lambda f: f.t == "plane" and abs(f.z[2]) < .1 and f.z[0] > -.5); p.F.append({"id": "dr", "type": "draft", "targets": ["body"], "neutral": "xy", "angle": "1.5 deg", "faces": f})
    p.fillet("fv", 10, lambda e: e.t == "line" and len(e.v) == 2 and min(e.v[0][0], e.v[1][0]) > 300 and abs(e.v[0][2] - e.v[1][2]) > 20)
    p.fillet("ft", 5, lambda e: len(e.v) == 2 and min(e.v[0][2], e.v[1][2]) > top - .1 and not (max(e.v[0][0], e.v[1][0]) < XF + 1))
    y, w = Y(-95, 90); p.box("fl", (XH - XF, w, 7), (XF, y, 0), op="join")
    y, w = Y(-83.6, 78.4); p.box("cav", (343.5 - XF + 1, w, top - 3.5 + 1), (XF - 1, y, -1), op="new")
    f2 = p.faces(lambda f: f.t == "plane" and abs(f.z[2]) < .1 and f.z[0] > -.5, "cav"); p.F.append({"id": "drc", "type": "draft", "targets": ["cav"], "neutral": "xy", "angle": "1.5 deg", "faces": f2})
    p.boolean("core", "subtract", "cav")
    for i, (x, q) in enumerate(COVER_BOLTS[b]): p.cyl(f"bo{i}", 10, top - 6, (x, s*q, 0), op="join")
    # trim bosses to the flange outline, then sink the bolt heads
    for nm, q0, q1 in (("ti", 90, 110), ("te", -115, -95)): y, w = Y(q0, q1); p.box(nm, (400, w, 60), (XF - 10, y, -5), op="cut")
    for i, (x, q) in enumerate(COVER_BOLTS[b]): p.cyl(f"bp{i}", 7.4, top + 5, (x, s*q, 7), op="cut")
    # wall across the front above the plate joint is open; tubes, coil bosses, caps
    for i, x in enumerate(bx(b)):
        p.cyl(f"tb{i}", 18.5, 22, (x, s*PLUG_Q, top - 20), op="join"); p.cyl(f"cb{i}", 7, 20, (x + COIL_B, s*PLUG_Q, top - 18), op="join")
        p.cyl(f"tc{i}", 12.6, 60, (x, s*PLUG_Q, top - 30), op="cut"); p.cyl(f"ts{i}", 15.98, 9, (x, s*PLUG_Q, top - 21), op="cut")
        c = (1 if b == "R" else 4) + i; p.cs(f"seal{c}", Frame((x, s*PLUG_Q, top - 12), (0, 0, -1), (1, 0, 0))); p.cs(f"coil{c}", Frame((x, s*PLUG_Q, top + 2)))
    p.hole("cbh", [(x + COIL_B, s*PLUG_Q) for x in bx(b)], Frame((0, 0, top + 2)), **tap(6, 13, 15))
    for i, x in enumerate(bx(b)): p.cyl(f"rl{i}", 7, 5, (x + COIL_B, s*PLUG_Q, top + 2), op="cut")
    p.hole("b", [(x, s*q) for x, q in COVER_BOLTS[b]], Frame((0, 0, 7)), diameter="6.6 mm", depth="through_all")
    if b == "R":
        fx, fq = 196.5, 45.0; p.cyl("fb", 24, 12, (fx, s*fq, top - 4), op="join"); p.cyl("fill", 18, 30, (fx, s*fq, top - 20), op="cut"); p.cs("filler", Frame((fx, s*fq, top + 8)))
        x, q = BREATHER; p.cyl("vb", 11, 10, (x, s*q, top - 4), op="join"); p.cyl("vn", 7, 22, (x, s*q, top + 6), op="join"); p.torus("vt", 7, .8, (x, s*q, top + 24), op="join"); p.cyl("vent", 4.5, 50, (x, s*q, top - 20), op="cut"); p.cs("breather", Frame((x, s*q, top + 28)))
        x, q = FP_X, VALVE["i"]["cam"][0]; p.cyl("pb", 27, 14, (x, s*q, top - 4), op="join"); p.cyl("pc", 15.02, 60, (x, s*q, top - 40), op="cut"); p.cs("pump", Frame((x, s*q, top + 10)))
        p.hole("pbh", [(x, s*q + d) for d in (21, -21)], Frame((0, 0, top + 10)), **tap(6, 11, 12.5))
    else:
        x, q = PCV; p.cyl("vb", 15, 10, (x, s*q, top - 4), op="join"); p.cyl("vent", 9.5, 30, (x, s*q, top - 20), op="cut"); p.cs("pcv", Frame((x, s*q, top + 6)))
    p.cs("rail", ID); return p
PCV = (228.0, 40.0)
BREATHER = (90.5, 45.0)
def tube_seal():
    p = Part("plug-tube-seal", "EB35-3321", "Spark plug tube seal", "FKM / steel", "moulded", "buy"); p.revz("body", [(16, 0), (16, 8.8), (14.8, 8.8), (14.8, 2), (13, 3), (12.03, 5), (12.03, 1), (13, 0)]); p.cs("s", Frame((0, 0, 0), (0, 0, 1), (1, 0, 0))); return p
def filler_cap():
    p = Part("oil-filler-cap", "EB35-3331", "Oil filler cap", "PA66-GF30", "moulded", "buy"); p.revz("body", [(0, -14), (15, -14), (17.95, -12), (17.95, 0), (24, 0), (24, 9), (22, 11), (0, 11)]); p.box("grip", (34, 8, 10), (-17, -4, 10), op="join"); p.cs("s", ID); return p
def pcv_valve():
    p = Part("pcv-valve", "EB35-3332", "PCV valve", "PA66-GF30", "moulded", "buy"); p.revz("body", [(3.5, -12), (9.45, -12), (9.45, 0), (14, 0), (14, 4), (9, 5), (9, 10), (7, 10), (7, 30), (3.5, 30)]); p.cs("s", ID); p.cs("out", Frame((0, 0, 30))); return p
# ---- spark plug and coil
def spark_plug():
    """Datum `seat` on its gasket seat, z out of the engine."""
    p = Part("plug-spark-m12", "EB35-3401", "Spark plug M12x1.25, 19 reach", "Steel / alumina", "bought", "buy")
    p.revz("body", [(0, -21), (1.3, -21), (1.3, -19), (5.2, -19), (6, -18.2), (6, 0), (9, 0), (9, 5), (7.8, 5), (7.8, 16), (5, 18), (5, 52), (2.2, 52), (2.2, 58), (0, 58)])
    p.ext("hex", [[(9.2*math.cos(math.pi*k/3), 9.2*math.sin(math.pi*k/3)) for k in range(6)]], 11, Frame((0, 0, 5)), op="join")
    p.box("gnd", (2, 7, 1.2), (-1, -1.5, -22.8), op="join"); p.box("gnl", (2, 1.2, 4.5), (-1, 4.3, -22.8), op="join"); p.cs("seat", ID); return p
def coil():
    """Datum `s` on the cover boss, tube axis; bolt ear along +x."""
    p = Part("ignition-coil", "EB35-3411", "Ignition coil, on plug", "PBT / copper / silicone", "potted", "buy"); depth = CV_TOP + 2 - PLUG_H - 26
    p.revz("body", [(5.1, -depth), (8.5, -depth), (10, -depth + 30), (10, 0), (16, 0), (16, 6), (0, 6), (0, -depth + 33), (5.1, -depth + 33)])
    p.box("head", (34, 26, 20), (-17, -13, 6), op="join"); p.ext("ear", [slot(10, 0, COIL_B, 0, 8)], 6, op="join"); p.box("conn", (18, 16, 14), (-33, -8, 8), op="join")
    p.box("earr", (20, 18, 30), (15.5, -9, 6), op="cut"); p.hole("b", [(COIL_B, 0)], Frame((0, 0, 6)), diameter="6.6 mm", depth="through_all"); p.cs("s", ID); return p
# ---- fuel: injectors, clamps, rails, pump
def injector():
    """Datum `s` on the head's counterbore floor, z out."""
    p = Part("injector", "EB35-3501", "Direct injector", "Steel / PBT", "bought", "buy")
    p.revz("body", [(0, -24.5), (3.0, -24.5), (3.0, -20), (3.94, -20), (3.94, 0), (7.4, 0), (7.4, 40), (6, 42), (6, 50), (4.98, 51), (4.98, 58), (0, 58)])
    p.box("conn", (12, 24, 13), (-6, 0, 22), op="join"); p.cs("s", ID); p.cs("top", Frame((0, 0, 58))); return p
