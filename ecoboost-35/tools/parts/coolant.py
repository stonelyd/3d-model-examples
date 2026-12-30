"""Cooling (EB35-5xxx): water pump on the front cover, rear crossover, thermostat, valley return pipe."""
from interfaces import *
from fast import *
YC, ZC = WP
CPS = [cp_yz(b) for b in "RL"]
XG = X_CO - 0.8                                       # gasket, then pump housing rear face
X1, X2, X3, X4 = XG - 17.0, XG - 20.0, XG - 34.0, XG - 38.0     # volute chamber front, eye wall front, inlet chamber front, housing front
R_CH, R_EYE, R_IN = 38.0, 20.0, 25.0
ARMX, ARMR = XG - 10.0, 7.5
ZN, XN, NECK = TUN[1] + 17, (X2 + X4)/2, 12.0                    # radiator hose neck: root height, x, bore
def pump_ways(p, g=0.0, cut=False):
    J = dict(op="cut") if cut else dict(op="join", target="wch"); e = 1.0 if cut else 0.0; X = lambda i, r, x0, x1, y, z, **kw: p.cyl(i, r + g, x1 - x0 + 2*g, (x0 - g, y, z), (1, 0, 0), **kw)
    X("wch", R_CH, X1, XG + e, YC, ZC, **(dict(op="cut") if cut else dict(op="new"))); X("weye", R_EYE, X2 - .5, X1 + .5, YC, ZC, **J); X("win", R_IN, X3, X2, YC, ZC, **J)
    for b, (y, z) in zip("RL", CPS):
        s = 1 if y > 0 else -1; p.cyl(f"wa{b}", ARMR + g, abs(y) - 25 + g, (ARMX, s*25, z), (0, s, 0), **J); X(f"wo{b}", ARMR, ARMX, XG + e, y, z, **J)
    p.box("wdu", (X2 - X3 + 2*g, 26 + 2*g, ZN - 3 - ZC + 2*g), (X3 - g, YC - 13 - g, ZC - g), **J); X("wtu", TUN[2], X3, XG + e, TUN[0], TUN[1], **J)
    p.cyl("wne", NECK + g, 42.5 + e + 2*g, (XN, 0, ZN - 5.5 - g), (0, 0, 1), **J)
def pump_gasket():
    p = Part("water-pump-gasket", "EB35-5111", "Water pump gasket", "Steel / FKM", "stamped, moulded bead", "buy")
    p.ext("body", [_flange(), ("C", YC, -ZC, R_CH), ("C", TUN[0], -TUN[1], TUN[2])] + [("C", y, -z, ARMR) for y, z in CPS] + [("C", y, -z, 3.4) for y, z in WP_BOLTS], .8, FY(X_CO)); p.cs("back", FY(X_CO)); p.cs("front", FY(XG)); return p
def _flange():
    c = [(0, 150, 46), (52, 114, 9), (145, 148, 10), (118, 180, 10), (40, 232, 10), (-40, 232, 10), (-118, 180, 10), (-145, 148, 10), (-52, 114, 9)]
    return hull([(-145, -148, 10), (-118, -180, 10), (-40, -232, 10), (40, -232, 10), (118, -180, 10), (145, -148, 10), (52, -104, 9), (-52, -104, 9)])
def pump_housing():
    p = Part("water-pump-housing", "EB35-5101", "Water pump housing", "ADC12", "die cast, faces and bores machined")
    p.ext("fl", [_flange()], 7, FY(XG)); p.cyl("vol", R_CH + 5, XG - X2, (X2, YC, ZC), (1, 0, 0), op="join"); p.cyl("inl", R_IN + 4, XG - X4, (X4, YC, ZC), (1, 0, 0), op="join")
    for b, (y, z) in zip("RL", CPS): s = 1 if y > 0 else -1; p.cyl(f"ar{b}", ARMR + 4, abs(y) + 11, (ARMX, 0, z), (0, s, 0), op="join")
    p.box("trim", (30, 330, 60), (XG, -165, 130), op="cut")
    p.box("duct", (XG - X4, 34, TUN[1] - ZC + 17), (X4, -17, ZC), op="join"); p.cyl("bb", 19, 24, (X4 - 24, YC, ZC), (1, 0, 0), op="join")
    p.cyl("neck", 15, 47, (XN, 0, ZN - 10), (0, 0, 1), op="join"); p.torus("bead", 15, 1.2, (XN, 0, ZN + 31), op="join")
    pump_ways(p, cut=True);
    p.cyl("bbore", 14.99, 26, (X4 - 25, YC, ZC), (1, 0, 0), op="cut"); p.cyl("sbore", 11.98, 8, (X4 - 2, YC, ZC), (1, 0, 0), op="cut"); p.cyl("weep", 2, 20, (X4 - 3, YC, ZC - 10), (0, 0, -1), op="cut")
    for i, (y, z) in enumerate(WP_BOLTS): p.cyl(f"sf{i}", 7.2, 20, (XG - 27, y, z), (1, 0, 0), op="cut")
    p.hole("b", [(y, -z) for y, z in WP_BOLTS], FY(XG - 7), diameter="6.6 mm", depth="through_all"); p.cs("back", FY(XG)); p.cs("ax", AX((X4, YC, ZC))); p.cs("bf", Frame((X4 - 24, YC, ZC), (1, 0, 0), (0, 1, 0))); p.cs("neck-c", Frame((XN, 0, ZN + 37))); return p
def pump_bearing():
    p = Part("water-pump-bearing", "EB35-5121", "Water pump bearing cartridge", "Bearing steel", "bought", "buy"); p.revz("body", [(8.0, 0), (15.0, 0), (15.0, 23), (8.0, 23)]); p.cs("f", ID); return p
def pump_seal():
    p = Part("water-pump-seal", "EB35-5122", "Water pump mechanical seal", "SiC / carbon / steel", "bought", "buy"); p.revz("body", [(8.0, 0), (12.0, 0), (12.0, 4), (14, 4), (14, 6), (10, 12), (8.0, 12)]); p.cs("f", ID); return p
def pump_shaft():
    """Turning group datum `ax`: pump axis at the housing front face, x rearward."""
    p = Part("water-pump-shaft", "EB35-5123", "Water pump shaft", "Steel, hardened", "ground"); p.cyl("body", 7.99, XG - 2.5 - (PUL[1] + 2), (PUL[1] + 2, YC, ZC), (1, 0, 0)); p.cs("ax", AX((X4, YC, ZC))); return p
def impeller():
    p = Part("water-pump-impeller", "EB35-5124", "Water pump impeller", "PPS-GF40", "injection moulded"); x0 = X1 + 2.0; x1 = XG - 2.0
    p.revz("hub", [(8.01, 0), (34, 0), (34, 2.5), (14, 5), (12, x1 - x0), (8.01, x1 - x0)], (x1, YC, ZC), (-1, 0, 0))
    bl = [(9, -1.0), (32.5, 6.0), (32.5, 8.4), (9, 1.0)]; p.ext("b0", [bl], x1 - x0 - 1.0, Frame((x1 - .5, YC, ZC), (-1, 0, 0), (0, 1, 0)), op="join")
    for i in range(1, 7):
        a = 2*math.pi*i/7; f = lambda u, v: (u*math.cos(a) - v*math.sin(a), u*math.sin(a) + v*math.cos(a)); p.ext(f"b{i}", [xform(bl, f)], x1 - x0 - 1.0, Frame((x1 - .5, YC, ZC), (-1, 0, 0), (0, 1, 0)), op="join")
    p.cs("ax", AX((X4, YC, ZC))); return p
def pump_pulley():
    from parts.front import ribs
    p = Part("water-pump-pulley", "EB35-5125", "Water pump pulley, 6-rib", "Steel", "spun, grooved"); w = PUL[2] - PUL[1]
    p.revz("body", [(8.01, 0)] + ribs(55, w) + [(48, w), (48, 4), (8.01, 4)], (PUL[1], YC, ZC), (1, 0, 0)); p.cs("ax", AX((X4, YC, ZC))); return p
# ---- rear: crossover with the thermostat chamber, valley pipe forward to the tunnel
WR = [head_frame(b).pt((XH, 0, WOUT[1])) for b in "RL"]; ZW, YW = WR[0][2], WR[0][1]; XT = XH + 17.0; RT = 9.0
XR_IN = XH - 30.0
def rear_ways(p, g=0.0, cut=False):
    J = dict(op="cut") if cut else dict(op="join", target="cx"); e = 1.0 if cut else 0.0; X = lambda i, r, x0, x1, y, z, **kw: p.cyl(i, r + g, x1 - x0 + 2*g, (x0 - g, y, z), (1, 0, 0), **kw)
    p.cyl("cx", RT + g, 2*YW + 2*g, (XT, -YW - g, ZW), (0, 1, 0), **(dict(op="cut") if cut else dict(op="new")))
    for s in (1, -1): X(f"ci{s > 0:d}", 8.0, XH - e, XT, s*YW, ZW, **J)
    p.cyl("tc", 18 + g, 34 + e + 2*g, (XT, 0, ZW - 14 - g), (0, 0, 1), **J); X("by", TUN[2] - 1.5, XH - 12 - e, XT, 0, ZW, **J)
def crossover():
    p = Part("coolant-crossover", "EB35-5201", "Rear coolant crossover and thermostat housing", "ADC12", "die cast, faces machined")
    p.cyl("body", RT + 4, 2*YW + 24, (XT, -YW - 12, ZW), (0, 1, 0)); p.cyl("tcb", 29, 38, (XT, 0, ZW - 18), (0, 0, 1), op="join"); p.cyl("byb", 16.5, XT - XH + 12, (XH - 12, 0, ZW), (1, 0, 0), op="join")
    for s, b in ((1, "R"), (-1, "L")):
        fr = Frame((XH, s*YW, ZW), (1, 0, 0), head_frame(b).y); p.ext(f"f{b}", [slot(0, -22, 0, 22, 8)], 7, fr, op="join"); p.cyl(f"fb{b}", 12, XT - XH, (XH, s*YW, ZW), (1, 0, 0), op="join")
    for i, s in enumerate((1, -1)): p.box(f"te{i}", (18, 18, 14), (XT - 9, 26 if s > 0 else -44, ZW + 6), op="join")
    rear_ways(p, cut=True); p.cyl("ledge", 21, 3, (XT, 0, ZW + 19), (0, 0, 1), op="cut")
    for s, b in ((1, "R"), (-1, "L")):
        fr = Frame((XH + 7, s*YW, ZW), (1, 0, 0), head_frame(b).y); p.hole(f"h{b}", [(0, 22), (0, -22)], fr, diameter="6.6 mm", depth="through_all"); p.cs(f"in{b}", Frame((XH, s*YW, ZW), (1, 0, 0), head_frame(b).y))
        p.cyl(f"sp{b}0", 7, 40, fr.pt((0, 22, 0)), (1, 0, 0), op="cut"); p.cyl(f"sp{b}1", 7, 40, fr.pt((0, -22, 0)), (1, 0, 0), op="cut")
    p.hole("tb", [(XT, 35), (XT, -35)], Frame((0, 0, ZW + 20)), **tap(6, 7.5, 8)); p.cs("top", Frame((XT, 0, ZW + 20))); p.cs("by-c", Frame((XH - 12, 0, ZW), (-1, 0, 0), (0, 1, 0))); return p
def thermostat():
    """Clamped by its rim at the joint; closed."""
    p = Part("thermostat", "EB35-5211", "Thermostat, 90 C", "Stainless / brass / wax", "bought", "buy"); p.revz("body", [(0, -14), (6, -14), (6, -3), (14, -3), (14, -1), (20.9, -1), (20.9, 1.5), (14, 1.5), (8, 6), (0, 6)]); p.cs("rim", Frame((0, 0, 0))); return p
def outlet():
    p = Part("coolant-outlet", "EB35-5212", "Thermostat outlet elbow to radiator", "ADC12", "die cast"); p.ext("fl", [hull([(-35, 0, 8), (0, -28, 1), (35, 0, 8), (0, 28, 1)])], 8, Frame((0, 0, 0), (0, 0, 1), (0, 1, 0))); p.cyl("dome", 24, 16, op="join")
    p.tube("e", [(0, 0, 10), (0, 0, 32), (52, 0, 32)], 15, op="join", bend=17); outlet_way(p, cut=True); p.cyl("ledge", 21, 2.5, (0, 0, -1), op="cut")
    p.hole("b", [(35, 0), (-35, 0)], Frame((0, 0, 8), (0, 0, 1), (0, 1, 0)), diameter="6.6 mm", depth="through_all"); p.cs("face", ID); p.cs("out", Frame((52, 0, 32), (1, 0, 0), (0, 1, 0))); return p
def outlet_way(p, g=0.0, cut=False):
    e = 1.0 if cut else 0.0; p.cyl("ow", 18 + g, 9 + e + 2*g, (0, 0, -e - g), op="cut" if cut else "new"); p.tube("oe", [(0, 0, 8), (0, 0, 32), (52 + e + g, 0, 32)], 12 + g, op="cut" if cut else "join", bend=17, **({} if cut else {"target": "ow"}))
def valley_pipe():
    """From the crossover's bypass spigot to the tunnel in the timing plate."""
    p = Part("coolant-return-pipe", "EB35-5221", "Coolant return pipe, valley", "Steel", "bent tube, belled ends"); pts = PIPE; p.tube("t", pts, TUN[2] + 2, bend=30); p.cyl("bell", 19, 20, (XH - 32, 0, ZW), (1, 0, 0), op="join")
    pipe_way(p, cut=True); p.cyl("bb", 16.52, 14, (XH - 12.5, 0, ZW), (1, 0, 0), op="cut"); p.cs("fr", Frame((XF, TUN[0], TUN[1]), (1, 0, 0), (0, 1, 0))); return p
PIPE = [(X_PL, *TUN[:2]), (90, *TUN[:2]), (150, 0, ZW), (XH - 12.5, 0, ZW)]
def pipe_way(p, g=0.0, cut=False):
    a = PIPE[0]; e = 1.0 if cut else g; p.tube("w", [(a[0] - e, *a[1:]), *PIPE[1:3], (PIPE[3][0] + e, 0, ZW)], TUN[2] + g, op="cut" if cut else "new", bend=30)
