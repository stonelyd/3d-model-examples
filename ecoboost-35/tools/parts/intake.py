"""Induction and fuel (EB35-34xx fuel, 73xx charge air, 74xx manifold). Engine axes unless a datum says otherwise."""
from interfaces import *
from fast import *
from parts import turbo as T, exhaust as X
N = {"R": 1, "L": 2}; SX = {"R": 1, "L": -1}
GT, FT, RO, RW = 1.5, 10.0, 24.0, 3.0                                   # gasket, flange, runner bend, runner wall
PX, PY, PZ, PW = (-10.0, 330.0), 73.0, (330.0, 398.0), 4.0               # plenum outside: x, half width, z; wall
THR = (40.0, 0.0, 30.0)                                                  # throttle axis x, y, bore r
NIP = (181.0, -45.0)                                                     # crankcase vent nipple on top of the plenum: x, y
def nrm(b): return unit(sub(valley_pt(b, 0, 45, 1), valley_pt(b, 0, 45)))
def fface(b, d=0.0, h=45.0): return Frame(valley_pt(b, 0, h, d), nrm(b), (1, 0, 0))
def _k(b): return 1 if dot(fface(b).y, head_frame(b).z) > 0 else -1      # sign of +h in fface's sketch y
def fpt(b, x, h): return (x, _k(b)*(h - 45.0))
def runner_pts(b, x, d0, ztop):
    p0 = valley_pt(b, x, 45, d0); c = valley_pt(b, x, 45, GT + FT + RO*math.tan(math.radians(30))); return [p0, c, (c[0], c[1], ztop)]
SL = lambda r: slot(-vx_i, 0, vx_i, 0, r)
def man_xy(b): return [valley_pt(b, x, MAN_H)[:2] for x in man_x(b)]
def outline(b, lo=27.5): x = man_x(b); return [fpt(b, x[0] - 9, lo), fpt(b, x[-1] + 9, lo), fpt(b, x[-1] + 9, 61.5), fpt(b, x[0] - 9, 61.5)][::_k(b)]
def gasket(b):
    p = Part(f"intake-gasket-{b.lower()}", f"EB35-740{N[b]}", f"Intake manifold gasket, {b}H", "PA66 / FKM bead", "moulded", "buy"); f = fface(b)
    p.ext("body", [outline(b, 27.9)] + [("C", *fpt(b, x, 45), 15.0) for _, _, x in valves(b, "i")], GT, f)
    for i, x in enumerate(man_x(b)): p.cyl(f"m{i}", 4.6, 60, (*valley_pt(b, x, MAN_H)[:2], valley_pt(b, x, MAN_H)[2] - 25), op="cut")
    for i, x in enumerate(rail_x(b)): p.cyl(f"r{i}", 7.6, 60, (*valley_pt(b, x, RAIL_H)[:2], valley_pt(b, x, RAIL_H)[2] - 25), op="cut")
    hd = head_frame(b); p.cs("in", Frame(hd.pt((0, SGN[b]*QV, 0)), nrm(b), (1, 0, 0))); p.cs("out", Frame(hd.pt((0, SGN[b]*(QV + GT), 0)), nrm(b), (1, 0, 0))); return p
def air_ways(p, g=0.0, cut=False, d0=None):
    """Plenum and runners. As a volume: runners start at the gasket's outer face."""
    e = 1.0 if cut else 0.0; J = dict(op="cut") if cut else dict(op="join", target="pl")
    def box(nm, w, op): p.ext(nm, [rrect(PX[0] + w, -PY + w, PX[1] - w, PY - w, 14 - w)], PZ[1] - PZ[0] - 2*w, Frame((0, 0, PZ[0] + w)), op=op, **({"target": "plc"} if op == "cut" and not cut else {}))
    box("pl", PW - g, "new")
    for b in "RL":
        for i, (x, y) in enumerate(man_xy(b)):
            if PX[0] - 20 < x < PX[1] + 20: p.cyl(f"sc{b}{i}", 14 - g, 90, (x, y, 320), op="cut", target="pl")
    if cut: p.boolean("plb", "subtract", "pl"); 
    for b in "RL":
        for i, x in enumerate(bx(b)): p.tube(f"ru{b}{i}", runner_pts(b, x, GT - g - e, PZ[0] + PW + 1), None, section=[SL(14.5 + g)], bend=RO, x=(1, 0, 0), **J)
    p.cyl("th", THR[2] + g, PW + 7 + e + 2*g, (THR[0], THR[1], PZ[1] - PW - 1 - g), **J)
def manifold():
    p = Part("intake-manifold", "EB35-7411", "Intake manifold", "AL-356-T6", "sand cast, cored; flanges and bores machined")
    p.ext("body", [rrect(PX[0], -PY, PX[1], PY, 14)], PZ[1] - PZ[0], Frame((0, 0, PZ[0])))
    p.fillet("fp", 5, lambda e: len(e.v) == 2 and min(e.v[0][2], e.v[1][2]) > PZ[1] - .01)
    for b in "RL":
        for i, (x, y) in enumerate(man_xy(b)): p.cyl(f"sb{b}{i}", 10.5, 90, (x, y, 320), op="cut")
    p.cyl("tb", 48, 6, (THR[0], THR[1], PZ[1]), op="join")
    for b in "RL":
        p.ext(f"fl{b}", [outline(b)], FT, fface(b, GT), op="new"); z0 = valley_pt(b, 0, MAN_H)[2]
        for i, x in enumerate(man_x(b)): p.cyl(f"lg{b}{i}", 9, 45, (*valley_pt(b, x, MAN_H)[:2], z0 - 25), op="join", target=f"fl{b}")
        x = man_x(b); f = fface(b, GT); p.box(f"tr{b}", (x[-1] - x[0] + 60, 110, 40), op="cut", target=f"fl{b}", fr=Frame(add(valley_pt(b, x[0] - 30, 45, GT), mul(f.y, 55)), mul(f.z, -1), (1, 0, 0)))
        for i, x in enumerate(bx(b)): p.tube(f"ro{b}{i}", runner_pts(b, x, GT, PZ[0] + 2), None, section=[SL(14.5 + RW)], bend=RO, x=(1, 0, 0), op="join", target=f"fl{b}")
        for i, x in enumerate(rail_x(b)): p.cyl(f"rc{b}{i}", 8.6, 60, (*valley_pt(b, x, RAIL_H)[:2], valley_pt(b, x, RAIL_H)[2] - 25), op="cut", target=f"fl{b}")
        p.boolean(f"u{b}", "unite", f"fl{b}")
    p.cyl("nip", 7, 20, (*NIP, PZ[1] - 2), op="join"); p.torus("nb", 7, .8, (*NIP, PZ[1] + 14), op="join")
    air_ways(p, cut=True); p.cyl("nh", 4.5, 28, (*NIP, PZ[1] - 8), op="cut")
    for b in "RL": p.hole(f"m{b}", man_xy(b), Frame((0, 0, valley_pt(b, 0, MAN_H)[2] + 20)), diameter="9 mm", depth=46); [p.cyl(f"sf{b}{i}", 9.5, 30, (x, y, valley_pt(b, 0, MAN_H)[2] + 20), op="cut") for i, (x, y) in enumerate(man_xy(b))]
    p.hole("t", [(THR[0] + 41*math.cos(a), 41*math.sin(a)) for a in (math.pi/4, 3*math.pi/4, 5*math.pi/4, 7*math.pi/4)], Frame((0, 0, PZ[1] + 6)), **tap(6, 5.5, 6.5))
    p.cs("inR", Frame(head_frame("R").pt((0, SGN["R"]*(QV + GT), 0)), nrm("R"), (1, 0, 0))); p.cs("w", ID); p.cs("throttle", Frame((THR[0], THR[1], PZ[1] + 6))); p.cs("vent", Frame((*NIP, PZ[1] + 18))); return p
# ---- fuel
def inj_frame(b, x):
    """Injector seat on the head in engine axes, z along the injector out of the head, x as the head's datum."""
    s = SGN[b]; h = head_frame(b); a, e = (x, s*INJ[0][0], INJ[0][1]), (x, s*INJ[1][0], INJ[1][1]); u = unit(sub(e, a)); return h * Frame(add(a, mul(u, 21)), u, (s, 0, 0))
RAIL_D = 64.0                                                            # rail axis from the injector seat
def rail_c(b): return inj_frame(b, 0).pt((0, 0, RAIL_D))
def rail_span(b): c = bx(b); return c[0] - 24, c[2] + 62
def fuel_rail(b):
    p = Part(f"fuel-rail-{b.lower()}", f"EB35-344{N[b]}", f"Fuel rail, high pressure, {b}H", "Stainless 304", "forged bar, gun drilled"); s = SX[b]; _, y, z = rail_c(b); x0, x1 = rail_span(b)
    p.cyl("body", 9, x1 - x0, (x0, y, z), (1, 0, 0))
    for i, x in enumerate(bx(b)): f = inj_frame(b, x); p.cyl(f"c{i}", 8.4, 13, f.pt((0, 0, 51.5)), f.z, op="join")
    for i, x in enumerate(rail_x(b)):
        a = valley_pt(b, x, RAIL_H); t = 15.0; p.cyl(f"b{i}", 6.4, 38, (x, a[1], a[2] + t - 38), op="new")
        # half space behind the head face, cut away
        f = Frame(add(a, mul(nrm(b), .02)), mul(nrm(b), -1), (1, 0, 0)); p.box(f"bt{i}", (30, 80, 60), op="cut", target=f"b{i}", fr=Frame(f.pt((-15, -40, 0)), f.z, f.x))
        q = [(a[1], a[2] + t - 6), (y, z)]; p.ext(f"w{i}", [slot(q[1][0], q[1][1], q[0][0] - s*3, q[0][1] + 1, 4.8)], 8, AX((x - 4, 0, 0)), op="join", target=f"b{i}")
    p.boolean("lugs", "unite", [f"b{i}" for i in range(3)])
    p.cyl("bore", 5.5, x1 - x0 - 12, (x0 + 6, y, z), (1, 0, 0), op="cut")
    for nm, x, d in (("e0", x0, 1), ("e1", x1, -1)): p.cyl(nm, 2.5, 8, (x - d, y, z), (d, 0, 0), op="cut")
    for i, x in enumerate(bx(b)): f = inj_frame(b, x); p.cyl(f"cb{i}", 5.0, 9, f.pt((0, 0, 50.5)), f.z, op="cut")
    p.hole("h", [(x, valley_pt(b, x, RAIL_H)[1]) for x in rail_x(b)], Frame((0, 0, valley_pt(b, 0, RAIL_H)[2] + 15)), diameter="6.6 mm", depth=30)
    for i, x in enumerate(rail_x(b)): p.cyl(f"hc{i}", 6.8, 30, (x, valley_pt(b, x, RAIL_H)[1], valley_pt(b, x, RAIL_H)[2] + 15), op="cut")
    p.cs("inj", inj_frame(b, bx(b)[0])); p.cs("w", ID); return p
def fuel_pipe(which):
    """HP pipes with captive flare nuts: 'x' joins the rails at the front, 'p' brings fuel from the pump to the right rail."""
    yr, zr = rail_c("R")[1:]; yl, zl = rail_c("L")[1:]
    if which == "x": P = [(rail_span("R")[0], yr, zr), (-14, yr, zr), (-14, yl, zl), (rail_span("L")[0], yl, zl)]; num, nm = "EB35-3421", "Fuel crossover pipe"
    else: o = HPP_OUT; k = FPF.pt((0, -51, 26)); P = [(rail_span("R")[1], yr, zr), (341, yr, zr), (341, yr, k[2]), (341, k[1], k[2]), k, o]; num, nm = "EB35-3422", "Fuel pipe, pump to rail"
    p = Part(f"fuel-pipe-{which}", num, nm, "Stainless 304", "bent tube, flared"); bend = 10 if which == "x" else [10, 10, 10, 8]
    p.tube("t", P, 4, bend=bend)
    for i, (a, q) in enumerate(((P[0], P[1]), (P[-1], P[-2]))): u = unit(sub(q, a)); r = 14/2/math.cos(math.pi/6); f = Frame(a, u); p.ext(f"n{i}", [[(r*math.cos(math.pi*k/3), r*math.sin(math.pi*k/3)) for k in range(6)]], 10, f, op="join")
    ends = [add(P[0], mul(unit(sub(P[1], P[0])), -1))] + P[1:-1] + [add(P[-1], mul(unit(sub(P[-2], P[-1])), -1))]; p.tube("ti", ends, 2.4, op="cut", bend=bend)
    p.cs("w", ID); return p
FPF = head_frame("R") * Frame((FP_X, SGN["R"]*VALVE["i"]["cam"][0], CV_Z)) if (CV_Z := 104.0 + 1.5 + 51.5 + 10) else None   # pump face on the right cam cover
HPP_OUT = FPF.pt((0, -27, 26))
def hp_pump():
    p = Part("fuel-pump-hp", "EB35-3431", "High pressure fuel pump", "Stainless / steel", "bought", "buy"); p.cyl("body", 24, 44, (0, 0, 0)); p.ext("fl", [slot(0, -21, 0, 21, 8)], 9, op="join")
    p.cyl("sp", 14.98, 9, (0, 0, -9), op="join"); p.cyl("out", 6, 27, (0, 0, 26), (0, -1, 0), op="join"); p.cyl("inl", 5, 34, (0, 0, 34), (1, 0, 0), op="join"); p.cyl("sol", 11, 22, (0, 0, 44), op="join"); p.box("conn", (14, 20, 10), (-7, -10, 60), op="join")
    p.cyl("pb", 5.03, 33, (0, 0, -10), op="cut"); p.cyl("sb", 11, 10, (0, 0, -10), op="cut"); p.cyl("ob", 2.5, 30, (0, 2, 26), (0, -1, 0), op="cut")
    p.hole("b", [(0, 21), (0, -21)], Frame((0, 0, 9)), diameter="6.6 mm", depth="through_all"); p.cyl("rb0", 6.9, 60, (0, 21, 9), op="cut"); p.cyl("rb1", 6.9, 60, (0, -21, 9), op="cut"); p.cs("face", ID); return p
def hp_tappet():
    """Datum `f` on the face the cam pushes."""
    p = Part("fuel-pump-tappet", "EB35-3432", "Fuel pump tappet and plunger", "Steel, hardened", "ground", "buy"); p.revz("body", [(0, 0), (15, 0), (15, 13), (12.5, 13), (12.5, 3), (5, 3), (5, 36), (0, 36)]); p.cs("f", ID); return p
# ---- throttle and charge pipes
def throttle_body():
    p = Part("throttle-body", "EB35-7421", "Throttle body, 60 mm", "AL-380", "die cast, bored", "buy"); r = THR[2]; p.revz("body", [(r, 0), (48, 0), (48, 9), (r + 4, 12), (r + 4, 28), (r + 2, 28), (r + 2, 60), (r, 60)]); p.torus("bd", r + 2, 1.0, (0, 0, 56), op="join")
    p.cyl("bs", 9, 104, (0, -46, 22), (0, 1, 0), op="join"); p.box("mot", (40, 22, 26), (-20, 38, 8), op="join"); p.cyl("bc", r, 62, (0, 0, -1), op="cut"); p.cyl("sh", 4.03, 90, (0, -44, 22), (0, 1, 0), op="cut")
    p.hole("b", [(41*math.cos(a), 41*math.sin(a)) for a in (math.pi/4, 3*math.pi/4, 5*math.pi/4, 7*math.pi/4)], Frame((0, 0, 9)), diameter="6.6 mm", depth=10)
    for i in range(4): a = math.pi/4 + i*math.pi/2; p.cyl(f"cb{i}", 6.6, 60, (41*math.cos(a), 41*math.sin(a), 9), op="cut")
    p.cs("face", ID); p.cs("sh-c", Frame((0, 0, 22), (0, 1, 0), (1, 0, 0))); p.cs("top", Frame((0, 0, 60))); return p
def throttle_plate():
    p = Part("throttle-shaft", "EB35-7422", "Throttle shaft and plate", "Steel / brass", "ground, screwed", "buy"); p.cyl("sh", 4, 80, (0, 0, -40)); p.cyl("pl", THR[2] - .1, 2, (0, -1, 0), (0, 1, 0), op="join"); p.cs("ax", ID); return p
IC = dict(x=-270.0, hx=32.0, hy=270.0, z0=-105.0, z1=75.0)               # intercooler core: centre x, half depth, half width, bottom, top
NK = 60.0                                                                # length of hose on a neck pair
def hose(pid, num, name, r, L, r2=None, bead=1.0, bead2=0.0):
    """Coupler centred at its datum: r and r2 the outside radii of the pipes at its -z and +z ends; a groove takes each pipe's bead 6 mm off centre."""
    p = Part(pid, num, name, "Silicone, 4 ply", "wrapped, cured", "buy"); r2 = r2 or r; t = 4.5; h = L/2; g = .02
    if r2 == r: o = [(r + g, -h), (r + t, -h), (r + t, h), (r + g, h)]
    else: o = [(r + g, -h), (r + t, -h), (r + t, -4), (r2 + t, 6), (r2 + t, h), (r2 + g, h), (r2 + g, 2), (r + g, -2)]
    p.revz("body", o)
    for i, (R_, z, m) in enumerate(((r, -6, bead), (r2, 6, bead2))):
        if m: p.torus(f"g{i}", R_, m + .05, (0, 0, z), op="cut")
    p.cs("m", ID); p.cs("c0", Frame((0, 0, -h + 9))); p.cs("c1", Frame((0, 0, h - 9))); return p
def clamp(r):
    """Worm-drive clamp on a hose of outside radius r."""
    p = Part(f"hose-clamp-{n(2*r).replace('.', 'p')}", f"EB35-94{int(2*r):03d}", f"Hose clamp, {n(2*r)} mm", "Stainless", "stamped", "buy"); p.cyl("body", r + 1, 10, (0, 0, -5)); p.box("w", (14, 9, 10), (-7, r - .5, -5), op="join"); p.cyl("b", r + .02, 12, (0, 0, -6), op="cut"); p.cs("m", ID); return p
# ---- intercooler and charge pipes
def ic_ways(p, part, g=0.0, cut=False):
    """Air inside the intercooler: 'core' channels, 'hot' (bottom) and 'cold' (top) tank."""
    x, hx, hy = IC["x"], IC["hx"], IC["hy"]; e = 1.0 if cut else 0.0; J = dict(op="cut") if cut else dict(op="join")
    if part == "core":
        f = Frame((x, 0, IC["z0"] - e - g)); H = IC["z1"] - IC["z0"] + 2*(e + g)
        for i, y in enumerate(IC_Y): p.box(f"ch{i}", (2*hx - 8 + 2*g, 8 + 2*g, H), (x - hx + 4 - g, y - 4 - g, IC["z0"] - e - g), op="cut" if cut else "new")
        return
    sg = -1 if part == "hot" else 1; zf = IC["z0"] if part == "hot" else IC["z1"]
    p.box("tk", (2*hx - 6 + 2*g, 2*hy - 6 + 2*g, 44 + e + 2*g), (x - hx + 3 - g, -hy + 3 - g, zf - 44 - g if sg < 0 else zf - e - g), op="cut" if cut else "new")
    if part == "hot":
        for b in "RL": p.cyl(f"nk{b}", HOT_R + g, 60 + e + g, (x + hx - 10, SX[b]*HOT_Y, IC["z0"] - 24), (1, 0, 0), **J)
    else: p.cyl("nk", THR[2] + g, 60 + e + g, (x, 0, IC["z1"] + 34), (0, 0, 1), **J)
IC_Y = [-255.0 + 510.0*i/29 for i in range(30)]
HOT_R, HOT_Y = 20.0, 240.0
def ic_core():
    p = Part("intercooler-core", "EB35-7311", "Intercooler core, bar and plate", "Aluminium 3003", "vacuum brazed", "buy"); x, hx, hy = IC["x"], IC["hx"], IC["hy"]
    p.box("body", (2*hx, 2*hy, IC["z1"] - IC["z0"]), (x - hx, -hy, IC["z0"])); ic_ways(p, "core", cut=True); d = IC_Y[1] - IC_Y[0]; H = IC["z1"] - IC["z0"] - 20
    L = []
    for i in range(29):
        for j in range(8): y = IC_Y[i] + d/2; z = IC["z0"] + 10 + H*j/8; L.append(rect(y - 3.0, z + 1.0, y + 3.0, z + H/8 - 1.0))
    p.ext("fins", L, 2*hx + 2, AX((x - hx - 1, 0, 0)), op="cut"); p.cs("w", ID); return p
def ic_tank(part):
    hot = part == "hot"; p = Part(f"intercooler-tank-{part}", f"EB35-731{2 if hot else 3}", f"Intercooler tank, {'inlet' if hot else 'outlet'}", "Aluminium 5052", "cast, welded to the core"); x, hx, hy = IC["x"], IC["hx"], IC["hy"]
    p.box("body", (2*hx, 2*hy, 47), (x - hx, -hy, IC["z0"] - 47 if hot else IC["z1"])); p.fillet("f", 8, lambda e: len(e.v) == 2 and (max(e.v[0][2], e.v[1][2]) < IC["z0"] - 46 if hot else min(e.v[0][2], e.v[1][2]) > IC["z1"] + 46))
    if hot:
        for b in "RL": c = (x + hx, SX[b]*HOT_Y, IC["z0"] - 24); p.cyl(f"n{b}", HOT_R + 2, 50, add(c, (-2, 0, 0)), (1, 0, 0), op="join"); p.torus(f"b{b}", HOT_R + 2, .8, add(c, (44, 0, 0)), (1, 0, 0), op="join"); p.cs(f"n-{b}", Frame(add(c, (48, 0, 0)), (1, 0, 0), (0, 0, 1)))
    else: p.cyl("n", THR[2] + 2, 50, (x, 0, IC["z1"] + 45), op="join"); p.torus("b", THR[2] + 2, 1.0, (x, 0, IC["z1"] + 91), op="join"); p.cs("n-c", Frame((x, 0, IC["z1"] + 95)))
    ic_ways(p, part, cut=True); p.cs("w", ID); return p
# charge pipes: hot from each compressor down and forward, cold from the intercooler up and over to the throttle; 4 mm gaps bridged by hoses
G_ = 4.0
def hot_pts(b):
    s = SX[b]; o = (X.XT[b] + (T.CX0 + T.CX1)/2, s*(X.YT + T.CY), X.ZT + T.C_END); z = IC["z0"] - 24; e = (IC["x"] + IC["hx"] + 48 + G_, s*HOT_Y, z)
    return [add(o, (0, 0, -G_)), (o[0], o[1], z - 0.0), (o[0] - 75, o[1], z), (e[0] + 60, e[1], z), e]
def hot_pipe(b, r=None, op="new"):
    p = Part(f"charge-pipe-hot-{b.lower()}", f"EB35-732{N[b]}", f"Charge pipe, compressor to intercooler, {b}H", "Aluminium 6061", "mandrel bent"); P = hot_pts(b); B = [45, 40, 40]
    p.tube("t", P, HOT_R + 2, bend=B); 
    # the compressor's outlet is smaller: a cone inside the first straight takes the bore from 11.8 to 20
    u0, u1 = unit(sub(P[1], P[0])), unit(sub(P[-2], P[-1])); p.tube("ti", [add(P[0], mul(u0, -1))] + P[1:-1] + [add(P[-1], mul(u1, -1))], HOT_R, op="cut", bend=B)
    p.cs("w", ID); p.cs("a", Frame(P[0], mul(u0, -1), (1, 0, 0))); p.cs("b", Frame(P[-1], mul(u1, -1), (0, 0, 1))); return p
def cold_pts():
    z = PZ[1] + 6 + 60 + G_; a = (THR[0], 0, z); return [a, (THR[0], 0, z + 82), (IC["x"], 0, z + 82), (IC["x"], 0, IC["z1"] + 95 + G_)]
def cold_pipe():
    p = Part("charge-pipe-cold", "EB35-7323", "Charge pipe, intercooler to throttle", "Aluminium 6061", "mandrel bent"); P = cold_pts(); p.tube("t", P, THR[2] + 2, bend=48)
    u0, u1 = unit(sub(P[1], P[0])), unit(sub(P[-2], P[-1])); p.tube("ti", [add(P[0], mul(u0, -1))] + P[1:-1] + [add(P[-1], mul(u1, -1))], THR[2], op="cut", bend=48)
    p.cs("w", ID); p.cs("a", Frame(P[0], mul(u0, -1), (1, 0, 0))); p.cs("b", Frame(P[-1], mul(u1, -1), (1, 0, 0))); return p
