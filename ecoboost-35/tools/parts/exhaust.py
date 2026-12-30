"""Exhaust side (EB35-81xx): header gaskets, tubular headers, turbine inlet gaskets, downpipe stubs, heat shields. Engine axes."""
from interfaces import *
from fast import *
from parts import turbo as T
N = {"R": 1, "L": 2}; SX = {"R": 1, "L": -1}
XT = {b: bx(b)[2] - 48.0 for b in "RL"}; ZT = 58.0                        # turbo centre x and z
def face(b, x, d=0.0):                                                    # point on the exhaust face, d outward
    f = head_frame(b); return f.pt((x, SGN[b]*(PORT_EXIT["e"][0] - d), PORT_EXIT["e"][1]))
def out(b): return unit(sub(face(b, 0, 1), face(b, 0, 0)))
GT, FT = 1.5, 10.0                                                        # gasket, flange
LOG_D = 62.0; RL_, RP, RB = 18.0, 14.5, 11.5                              # log distance from the face; bores of log, primary, branch
YT = abs(add(face("R", 0), mul(out("R"), LOG_D))[1]) - T.TY               # turbo centre |y|: the turbine inlet hangs under the log
def gasket_loops(b):
    s = SGN[b]; L = []
    for i, x in enumerate(bx(b)): L += [("C", x + e*VALVE["e"]["x"], 0, RB + .5) for e in (-1, 1)] + [("C", x + e*STUD_X["e"], STUD_H - PORT_EXIT["e"][1], 4.4) for e in (-1, 1)]
    return L
def _fr(b, d=0.0): return Frame(face(b, 0, d), out(b), (1, 0, 0))         # sketch x = engine x, y = +-h
def _h(b): f = _fr(b); return 1 if dot(f.y, head_frame(b).z) > 0 else -1  # sketch y sign of +h
def outline(b):
    x0, x1 = bx(b)[0] - 54, bx(b)[2] + 54; return rrect(x0, -19, x1, 19, 8)
def header_gasket(b):
    p = Part(f"header-gasket-{b.lower()}", f"EB35-811{N[b]}", f"Exhaust header gasket, {b}H", "Stainless / graphite, MLS", "stamped", "buy"); k = _h(b)
    p.ext("body", [outline(b)] + [(c[0], c[1], k*c[2], c[3]) for c in gasket_loops(b)], GT, _fr(b)); p.cs("in", _fr(b)); p.cs("out", _fr(b, GT)); p.cs("hd", Frame(head_frame(b).pt((0, SGN[b]*PORT_EXIT["e"][0], 0)), out(b), (1, 0, 0))); return p
def paths(b):
    """Centrelines: (name, points, bore, bend) for the branches, primaries and the log."""
    o = out(b); a = GT; P = []; c = bx(b); at = lambda x, d: add(face(b, x), mul(o, d))
    for i, x in enumerate(c):
        for e in (-1, 1): P.append((f"b{i}{e > 0:d}", [at(x + e*VALVE["e"]["x"], a), at(x + e*VALVE["e"]["x"], a + FT + 6), at(x, a + FT + 34)], RB, 14))
    P.append(("p0", [at(c[0], a + FT + 26), at(c[0], LOG_D), at(c[0] + 60, LOG_D)], RP, 20)); P.append(("p1", [at(c[1], a + FT + 26), at(c[1], LOG_D)], RP, 1)); P.append(("p2", [at(c[2], a + FT + 26), at(c[2], LOG_D)], RP, 1))
    e = at(c[2], LOG_D); P.append(("log", [at(c[0] + 50, LOG_D), e], RL_, 1)); P.append(("down", [e, (e[0], e[1], ZT + T.T_IN + GT)], RP, 1)); return P
def tubes(p, b, g=0.0, op="join", ext_=0.0):
    for nm, pts, r, bend in paths(b):
        q = list(pts); 
        if nm[0] == "b": q[0] = add(q[0], mul(out(b), -ext_))
        if nm[0] == "p" and g > 0: q[0] = add(q[0], mul(out(b), -g))
        if nm == "down": q[-1] = add(q[-1], (0, 0, -ext_))
        if len(q) == 2: u = sub(q[1], q[0]); p.cyl(nm + op[0], r + g, norm(u), q[0], unit(u), op=op)
        else: p.tube(nm + op[0], q, r + g, op=op, bend=bend)
def header(b):
    p = Part(f"exhaust-header-{b.lower()}", f"EB35-810{N[b]}", f"Exhaust header, tubular, {b}H", "Stainless 321", "bent tube, TIG welded to machined flanges"); k = _h(b); o = out(b)
    p.ext("fl", [outline(b)], FT, _fr(b, GT)); e = add(face(b, bx(b)[2]), mul(o, LOG_D)); p.sphere("ball", RL_ + 2, e, op="join")
    p.box("tf", (58, 58, 10), (e[0] - 29, e[1] - 29, ZT + T.T_IN + GT), op="join"); tubes(p, b, 2.0, "join"); c0 = add(face(b, bx(b)[0] + 50), mul(o, LOG_D)); p.cyl("cap", RL_ + 2, 3, c0, (-1, 0, 0), op="join")
    tubes(p, b, 0.0, "cut", 1.0); p.sphere("balli", RL_, e, op="cut")
    p.hole("s", [(x + d*STUD_X["e"], k*(STUD_H - PORT_EXIT["e"][1])) for x in bx(b) for d in (-1, 1)], _fr(b, GT + FT), diameter="9 mm", depth=FT + 1)
    zf = ZT + T.T_IN + GT; p.hole("ts", [(e[0] + i*20.5, e[1] + j*20.5) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))], Frame((0, 0, zf + 10)), diameter="9 mm", depth=11)
    p.cs("in", _fr(b, GT)); p.cs("t-top", Frame((e[0], e[1], zf + 10))); p.cs("t-face", Frame((e[0], e[1], zf))); return p
def inlet_gasket():
    p = Part("turbine-inlet-gasket", "EB35-8121", "Turbine inlet gasket", "Stainless, MLS", "stamped", "buy"); p.ext("body", [rrect(-29, -29, 29, 29, 6), ("C", 0, 0, RP + .3)] + [("C", i*20.5, j*20.5, 4.5) for i in (1, -1) for j in (1, -1)], GT); p.cs("bot", ID); p.cs("top", Frame((0, 0, GT))); return p
def stud(d, L, a, num, name):
    """Stud, datum `f` at the joint it screws into: a below, L-a above."""
    p = Part(f"stud-m{d}x{L}", num, name, "Steel A286" if d == 8 else "Steel 10.9", "rolled thread", "buy"); r = d/2; p.revz("body", [(0, -a), (r - .6, -a), (r, -a + .6), (r, L - a - .6), (r - .6, L - a), (0, L - a)]); p.cs("f", ID); return p
def downpipe(b):
    """Turbine outlet to the vehicle exhaust: V-band flange, bend, flange face is the circuit's outlet."""
    p = Part(f"downpipe-{b.lower()}", f"EB35-813{N[b]}", f"Downpipe, {b}H", "Stainless 409", "bent tube, welded V-band flange"); s = SX[b]
    pts = [(0, 0, 0), (55, 0, 0), (95, 0, -75), (95, 0, -150)]; p.tube("t", pts, 26, bend=40); T.revx(p, "vf", [(22, 0), (34.5, 0), (34.5, 2.2), (28, 4.2), (22, 4.2)], op="join"); p.tube("ti", [(-1, 0, 0)] + pts[1:-1] + [(95, 0, -151)], 24, op="cut", bend=40)
    p.cs("in", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("out", Frame((95, 0, -150), (0, 0, -1), (1, 0, 0))); return p
# ---- turbo oil lines
def ports(b): s = SX[b]; F_ = TURBO_FEED[b]; return (F_[0], s*F_[1], F_[2]), (XT[b], s*YT, ZT + 32.0), (XT[b], s*YT, ZT - 32.0), (DRN[0], s*SKIRT_Y, DRN[1])
def feed_pts(b): s = SX[b]; a, c, _, _ = ports(b); return [a, (a[0], s*138, a[2]), (XT[b], s*166, a[2]), (XT[b], s*166, 118), (XT[b], s*YT, 118), c]
def feed_line(b):
    p = Part(f"turbo-oil-feed-{b.lower()}", f"EB35-622{N[b]}", f"Turbo oil feed pipe, {b}H", "Stainless", "bent tube, brazed flanges"); s = SX[b]; P = feed_pts(b)
    p.tube("t", P, 4, bend=10); p.ext("f0", [slot(0, -16, 0, 0, 7)], 5, Frame(P[0], (0, s, 0), (1, 0, 0) if s < 0 else (-1, 0, 0)), op="join"); p.ext("f1", [slot(-11, 0, 11, 0, 6)], 4, Frame(P[-1], (0, 0, 1), (1, 0, 0)), op="join")
    p.tube("ti", [add(P[0], (0, -s, 0))] + P[1:-1] + [add(P[-1], (0, 0, -1))], 2.5, op="cut", bend=10)
    fr = Frame((P[0][0], P[0][1] + s*5, P[0][2]), (0, s, 0), (1, 0, 0)); p.hole("b0", [(0, fr.ivec((0, 0, -16))[1])], fr, diameter="6.6 mm", depth="through_all"); p.hole("b1", [(-11, 0), (11, 0)], Frame(add(P[-1], (0, 0, 4)), (0, 0, 1), (1, 0, 0)), diameter="5.5 mm", depth=6)
    p.cs("block", Frame(P[0], (0, s, 0), (1, 0, 0))); return p
def drain_pts(b): s = SX[b]; _, _, c, d = ports(b); return [c, (c[0], c[1], -8), (d[0], s*160, d[2]), d]
def drain_line(b):
    p = Part(f"turbo-oil-drain-{b.lower()}", f"EB35-623{N[b]}", f"Turbo oil drain pipe, {b}H", "Stainless", "bent tube, brazed flanges"); s = SX[b]; P = drain_pts(b)
    p.tube("t", P, 7.5, bend=16); p.ext("f0", [slot(0, -16, 0, 16, 7)], 5, Frame(P[0], (0, 0, -1), (1, 0, 0)), op="join"); p.ext("f1", [slot(-16, 0, 16, 0, 7)], 5, Frame(P[-1], (0, s, 0), (1, 0, 0)), op="join")
    p.tube("ti", [add(P[0], (0, 0, 1))] + P[1:-1] + [add(P[-1], (0, -s, 0))], 6, op="cut", bend=16)
    p.hole("b0", [(0, -16), (0, 16)], Frame(add(P[0], (0, 0, -5)), (0, 0, -1), (1, 0, 0)), diameter="6.6 mm", depth=7); p.hole("b1", [(-16, 0), (16, 0)], Frame(add(P[-1], (0, 5*s, 0)), (0, s, 0), (1, 0, 0)), diameter="6.6 mm", depth=7)
    p.cs("block", Frame(P[-1], (0, s, 0), (1, 0, 0))); return p
