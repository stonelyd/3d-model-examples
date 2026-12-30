"""Oil system (EB35-6xxx): gerotor pump on the crank nose, relief valve, pickup, filter."""
from interfaces import *
from fast import *
from lobe import biarc
G_P, G_E, G_A, G_N = 42.0, 3.5, 9.0, 7          # lobe centre radius, eccentricity, lobe radius, inner lobes
G_GAP, G_OD = 0.07, 47.0                        # tip clearance, outer rotor radius
XB0, XB1, XC = XF, -42.0, -46.0                 # pump body back, body front, cover front
X_R0 = -32.0                                    # rotor cavity floor
O2 = (0.0, G_E)                                 # outer rotor centre (y, z)
PB = PUMP_B                                     # bolts through cover and body into the block
def _pt(t, a):
    c = lambda k, r: (r*math.cos(k*t), r*math.sin(k*t)); u, v = c(1, G_P), c(G_N + 1, G_E); C = (u[0]+v[0], u[1]+v[1])
    d = (-u[1] - (G_N+1)*v[1], u[0] + (G_N+1)*v[0]); L = math.hypot(*d); d = (d[0]/L, d[1]/L); return (C[0] - d[1]*a, C[1] + d[0]*a), d
def inner_loop(per=14):
    k = per*G_N; P = [_pt(2*math.pi*i/k, G_A + G_GAP) for i in range(k)]; out = [P[0][0]]
    for i in range(k):
        (p0, t0), (p1, t1) = P[i], P[(i+1) % k]; q0 = p0
        for c, e in biarc(p0, t0, p1, t1):
            ccw = (q0[0]-c[0])*(e[1]-c[1]) - (q0[1]-c[1])*(e[0]-c[0]) > 0; out.append(("A", *c, *e, int(ccw))); q0 = e
    return out
def outer_loop():
    """Hollow of the outer rotor: N+1 lobes of radius G_A on G_P, joined by the root circle."""
    ro = G_P + 2*G_E - G_A + .08; m = G_N + 1; out = []       # root radius
    ca = (G_P**2 + ro**2 - G_A**2)/(2*G_P*ro); h = math.acos(ca)     # half angle where lobe and root meet
    for i in range(m):
        a = 2*math.pi*i/m; p = lambda b: (ro*math.cos(b), ro*math.sin(b))
        if i == 0: out.append(p(a - h))
        out.append(("A", G_P*math.cos(a), G_P*math.sin(a), *p(a + h), 0)); out.append(("A", 0, 0, *p(a + 2*math.pi/m - h), 1))
    return out
def inner_rotor():
    p = Part("oil-pump-inner", "EB35-6111", "Oil pump inner rotor, 7 lobes", "Sintered steel", "sintered, ground"); p.ext("body", [inner_loop()], 9.96, AX((X_R0 - 9.98, 0, 0)))
    f = FLATS_ + .05; r = 22.03; y = math.sqrt(r*r - f*f/4)
    p.ext("bore", [[(-y, -f/2), (y, -f/2), ("A", 0, 0, y, f/2, 1), (-y, f/2), ("A", 0, 0, -y, -f/2, 1)]], 14, AX((X_R0 - 12, 0, 0)), op="cut"); p.cs("ax", AX((0, 0, 0))); return p
FLATS_ = 40.0
def outer_rotor():
    p = Part("oil-pump-outer", "EB35-6112", "Oil pump outer rotor, 8 lobes", "Sintered steel", "sintered, ground"); p.ext("body", [("C", 0, 0, G_OD), outer_loop()], 9.96, AX((X_R0 - 9.98, 0, 0))); p.cs("ax", AX((0, 0, 0))); return p
def kidney(r0, r1, a0, a1):
    P = lambda r, a: (r*math.cos(math.radians(a)), r*math.sin(math.radians(a))); return [P(r0, a0), P(r1, a0), ("A", 0, 0, *P(r1, a1), 1), P(r0, a1), ("A", 0, 0, *P(r0, a0), 0)]
def kid(p, fid, a0, a1, x0, x1, g=0.0, **kw): p.ext(fid, [kidney(29.5 - g, 39 + g, a0 - 1.5*g, a1 + 1.5*g)], x1 - x0 + 2*g, AX((x0 - g, 0, 0)), **kw)
def ways(p, g=0.0, cut=False):
    """Suction and delivery ways as solids `suc` and `dlv`, or cut into the founder. g grows every wall. The rotor side opens at X_R0."""
    J = lambda t: dict(op="cut") if cut else dict(op="join", target=t); N = dict(op="cut") if cut else dict(op="new"); e = 1.0 if cut else 0.0
    B = lambda i, x0, x1, y0, y1, z0, z1, kw: p.box(i, (x1 - x0 + 2*g, y1 - y0 + 2*g, z1 - z0 + 2*g), (x0 - g, y0 - g, z0 - g), **kw)
    kid(p, "suc", -72, -6, X_R0 - e, -24, g, **N); kid(p, "suc1", -8, 66, X_R0 - e, -29.5, g, **J("suc"))
    y, z, r = SUC; p.cyl("suc2", r + g, -16 - z + e + 2*g, (XS, y, z - e - g), (0, 0, 1), **J("suc"))
    kid(p, "dlv", 114, 192, X_R0 - e, -29.5, g, **N); kid(p, "dlv1", 190, 252, X_R0 - e, -24, g, **J("dlv")); yb, zb = PUMP_OUT
    B("dlv2", -30.5, -22, -62, -34, -14.9, -5.1, J("dlv")); B("dlv3", -40, -22, -62, -51, -14.9, -5.1, J("dlv"))
    p.cyl("dlv4", 5 + g, -56 - yb + g, (XM, yb, zb), (0, 1, 0), **J("dlv")); p.cyl("dlv5", 5 + g, XB0 - XM + e + g, (XM, yb, zb), (1, 0, 0), **J("dlv"))
    p.cyl("dlv6", 3.5 + g, 8 + g, (XM, REL[0], REL[2] - g), (0, 0, 1), **J("dlv"))
SUC = (30.0, -58.0, 7.0)                        # suction flange face: y, z, passage r
XS, XM = -24.5, -35.0                           # suction bore and delivery bore planes
REL = (-76.0, 5.0, -18.0)                       # relief bore y, r, plunger seat z
def pump_body():
    p = Part("oil-pump-body", "EB35-6101", "Oil pump body", "ADC12", "die cast, rotor bore and faces machined"); D = XB0 - XB1; y, z, r = SUC
    p.ext("disc", [("C", 0, 3, 55)], D, AX((XB1, 0, 0)))
    for i, (u, w) in enumerate(PB): p.ext(f"ear{i}", [slot(*unit2(u, w, 40), u, w, 8.5)], D, AX((XB1, 0, 0)), op="join")
    p.ext("arm", [rect(-104, -22, -40, 2)], D, AX((XB1, 0, 0)), op="join"); p.ext("relb", [rect(REL[0] - 9, -56, REL[0] + 9, -10)], D, AX((XB1, 0, 0)), op="join")
    p.ext("sucb", [rect(y - 22, z, y + 22, z + 30)], D, AX((XB1, 0, 0)), op="join")
    p.ext("bs", [rect(y - 22, z, y + 22, -1.5)], 14, AX((XB0 - 1, 0, 0)), op="join"); p.ext("bd", [rect(-66, -44, -6, -1.5)], 10, AX((XB0 - 1, 0, 0)), op="join")
    p.cyl("snout", 24, 40, (XB1 - 1, 0, 0), (1, 0, 0), op="cut"); p.cyl("cav", G_OD + .06, X_R0 - XB1 + 1, (XB1 - 1, *O2), (1, 0, 0), op="cut")
    ways(p, cut=True); u, r, zs = REL
    p.cyl("relief", r + .01, 40, (XM, u, zs - 40), (0, 0, 1), op="cut"); p.cyl("dump", 3, 10, (XM, u, -28), (1, 0, 0), op="cut"); p.hole("relp", [(XM, -u)], Frame((0, 0, -56), (0, 0, -1), (1, 0, 0)), **tap(12, 9, 10))
    p.hole("b", [(u, -w) for u, w in PB], FY(XB1), diameter="6.6 mm", depth="through_all")
    p.hole("sf", [(XS, -(y + s*15.6)) for s in (1, -1)], Frame((0, 0, z), (0, 0, -1), (1, 0, 0)), **tap(6, 11, 13))
    p.cs("back", FY(XB0)); p.cs("front", FY(XB1)); p.cs("o2", AX((0, *O2))); p.cs("ax", AX((0, 0, 0))); p.cs("suction", Frame((XS, y, z), (0, 0, -1), (1, 0, 0))); p.cs("rel", Frame((XM, u, zs), (0, 0, 1), (1, 0, 0))); return p
def unit2(y, z, r): k = math.hypot(y, z); return y*r/k, z*r/k
def pump_cover():
    p = Part("oil-pump-cover", "EB35-6102", "Oil pump cover", "ADC12", "die cast, ground face"); D = XB1 - XC
    p.ext("disc", [("C", 0, 3, 55)], D, AX((XC, 0, 0)))
    for i, (y, z) in enumerate(PB): p.ext(f"ear{i}", [slot(*unit2(y, z, 40), y, z, 8.5)], D, AX((XC, 0, 0)), op="join")
    p.cyl("snout", 22.4, D + 2, (XC - 1, 0, 0), (1, 0, 0), op="cut"); p.hole("b", [(y, -z) for y, z in PB], FY(XC), diameter="6.6 mm", depth="through_all"); p.cs("back", FY(XB1)); return p
def relief_plunger():
    p = Part("relief-plunger", "EB35-6121", "Oil pressure relief plunger", "Steel, hardened", "ground", "buy"); p.revz("body", [(0, 0), (4, 0), (4.98, -1), (4.98, -16), (3.4, -16), (3.4, -4), (0, -4)]); p.cs("top", ID); p.cs("sp", Frame((0, 0, -4))); return p
def relief_spring():
    p = Part("relief-spring", "EB35-6122", "Relief valve spring", "Spring steel", "wound, ends ground", "buy"); H = 25.8; k = 9
    p._add("hx", "helix", axis="z", radius="2.6 mm", pitch=mm((H + .4)/k), turns=n(k)); p.sketch("prof", [("C", 2.6, 0, .5)], Frame((0, 0, 0), (0, -1, 0), (1, 0, 0))); p._add("w", "sweep", "new", sketch="prof", path=p.id + "/hx")
    p.box("lo", (12, 12, 3), (-6, -6, -2.8), op="cut", target="w"); p.box("hi", (12, 12, 3), (-6, -6, H + .2), op="cut", target="w"); p.cs("top", Frame((0, 0, H + .2))); return p
def relief_plug():
    p = Part("plug-relief-m12", "EB35-6123", "Relief valve plug, M12", "Steel", "bought", "buy"); p.revz("body", [(0, 0), (9, 0), (9, 2), (0, 2)]); p.cyl("th", 6, 8, (0, 0, -8), op="join"); p.ext("hex", [[(8*math.cos(math.pi*k/3), 8*math.sin(math.pi*k/3)) for k in range(6)]], 6, op="join"); p.cs("seat", ID); return p
# ---- pickup: flange on the pump, tube down and back, bell over the sump floor
PKX, PKZ = 106.0, -150.0
def pickup():
    p = Part("oil-pickup", "EB35-6131", "Oil pickup tube and strainer", "Steel", "bent tube, brazed flange, bracket and screen"); y, z, r = SUC; pts = [(XS, y, -112), (PKX, y, -112), (PKX, y, PKZ + 14)]
    p.tube("tube", [(XS, y, z), *pts], r + 1.5, bend=20); p.ext("fl", [slot(0, -15.6, 0, 15.6, 7.5)], 5, Frame((XS, y, z), (0, 0, -1), (1, 0, 0)), op="join")
    p.revz("bell", [(0, PKZ), (32, PKZ), (32, PKZ + 5), (r + 1.5, PKZ + 22), (0, PKZ + 22)], (PKX, y, 0), op="join")
    p.revz("bellin", [(0, PKZ - 1), (30.5, PKZ - 1), (30.5, PKZ + 4.2), (r, PKZ + 20.5), (0, PKZ + 20.5)], (PKX, y, 0), op="cut")
    p.tube("bore", [(XS, y, z + 1), *pts], r, op="cut", bend=20)
    for k in range(-2, 3): p.box(f"scx{k+2}", (2 * math.sqrt(31**2 - (10*k)**2), 1.2, 1.2), (PKX - math.sqrt(31**2 - (10*k)**2), y + 10*k - .6, PKZ + .5), op="join")
    for k in range(-2, 3): p.box(f"scy{k+2}", (1.2, 2 * math.sqrt(31**2 - (10*k)**2), 1.2), (PKX + 10*k - .6, y - math.sqrt(31**2 - (10*k)**2), PKZ + .5), op="join")
    p.box("br", (12, y + 9.5, 3), (PKX - 6, -8, -61.0), op="join"); p.box("br2", (12, 3, 46), (PKX - 6, y - 1.5, -104.5), op="join"); p.cyl("bh", 3.3, 10, (PKX, 0, -65), op="cut")
    p.hole("b", [(XS, -(y + s*15.6)) for s in (1, -1)], Frame((0, 0, z - 5), (0, 0, -1), (1, 0, 0)), diameter="6.6 mm", depth="through_all")
    p.cs("f", Frame((XS, y, z), (0, 0, -1), (1, 0, 0))); p.cs("stay", Frame((PKX, 0, -61), (0, 0, -1), (1, 0, 0))); return p
# ---- spin-on filter on the block pad: the annulus is the dirty side, the threaded nipple the clean side
FH = 90.0
def nipple():
    p = Part("stud-filter-nipple-m20", "EB35-6142", "Oil filter nipple, M20x1.5", "Steel", "turned", "buy"); p.revz("body", [(6, -14), (9.4, -14), (10, -13.4), (10, 17.4), (9.4, 18), (6, 18)]); p.cs("f", ID); return p
def filter_can():
    """Datum `f` on the pad, z away from the block."""
    p = Part("oil-filter-can", "EB35-6143", "Oil filter can and base", "Steel", "deep drawn, rolled seam", "buy"); H = FH
    p.revz("can", [(9.2, 4), (37, 4), (38, 5), (38, H - 8), (30, H), (0, H), (0, H - 1.2), (29.5, H - 1.2), (36.8, H - 8.5), (36.8, 8), (12, 8), (12, 17), (9.2, 17)]); p.cyl("h", 3, 6, (22, 0, 3), op="cut"); p.circ("hp", ["h"], 8); p.cs("f", ID); return p
def filter_gasket():
    p = Part("oil-filter-gasket", "EB35-6144", "Oil filter gasket", "NBR", "moulded", "buy"); p.revz("body", [(31, 0), (36, 0), (36, 4), (31, 4)]); p.cs("f", ID); return p
def filter_element():
    p = Part("oil-filter-element", "EB35-6145", "Oil filter element with end caps", "Cellulose / steel", "pleated, bonded", "buy"); H = FH
    p.revz("body", [(12.05, 8), (14, 8), (14, 10.5), (31, 10.5), (31, H - 12.5), (0, H - 12.5), (0, H - 14), (17, H - 14), (17, 12), (12.05, 12)]); p.cs("f", ID); return p
