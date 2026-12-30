"""Turbochargers (EB35-71xx/72xx). Local frame: x = turbine end, y = outward from the engine (mirrored on the left bank), z = up; origin mid centre housing.
Right and left differ in hand, so everything with a scroll or blades comes in two hands."""
from interfaces import *
from fast import *
N = {"R": 1, "L": 2}; SX = {"R": 1, "L": -1}
YZ = lambda x: AX((x, 0, 0))
YZ_X = Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))
def hand(b, loop): s = SX[b]; return loop if s > 0 else (xform(loop, lambda u, v: (-u, v)))
def spiral(R, c0, o=0.0, down=False):
    """Scroll outline of four quarter arcs shrinking clockwise from +y, closed by a line on the +y side; o = offset outward."""
    r = [v + o for v in R]; z = lambda v: -v if down else v; f = 0 if not down else 1
    p0 = (c0 + r[0], 0.0); c = [(c0, 0.0)]; c.append((c0, -R[0] + R[1])); c.append((c0 - R[1] + R[2], c[1][1])); c.append((c[2][0], c[2][1] + R[2] - R[3]))
    e = [(c[0][0], c[0][1] - r[0]), (c[1][0] - r[1], c[1][1]), (c[2][0], c[2][1] + r[2]), (c[3][0] + r[3], c[3][1])]
    return [(p0[0], z(0.0))] + [("A", ci[0], z(ci[1]), ei[0], z(ei[1]), f) for ci, ei in zip(c, e)]
TS, TC0, TY, TR = (44, 39, 34, 29), 3.0, 36.5, 13.0           # turbine scroll radii, offset, duct axis y, duct bore
CS, CC0, CY, CR = (58, 54, 50, 46), 2.0, 48.0, 11.8           # compressor scroll
TX0, TX1 = 35.0, 61.0; CX0, CX1 = -60.0, -36.0                # scroll chambers in x
T_IN, C_OUT = 60.0, -58.0                                     # turbine inlet flange face z, compressor outlet end z
WG = (33.0, 27.0, 7.5)                                        # wastegate port: y, z, r
XSEAT, XCUP, XOUT = 67.0, 92.0, 108.0                          # wastegate seat face, cup cavity end, outlet flange face
WS = (33.0, 46.0, 73.0)                                       # wastegate shaft: along y, at z, x
V_R, V_N = 44.0, 37.0                                         # V-band flange radii
def vflange(x, d, bore, r=V_R): return [(bore, x), (r, x), (r, x + d*2.2), (r - 6.5, x + d*4.2), (bore, x + d*4.2)][::1]
def revx(p, fid, prof, **kw): return p.revz(fid, prof, (0, 0, 0), (1, 0, 0), **kw)     # (r, x) profile
def turbine_ways(p, b, g=0.0, cut=False):
    s = SX[b]; e = 1.0 if cut else 0.0; J = dict(op="cut") if cut else dict(op="join", target="ts")
    p.ext("ts", [hand(b, spiral(TS, TC0, g)), ("C", 0, 0, 25.5 - g)], TX1 - TX0 + 2*g, YZ(TX0 - g), **(dict(op="cut") if cut else dict(op="new")))
    p.cyl("td", TR + g, T_IN + e + 2*g, ((TX0 + TX1)/2, s*TY, -g), (0, 0, 1), **J)
    if cut: revx(p, "tw", [(0, 23), (28.05, 23), (28.05, 42), (22.9, 42), (21.4, 44), (21.4, XSEAT + 1), (0, XSEAT + 1)], op="cut")
    else: revx(p, "tw", [(22.9 - g, 33 - g), (28 + g, 33 - g), (28 + g, 42 + g), (22.9 - g, 42 + g)], op="join", target="ts")
    p.cyl("wg", WG[2] + g, XSEAT - TX1 + 4 + e + g, (TX1 - 4, s*WG[0], WG[1]), (1, 0, 0), **J)
CUP = [(0, 0, 25.0), (WG[0], WG[1], 15.0)]
def cup(o): return hull([(0, 0, CUP[0][2] + o), (CUP[1][0], CUP[1][1], CUP[1][2] + o)])
def outlet_ways(p, b, g=0.0, cut=False):
    e = 1.0 if cut else 0.0
    p.ext("oc", [hand(b, cup(g))], XCUP - XSEAT + 2*g, YZ(XSEAT - g), op="cut" if cut else "new"); p.cyl("oo", 24 + g, XOUT - XCUP + e + 2*g, (XCUP - g, 0, 0), (1, 0, 0), op="cut" if cut else "join", **({} if cut else {"target": "oc"}))
def turbine_housing(b):
    p = Part(f"turbine-housing-{b.lower()}", f"EB35-710{N[b]}", f"Turbine housing, {b}H", "D5S ductile iron", "sand cast, cored; flanges, bores and seat machined"); s = SX[b]; xm = (TX0 + TX1)/2
    p.ext("body", [hand(b, spiral(TS, TC0, 5))], TX1 - TX0 + 11, YZ(TX0 - 5)); p.cyl("duct", TR + 5, T_IN, (xm, s*TY, 0), (0, 0, 1), op="join")
    p.box("fl", (58, 58, 10), (xm - 29, s*TY - 29, T_IN - 10), op="join"); revx(p, "col", [(20, 24), (37.5, 24), (37.5, 40), (20, 40)], op="join")
    revx(p, "vf", [(20, 24), (V_R, 24), (V_R, 26.2), (37.5, 28.2), (20, 28.2)], op="join")
    p.ext("cup", [hand(b, cup(5))], XCUP + 5 - 60, YZ(60), op="join"); revx(p, "of", [(20, XCUP), (28, XCUP), (28, XOUT - 4.2), (34.5, XOUT - 2.2), (34.5, XOUT), (20, XOUT)], op="join")
    y, z, x = WS; p.cyl("bsh", 13.5, 57, (x, s*(y - 18), z), (0, s, 0), op="join"); turbine_ways(p, b, cut=True); outlet_ways(p, b, cut=True)
    p.cyl("sw", 6.02, 60, (x, s*(y + 5), z), (0, s, 0), op="cut"); p.cyl("swc", 9.0, 24, (x, s*(y - 12), z), (0, s, 0), op="cut")
    p.hole("st", [(xm + i*20.5, s*TY + j*20.5) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))], Frame((0, 0, T_IN)), **tap(8, 8, 8.5))
    p.cs("chra", Frame((24, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("in", Frame((xm, s*TY, T_IN))); p.cs("wgs", Frame((x, s*(y + 39), z), (0, s, 0), (1, 0, 0))); p.cs("out", Frame((XOUT, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("ax", YZ(0)); return p
def comp_ways(p, b, g=0.0, cut=False):
    s = SX[b]; e = 1.0 if cut else 0.0; J = dict(op="cut") if cut else dict(op="join", target="cs")
    p.ext("cs", [hand(b, spiral(CS, CC0, g, True)), ("C", 0, 0, 38 - g)], CX1 - CX0 + 2*g, YZ(CX0 - g), **(dict(op="cut") if cut else dict(op="new")))
    p.cyl("cd", CR + g, -C_OUT - 40 + 60 + e + g, ((CX0 + CX1)/2, s*CY, g), (0, 0, -1), **J)
    if cut: revx(p, "cw", [(0, -99), (19.35, -99), (19.35, -50), (26, -38.3), (39, -38.3), (39, -34), (30.05, -34), (30.05, -23), (0, -23)], op="cut")
    else: revx(p, "cw", [(26 - g, -38.3 - g), (39 + g, -38.3 - g), (39 + g, -34 + g), (26 - g, -34 + g)], op="join", target="cs")
C_END = -(-C_OUT - 40 + 60)
def comp_inlet(p, g=0.0): p.cyl("ci", 19.35 + g, 30 + 2*g, (-88 - g, 0, 0), (1, 0, 0), op="new")
def compressor_housing(b):
    p = Part(f"compressor-housing-{b.lower()}", f"EB35-711{N[b]}", f"Compressor housing, {b}H", "AL-354-T6", "plaster cast, cored, bores machined"); s = SX[b]; xm = (CX0 + CX1)/2
    p.ext("body", [hand(b, spiral(CS, CC0, 4, True))], CX1 - CX0 + 8, YZ(CX0 - 4)); p.cyl("duct", CR + 3.7, -C_END, (xm, s*CY, 0), (0, 0, -1), op="join"); p.torus("db", CR + 3.7, 1.2, (xm, s*CY, C_END + 4), op="join")
    p.cyl("inl", 23.5, 28, (-88, 0, 0), (1, 0, 0), op="join"); p.torus("ib", 23.5, 1.2, (-84, 0, 0), (1, 0, 0), op="join")
    revx(p, "vf", [(25, -33), (37.5, -33), (37.5, -28.2), (V_R, -26.2), (V_R, -24), (25, -24)], op="join")
    p.box("pad", (24, 12, 26), (xm - 12, s*30 - 6, 38), op="join")
    comp_ways(p, b, cut=True); p.hole("act", [(xm + d, s*30) for d in (-7, 7)], Frame((0, 0, 64)), **tap(5, 9, 10.5)); p.cs("act-c", Frame((xm, s*30, 64), (0, 0, 1), (1, 0, 0)))
    p.cs("chra", Frame((-24, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("out", Frame((xm, s*CY, C_END), (0, 0, -1), (1, 0, 0))); p.cs("in", Frame((-88, 0, 0), (-1, 0, 0), (0, 0, 1))); return p
# ---- centre housing: symmetrical about its xz plane, one part for both hands
BR = 8.0                                                      # bearing bore radius
def oil_ways(p, g=0.0, cut=False):
    """Feed: port at the top, down and out to both journal bearings."""
    J = dict(op="cut") if cut else dict(op="join", target="of0"); e = 1.0 if cut else 0.0
    p.cyl("of0", 2.5 + g, 14 + e + 2*g, (0, 0, 18 - g), (0, 0, 1), op="cut" if cut else "new"); a = (0, 0, 20.0)
    for i, x in enumerate((-12.5, 12.5)): u = unit(sub((x, 0, 7.0), a)); p.cyl(f"of{i+1}", 1.25 + g, norm(sub((x, 0, 7.0), a)), a, u, **J)
def drain_ways(p, g=0.0, cut=False):
    J = dict(op="cut") if cut else dict(op="join", target="dr0"); e = 1.0 if cut else 0.0
    p.cyl("dr0", 13 + g, 14 + 2*g, (-7 - g, 0, -3), (1, 0, 0), op="cut" if cut else "new"); p.cyl("dr1", 6 + g, 30 + e, (0, 0, -32 - e - g), (0, 0, 1), **J)
def center_housing():
    p = Part("turbo-center-housing", "EB35-7121", "Turbo centre housing", "Grey iron", "sand cast, cored, honed"); revx(p, "body", [(0, -34), (30, -34), (30, -24), (V_R, -24), (V_R, -21.8), (37.5, -19.8), (26, -17), (26, 17), (37.5, 19.8), (V_R, 21.8), (V_R, 24), (28, 24), (28, 33), (0, 33)])
    p.box("ft", (34, 22, 32), (-17, -11, 0), op="join"); p.box("fb", (24, 46, 32), (-12, -23, -32), op="join")
    p.cyl("bore", BR, 41, (-21, 0, 0), (1, 0, 0), op="cut"); p.cyl("thb", 18.02, 14, (-35, 0, 0), (1, 0, 0), op="cut"); p.cyl("thr", 9.5, 4, (-21.5, 0, 0), (1, 0, 0), op="cut"); p.cyl("tsb", 5.35, 20, (15, 0, 0), (1, 0, 0), op="cut")
    p.cyl("tdr", 11, 3.5, (17, 0, 0), (1, 0, 0), op="cut"); oil_ways(p, cut=True); drain_ways(p, cut=True)
    u = unit((14, 0, -10)); p.cyl("dt", 2.5, 16, (18.5, 0, -8.0), unit((-14, 0, -7)), op="cut"); p.cyl("dc", 2.5, 16, (-19.5, 0, -8.5), unit((14, 0, -7)), op="cut")
    p.hole("fd", [(d, 0) for d in (-11, 11)], Frame((0, 0, 32)), **tap(5, 9, 10.5)); p.hole("dn", [(0, d) for d in (-16, 16)], Frame((0, 0, -32), (0, 0, -1), (1, 0, 0)), **tap(6, 11, 13))
    p.cs("t", Frame((24, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("c", Frame((-24, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("tv", Frame((24, 0, 0), (1, 0, 0), (0, 0, -1))); p.cs("feed", Frame((0, 0, 32), (0, 0, 1), (1, 0, 0))); p.cs("drain", Frame((0, 0, -32), (0, 0, -1), (1, 0, 0))); p.cs("ax", YZ(0))
    for i, x in enumerate((-17, 8)): p.cs(f"b{i}", YZ(x))
    return p
def journal():
    p = Part("turbo-journal-bearing", "EB35-7122", "Turbo journal bearing", "Leaded bronze", "turned, fully floating", "buy"); p.revz("body", [(4.02, 0), (7.97, 0), (7.97, 9), (4.02, 9)]); p.cyl("h", 1, 20, (0, -10, 4.5), (0, 1, 0), op="cut"); p.circ("hp", ["h"], 3, angle=360); p.cs("f", ID); return p
def thrust_bearing():
    p = Part("turbo-thrust-bearing", "EB35-7123", "Turbo thrust bearing, 270 deg", "Bronze", "sintered, ground", "buy"); revx(p, "body", [(6.0, -24), (18, -24), (18, -21), (6.0, -21)]); p.cs("ax", YZ(0)); return p
def thrust_collar():
    p = Part("turbo-thrust-collar", "EB35-7124", "Turbo thrust collar", "Steel, hardened", "ground", "buy"); revx(p, "body", [(3.01, -34.5), (5.3, -34.5), (5.3, -26.6), (9, -26.6), (9, -24.04), (5.9, -24.04), (5.9, -20.96), (9, -20.96), (9, -18.2), (3.01, -18.2)]); p.cs("ax", YZ(0)); return p
def seal_plate():
    p = Part("turbo-seal-plate", "EB35-7125", "Turbo oil seal plate, compressor end", "Aluminium", "turned"); revx(p, "body", [(5.6, -34), (18, -34), (18, -24), (9.6, -24), (9.6, -27), (5.6, -27)]); p.cs("ax", YZ(0)); return p
def shaft_wheel(b):
    p = Part(f"turbine-wheel-shaft-{b.lower()}", f"EB35-713{N[b]}", f"Turbine wheel and shaft, {b}H", "Inconel 713C / steel", "investment cast, friction welded, ground"); s = SX[b]
    revx(p, "hub", [(0, -66), (2.4, -66), (3, -65.4), (3, -18.1), (4, -18.1), (4, 18), (5.3, 18), (5.3, 33.4), (21.5, 33.6), (21.5, 34.8), (14, 38), (8.5, 48), (6.5, 62), (0, 62)])
    # another blade outline, (21, 1.4)-(22.4, 2)-(22.3, 3)-(20.8, 2.4), joined as nothing at all without an error in ryucad 0.13.4
    for i in range(11):
        a = 2*math.pi*i/11; f = lambda u, v: (s*(u*math.cos(a) - v*math.sin(a)), u*math.sin(a) + v*math.cos(a)); lp = xform([(4.5, -.5), (16, -.5), (22.4, 1.5), (22.4, 2.5), (16, .5), (4.5, .5)], f)
        p.ext(f"tb{i}", [lp if s > 0 else lp[::-1]], 26, YZ(34), op="join")
    revx(p, "tip", [(22.5, 41.8), (30, 41.8), (30, 61), (21, 61), (21, 44)], op="cut"); p.cs("ax", YZ(0)); return p
def blades(p, fid, count, prof, line, h, s, phase=0.0):
    """Blades: an extruded swept plate cut to the meridional outline (r, x), joined to the founder and patterned."""
    x0, x1 = min(q[1] for q in prof), max(q[1] for q in prof); up = [(u, v + h) for u, v in line]; dn = [(u, v - h) for u, v in line]; lp = dn + up[::-1]
    for i in range(count):
        a = phase + 2*math.pi*i/count; f = lambda u, v: (s*(u*math.cos(a) - v*math.sin(a)), u*math.sin(a) + v*math.cos(a)); q = xform(lp, f); p.ext(f"{fid}{i}", [q if s > 0 else q[::-1]], x1 - x0 + 2, YZ(x0 - 1), op="new"); revx(p, f"{fid}{i}m", prof, op="intersect", target=f"{fid}{i}")
    p.boolean(fid + "j", "unite", [f"{fid}{i}" for i in range(count)])
def comp_wheel(b):
    p = Part(f"compressor-wheel-{b.lower()}", f"EB35-714{N[b]}", f"Compressor wheel, 6 + 6 splitters, {b}H", "AL-2618-T6", "forged, milled from solid"); s = SX[b]
    revx(p, "hub", [(3.01, -34.5), (25.5, -34.5), (25.5, -35.7), (15, -39), (8.5, -47), (6.5, -59), (3.01, -59)])
    full = [(5, -57), (19, -57), (19, -50), (25.5, -38), (25.5, -35), (5, -35)]; spl = [(5, -49), (19, -49), (25.5, -38), (25.5, -35), (5, -35)]
    ln = [(5, 0), (17, -2.0), (26.5, -7.5)]; blades(p, "fb", 6, full, ln, .45, s); blades(p, "sb", 6, spl, ln, .45, s, math.pi/6); p.cs("ax", YZ(0)); return p
def wheel_nut():
    p = Part("compressor-nut", "EB35-7151", "Compressor wheel nut, M6 left hand", "Steel", "bought", "buy"); revx(p, "body", [(2.6, -65), (6, -65), (6, -59), (2.6, -59)]); p.ext("hx", [[(5.6*math.cos(math.pi*k/3), 5.6*math.sin(math.pi*k/3)) for k in range(6)]], 6, YZ(-65), op="intersect"); p.cs("ax", YZ(0)); return p
def vband(r=V_R, num="EB35-7161", pid="v-band-88"):
    """V-band clamp about x, the joint plane at 0."""
    p = Part(pid, num, f"V-band clamp, {2*r:.0f} mm", "Stainless", "rolled, welded trunnions", "buy"); k = .05
    p.revz("body", [(r - 5.2, -5.6), (r + 3.5, -5.6), (r + 3.5, 5.6), (r - 5.2, 5.6), (r - 5.2, 3.8 + k), (r + k, 2.2 + k), (r + k, -2.2 - k), (r - 5.2, -3.8 - k)], (0, 0, 0), (1, 0, 0))
    p.box("lug", (11.2, 26, 14), (-5.6, -13, r + 2), op="join"); p.box("slit", (20, 5, 40), (-10, -2.5, r - 8), op="cut"); p.cyl("bh", 3.3, 40, (0, -20, r + 9.5), (0, 1, 0), op="cut");
    p.cs("j", YZ_X); p.cs("b", Frame((0, -13, r + 9.5), (0, -1, 0), (1, 0, 0))); p.cs("nt", Frame((0, 13, r + 9.5), (0, 1, 0), (1, 0, 0))); return p
def nut(d):
    p = Part(f"nut-m{d}", f"EB35-98{d:02d}0", f"Nut, hex flange, M{d}", "Steel 10", "cold formed", "buy"); af = {5: 8, 6: 10, 8: 13, 12: 18}[d]; r = af/2/math.cos(math.pi/6); ri = d/2 - .54*PITCH[d]
    p.ext("hx", [[(r*math.cos(math.pi*k/3), r*math.sin(math.pi*k/3)) for k in range(6)], ("C", 0, 0, ri)], d*.95); p.revz("fl", [(ri, 0), (af*.62, 0), (af*.62, 1), (ri, 1)], op="join"); p.cs("seat", ID); return p
# ---- wastegate
WL = 30.0                                                      # lever length
def wg_bush(): 
    p = Part("wastegate-bush", "EB35-7171", "Wastegate bush", "Cobalt alloy", "sintered, pressed in", "buy"); p.revz("body", [(4.03, -26), (6.03, -26), (6.03, 0), (4.03, 0)]); p.cs("f", ID); return p
def wg_flap(b):
    """Shaft, arm and valve in one welded piece; datum `f` at the outer end of the bush, z outward along the shaft, x along the engine."""
    p = Part(f"wastegate-valve-{b.lower()}", f"EB35-717{N[b]+1}", f"Wastegate valve and shaft, {b}H", "Inconel 713C", "investment cast, welded"); s = SX[b]; y, z, x = WS; yf = y + 39.0
    # modelled in turbo axes, moved by its datum
    p.cyl("sh", 4, 58, (x, s*(y - 9), z), (0, s, 0)); p.cyl("disc", 10.5, 4.5, (XSEAT + .02, s*WG[0], WG[1]), (1, 0, 0), op="join"); p.box("arm", (6, 12, z - WG[1]), (XSEAT + 3, s*WG[0] - 6, WG[1]), op="join")
    p.cs("f", Frame((x, s*yf, z), (0, s, 0), (1, 0, 0))); return p
def wg_lever(b):
    p = Part(f"wastegate-lever-{b.lower()}", f"EB35-717{N[b]+3}", f"Wastegate lever, {b}H", "Stainless", "stamped, welded to the shaft"); s = SX[b]
    up = -s                                        # the datum's y axis is engine -z on the right bank, +z on the left
    p.ext("body", [slot(0, 0, 0, up*WL, 7)], 4, Frame((0, 0, 1))); p.cyl("h", 4.02, 8, (0, 0, 0), op="cut"); p.cyl("pin", 3, 10, (0, up*WL, 4), op="join"); p.cs("f", ID); p.cs("pin-c", Frame((0, up*WL, 5.2), (0, 0, 1), (1, 0, 0))); return p
