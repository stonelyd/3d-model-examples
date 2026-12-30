"""Timing drive (EB35-4xxx): chains, sprockets, phasers, guides, tensioners, front cover, damper."""
from interfaces import *
from fast import *
CH = {"p": dict(p=p_prim, r=2.5, pin=1.25, ip=(2.3, 3.3), op=(3.4, 4.4), h=3.2, sw=4.2, tip=2.0), "s": dict(p=p_sec, r=1.65, pin=1.0, ip=(1.45, 2.25), op=(2.35, 3.15), h=2.55, sw=2.6, tip=1.6)}
def link(kind, outer):
    c = CH[kind]; P = c["p"]; nm = {"p": "primary", "s": "secondary"}[kind]
    p = Part(f"link-{kind}-{'outer' if outer else 'inner'}", f"EB35-40{1 if kind == 'p' else 2}{1 if outer else 2}", f"Chain link, {nm}, {'outer with pins' if outer else 'inner with bushes'}", "Steel, hardened", "stamped, pressed", "buy")
    a, b = c["op"] if outer else c["ip"]; sl = slot(0, 0, P, 0, c["h"])
    p.ext("pl0", [sl], b - a, Frame((0, 0, a))); p.ext("pl1", [sl], b - a, Frame((0, 0, -b)), op="new")
    if outer:
        for i, x in enumerate((0, P)): p.cyl(f"pin{i}", c["pin"], 2*b + .3, (x, 0, -b - .15), op="new")
        p.boolean("one", "unite", ["pin0", "pin1", "pl1"], "pl0")
    else:
        for i, x in enumerate((0, P)): p.cyl(f"b{i}", c["r"], 2*b - .2, (x, 0, -b + .1), op="new")
        p.boolean("one", "unite", ["b0", "b1", "pl1"], "pl0")
        for i, x in enumerate((0, P)): p.cyl(f"h{i}", c["pin"] + .12, 2*b + 2, (x, 0, -b - 1), op="cut")
    p.cs("a", ID); return p
def teeth(p, fid, kind, z, x, target=None, phase=0.0):
    """Cut z roller seats at plane x round the X axis."""
    c = CH[kind]; R = pitch_r(c["p"], z); rr = c["r"] + .06; be = math.radians(25); t = R + c["tip"] + 1.5
    u = R - rr*math.sin(be); w = rr*math.cos(be); e = w + (t - u)*math.tan(be)
    lp = [(u, w), ("A", R, 0, u, -w, 1), (t, -e), (t, e)]
    p.ext(fid, [lp], c["sw"] + 1, AX((x - c["sw"]/2 - .5, 0, 0)), op="cut", target=target); p.circ(fid + "p", [fid], z, axis="x")
def crank_sprocket():
    p = Part("crank-sprocket", "EB35-4101", "Crank sprocket, 20T", "Sintered steel", "sintered, hardened"); c = CH["p"]
    p.cyl("hub", 22, 14, (-8, 0, 0), (1, 0, 0)); p.cyl("rim", RC + c["tip"], c["sw"], (-c["sw"]/2, 0, 0), (1, 0, 0), op="join")
    teeth_at(p, "t", "p", z_crank, 0, gap_phase(PRIM, (0, 0))); p.cyl("bore", SNOUT_R + .01, 20, (-10, 0, 0), (1, 0, 0), op="cut"); p.box("key", (20, 6.02, 6), (-10, -3.01, SNOUT_R - 3), op="cut")

    p.cs("back", Frame((6, 0, 0), (-1, 0, 0), (0, 0, 1))); p.cs("fr", Frame((-8, 0, 0), (-1, 0, 0), (0, 0, 1))); return p
SNOUT_R = 19.0
def sprocket_angle(b, k, kind):
    """Gap angle (rad about +X from +Y) wanted at crank 0 on a cam sprocket."""
    return gap_phase(PRIM if kind == "p" else SEC[b], cam_yz(b, k))
def vanes(r0, r1, half): 
    out = []
    for i in range(4):
        a = math.pi/2*i; h = math.asin(half/r1)
        out.append((a, h))
    return out
def stator(b, k):
    """Phaser stator with its sprocket rings; local frame on the cam axis, x along the engine, y engine y."""
    p = Part(f"phaser-stator-{k}-{b.lower()}", f"EB35-41{'RL'.index(b)+1}{1 if k == 'i' else 2}", f"VCT phaser stator and sprocket, {'intake' if k == 'i' else 'exhaust'}, {b}H", "Sintered steel", "sintered, machined, hardened", "buy")
    cs_, cp = CH["s"], CH["p"]; X = lambda i, r, x0, x1, op="join": p.cyl(i, r, x1 - x0, (x0, 0, 0), (1, 0, 0), op=op)
    X("body", 36.5, -61, -36, "new"); X("rs", RSEC + cs_["tip"], X_SEC - cs_["sw"]/2, X_SEC + cs_["sw"]/2)
    if k == "i": X("rb", 45.5, -61, -47); X("rp", RCAM + cp["tip"], X_PRI - cp["sw"]/2, X_PRI + cp["sw"]/2)
    f0 = len(p.F); teeth_at(p, "ts", "s", z_sec, X_SEC, sprocket_angle(b, k, "s"))
    if k == "i": teeth_at(p, "tp", "p", z_cam, X_PRI, sprocket_angle(b, k, "p"))
    X("bore", 17.05, -62, -35, "cut")
    # four vane chambers, r 17 to 31, 62 degrees each
    lp = lambda a: [(17*math.cos(a-.54), 17*math.sin(a-.54)), (31*math.cos(a-.54), 31*math.sin(a-.54)), ("A", 0, 0, 31*math.cos(a+.54), 31*math.sin(a+.54), 1), (17*math.cos(a+.54), 17*math.sin(a+.54))]
    for i in range(4): p.ext(f"ch{i}", [lp(math.pi/2*i)], 16.5, AX((-61.5, 0, 0)), op="cut")
    p.hole("cb", [(33.0*math.cos(math.pi/4+math.pi/2*i), 33.0*math.sin(math.pi/4+math.pi/2*i)) for i in range(4)], Frame((-61, 0, 0), (-1, 0, 0), (0, 1, 0)), **tap(5, 10, 12))
    p.cs("ax", Frame((0, 0, 0), (1, 0, 0), bank_frame(b).z)); p.cs("axe", AX((0, 0, 0))); p.cs("fr", Frame((-61, 0, 0), (-1, 0, 0), (0, 1, 0))); return p
def teeth_at(p, fid, kind, z, x, ang):
    c = CH[kind]; R = pitch_r(c["p"], z); rr = c["r"] + .06; be = math.radians(25); t = R + c["tip"] + 1.5
    u = R - rr*math.sin(be); w = rr*math.cos(be); e = w + (t - u)*math.tan(be); f = lambda x_, y_: (x_*math.cos(ang) - y_*math.sin(ang), x_*math.sin(ang) + y_*math.cos(ang))
    p.ext(fid, [xform([(u, w), ("A", R, 0, u, -w, 1), (t, -e), (t, e)], f)], c["sw"] + 1, AX((x - c["sw"]/2 - .5, 0, 0)), op="cut"); p.circ(fid + "p", [fid], z, axis="x")
def rotor():
    p = Part("phaser-rotor", "EB35-4131", "VCT phaser rotor", "Sintered steel", "sintered, ground", "buy"); X = lambda i, r, x0, x1, op="join": p.cyl(i, r, x1 - x0, (x0, 0, 0), (1, 0, 0), op=op)
    X("hub", 17, -65.5, -27.45, "new")
    for i in range(4):
        a = math.pi/2*i; d = (math.cos(a), math.sin(a)); m = (-d[1], d[0]); q = lambda r, w: (r*d[0] + w*m[0], r*d[1] + w*m[1]); h = math.sqrt(30.95**2 - 25)
        p.ext(f"v{i}", [[q(10, -5), q(h, -5), ("A", 0, 0, *q(h, 5), 1), q(10, 5)]], 15.8, AX((-60.9, 0, 0)), op="join")
    X("bore", 12.02, -62.3, -20, "cut"); p.hole("b", [(0, 0)], Frame((-65.5, 0, 0), (-1, 0, 0), (0, 1, 0)), diameter="13 mm", depth="through_all")
    p.cs("back", Frame((-27.45, 0, 0), (-1, 0, 0), (0, 0, 1))); p.cs("ax", AX((0, 0, 0))); return p
def phaser_cover():
    p = Part("phaser-cover", "EB35-4132", "VCT phaser front cover", "Steel", "fine blanked, ground", "buy"); p.ext("body", [("C", 0, 0, 36.4), ("C", 0, 0, 17.1)], 3)
    p.hole("b", [(33.0*math.cos(math.pi/4+math.pi/2*i), 33.0*math.sin(math.pi/4+math.pi/2*i)) for i in range(4)], Frame((0, 0, 3)), diameter="5.5 mm", depth="through_all"); p.cs("back", ID); return p
