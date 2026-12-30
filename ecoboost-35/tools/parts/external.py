"""Front-end drive, starter, mounts, air inlets, vent hoses, wastegate actuators (EB35-9xxx, 76xx). Engine axes unless said."""
from interfaces import *
from fast import *
from chain import Path
from parts import turbo as T, exhaust as X, intake as I
from parts.front import ribs
from parts.topend import PCV, BREATHER, CV_TOP
SX = {"R": 1, "L": -1}; N = {"R": 1, "L": 2}
ALT = (195.0, -5.0); TPL = (-104.0, 96.0); R_ALT, R_TPL, R_WP = 30.0, 32.0, 55.0
BELT = [(0.0, 0.0, PUL[0]), (*ALT, R_ALT), (*WP, R_WP), (*TPL, R_TPL)]
def belt():
    p = Part("belt-6pk", "EB35-9101", "Accessory belt, 6-rib", "EPDM / aramid", "moulded, ground", "buy"); P = Path([(y, z, r, 1) for y, z, r in BELT], 1.0); w = 26.0; pit = 3.56; a = (w - 6*pit)/2
    prof = [(.04, a)]
    for i in range(6): prof += [(-2.4, a + pit*(i + .38)), (-2.4, a + pit*(i + .62)), (.04, a + pit*(i + 1))]
    prof += [(3.0, a + 6*pit), (3.0, a)]                                  # (outward, along x from the grooves' front edge)
    V = lambda u, v: (PUL[1], u, v); segs = []; first = None
    for g in P.segs:
        if g[0] == "L":
            u = (g[5], g[6]); a0, b0 = (g[3], g[4]), (g[3] + g[2]*u[0], g[4] + g[2]*u[1])
            if first is None: m = ((a0[0] + b0[0])/2, (a0[1] + b0[1])/2); first = (m, a0); segs.append(("L", (V(*m), V(*b0)))); st = (m, u)
            else: segs.append(("L", (V(*a0), V(*b0))))
        else:
            ang = g[2]*g[7]; ac = (g[3] + g[5]*math.cos(g[6]), g[4] + g[5]*math.sin(g[6])); segs.append(("A", {"c": V(g[3], g[4]), "z": (1, 0, 0), "a": V(*ac), "r": g[5], "t": ang}))
    m, a0 = first; k = next(i for i, sg in enumerate(segs) if sg[0] == "L" and sg[1][0] == V(*m)); segs = segs[k:] + segs[:k]; u = st[1]
    segs.append(("L", (V(*a0), V(m[0] - .05*u[0], m[1] - .05*u[1]))))
    # section frame: z along the belt, x = outward (right of travel for a counterclockwise loop), y = z cross x = -X or +X
    out = (0, u[1], -u[0]); f = Frame(V(*m), (0, *u), out); sy = 1 if f.y[0] > 0 else -1; sec = [(q, sy*h) for q, h in prof]; p.tube("b", [V(*m), V(m[0] + u[0], m[1] + u[1])], 1, segs=segs, section=[sec if sy > 0 else sec[::-1]], x=out); p.cs("w", ID); return p
def alt_bracket():
    p = Part("alternator-bracket", "EB35-9111", "Alternator bracket", "AL-380", "die cast"); y0 = SKIRT_Y + 10; ay, az = ALT
    p.ext("pad", [hull([(x, z, 12) for x, z in ALT_B])], 10, Frame((0, y0 + 10, 0), (0, -1, 0), (1, 0, 0))); E = alt_ears()
    p.ext("arm", [hull([(y0 + 6, -44, 6), (E[0][0], E[0][1], 12), (E[1][0], E[1][1], 12), (E[2][0], E[2][1], 12), (y0 + 6, 30, 6)])], 12, AX((5, 0, 0)), op="join"); p.box("web", (54, 16, 8), (14, y0 + 2, -42), op="join")
    p.cyl("rb", 42, 14, (4, ay, az), (1, 0, 0), op="cut"); fa = Frame((0, y0 + 10, 0), (0, 1, 0), (1, 0, 0)); p.hole("b", [(x, fa.inv((0, 0, z))[1]) for x, z in ALT_B], fa, diameter="9 mm", depth="through_all")
    for i, (x, z) in enumerate(ALT_B): p.cyl(f"sf{i}", 9.7, 60, (x, y0 + 10, z), (0, 1, 0), op="cut")
    fe = Frame((5, 0, 0), (-1, 0, 0), (0, 1, 0)); p.hole("e", [fe.inv((5, y, z))[:2] for y, z in E], fe, **tap(8, 11.9, 11.9)); p.cs("alt", Frame((5, ay, az), (-1, 0, 0), (0, 1, 0))); p.cs("pad-c", Frame((0, y0, 0), (0, 1, 0), (1, 0, 0))); return p
def alt_ears(): return [(ALT[0] + 74*math.cos(math.radians(a)), ALT[1] + 74*math.sin(math.radians(a))) for a in (-62, 20, 112)]
def alternator():
    """Datum `rear` on the mounting face, x toward the outside of the engine, z forward."""
    p = Part("alternator", "EB35-9112", "Alternator, 220 A", "AL-380 / copper / steel", "bought", "buy"); f = Frame((0, 0, 0), (0, 0, 1), (1, 0, 0)); E = [(y - ALT[0], ALT[1] - z) for y, z in alt_ears()]
    p.revz("body", [(0, -14), (38, -14), (38, 0), (62, 0), (64, 4), (64, 88), (56, 100), (20, 104), (20, 112), (0, 112)])
    for i, (u, v) in enumerate(E): k = math.hypot(u, v); p.ext(f"ear{i}", [slot(u*.75, v*.75, u, v, 11)], 14, op="join")
    p.cyl("bb", 8.51, 140, (0, 0, -10), op="cut"); p.hole("b", E, Frame((0, 0, 14)), diameter="9 mm", depth=16)
    for i in range(12): a = 2*math.pi*i/12; p.box(f"v{i}", (4, 26, 10), op="cut", fr=Frame((48*math.cos(a) + 13*math.sin(a), 48*math.sin(a) - 13*math.cos(a), 93), (0, 0, 1), (math.cos(a), math.sin(a), 0)))
    p.cs("rear", ID); return p
def alt_rotor():
    """Rotor shaft and pulley; datum on the alternator's `rear`."""
    p = Part("alternator-rotor", "EB35-9113", "Alternator rotor and pulley", "Steel / copper", "bought", "buy"); w = PUL[2] - PUL[1]; z0 = 5 - PUL[2]      # pulley rear face along z (forward = -x)
    p.revz("body", [(0, -9), (8.49, -9), (8.49, z0 - 2), (12, z0 - 2)] + [(12, z0)] + [(r, z0 + h) for r, h in ribs(R_ALT, w)] + [(24, z0 + w), (24, z0 + 10), (12, z0 + 10), (12, z0 + 14), (0, z0 + 14)]); p.cs("rear", ID); return p
def tens_base():
    p = Part("belt-tensioner-base", "EB35-9121", "Belt tensioner spring housing", "AL-380 / spring steel", "bought", "buy"); p.revz("body", [(5.5, 0), (24, 0), (26, 2), (26, 17), (5.5, 17)]); p.cs("back", ID); p.cs("fr", Frame((0, 0, 17))); return p
def tens_arm():
    p = Part("belt-tensioner-arm", "EB35-9122", "Belt tensioner arm", "AL-380", "die cast", "buy"); d = (TPL[0] - TENS_B[0], -(TPL[1] - TENS_B[1])); p.ext("body", [slot(0, 0, *d, 13)], 4); p.cyl("bs", 10, 14, (*d, -10), op="join"); p.cyl("b", 5.5, 6, (0, 0, -1), op="cut")
    p.hole("h", [d], Frame((0, 0, 4)), **tap(8, 13, 13.9)); p.cs("back", ID); p.cs("bolt", Frame((0, 0, 4))); p.cs("pul", Frame((*d, 4))); return p
def tens_pulley():
    p = Part("belt-tensioner-pulley", "EB35-9123", "Belt tensioner pulley", "PA66 / bearing steel", "bought", "buy"); w = PUL[2] - PUL[1]; z0 = X_CO - 20 - 17 - 4 - PUL[2]       # rear of the grooves in front of the arm
    p.revz("body", [(4.05, 0), (9, 0), (9, z0 + 6), (R_TPL - 5, z0 + 6), (R_TPL - 5, z0)] + [(r, z0 + h) for r, h in ribs(R_TPL, w)] + [(R_TPL - 5, z0 + w), (R_TPL - 5, z0 + 16), (4.05, z0 + 16)]); p.cs("back", ID); p.cs("fr", Frame((0, 0, z0 + 16))); p.z1 = z0 + 16; return p
# ---- starter
STA = (-155.0, -51.0)                                                      # pinion axis y, z: 163.2 from the crank
def starter():
    p = Part("starter", "EB35-9201", "Starter motor", "Steel / AL-380 / copper", "bought", "buy"); y, z = STA; yp = -SKIRT_Y - 10
    p.cyl("mot", 34, 60, (262, y, z), (1, 0, 0)); p.revz("nose", [(0, 0), (34, 0), (34, 8), (18, 20), (0, 20)], (322, y, z), (1, 0, 0), op="join"); p.cyl("sol", 17, 56, (268, y - 10, z - 46), (1, 0, 0), op="join"); p.box("solw", (50, 22, 24), (270, y - 21, z - 44), op="join")
    p.ext("foot", [hull([(x, -z_, 11) for x, z_ in STM_B])], 10, Frame((0, yp - 10, 0), (0, 1, 0), (1, 0, 0)), op="join"); p.box("fw", (44, 26, 22), (284, yp - 30, -30), op="join"); p.cyl("pb", 7.02, 40, (310, y, z), (1, 0, 0), op="cut")
    fa = Frame((0, yp - 10, 0), (0, -1, 0), (1, 0, 0)); p.hole("b", [(x, fa.inv((0, 0, z_))[1]) for x, z_ in STM_B], fa, diameter="11 mm", depth="through_all")
    for i, (x, z_) in enumerate(STM_B): p.cyl(f"sf{i}", 11.5, 60, (x, yp - 10, z_), (0, -1, 0), op="cut")
    p.cs("foot-c", Frame((0, yp, 0), (0, -1, 0), (1, 0, 0))); p.cs("ax", AX((0, y, z))); return p
def pinion():
    """Drive pinion, drawn retracted: 10 teeth, module 2.4."""
    p = Part("starter-pinion", "EB35-9202", "Starter pinion", "Steel, hardened", "hobbed", "buy"); y, z = 0, 0; rp, ra, rd = 12.0, 14.2, 9.4; L = []
    tw = lambda r: math.pi*rp/10/2 - (r - rp)*.36
    p.cyl("sh", 7, 32, (311, 0, 0), (1, 0, 0)); p.cyl("body", rd, 12, (343, 0, 0), (1, 0, 0), op="join"); t = [(rd - 2, -tw(rd)), (ra, -tw(ra)), (ra, tw(ra)), (rd - 2, tw(rd))]
    for i in range(10): a = 2*math.pi*i/10; f = lambda u, v: (u*math.cos(a) - v*math.sin(a), u*math.sin(a) + v*math.cos(a)); p.ext(f"t{i}", [xform(t, f)], 12, AX((343, 0, 0)), op="join")
    p.cs("ax", AX((0, 0, 0))); return p
# ---- mounts
def mount_bracket(b):
    p = Part(f"engine-mount-bracket-{b.lower()}", f"EB35-922{N[b]}", f"Engine mount bracket, {b}H", "Ductile iron", "sand cast"); s = SX[b]; y0 = SKIRT_Y + 10; Y = lambda a, w: min(s*a, s*(a + w))
    p.box("pl", (78, 12, 58), (120, Y(y0, 12), -41)); p.box("arm", (56, 66, 12), (131, Y(y0 + 2, 66), -64), op="join")
    for i, x in enumerate((131, 179)): p.ext(f"rib{i}", [[(s*(y0 + 8), -54), (s*(y0 + 60), -54), (s*(y0 + 8), 6)][::s]], 8, AX((x, 0, 0)), op="join")
    fr = Frame((0, s*(y0 + 12), 0), (0, s, 0), (1, 0, 0)); g = lambda x, z: (x, fr.inv((0, 0, z))[1]); p.hole("b", [g(130, -30), g(188, -30), g(188, 6), g(130, 6)], fr, diameter="11 mm", depth=13)
    for i, (x, z) in enumerate(((130, -30), (188, -30), (188, 6), (130, 6))): p.cyl(f"sf{i}", 11.2, 50, (x, s*(y0 + 12), z), (0, s, 0), op="cut")
    p.hole("iso", [(159, s*(y0 + 48))], Frame((0, 0, -52)), diameter="13 mm", depth=14); p.cs("block", Frame((0, s*y0, 0), (0, s, 0), (1, 0, 0))); p.cs("under", Frame((159, s*(y0 + 48), -64), (0, 0, -1), (1, 0, 0))); p.cs("top", Frame((159, s*(y0 + 48), -52))); return p
def isolator():
    p = Part("engine-mount-isolator", "EB35-9223", "Engine mount isolator", "Natural rubber / steel", "bonded", "buy"); p.revz("body", [(0, -28), (6, -28), (6, 0), (28, 0), (28, 4), (24, 8), (24, 32), (28, 36), (28, 40), (0, 40)]); p.cyl("st", 6, 26, (0, 0, 40), op="join"); p.cs("top", ID); return p
# ---- air inlets and vents
def inlet_elbow(b):
    """Clean air elbow on the compressor; its open end is the circuit's inlet. A side nipple takes the breather (right bank)."""
    p = Part(f"air-inlet-elbow-{b.lower()}", f"EB35-733{N[b]}", f"Air inlet elbow, {b}H", "PA66-GF30", "blow moulded"); P = inlet_pts(b); s = SX[b]; r = T_IN_R; p.tube("t", P, r + 2.5, bend=30)
    if b == "R": e = P[-1]; p.cyl("nip", 7, 24, (e[0], e[1] - 24, e[2] + r), (0, 0, 1), op="join"); p.torus("nb", 7, .8, (e[0], e[1] - 24, e[2] + r + 20), op="join")
    p.tube("ti", [add(P[0], (1, 0, 0)), P[1], add(P[2], (0, s, 0))], r, op="cut", bend=30)
    if b == "R": p.cyl("nh", 4.5, 34, (e[0], e[1] - 24, e[2] + r - 8), (0, 0, 1), op="cut"); p.cs("nip-c", Frame((e[0], e[1] - 24, e[2] + r + 24)))
    p.cs("a", Frame(P[0], (1, 0, 0), (0, 0, 1))); p.cs("w", ID); return p
T_IN_R = 21.0                                                              # bore; outside 23.5, as the compressor's inlet
def inlet_pts(b): s = SX[b]; x = X.XT[b] - 88 - 4; return [(x, s*X.YT, X.ZT), (x - 56, s*X.YT, X.ZT), (x - 56, s*(X.YT + 96), X.ZT)]
def cover_pt(b, x, q, dz): return head_frame(b).pt((x, SGN[b]*q, CV_TOP + dz))
def vent_pts(which):
    """Hose centrelines, ending where the nipples end; each hose is pushed 18 mm over them."""
    if which == "pcv": n0 = head_frame("L").z; a = cover_pt("L", PCV[0], PCV[1], 6 + 30); b = (*I.NIP, I.PZ[1] + 18); u = (0, 0, 1); m = [add(a, mul(n0, 26)), add(b, mul(u, 24))]
    else: n0 = head_frame("R").z; a = cover_pt("R", BREATHER[0], BREATHER[1], 28); e = inlet_pts("R")[-1]; b = (e[0], e[1] - 24, e[2] + T_IN_R + 24); u = (0, 0, 1); k = add(a, mul(n0, 26)); m = [k, (k[0], 296, k[2] - 40), (e[0], 296, 170), (e[0], b[1], 130)]
    return [add(a, mul(n0, -18)), *m, add(b, mul(u, -18))], n0, u
def vent_hose(which):
    p = Part(f"vent-hose-{which}", f"EB35-334{1 if which == 'pcv' else 2}", "PCV hose, left cover to plenum" if which == "pcv" else "Breather hose, right cover to air inlet", "NBR / PVC", "extruded, formed", "buy"); P, n0, u = vent_pts(which); bd = [16]*(len(P) - 2)
    p.tube("t", P, 10, bend=bd); p.tube("ti", [add(P[0], mul(n0, -1))] + P[1:-1] + [add(P[-1], mul(u, -1))], 7.02, op="cut", bend=bd)
    for i, (c, d) in enumerate(((P[0], n0), (P[-1], u))): p.cyl(f"g{i}", 7.9, 2, add(c, mul(d, 13)), d, op="cut")
    p.cs("w", ID); p.cs("c0", Frame(add(P[0], mul(n0, 6)), n0)); p.cs("c1", Frame(add(P[-1], mul(u, 6)), u)); return p
# ---- wastegate actuator: turbo axes, mirrored in y on the left
AY, AZ, AX0 = 80.0, T.WS[1] + T.WL, -36.0
def act_bracket(b):
    p = Part(f"wastegate-bracket-{b.lower()}", f"EB35-717{N[b]+5}", f"Wastegate actuator bracket, {b}H", "Steel, zinc plated", "laser cut, bent"); s = SX[b]; Y = lambda a, w: min(s*a, s*(a + w)); xm = (T.CX0 + T.CX1)/2
    p.box("base", (xm + 13 - (xm - 13) + 6, 26, 3), (xm - 13, Y(18, 26), 64)); x1 = xm + 13 + 6
    p.ext("tab", [[(s*18, 64), (s*44, 64), (s*AY, AZ - 22), (s*(AY + 16), AZ - 16), (s*(AY + 16), AZ + 20), (s*(AY - 12), AZ + 20), (s*(AY - 20), AZ - 4), (s*18, 76)][::s]], 3, AX((x1 - 3, 0, 0)), op="join"); p.cyl("n", 8, 6, (x1 - 4, s*AY, AZ), (1, 0, 0), op="cut")
    f = Frame((x1, 0, 0), (1, 0, 0), (0, 1, 0)); p.hole("c", [(s*AY, AZ + d) for d in (-13, 11)], f, diameter="5.5 mm", depth=4) ; p.hole("b", [(xm + d, s*30) for d in (-7, 7)], Frame((0, 0, 67)), diameter="5.5 mm", depth=4)
    p.cs("pad", Frame((xm, s*30, 64), (0, 0, 1), (1, 0, 0))); p.cs("can", Frame((x1 - 3, s*AY, AZ), (-1, 0, 0), (0, 0, 1))); p.cs("tabf", Frame((x1, s*AY, AZ - 13), (1, 0, 0), (0, 1, 0))); p.x1 = x1; return p
def act_can():
    """Vacuum canister: datum on its front face, z back along the engine's -x."""
    p = Part("wastegate-actuator", "EB35-7178", "Wastegate actuator canister", "Steel, crimped", "bought", "buy"); p.revz("body", [(7.8, -2.9), (7.8, 0), (19, 0), (20, 1), (20, 30), (18, 32), (0, 32), (0, 30), (18, 30), (18, 5), (6.5, 5), (6.5, -2.9)]); p.cyl("vac", 3, 14, (0, 0, 31), op="join")
    p.hole("t", [(13*1, 0), (-11, 0)], Frame((0, 0, 0), (0, 0, -1), (-1, 0, 0)), **tap(5, 6, 6.1)); 
    p.cs("f", ID); return p
def act_rod():
    """Rod and diaphragm plate; datum `pin` at the lever pin, x along the rod toward the canister."""
    p = Part("wastegate-rod", "EB35-7179", "Wastegate actuator rod", "Steel", "bought", "buy"); L = T.WS[2] - AX0_ + 14; p.cyl("eye", 6, 4, (0, 0, 0)); p.cyl("rod", 2.5, L - 4, (4, 0, 3), (1, 0, 0), op="join"); p.cyl("pl", 15, 1.5, (L - 1, 0, 3), (1, 0, 0), op="join"); p.cyl("h", 3.1, 8, (0, 0, -2), op="cut"); p.cs("pin", ID); return p
AX0_ = -29.0
