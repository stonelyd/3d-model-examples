"""Crank, bearings, rods, pistons, rings, pins, flywheel (EB35-2xxx)."""
from interfaces import *
from fast import *
STEEL = "Steel 1548"
REAR_X = 366.0                 # flywheel face of the crank
SNOUT = (22.0, -48.0, 19.0, -116.0)   # pump drive r, shoulder x, nose r, nose end x
FLATS = 40.0                   # across the oil pump drive flats
PINX = {1: (26.5, 48.5), 4: (57.5, 79.5)}
WEBS = [(12, 26.5, 1, 1), (48.5, 57.5, None, 0), (79.5, 94, 4, 1)]
FW_PCD = [(32*math.cos(math.pi*k/4), 32*math.sin(math.pi*k/4)) for k in range(8)]

def crank():
    p = Part("crankshaft", "EB35-2001", "Crankshaft", STEEL, "forged, journals ground, fillets rolled")
    X = lambda x, c=0: AX((x, 0, 0))
    def cyl(i, x0, x1, r, yz=(0, 0), op="join"): p.cyl(i, r, x1 - x0, (x0, *yz), (1, 0, 0), op=op)
    cyl("m0", -12, 12, R_MAIN, op="new")
    for i in (1, 2, 3): cyl(f"m{i}", MAINS[i] - 12, MAINS[i] + 12, R_MAIN, op="new")
    ov = 0
    solids = ["m0", "m1", "m2", "m3"]
    # webs and pins of each bay are solids that touch face to face, then unite
    for b in range(3):
        x0 = MAINS[b]; c1, c4 = b + 1, b + 4
        a1, a4 = PIN[c1], PIN[c4]
        for w, (xa, xb, own, cw) in enumerate(WEBS):
            fr = X(x0 + xa); th = xb - xa; nm = f"w{b}{w}"
            pt = lambda a, u, v: rotx((0, v, u), a)[1:]          # u toward the pin, v across
            if cw:
                a = a1 if own == 1 else a4
                q = pt(a, R, 0)
                g = 57.0; p0 = pt(a, 79*math.cos(math.radians(180 - g)), 79*math.sin(math.radians(180 - g))); p1 = pt(a, 79*math.cos(math.radians(180 - g)), -79*math.sin(math.radians(180 - g)))
                # sector and hull in one outline: pin arc, tangents to the counterweight's shoulders, arc
                hw = 36.0; e0, e1 = pt(a, R, hw), pt(a, R, -hw)
                loop = [e0, ("A", *q, *e1, 1), p1, ("A", 0, 0, *p0, 1)]
                if _area(loop) < 0: raise SystemExit("web outline is clockwise")
            else:
                q1, q4 = pt(a1, R, 0), pt(a4, R, 0)
                loop = hull(_ccw([(*q1, 35.0), (*q4, 35.0), (0, 0, 20.0)]))
            p.ext(nm, [loop], th, fr, op="new"); solids.append(nm)
        for c, a in ((c1, a1), (c4, a4)):
            xa, xb = PINX[1 if c <= 3 else 4]; cyl(f"p{c}", x0 + xa, x0 + xb, R_ROD, rotx((0, 0, R), a)[1:], op="new"); solids.append(f"p{c}")
    cyl("fl", MAINS[3] + 12, REAR_X, 44, op="new"); cyl("s1", SNOUT[1], -12, SNOUT[0], op="new"); cyl("s2", SNOUT[3], SNOUT[1], SNOUT[2], op="new")
    solids += ["fl", "s1", "s2"]
    p.founder = "m0"
    p.boolean("one", "unite", solids[1:], "m0")
    # rolled fillets where the journals meet the webs and flange
    def jf(e):
        return e.t == "circle" and (near(e.r, R_MAIN) or near(e.r, R_ROD)) and -11 < e.o[0] < MAINS[3] + 13
    p.fillet("roll", 1.5, jf)
    for x in (SNOUT[1] + 1, ): p.box("flat1", (22, 60, 20), (-49, -30, FLATS/2), op="cut"); p.box("flat2", (22, 60, 20), (-49, -30, -FLATS/2 - 20), op="cut")
    p.box("key", (62, 6, 6), (SNOUT[3] + 4, -3, SNOUT[2] - 3), op="cut")
    # oil ways: pin surface through the web to the main journal
    for c in range(1, 7):
        b = (c - 1) % 3; xm = MAINS[b] if c <= 3 else MAINS[b + 1]; xp = CYL_X[c]; d = rotx((0, 0, 1), PIN[c])
        a = add((xp, 0, 0), mul(d, R + R_ROD + 3)); e = add((xm, 0, 0), mul(d, -R_MAIN - 3))
        p.cyl(f"oil{c}", 2.5, norm(sub(e, a)), a, unit(sub(e, a)), op="cut")
    p.hole("fwb", FW_PCD, Frame((REAR_X, 0, 0), (1, 0, 0), (0, 1, 0)), **tap(10, 20, 24))
    p.hole("nose", [(0, 0)], Frame((SNOUT[3], 0, 0), (-1, 0, 0), (0, 1, 0)), **tap(16, 40, 46))
    p.cyl("pilot", 13, 14, (REAR_X - 14, 0, 0), (1, 0, 0), op="cut")
    p.cs("axis", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1)))
    for c in range(1, 7): p.cs(f"pin{c}", Frame((CYL_X[c], *pin_yz(c)), (1, 0, 0), (0, 0, 1)))
    p.cs("axisx", AX((0, 0, 0))); p.cs("rear", Frame((REAR_X, 0, 0), (1, 0, 0), (0, 1, 0))); p.cs("shoulder", Frame((SNOUT[1], 0, 0), (-1, 0, 0), (0, 0, 1)))
    p.cs("keyseat", Frame((SNOUT[3] + 4, 0, SNOUT[2] - 3), (0, 0, 1), (1, 0, 0))); p.cs("pump", Frame((XF, 0, 0), (-1, 0, 0), (0, 0, 1)))
    return p
def _area(loop):
    P = [end_of(s) for s in loop]; return sum(P[i][0]*P[(i+1) % len(P)][1] - P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P)))
def _ccw(c):
    a = sum(c[i][0]*c[(i+1) % 3][1] - c[(i+1) % 3][0]*c[i][1] for i in range(3)); return c if a > 0 else c[::-1]

def _half(pid, num, name, ri, ro, w, groove=False, hole=False):
    p = Part(pid, num, name, "Steel / Al-Sn", "strip formed, bored", "buy")
    p.ext("body", [[(-ro, 0), (-ri, 0), ("A", 0, 0, ri, 0, 0), (ro, 0), ("A", 0, 0, -ro, 0, 1)]], w, AX((-w/2, 0, 0)))
    if groove: p.rev("grv", [rect(ri - 1, -2, ri + 1.2, 2)], Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)), op="cut")
    if hole: p.cyl("oh", 3, 10, (0, 0, ri - 2), (0, 0, 1), op="cut")
    p.cs("c", AX((0, 0, 0))); return p
def shells():
    m = (R_MAIN + oil_gap, R_MB, 20.0); r = (R_ROD + oil_gap, R_RB, 18.6)
    return [_half("shell-main-u", "EB35-2011", "Main bearing shell, upper, grooved", *m, True, True), _half("shell-main-l", "EB35-2012", "Main bearing shell, lower", *m),
            _half("shell-rod", "EB35-2013", "Rod bearing shell", *r)]
def thrust():
    p = Part("thrust-washer", "EB35-2014", "Crank thrust washer, half", "Steel / Al-Sn", "stamped", "buy")
    ri, ro, t = 38.0, 47.8, 2.35
    p.ext("body", [[(-ro, .2), (-ri, .2), ("A", 0, .2, ri, .2, 0), (ro, .2), ("A", 0, .2, -ro, .2, 1)]], t); p.cs("back", ID); return p

# ---- rod, frame at the big end, z to the small end
SEAT_Z, RB_Y = -16.0, 36.0
def rod():
    p = Part("con-rod", "EB35-2101", "Connecting rod", "Steel C70S6", "powder forged, fracture split, bored"); w = rod_w
    p.ext("big", [[(-43.5, 0), (43.5, 0), (43.5, 22), (30, 36), (-30, 36), (-43.5, 22)]], w, AX((-w/2, 0, 0)))
    p.ext("shank", [[(-24, 20), (24, 20), (13, 60), (11, rod_len - 8), (-11, rod_len - 8), (-13, 60)]], w, AX((-w/2, 0, 0)), op="join")
    p.cyl("small", 18.5, w, (-w/2, 0, rod_len), (1, 0, 0), op="join")
    for s in (-1, 1):
        x0 = w/2 - 6.5 if s > 0 else -w/2 - 1
        p.ext(f"pk{s > 0:d}", [[(-9.5, 46), (9.5, 46), (7, rod_len - 24), (-7, rod_len - 24)]], 7.5, AX((x0, 0, 0)), op="cut")
    p.try_(p.fillet, "fs", 6, lambda e: e.t == "line" and len(e.v) == 2 and abs(e.dir[0]) > .99 and near(e.v[0][2], 60, .1))
    p.cyl("bb", R_RB, w + 2, (-w/2 - 1, 0, 0), (1, 0, 0), op="cut"); p.cyl("sb", 13, w + 2, (-w/2 - 1, 0, rod_len), (1, 0, 0), op="cut")
    p.cyl("squirt", 1, 40, (0, 0, rod_len + 5), (0, 0, 1), op="cut")
    p.hole("bolt", [(0, RB_Y), (0, -RB_Y)], Frame((0, 0, 0), (0, 0, -1), (1, 0, 0)), spec="M8x1.25-6H THRU")
    p.cs("big-c", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("joint", ID); p.cs("shc", AX((0, 0, 0))); p.cs("small-c", Frame((0, 0, rod_len), (1, 0, 0), (0, 0, 1))); return p
def rod_cap():
    p = Part("rod-cap", "EB35-2102", "Connecting rod cap", "Steel C70S6", "fractured from the rod"); w = rod_w
    p.ext("body", [[(43.5, 0), (-43.5, 0), (-43.5, SEAT_Z), (-28.5, SEAT_Z), (-24, -28), (-14, -37), (14, -37), (24, -28), (28.5, SEAT_Z), (43.5, SEAT_Z)]], w, AX((-w/2, 0, 0)))
    p.cyl("bb", R_RB, w + 2, (-w/2 - 1, 0, 0), (1, 0, 0), op="cut")
    p.hole("bolt", [(0, RB_Y), (0, -RB_Y)], Frame((0, 0, SEAT_Z), (0, 0, -1), (1, 0, 0)), diameter="8.5 mm", depth="through_all")
    p.cs("joint", ID); p.cs("shc", Frame((0, 0, 0), (1, 0, 0), (0, -1, 0))); return p
def rod_bolt(): return bolt(8, 38, head=14, grade="Steel 12.9", number="EB35-2103", name="Rod bolt M8x38")
def bushing():
    p = Part("rod-bushing", "EB35-2104", "Small-end bushing", "CuSn8", "rolled, pressed in", "buy"); w = rod_w
    p.revz("body", [(pin_d/2 + .015, -w/2), (13.02, -w/2), (13.02, w/2), (pin_d/2 + .015, w/2)], z=(1, 0, 0)); p.cs("c", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))); return p

# ---- piston, frame at the pin, z to the crown; valve reliefs: intake at +y
BOWL = (30.0, 1.216)             # bowl radius and depth; the depth is set by checks/volumes.py
GROOVES = [(24.0, 1.2, 42.4), (18.3, 1.2, 42.4), (12.4, 2.0, 42.4)]     # bottom z, height, root radius
def piston():
    p = Part("piston", "EB35-2201", "Piston", "AL-4032-T6", "forged, turned, pin bored"); rs = bore/2 - piston_gap
    p.cyl("body", rs, comp_h + 22, (0, 0, -22))
    p.cyl("in", 40, 43.2, (0, 0, -23), op="cut")                     # to z 20.2 under the crown
    for s in (1, -1): p.box(f"boss{s > 0:d}", (36 - 11.4, 34, 34), ((11.4 if s > 0 else -36), -17, -15), op="join")
    for s in (1, -1): p.box(f"side{s > 0:d}", (30, 100, 32), ((36 if s > 0 else -66), -50, -23), op="cut")
    p.cyl("lands", 47, comp_h - 8 + 1, (0, 0, 8.0), op="new")
    p.cyl("landi", rs - .22, comp_h + 2, (0, 0, 7), op="cut", target="lands"); p.boolean("top", "subtract", "lands")
    for i, (z, h, r) in enumerate(GROOVES): p.revz(f"g{i}", [(r, z), (47, z), (47, z + h), (r, z + h)], op="cut")
    p.cyl("pin", pin_d/2 + .01, 100, (-50, 0, 0), (1, 0, 0), op="cut")
    for s in (1, -1): p.cyl(f"clip{s > 0:d}", 12.35, 1.3, (31.85 if s > 0 else -33.15, 0, 0), (1, 0, 0), op="cut")
    p.revz("bowl", [(0, comp_h - BOWL[1]), (BOWL[0] - 3*BOWL[1], comp_h - BOWL[1]), (BOWL[0], comp_h + .001), (BOWL[0], comp_h + 5), (0, comp_h + 5)], op="cut")
    for k in "ie":
        v = VALVE[k]
        for s in (1, -1):
            # a pocket square to the valve, its floor 1 mm under the crown at the valve's low edge
            ax = (0, -v["t"][0], -v["t"][1]); q = v["q"]; r = v["d"]/2 + 1.5
            low_q = abs(q) + (v["d"]/2)*CA; z = comp_h - 1.0 + (low_q - abs(q))*TA
            o = (s*v["x"], q, z); p.cyl(f"rel{k}{s > 0:d}", r, 20, o, mul(ax, -1), op="cut")
    p.cs("pin-c", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("ax", ID); p.cs("axl", Frame((0, 0, 0), (0, 0, 1), (-1, 0, 0)))
    for i, (z, h, r) in enumerate(GROOVES): p.cs(f"gr{i}", Frame((0, 0, z + .015), (0, 0, 1), (math.cos(math.radians(40 + 120*i)), math.sin(math.radians(40 + 120*i)), 0)))
    for s in (1, -1): p.cs(f"cl{s > 0:d}", Frame((32.5*s, 0, 0), (1, 0, 0), (0, 0, 1)))
    return p
def rings():
    out = []
    for i, (z, h, r) in enumerate(GROOVES):
        nm = ["Top compression ring", "Second compression ring", "Oil control ring"][i]
        p = Part(f"ring-{i+1}", f"EB35-221{i+1}", nm, "Steel, nitrided" if i != 1 else "Ductile iron", "coiled, gapped, lapped", "buy")
        ro = bore/2 - .005; p.revz("body", [(42.8, 0), (ro, 0), (ro, h - .03), (42.8, h - .03)])
        if i == 2: p.revz("slot", [(44.9, .7), (47, .7), (47, 1.25), (44.9, 1.25)], op="cut")
        p.box("gap", (8, .35, 6), (41, -.175, -2), op="cut"); p.cs("bot", ID); out.append(p)
    return out
def wrist_pin():
    p = Part("wrist-pin", "EB35-2221", "Wrist pin", "Steel 16MnCr5", "cold formed, case hardened, ground"); h = pin_len/2; r = pin_d/2
    p.revz("body", [(6.5, -h), (r - .6, -h), (r, -h + .6), (r, h - .6), (r - .6, h), (6.5, h)], z=(1, 0, 0)); p.cs("c", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))); return p
def pin_clip():
    p = Part("pin-clip", "EB35-2222", "Wrist pin clip", "Spring steel", "wire formed", "buy")
    p.rev("body", [("C", 11.7, 0, .6)], Frame((0, 0, 0), (0, 0, 1), (0, 1, 0)), angle=320); p.cs("c", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))); return p

RG_Z, RG_R = 126, 151.2         # ring gear teeth, pitch radius (module 2.4)
def flywheel():
    p = Part("flywheel", "EB35-2301", "Flywheel", "Ductile iron", "cast, turned, balanced")
    p.revz("body", [(13, 0), (70, 0), (70, 4), (100, 4), (100, 0), (141.98, 0), (141.98, 12), (146, 12), (146, 28), (60, 28), (60, 14), (13, 14)], z=(1, 0, 0), x=(0, 1, 0))
    p.hole("b", FW_PCD, Frame((14, 0, 0), (1, 0, 0), (0, 1, 0)), diameter="11 mm", depth="through_all")
    p.hole("pp", [(125*math.cos(math.pi*k/3), 125*math.sin(math.pi*k/3)) for k in range(6)], Frame((28, 0, 0), (1, 0, 0), (0, 1, 0)), **tap(8, 14, 18))
    p.cs("face", Frame((0, 0, 0), (1, 0, 0), (0, 1, 0))); return p
def ring_gear():
    p = Part("ring-gear", "EB35-2302", "Starter ring gear", "Steel 1045", "hobbed, induction hardened, shrunk on"); m = 2.4; ra, rd = RG_R + 2.2, RG_R - 2.8
    p.cyl("body", ra, 11.9, (0, 0, 0), (1, 0, 0)); p.cyl("bore", 142, 14, (-1, 0, 0), (1, 0, 0), op="cut")
    tw = lambda r: math.pi*RG_R/RG_Z/2 + (r - RG_R)*.36                    # half gap width at r
    p.ext("t", [[(rd, -tw(rd)), (ra + 1, -tw(ra + 1)), (ra + 1, tw(ra + 1)), (rd, tw(rd))]], 14, AX((-1, 0, 0)), op="cut")
    p.circ("teeth", ["t"], RG_Z, axis="x"); p.cs("face", Frame((0, 0, 0), (1, 0, 0), (0, 1, 0))); return p
def crank_key():
    p = Part("crank-key", "EB35-2303", "Crank key", "Steel 1045", "drawn bar", "buy"); p.box("body", (61.9, 5.98, 5.5), (.05, -2.99, 0)); p.cs("s", Frame((0, 0, 0), (0, 0, 1), (1, 0, 0))); return p
