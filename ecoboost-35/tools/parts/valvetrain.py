"""Valves, springs, retainers, keepers, buckets, camshafts (EB35-31xx, 32xx). Valve parts share the valve frame: z up the stem from the face."""
from interfaces import *
from fast import *
from lobe import outline
NM = {"i": "intake", "e": "exhaust"}
def valve(k):
    v = VALVE[k]; r = v["d"]/2; L = v["L"]; m = r + 1.19; rs = stem_d/2          # seat cone r + s = m, 7 um clear of the insert
    p = Part(f"valve-{k}", f"EB35-310{1 if k == 'i' else 2}", f"Valve, {NM[k]}", "Steel X45CrSi9-3" if k == "i" else "Steel X50CrMnNiNbN21-9", "forged, friction welded, ground", "buy")
    rt = SEAT_ID[k] - .3
    p.rev("body", [[(0, 0), (r, 0), (r, 1.19), (rt, m - rt), (7.5, m - rt + 3.2), (4.0, m - rt + 7.5), (rs, m - rt + 13), (rs, L - 8.5), (rs - .5, L - 8.5), (rs - .5, L - 7.3), (rs, L - 7.3), (rs, L - .4), (rs - .4, L), (0, L)]], Frame((0, 0, 0), (0, -1, 0), (1, 0, 0)))
    p.cs("face", ID); return p
def keeper(k):
    L = VALVE[k]["L"]; p = Part(f"valve-keeper-{k}", f"EB35-311{1 if k == 'i' else 2}", f"Valve keeper half, {NM[k]}", "Steel, case hardened", "cold formed", "buy"); rs = stem_d/2
    p.rev("body", [[(rs + .02, L - 11), (3.9, L - 11), (4.9, L - 3.5), (rs + .02, L - 3.5), (rs + .02, L - 7.35), (rs - .45, L - 7.35), (rs - .45, L - 8.45), (rs + .02, L - 8.45)]], Frame((0, 0, 0), (0, -1, 0), (1, 0, 0)), angle=176)
    p.cs("face", ID); p.cs("face2", Frame((0, 0, 0), (0, 0, 1), (-1, 0, 0))); return p
def retainer(k):
    L = VALVE[k]["L"]; p = Part(f"spring-retainer-{k}", f"EB35-312{1 if k == 'i' else 2}", f"Spring retainer, {NM[k]}", "Steel, hardened", "cold formed", "buy")
    p.rev("body", [[(3.9, L - 11), (9.7, L - 11), (9.7, L - 6), (14.2, L - 6), (14.2, L - 3.5), (4.9, L - 3.5)]], Frame((0, 0, 0), (0, -1, 0), (1, 0, 0))); p.cs("face", ID); return p
SPRING_L = VALVE["e"]["L"] - 6 - S_SPRING - 1.5
def spring_seat(k):
    t = VALVE[k]["L"] - 6 - S_SPRING - SPRING_L; p = Part(f"spring-seat-{k}", f"EB35-313{1 if k == 'i' else 2}", f"Spring seat, {NM[k]}, {t:.2f} mm", "Steel, hardened", "stamped", "buy")
    p.revz("body", [(7.2, 0), (14, 0), (14, t), (7.2, t)], (0, 0, S_SPRING)); p.cs("face", ID); p.cs("top", Frame((0, 0, S_SPRING + t))); return p
def spring(tag="0", lift=0.0):
    """One spring at its length for a given valve lift: ryucad has no part that deforms with an assembly."""
    H = SPRING_L - lift; p = Part(f"valve-spring-{tag}", "EB35-3141" + ("" if tag == "0" else "-" + tag.upper()), "Valve spring" + ("" if tag == "0" else f", drawn at {lift:.2f} mm lift"), "Spring steel, CrSi", "wound, ends ground, shot peened", "buy")
    w, n_ = 1.6, 6.5; pit = (H + .4)/n_
    p._add("hx", "helix", axis="z", radius="12 mm", pitch=mm(pit), turns=n(n_))
    p.sketch("prof", [("C", 12, 0, w)], Frame((0, 0, 0), (0, -1, 0), (1, 0, 0))); p._add("w", "sweep", "new", sketch="prof", path=p.id + "/hx")
    p.box("lo", (40, 40, 5), (-20, -20, -4.8), op="cut", target="w"); p.box("hi", (40, 40, 5), (-20, -20, H + .2), op="cut", target="w"); p.cs("bot", Frame((0, 0, .2))); return p
def bucket(k):
    L = VALVE[k]["L"]; r = bucket_d/2; p = Part(f"bucket-{k}", f"EB35-315{1 if k == 'i' else 2}", f"Tappet bucket, {NM[k]}", "Steel, carburised, DLC", "cold extruded, ground", "buy")
    p.rev("body", [[(0, L), (13.8, L), (14.6, L - .8), (14.6, L - 23), (r, L - 23), (r, L + bucket_t - .5), (r - .5, L + bucket_t), (0, L + bucket_t)]], Frame((0, 0, 0), (0, -1, 0), (1, 0, 0))); p.cs("face", ID); p.cs("crown", Frame((0, 0, L + bucket_t))); return p

# ---- camshafts in head coordinates about their own axis (x along the engine)
NOSE_X = -62.0
def lobe_angle(b, k, cyl):
    """Angle about +X from +z of a lobe's peak at crank 0. The peak points down the valve at FIRE + centreline."""
    s = SGN[b]; t = VALVE[k]["t"]; down = math.degrees(math.atan2(s*t[0], -t[1]))       # rotx takes +z to (y,z)=(-sin a, cos a)
    return (down - (FIRE[cyl] + VALVE[k]["cl"])/2) % 360
def camshaft(b, k):
    v = VALVE[k]; p = Part(f"camshaft-{k}-{b.lower()}", f"EB35-32{'RL'.index(b)+1}{1 if k == 'i' else 2}", f"Camshaft, {NM[k]}, {b}H", "Chilled iron", "cast, ground"); xe = FP_X + 8 if (b, k) == ("R", "i") else bx(b)[2] + 34
    cyl = lambda i, x0, x1, r, op="join": p.cyl(i, r, x1 - x0, (x0, 0, 0), (1, 0, 0), op=op)
    cyl("shaft", -27, xe, 11, "new")
    for i, x in enumerate(J_X(b)): cyl(f"j{i}", x - 8.6 if i else -27, x + 8.6 if i else FRONT_J + 8.6, cam_j_r)
    cyl("th0", -27.4, FRONT_J - 8.15, 17); cyl("th1", FRONT_J + 8.15, FRONT_J + 11, 17); cyl("nose", NOSE_X, -27.4, 12)
    lp, err = outline(base_r, lambda a: lift_cam(k, 2*a), dur/4)
    for c, i, x in valves(b, k):
        a = math.radians(lobe_angle(b, k, c)); f = lambda u, w: (u*math.cos(a) - w*math.sin(a), u*math.sin(a) + w*math.cos(a))
        p.ext(f"l{c}{i}", [xform(lp, f)], 10, AX((x - 5, 0, 0)), op="join")
    if b == "R" and k == "i":                                   # three-lobe drive for the fuel pump
        fp = [(14.5*math.cos(t), 14.5*math.sin(t), 4.5) for t in (0, 2*math.pi/3, 4*math.pi/3)]; p.ext("pump", [hull(fp)], 12, AX((FP_X - 6, 0, 0)), op="join")
    p.cyl("gun", 5, xe - 30, (30, 0, 0), (1, 0, 0), op="cut")
    p.hole("bolt", [(0, 0)], Frame((NOSE_X, 0, 0), (-1, 0, 0), (0, 0, 1)), **tap(12, 32, 38))
    p.cs("axis", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("nosef", Frame((-27.4, 0, 0), (-1, 0, 0), (0, 0, 1))); return p
