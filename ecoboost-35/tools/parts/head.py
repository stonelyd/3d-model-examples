"""Heads, their cores, seats, guides, cam caps, towers, gaskets, tubes, covers (EB35-3xxx).
A head part's own frame is the bank frame raised to the head face."""
from interfaces import *
from fast import *
from lobe import outline
N = {"R": 1, "L": 2}
def side(b, x0): return Frame((x0, 0, 0), (1, 0, 0), (0, SGN[b], 0) if b == "L" else (0, 1, 0))
def prof(b, pts): return [(SGN[b]*q, h) for q, h in pts]            # (q, h) outline to (y, z)

# Cores run 3 mm past the face they open through: a core that ended flush left half of its opening covered.
def core_port(b, k):
    """The gas passages of one side of a head, seat to manifold face."""
    p = Part(f"core-port-{k}-{b.lower()}", f"EB35-T3{N[b]}{1 if k == 'i' else 2}", f"{'Intake' if k == 'i' else 'Exhaust'} port core, {b}H", "Air" if k == "i" else "Exhaust gas", "sand core / fluid volume")
    P = HP(b); q1, h1 = PORT_EXIT[k]; c = vt(k, 24.0); s0 = vt(k, S_THROAT)
    out = 1 if k == "i" else -1
    for c_, i, x in valves(b, k):
        e = (q1 + 3*out, h1); t = 1 + (3.0 if k == "i" else 0)/abs(e[0] - c[0]); e = (c[0] + t*(e[0] - c[0]), c[1] + t*(e[1] - c[1]))        # the intake port leaves at 15 deg: 3 mm more on the same line, or its square end leaves a wedge in the opening
        p.tube(f"p{c_}{i}", [P(x, *s0), P(x, *c), P(x, *e)], PORT_R[k], op="new", bend=21 if k == "i" else 20)
    return p
def core_water(b):
    p = Part(f"core-water-{b.lower()}", f"EB35-T3{N[b]}3", f"Coolant core, {b}H head", "Coolant", "sand core / fluid volume"); P = HP(b); rows = bolt_rows(b)
    for i, x in enumerate(rows):
        x0, x1 = max(x - 14, XF + 4), min(x + 14, XR - 4); p.box(f"b{i}", (x1 - x0, 72, 37), (x0, -36, 18), op="new")
    xa, xb = rows[0] + 2, rows[3] - 2
    for q, nm in ((14.5, "gi"), (-19.5, "ge")): p.cyl(nm, 5, xb - xa, P(xa, q, 49.5), (1, 0, 0), op="new")
    p.boolean("one", "unite", ["b1", "b2", "b3", "gi", "ge"], "b0")
    for i, x in enumerate(rows[1:3]):
        for s in (1, -1): p.cyl(f"t{i}{s > 0:d}", 4.5, 23, (x, 21*s, -3), op="join")
    for i, x in enumerate((bx(b)[0] - 54.6, bx(b)[2] + 54.6)): p.cyl(f"e{i}", 3, 23, (x, 0, -3), op="join")
    q, h, r = WOUT; x0 = rows[3]; p.cyl("out", r, XH - x0 + 3, P(x0, q, h), (1, 0, 0), op="join"); return p
def core_oil(b):
    p = Part(f"core-oil-{b.lower()}", f"EB35-T3{N[b]}4", f"Oil gallery volume, {b}H head", "Engine oil", "drilled passages / fluid volume"); P = HP(b)
    xr = XR - 12; xs = J_X(b); x0 = -21
    p.cyl("gi", 3.5, xr - x0, P(x0, OILG_I, OILG_H), (1, 0, 0)); p.cyl("rise", 2.5, OILG_H + 3, P(hf_x(b), HF_Q, -3), (0, 0, 1), op="join")
    p.cyl("cross", 3, OILG_I - OILG_E, P(cross_x(b), OILG_E, OILG_H), (0, SGN[b], 0), op="join"); xe = min(cross_x(b), J_X(b)[1]) - 5; p.cyl("ge", 2.5, xr - xe, P(xe, OILG_E, OILG_H), (1, 0, 0), op="join")
    for i, x in enumerate(xs[1:]):
        for k, q in (("i", OILG_I), ("e", OILG_E)):
            c = VALVE[k]["cam"]; a, e = P(x, q, OILG_H), P(x, c[0], c[1]); u = unit(sub(e, a)); L = norm(sub(e, a)) - cam_j_r + .8
            p.cyl(f"j{k}{i}", 1.5, L, a, u, op="join")
    return p

def head(b):
    p = Part(f"head-{b.lower()}", f"EB35-300{N[b]}", f"Cylinder head, {b}H", "AL-319-T7", "gravity cast, sand cored, line bored"); P = HP(b); s = SGN[b]; rows = bolt_rows(b); L = XH - XF
    F = lambda x0: AX((x0, 0, 0))
    out = [(-64, 0), (70, 0), (70, 64), (RAIL_I[1], 100), (RAIL_I[1], H_RAIL), (-RAIL_E[1], H_RAIL), (-RAIL_E[1], 86), (-64, 56)]
    p.ext("body", [prof(b, out) if s > 0 else prof(b, out)[::-1]], L, F(XF))
    p.try_(p.fillet, "cr", 4, lambda e: e.t == "line" and abs(abs(e.dir[0]) - 1) < 1e-6 and 50 < e.v[0][2] < 95)
    gal = [(-RAIL_E[0], H_FLOOR), (RAIL_I[0], H_FLOOR), (RAIL_I[0], H_RAIL + 1), (-RAIL_E[0], H_RAIL + 1)]
    p.ext("gal", [prof(b, gal) if s > 0 else prof(b, gal)[::-1]], L - 11, F(XF - 1), op="cut")
    # cam saddles on every cylinder centre
    for i, x in enumerate(bx(b)):
        for k in "ie":
            c = VALVE[k]["cam"]; p.box(f"sd{k}{i}", (16, 58, c[1] - H_FLOOR + 1), (x - 8, s*c[0] - 29, H_FLOOR - 1), op="join")
    for k in "ie":
        c = VALVE[k]["cam"]; p.cyl(f"line{k}", cam_j_r + .02, L - 12, P(XF - 1, *c), (1, 0, 0), op="cut")
    # wells between the cylinders for the head bolts
    for i, x in enumerate(rows):
        if b == "R" and i == 0:
            for q in (HB_Q, -HB_Q): p.box(f"wf{q > 0:d}", (26, 22, 50), (-29, s*q - 11, H_BOLT), op="cut")
        else: p.box(f"wl{i}", (26, 116.5, 50), (x - 13, s*-1.0 - 58.25, H_BOLT), op="cut")
    # pent roof chambers
    for i, x in enumerate(bx(b)):
        p.cyl(f"ch{i}", bore/2 - .25, HR + 3, (x, 0, -1), op="new")
        roof = [(-50, -2), (50, -2), (50, HR - 50*TA), (0, HR), (-50, HR - 50*TA)]
        p.ext(f"rf{i}", [roof], 100, F(x - 50), op="intersect", target=f"ch{i}")
    p.boolean("chambers", "subtract", [f"ch{i}" for i in range(3)])
    for nm in (f"core-port-i-{b.lower()}", f"core-port-e-{b.lower()}", f"core-water-{b.lower()}", f"core-oil-{b.lower()}"): p.insert("n" + nm[4:], nm)
    v = [f"n-port-{k}-{b}/p{c}{i}" for k in "ie" for c, i, x in valves(b, k)]
    p.boolean("cores", "subtract", v + [f"n-water-{b}/b0", f"n-oil-{b}/gi"])
    # valve machining, square to each stem
    for k in "ie":
        v = VALVE[k]
        for c, i, x in valves(b, k):
            f = vframe(b, k, x); t = f"{k}{c}{i}"; C = lambda n_, r, a, z: p.cyl(n_ + t, r, z - a, f.pt((0, 0, a)), f.z, op="cut")
            C("st", v["d"]/2 + .78, -3, S_SEAT); C("gd", 5.48, 10, S_SPRING + 2); C("bs", 14.2, S_SPRING, S_SPRING + 5); C("bk", bucket_d/2 + .02, S_SPRING + 4, v["L"] + bucket_t + lash + base_r + 8)      # stepped: the full bore would break into the port roof; open to above the cam axis, so the bucket goes in from the top past the saddle
            p.cyl("lr" + t, 28, 12, P(x - 6, *v["cam"]), (1, 0, 0), op="cut")            # the lobe swings into the floor
            p.cs(f"v{t}", f); p.cs(f"sp{t}", Frame(f.pt((0, 0, S_SPRING)), f.z, f.x))
    # plug wells, injector bores
    for i, x in enumerate(bx(b)):
        c = (1 if b == "R" else 4) + i
        p.cyl(f"pw{i}", 10, 80, P(x, PLUG_Q, PLUG_H), op="cut"); p.cyl(f"pt{i}", 12, 20, P(x, PLUG_Q, 88), op="cut")
        a, e = P(x, *INJ[0]), P(x, *INJ[1]); u = unit(sub(e, a)); p.cyl(f"in{i}", 4, 40, add(a, mul(u, -4)), u, op="cut"); p.cyl(f"ib{i}", 8, 30, add(a, mul(u, 21)), u, op="cut")
        p.cs(f"inj{c}", Frame(add(a, mul(u, 21)), u, (s, 0, 0))); p.cs(f"tube{c}", Frame(P(x, PLUG_Q, 88)))
    U = Frame((0, 0, 0))
    for i, x in enumerate(bx(b)): p.cs(f"plug{(1 if b == "R" else 4) + i}", Frame(P(x, PLUG_Q, PLUG_H)))
    p.hole("plug", [(x, s*PLUG_Q) for x in bx(b)], Frame((0, 0, PLUG_H)), spec="M12x1.75-6H THRU")
    # head bolts, dowels
    p.hole("hb", HB[b], Frame((0, 0, H_BOLT)), diameter="13 mm", depth="through_all")
    D = Frame((0, 0, 0), (0, 0, -1), (1, 0, 0)); dw = [HB[b][1], HB[b][7]]
    p.hole("dw", [(x, -y) for x, y in dw], D, diameter="15.96 mm", depth="7 mm")
    # cam cap bolts: into the saddles, and through the front towers into the floor
    for k in "ie":
        c = VALVE[k]["cam"]
        p.hole(f"cap{k}", [(x, s*(c[0] + d*CAP_B)) for x in bx(b) for d in (1, -1)], Frame((0, 0, c[1])), **tap(6, 18, 21))
        p.hole(f"tow{k}", [(FRONT_J, s*(c[0] + d*CAP_B)) for d in (1, -1)], Frame((0, 0, H_FLOOR)), **tap(6, 18, 21))
        for i, x in enumerate(bx(b)): p.cs(f"cap{k}{i+1}", Frame(P(x, *c)))
        p.cs(f"foot{k}", Frame(P(FRONT_J, c[0], H_FLOOR))); p.cs(f"cam{k}", Frame(P(0, *c), (1, 0, 0), (0, 0, 1)))
    p.hole("cov", [(x, s*q) for x, q in COVER_BOLTS[b]], Frame((0, 0, H_RAIL)), **tap(6, 14, 17))
    for k, f0 in (("e", PORT_EXIT["e"][0]),):
        z = (0, s*(1 if k == "i" else -1), 0); fr = Frame((0, s*f0, 0), z, (1, 0, 0)); d = 8
        p.hole(f"man{k}", [(x + e*STUD_X[k], fr.inv((0, 0, STUD_H))[1]) for x in bx(b) for e in (-1, 1)], fr, **tap(d, 12, 14)); p.cs(f"face{k}", fr)
    p.cs("facei", Frame((0, s*QV, 0), (0, s, 0), (1, 0, 0))); up = head_frame(b).ivec((0, 0, 1))      # engine vertical in head axes
    for nm, xs, h_, t in (("mani", man_x(b), MAN_H, tap(8, 23, 26)), ("rp", rail_x(b), RAIL_H, tap(6, 19, 21))):
        fv = Frame(add((0, s*QV, h_), mul(up, 8)), up, (1, 0, 0)); p.hole(nm, [(x, 0) for x in xs], fv, **t)      # drilled from 8 mm up, so the sloped face is cut clear all round
    q, h, r = WOUT; fr = Frame((XH, 0, 0), (1, 0, 0), (0, 1, 0)); p.hole("wo", [(s*q, h + d) for d in (-22, 22)], fr, **tap(6, 9, 10.5)); p.cs("wout", Frame(P(XH, q, h), (1, 0, 0), (0, 1, 0)))
    hf = head_frame(b); pb = [hf.inv((XF, *q)) for q in PLATE_BOLTS[:6][0 if b == "R" else 3:][:3]]; ff = Frame((XF, 0, 0), (-1, 0, 0), (0, 1, 0))
    p.hole("tpl", [ff.inv(q)[:2] for q in pb], ff, **tap(6, 11, 13))
    if b == "R": pv = hf.inv((XF, *shoe_pt(ARM["pr"], ARM["piv"]))); p.hole("piv", [ff.inv(pv)[:2]], ff, **tap(8, 13, 16))
    if b == "R": p.cs("fp", Frame(P(FP_X, *VALVE["i"]["cam"])))
    p.cs("deck", D); p.cs("deckup", ID); p.cs("rail", Frame((0, 0, H_RAIL))); p.cs("front", Frame((XF, 0, 0), (-1, 0, 0), (0, 0, 1))); return p

def seat(k):
    v = VALVE[k]; d = v["d"]; ro = d/2 + .8; ri = SEAT_ID[k]; m = d/2 + 1.2       # seat cone r + s = m
    p = Part(f"valve-seat-{k}", f"EB35-303{1 if k == 'i' else 2}", f"Valve seat insert, {'intake' if k == 'i' else 'exhaust'}", "Sintered steel", "pressed in, cut 45 deg", "buy")
    p.revz("body", [(ro, m - ro), (ro, S_SEAT), (ri, S_SEAT), (ri, m - ri)]); p.cs("face", ID); return p
def guide():
    p = Part("valve-guide", "EB35-3033", "Valve guide", "Sintered steel", "pressed in, reamed", "buy")
    p.revz("body", [(stem_d/2 + .02, 36), (4.6, 36), (5.5, 38), (5.5, 61), (5, 62), (stem_d/2 + .02, 62)]); p.cs("face", ID); return p
def stem_seal():
    p = Part("stem-seal", "EB35-3034", "Valve stem seal", "FKM / steel", "moulded", "buy")
    p.revz("body", [(5.5, 53), (7, 53), (7, 64), (4, 66), (stem_d/2 + .005, 66), (stem_d/2 + .005, 64.5), (4, 62.05), (5.5, 62.05)]); p.cs("face", ID); return p
def cam_cap():
    """Datum `seat` on the split plane at the cam axis; x along the cam."""
    p = Part("cam-cap", "EB35-3041", "Cam bearing cap", "AL-319-T7", "die cast, line bored with the head")
    yy = math.sqrt(15.4**2 - 81)
    p.ext("body", [[(-29, 0), (29, 0), (29, 9), (yy, 9), ("A", 0, 0, -yy, 9, 1), (-29, 9)]], 16, AX((-8, 0, 0)))
    p.cyl("bore", cam_j_r + .02, 18, (-9, 0, 0), (1, 0, 0), op="cut")
    p.hole("b", [(0, CAP_B), (0, -CAP_B)], Frame((0, 0, 9)), diameter="6.6 mm", depth="through_all"); p.cs("seat", ID); return p
def cam_tower(k):
    hh = VALVE[k]["cam"][1] - H_FLOOR; p = Part(f"cam-tower-{k}", f"EB35-304{2 if k == 'i' else 3}", f"Front cam bearing tower, {'intake' if k == 'i' else 'exhaust'}", "AL-319-T7", "die cast, bored with its cap")
    p.box("body", (16, 58, hh), (-8, -29, 0)); p.cyl("bore", cam_j_r + .02, 18, (-9, 0, hh), (1, 0, 0), op="cut")
    p.hole("b", [(0, CAP_B), (0, -CAP_B)], Frame((0, 0, hh)), diameter="6.6 mm", depth="through_all"); p.cs("foot", ID); p.cs("top", Frame((0, 0, hh))); return p
def plug_tube():
    p = Part("plug-tube", "EB35-3051", "Spark plug tube", "Steel", "drawn, pressed in", "buy"); p.revz("body", [(10.5, 0), (12.02, 0), (12.02, 67), (10.5, 67)]); p.cs("bot", ID); return p
def head_gasket(b):
    p = Part(f"head-gasket-{b.lower()}", f"EB35-306{N[b]}", f"Head gasket, {b}H", "Stainless, MLS", "stamped, embossed", "buy"); s = SGN[b]; q0, q1 = sorted((s*-64, s*70))
    C = [("C", x, 0, 47.0) for x in bx(b)] + [("C", x, y, 6.6) for i, (x, y) in enumerate(HB[b]) if i not in (1, 7)] + [("C", *HB[b][i], 8.1) for i in (1, 7)] + [("C", hf_x(b), s*HF_Q, 2.5)]
    C += [("C", x, 21*e, 4.5) for x in bolt_rows(b)[1:3] for e in (1, -1)] + [("C", x, 0, 3.0) for x in (bx(b)[0] - 54.6, bx(b)[2] + 54.6)]
    p.ext("body", [rect(XF, q0, XR, q1)] + C, gasket_t); p.cs("bot", ID); p.cs("top", Frame((0, 0, gasket_t))); return p
