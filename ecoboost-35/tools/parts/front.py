"""Front end: backplate, chain guides, tensioners, front cover, seal, damper (EB35-42xx, 43xx). Modelled in engine axes, mated on their joint faces."""
from interfaces import *
from fast import *
from parts.timing import CH, SNOUT_R
OFF = -14.0
CAM_HOLE = 21.0
Fy = lambda pts: [(y, -z) for y, z in pts]
def backplate():
    p = Part("timing-backplate", "EB35-4201", "Timing backplate", "ADC12", "die cast, both faces milled")
    p.ext("body", [front_outline(OFF)], PL, AX((X_PL, 0, 0)))
    op = [(-107, -73), (107, -73), (107, -14), (72, 24), (38, 62), (-38, 62), (-72, 28), (-107, 6)]
    p.ext("open", [op], PL + 2, AX((X_PL - 1, 0, 0)), op="cut")
    for b in "RL":
        for k in "ie": p.cyl(f"c{k}{b}", CAM_HOLE, PL + 2, (X_PL - 1, *cam_yz(b, k)), (1, 0, 0), op="cut")
        p.cyl(f"cp{b}", CP[2], PL + 2, (X_PL - 1, *cp_yz(b)), (1, 0, 0), op="cut")
    p.hole("cov", Fy(COVER_PTS), FY(X_PL), spec="M6x1-6H THRU")
    p.hole("b", Fy(PLATE_BOLTS), FY(X_PL), diameter="6.6 mm", depth="through_all")
    y, z = shoe_pt(ARM["pr"], ARM["piv"]); p.hole("piv", [(y, -z)], FY(X_PL), diameter="9 mm", depth="through_all")
    p.hole("gd", Fy(GUIDE_B), FY(X_PL), spec="M6x1-6H THRU"); p.hole("ten", Fy(TEN_B), FY(X_PL), spec="M6x1-6H THRU")
    for b in "RL": p.hole(f"st{b}", Fy(sec_mid(b)[1]), FY(X_PL), spec="M6x1-6H THRU")
    p.hole("tg", Fy(TOP_B), FY(X_PL), spec="M6x1-6H THRU")
    p.cyl("tun", TUN[2] + 2.02, PL + 2, (X_PL - 1, TUN[0], TUN[1]), (1, 0, 0), op="cut")
    p.cs("back", FY(XF)); p.cs("front", FY(X_PL)); p.cs("tun-c", Frame((XF, TUN[0], TUN[1]), (1, 0, 0), (0, 1, 0))); return p
# ---- guides: a straight one inside the taut strand, one under the top strand, an arm outside the slack strand
_L = PRIM.segs[7]; _T = PRIM.segs[5]
def _on(g, d, n): u = (g[5], g[6]); return g[3] + d*u[0] - n*u[1], g[4] + d*u[1] + n*u[0]        # n to the left of travel: into the loop
GUIDE_B = [_on(_L, d, 13.0) for d in (110.0, 250.0)]; TOP_B = [_on(_T, d, 13.0) for d in (74.0, 194.0)]
def _guide(pid, num, name, g, d0, d1, B):
    p = Part(pid, num, name, "PA66-GF, steel core", "moulded"); q = lambda d, n_: _on(g, d, n_)
    p.ext("shoe", [[q(d0, 3.3), q(d1, 3.3), q(d1 - 6, 19), q(d0 + 6, 19)][::1]], 9, AX((X_PRI - 4.5, 0, 0)))
    for i, b in enumerate(B): p.cyl(f"bs{i}", 6.5, X_PL - X_PRI + 1, (X_PRI - 1, *b), (1, 0, 0), op="join")
    p.hole("b", Fy(B), FY(X_PRI - 4.5), diameter="6.6 mm", depth="through_all"); p.cs("back", FY(X_PL)); p.cs("lk", AX((X_PRI, 0, 0))); return p
def guide_taut(): return _guide("guide-taut", "EB35-4211", "Primary chain guide, taut side", _L, 80, 325, GUIDE_B)
def guide_top(): return _guide("guide-top", "EB35-4212", "Primary chain guide, top", _T, 40, 228, TOP_B)
def arm():
    p = Part("tensioner-arm", "EB35-4213", "Primary tensioner arm", "PA66-GF, aluminium core", "moulded"); A = ARM; q = shoe_pt
    p.ext("band", [[q(A["r0"], A["a0"]), q(A["r1"], A["a0"]), ("A", *SHOE_C, *q(A["r1"], A["a1"]), 1), q(A["r0"], A["a1"]), ("A", *SHOE_C, *q(A["r0"], A["a0"]), 0)]], 9, AX((X_PRI - 4.5, 0, 0)))
    pv = q(A["pr"], A["piv"]); p.cyl("boss", 10, X_PL - X_PRI + 4.4, (X_PRI - 4.5, *pv), (1, 0, 0), op="join")
    p.ext("neck", [[q(239, 130.5), q(248, 131.5), q(253, 136.5), q(246.5, 136.5)]], 9, AX((X_PRI - 4.5, 0, 0)), op="join")
    p.cyl("h", 6.03, 40, (X_PRI - 6, *pv), (1, 0, 0), op="cut"); p.cs("piv", Frame((X_PL, *pv), (-1, 0, 0), (0, 1, 0))); return p
def pivot():
    p = Part("stud-arm-pivot-m8", "EB35-4214", "Tensioner arm pivot bolt, M8 shoulder", "Steel 10.9", "turned", "buy"); L = X_PL - X_PRI + 5.0
    p.revz("body", [(0, -L - PL - 11), (3.4, -L - PL - 11), (4, -L - PL - 10.4), (4, -L), (6, -L), (6, 0), (9, 0), (9, 3), (0, 3)]); p.ext("hex", [[(6.9*math.cos(math.pi*k/3), 6.9*math.sin(math.pi*k/3)) for k in range(6)]], 3, Frame((0, 0, 2.5)), op="join")
    p.cs("seat", Frame((0, 0, -L))); return p
# hydraulic tensioner on the outside of the arm's lower end
_TA = 163.0; _td = (math.cos(math.radians(_TA)), math.sin(math.radians(_TA)))
def _tq(r, w): c = shoe_pt(r, _TA); return c[0] - w*_td[1], c[1] + w*_td[0]
TEN_B = [_tq(216, 13.5), _tq(216, -13.5)]
def tensioner():
    p = Part("tensioner-body", "EB35-4221", "Primary chain tensioner body", "ADC12", "die cast, bored", "buy")
    p.ext("body", [[_tq(202, -21), _tq(230, -21), _tq(230, 21), _tq(202, 21)][::1]], 22, AX((X_PL - 22, 0, 0)))
    o = (X_PL - 13, *_tq(206, 0)); p.cyl("bore", 6.02, 40, o, (0, *_td), op="cut")
    p.hole("b", Fy(TEN_B), FY(X_PL - 22), diameter="6.6 mm", depth="through_all"); p.cs("back", FY(X_PL)); p.cs("bore-c", Frame(o, (0, *_td), (1, 0, 0))); return p
def plunger():
    p = Part("tensioner-plunger", "EB35-4222", "Primary tensioner plunger", "Steel, hardened", "turned, ground", "buy"); L = ARM["r0"] - 206 - .1
    p.revz("body", [(0, 12), (0, L), (4.5, L), (6, L - 1.5), (6, 0), (4, 0), (4, 12)]); p.cs("b", ID); return p
def sec_mid(b):
    i, e = cam_yz(b, "i"), cam_yz(b, "e"); m = ((i[0]+e[0])/2, (i[1]+e[1])/2); u = unit((e[0]-i[0], e[1]-i[1])); w = (-u[1], u[0]); return m, [(m[0] + d*w[0], m[1] + d*w[1]) for d in (15.0, -15.0)], w, u
def sec_tensioner(b):
    p = Part(f"tensioner-sec-{b.lower()}", f"EB35-423{'RL'.index(b)+1}", f"Secondary chain tensioner, {b}H", "PA66-GF, steel", "moulded", "buy"); m, B, w, u = sec_mid(b); h = RSEC - 2.65
    q = lambda s_, t: (m[0] + s_*u[0] + t*w[0], m[1] + s_*u[1] + t*w[1])
    p.ext("body", [[q(-6.5, -h + 2), q(-3, -h), q(3, -h), q(6.5, -h + 2), q(6.5, h - 2), q(3, h), q(-3, h), q(-6.5, h - 2)]], 10, AX((X_PL - 10, 0, 0)))
    p.box("thin", (20, 14, 44), op="cut", fr=Frame((X_PL - 25, *m), (0, *w), (1, 0, 0)) * Frame((0, -7, -22))); p.hole("b", Fy(B), FY(X_PL - 5), diameter="6.6 mm", depth="through_all"); p.cs("back", FY(X_PL)); p.cs("lk", AX((X_SEC, 0, 0))); return p

SEAL = (38.0, 26.0)
def cover():
    p = Part("front-cover", "EB35-4301", "Front cover", "ADC12", "die cast, drafted core, flange and seal bore machined"); D = X_PL - X_CO
    p.ext("body", [front_outline(0)], D, AX((X_CO, 0, 0))); p.ext("flange", [front_outline(OFF)], 9, AX((X_PL - 9, 0, 0)), op="join")
    p.ext("core", [front_outline(8, RAIL_Z - 1)], X_PL - X_CI + 1, AX((X_CI, 0, 0)), op="cut")
    # oil pan rail across the bottom
    p.ext("railf", [rect(-114, RAIL_Z, 114, RAIL_Z + 14)], 22, AX((X_CO, 0, 0)), op="join")
    for s in (1, -1): p.ext(f"rail{s > 0:d}", [rect(min(s*97, s*115), RAIL_Z, max(s*97, s*115), RAIL_Z + 14)], D, AX((X_CO, 0, 0)), op="join")
    # crank seal housing and coolant passages to the block
    p.cyl("sb", 46, 11, (X_CO, 0, 0), (1, 0, 0), op="join"); p.cyl("sbore", SEAL[0] - .02, 8, (X_CO - 1, 0, 0), (1, 0, 0), op="cut"); p.cyl("shaft", 29, 20, (X_CO - 1, 0, 0), (1, 0, 0), op="cut")
    for b in "RL": p.cyl(f"cp{b}", 12, D, (X_CO, *cp_yz(b)), (1, 0, 0), op="join")
    p.cyl("tun", TUN[2] + 6, D, (X_CO, TUN[0], TUN[1]), (1, 0, 0), op="join"); p.cyl("tunb", TUN[2], D + 2, (X_CO - 1, TUN[0], TUN[1]), (1, 0, 0), op="cut")
    for b in "RL": p.cyl(f"cq{b}", CP[2], D + 2, (X_CO - 1, *cp_yz(b)), (1, 0, 0), op="cut")
    p.hole("b", Fy(COVER_PTS), FY(X_PL - 9), diameter="6.6 mm", depth="through_all")
    p.hole("pan", [(x, -y) for x, y in PAN_COVER], Frame((0, 0, RAIL_Z), (0, 0, -1), (1, 0, 0)), **tap(6, 11, 13))
    # water pump pads
    for i, (y, z) in enumerate(WP_BOLTS): p.cyl(f"wp{i}", 8.5, 14, (X_CO, y, z), (1, 0, 0), op="join")
    p.cyl("tnb", 13, 20 + 4, (X_CO - 20, *TENS_B), (1, 0, 0), op="join"); p.hole("tnh", Fy([TENS_B]), FY(X_CO - 20), **tap(10, 16, 19)); p.cs("tens", FY(X_CO - 20) * Frame((TENS_B[0], -TENS_B[1], 0)))
    p.hole("wpb", Fy(WP_BOLTS), FY(X_CO), **tap(6, 11, 13))
    p.cs("back", FY(X_PL)); p.cs("face", FY(X_CO)); p.cs("seal", Frame((X_CO, 0, 0), (1, 0, 0), (0, 1, 0))); return p
def front_seal():
    p = Part("front-seal", "EB35-4302", "Front crank seal", "FKM / steel", "moulded", "buy")
    p.revz("body", [(38, 0), (38, 7), (36, 7), (36, 2), (29, 2), (29, 6), (26.01, 5.2), (26.01, 4.2), (27.5, 3.5), (27.5, 0)]); p.cs("seat", ID); return p
# ---- crank damper
DX = (-62.0, -117.0)
def damper_hub():
    p = Part("damper-hub", "EB35-4311", "Crank damper hub", "Ductile iron", "cast, turned")
    p.cyl("hub", 26, DX[0] - DX[1], (DX[1], 0, 0), (1, 0, 0)); p.cyl("web", 62, 10, (DX[1], 0, 0), (1, 0, 0), op="join"); p.revz("rim", [(54, PUL[1]), (62, PUL[1]), (62, -107), (54, -107)], z=(1, 0, 0), op="join")
    for i in range(6): a = math.pi/3*i; p.cyl(f"w{i}", 9, 12, (DX[1] - 1, 40*math.cos(a), 40*math.sin(a)), (1, 0, 0), op="cut")
    p.cyl("bore", SNOUT_R + .01, 60, (-120, 0, 0), (1, 0, 0), op="cut"); p.box("key", (56, 6.02, 6), (-117.5, -3.01, SNOUT_R - 3), op="cut")
    p.cs("back", Frame((DX[0], 0, 0), (-1, 0, 0), (0, 0, 1))); p.cs("end", Frame((DX[1], 0, 0), (-1, 0, 0), (0, 0, 1))); p.cs("rim-c", Frame((PUL[1], 0, 0), (1, 0, 0), (0, 0, 1))); return p
def damper_rubber():
    p = Part("damper-rubber", "EB35-4312", "Damper rubber ring", "EPDM", "moulded, pressed in", "buy"); p.revz("body", [(62, 0), (65, 0), (65, 26), (62, 26)]); p.cs("f", ID); return p
def ribs(r, w, n_=6, pit=3.56):
    """Outside of a poly-V pulley: (r, h) points from h=0 to h=w."""
    a = (w - n_*pit)/2; P = [(r, 0), (r, a)]
    for i in range(n_): P += [(r - 2.6, a + pit*(i + .38)), (r - 2.6, a + pit*(i + .62)), (r, a + pit*(i + 1))]
    return P + [(r, w)]
def damper_ring():
    p = Part("damper-ring", "EB35-4313", "Damper inertia ring and pulley", "Grey iron", "cast, turned, grooved"); p.revz("body", [(65, 0)] + ribs(PUL[0], 26) + [(65, 26)]); p.cs("f", ID); return p
def damper_washer():
    p = Part("damper-washer", "EB35-4314", "Crank bolt washer", "Steel, hardened", "turned", "buy"); p.revz("body", [(8.4, 0), (25, 0), (25, 5), (8.4, 5)]); p.cs("bot", ID); p.cs("top", Frame((0, 0, 5))); return p
