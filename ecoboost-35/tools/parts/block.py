"""Block, casting cores, liners, main caps, dowels, plugs, rear seal carrier, pan and gasket (EB35-1xxx)."""
from interfaces import *
from fast import *
AL, FE = "AL-319-T6", "Cast iron"

def core_jacket(b):
    p = Part(f"core-jacket-{b.lower()}", f"EB35-T11{'RL'.index(b)+1}", f"Coolant core, block, {b}H bank", "Coolant", "sand core / fluid volume")
    f = bank_frame(b); xs = bx(b); s = SGN[b]; H = deck - J_BOT + 3                 # cores run 3 mm past the faces they open through
    for i, x in enumerate(xs): p.cyl(f"o{i}", JR_OUT, H, f.pt((x, 0, J_BOT)), f.z, op="new" if i == 0 else "join")
    p.founder = "o0"
    for i, x in enumerate(xs): p.cyl(f"i{i}", JR_IN, H + 2, f.pt((x, 0, J_BOT - 1)), f.z, op="cut")
    for i in (0, 1): p.box(f"w{i}", (106, 52, H + 2), op="cut", fr=Frame(f.pt((xs[i], -26, J_BOT - 1)), f.z, f.x))
    o, h, r = CP; xr = xs[0] - math.sqrt(54.6**2 - o*o)
    p.cyl("port", r, xr - XF + 3, f.pt((XF - 3, -s*o, h)), (1, 0, 0), op="join")
    return p

def core_oil():
    """Main gallery, main drops, filter passages, head and turbo feeds: drilled oilways of the block."""
    p = Part("core-oil-block", "EB35-T120", "Oil gallery volume, block", "Engine oil", "drilled passages / fluid volume")
    y, z, r = GAL
    p.cyl("gal", r, XR - 12 - (XF + 12), (XF + 12, y, z), (1, 0, 0))
    for i, x in enumerate(MAINS): p.cyl(f"drop{i}", 3, z - R_MB + 1.0, (x, 0, R_MB - 1.0), (0, 0, 1), op="join")
    for b in "RL":
        f = bank_frame(b); s = SGN[b]
        p.cyl(f"head{b}", 2.5, deck - 101, f.pt((hf_x(b), s*HF_Q, 104)), f.z, op="join")
        X, Y, Z = TURBO_FEED[b]; a = (X, 0, z); e = (X, -s*Y, Z)
        p.cyl(f"turbo{b}", 2.5, norm(sub(e, a)), a, unit(sub(e, a)), op="join")
        # the port in the side face is a counterbore square to the skirt
        p.cyl(f"tport{b}", 5, 11, (X, -s*(Y - 8), Z), (0, -s, 0), op="join")
    fx, fy, fz = FILT; py, pz = PUMP_OUT
    fr, fi = -2.0, 2.0; a = (fr, -97.0, fz); e = (fr, y, z)
    p.cyl("fret", 6, norm(sub(e, a)), a, unit(sub(e, a)), op="join")
    p.cyl("fcen", 6, 24, (fx, fy, fz), (0, 1, 0), op="join"); p.cyl("fx", 5, fx - fr, (fr, -98.5, fz), (1, 0, 0), op="join")
    # delivery from the pump: a separate volume, upstream of the filter
    p.cyl("feed", 5, fi - XF + 7.5, (XF - 3, py, pz), (1, 0, 0), op="new"); q0, q1 = (fi, py, pz), (fx - 6, fy, fz - 24); u = unit(sub(q0, q1)); p.cyl("fin", 5, norm(sub(q0, q1)) + 2, sub(q1, mul(u, 2)), u, op="join", target="feed")
    return p

def block():
    p = Part("block", "EB35-1001", "Cylinder block", AL, "die cast aluminium, line bored, decks and rails milled")
    L = XR - XF
    p.ext("case", [[(-SKIRT_Y, RAIL_Z+2), (SKIRT_Y, RAIL_Z+2), (SKIRT_Y, 46), (20, 137), (-20, 137), (-SKIRT_Y, 46)]], L, AX((XF, 0, 0)))
    for b in "RL":
        s = SGN[b]; o, v = sorted((-s*QO, s*QV))
        p.ext(f"bank{b}", [rect(o, 62, v, deck)], L, BX(b, XF), op="join")
    p.box("rail", (L, 2*RAIL_Y, 14), (XF, -RAIL_Y, RAIL_Z), op="join")
    # casting radii on the outside, before anything cuts into them
    lng = lambda e: e.t == "line" and abs(abs(e.dir[0]) - 1) < 1e-6 and len(e.v) == 2 and abs(e.v[0][0] - e.v[1][0]) > 300
    hd = lambda e, b: bank_frame(b).inv(e.v[0])[2]
    out = lambda e: lng(e) and e.v[0][2] > RAIL_Z + 5 and max(hd(e, "R"), hd(e, "L")) < deck - 5
    # one long edge at a time: the kernel refuses the set as a whole and keeps most of them alone
    key = lambda e: tuple(round(c) for c in e.v[0][1:]); ks = []
    p.edges(lambda e: out(e) and (ks.append(key(e)) or True))
    for i, k in enumerate(sorted(set(ks))):
        for r in (5, 3):
            if p.try_(p.fillet, f"cr{i}", r, lambda e: out(e) and key(e) == k): break
    # filter pad, mount pads
    fx, fy, fz = FILT
    p.cyl("fpad", 38, 30, (fx, fy, fz), (0, 1, 0), op="join")
    for s in (1, -1): p.box(f"mnt{s}", (80, 14, 60), (119, SKIRT_Y - 4 if s > 0 else -SKIRT_Y - 10, -42), op="join")
    p.ext("altp", [hull([(x, z, 12) for x, z in ALT_B])], 14, Frame((0, SKIRT_Y + 10, 0), (0, -1, 0), (1, 0, 0)), op="join")
    p.ext("stp", [hull([(x, -z, 12) for x, z in STM_B])], 14, Frame((0, -SKIRT_Y - 10, 0), (0, 1, 0), (1, 0, 0)), op="join")
    for b in "RL": p.cyl("tfb" + b, 13, 24, (TURBO_FEED[b][0], -SGN[b]*(SKIRT_Y - 24), TURBO_FEED[b][2]), (0, -SGN[b], 0), op="join")
    # crankcase: three bays, open front and rear ends, cap pockets
    arch = [(-CASE_R, RAIL_Z - 1), (CASE_R, RAIL_Z - 1), (CASE_R, 0), ("A", 0, 0, -CASE_R, 0, 1)]
    for i in range(3):
        p.ext(f"bay{i}", [arch], 84, AX((MAINS[i] + 11, 0, 0)), op="cut")
    p.box("front", (18, 2*CAP_Y, 80), (XF - 1, -CAP_Y, -80), op="cut")
    for i, x in enumerate(MAINS): p.box(f"capp{i}", (22, 2*CAP_Y, 80), (x - 11, -CAP_Y, -80), op="cut")
    p.box("rear", (18, 2*CAP_Y, 80), (329, -CAP_Y, -80), op="cut")
    p.cyl("mainbore", R_MB, L + 2, (XF - 1, 0, 0), (1, 0, 0), op="cut")
    p.cyl("sealrel", 47, 20, (329.5, 0, 0), (1, 0, 0), op="cut")
    for x in (MAINS[1] - 11.5, MAINS[1] + 9.6): p.cyl(f"thr{int(x)}", 48, 1.9, (x, 0, 0), (1, 0, 0), op="cut")
    for b in "RL":
        f = bank_frame(b); s = SGN[b]
        for i, x in enumerate(bx(b)):
            p.cyl(f"lb{b}{i}", bore/2 + liner_t - .02, deck - LINER_BOT + 1, f.pt((x, 0, LINER_BOT)), f.z, op="cut")
            p.cyl(f"rb{b}{i}", bore/2 + .4, 40, f.pt((x, 0, LINER_BOT - 30)), f.z, op="cut")
    for k in ("core-jacket-r", "core-jacket-l", "core-oil-block"): p.insert("i" + k[4:], k)
    p.boolean("cores", "subtract", ["i-jacket-r/o0", "i-jacket-l/o0", "i-oil-block/gal", "i-oil-block/feed"])
    # decks
    for b in "RL":
        f = bank_frame(b); D = Frame(f.pt((0, 0, deck)), f.z, f.x)
        p.hole(f"hb{b}", HB[b], D, **tap(12, 60, 66))
        dw = [HB[b][1], HB[b][7]]
        p.hole(f"dw{b}", dw, D, diameter="15.96 mm", depth="7 mm")
        p.cs(f"deck{b}", D)
    # mains: caps, vertical bolts, side bolts
    F = Frame((0, 0, 0), (0, 0, -1), (1, 0, 0))                     # looking up from below: y -> -y
    for nm, d, Y, dp in (("mbi", 10, MB_IN, 36), ("mbo", 8, MB_OUT, 26)):
        p.hole(nm, [(x, s*Y) for x in MAINS for s in (1, -1)], F, **tap(d, dp))
    for s, nm in ((1, "sbR"), (-1, "sbL")):
        fr = Frame((0, s*SKIRT_Y, 0), (0, s, 0), (1, 0, 0))
        p.hole(nm, [(x, fr.inv((0, 0, SB_Z))[1]) for x in MAINS], fr, diameter="8.4 mm", depth="24 mm")
    p.cyl("sbsf", 9.2, 20, (MAINS[0], -SKIRT_Y, SB_Z), (0, -1, 0), op="cut")            # the filter pad gives way to the first side bolt
    for i, x in enumerate(MAINS):
        p.cs(f"cap{i}", Frame((x, 0, 0), (0, 0, 1), (1, 0, 0))); p.cs(f"shu{i}", AX((x, 0, 0)))
    for i, x in ((0, MAINS[1] - 9.6), (1, MAINS[1] + 9.6)): p.cs(f"thw{i}", Frame((x, 0, 0), (-1 if i == 0 else 1, 0, 0), (0, -1 if i == 0 else 1, 0)))
    p.cs("fface", FY(XF)); p.hole("tpl", [(y, -z) for y, z in PLATE_BOLTS[6:]], FY(XF), **tap(6, 11, 13))
    p.cs("crank", Frame((0, 0, 0), (1, 0, 0), (0, 0, 1))); p.cs("eng", ID)
    for b in "RL":
        f = bank_frame(b)
        for i, x in enumerate(bx(b)):
            c = i + 1 + (3 if b == "L" else 0)
            p.cs(f"cyl{c}", Frame(f.pt((x, 0, 0)), f.z, f.x)); p.cs(f"lin{c}", Frame(f.pt((x, 0, LINER_BOT)), f.z, f.x))
    p.hole("galp", [GAL[:2]], Frame((XR, 0, 0), (1, 0, 0), (0, 1, 0)), diameter="13.96 mm", depth="12 mm")
    # rail, rear, mounts, filter, ports, gallery plugs
    p.hole("pan", [(x, -y) for x, y in PAN_BLOCK], Frame((0, 0, RAIL_Z), (0, 0, -1), (1, 0, 0)), **tap(6, 11, 13)); p.cs("panface", Frame((0, 0, RAIL_Z), (0, 0, -1), (1, 0, 0)))
    p.hole("rsc", [(y, z) for y, z in REAR_BOLTS], Frame((XR, 0, 0), (1, 0, 0), (0, 1, 0)), **tap(6, 14)); p.cs("rearface", Frame((XR, 0, 0), (1, 0, 0), (0, 1, 0)))
    for s in (1, -1):
        fr = Frame((0, s*(SKIRT_Y + 10), 0), (0, s, 0), (1, 0, 0)); g = lambda x, z: (x, fr.inv((0, 0, z))[1])
        p.hole("mount" + "LR"[s > 0], [g(130, -30), g(188, -30), g(188, 6), g(130, 6)], fr, **tap(10, 15, 17))
        TF_ = TURBO_FEED["LR"[s > 0]]; p.cs("tfeed" + "LR"[s > 0], Frame((TF_[0], s*SKIRT_Y, TF_[2]), (0, s, 0), (1, 0, 0)))
        fd = Frame((0, s*SKIRT_Y, 0), (0, s, 0), (1, 0, 0)); h = lambda x, z: (x, fd.inv((0, 0, z))[1]); t = "LR"[s > 0]
        p.cyl("drn" + t, 6, 20, (DRN[0], s*(SKIRT_Y + 1), DRN[1]), (0, -s, 0), op="cut"); p.hole("drb" + t, [h(DRN[0] - 16, DRN[1]), h(DRN[0] + 16, DRN[1])], fd, **tap(6, 8, 9.5)); p.hole("fdb" + t, [h(TF_[0], TF_[2] - 16)], fd, **tap(6, 11, 13))
        p.cs("mnt" + t, Frame((0, s*(SKIRT_Y + 10), 0), (0, s, 0), (1, 0, 0))); p.cs("drain" + t, Frame((DRN[0], s*SKIRT_Y, DRN[1]), (0, s, 0), (1, 0, 0)))
    p.hole("opb", [(y, -z) for y, z in PUMP_B], FY(XF), **tap(6, 11, 13)); p.hole("fnip", [(FILT[0], FILT[2])], Frame((0, FILT[1], 0), (0, -1, 0), (1, 0, 0)), spec="M20x1.5-6H 15 DEEP, DRILL 17 DEEP 118DEG")
    fa = Frame((0, SKIRT_Y + 10, 0), (0, 1, 0), (1, 0, 0)); p.hole("alt", [(x, fa.inv((0, 0, z))[1]) for x, z in ALT_B], fa, **tap(8, 13, 16)); p.cs("altf", fa)
    fa = Frame((0, -SKIRT_Y - 10, 0), (0, -1, 0), (1, 0, 0)); p.hole("stm", [(x, fa.inv((0, 0, z))[1]) for x, z in STM_B], fa, **tap(10, 16, 19)); p.cs("stmf", fa)
    p.cs("world", ID)
    p.cs("filter", Frame(FILT, (0, -1, 0), (1, 0, 0)))
    return p

def liner():
    p = Part("liner", "EB35-1002", "Cylinder liner", FE, "centrifugally cast, cast in, honed"); H = deck - LINER_BOT
    p.revz("body", [(bore/2, 0), (bore/2 + liner_t, 0), (bore/2 + liner_t, H), (bore/2, H)]); p.cs("bot", ID); return p

def main_cap(i):
    """Main cap i (0 front .. 3 rear). Datum `seat` on the joint face at the crank axis, z up."""
    p = Part(f"main-cap-{i+1}", f"EB35-101{i+1}", f"Main bearing cap {i+1}", "Steel 1045", "powder forged, line bored with the block")
    w = 2*CAP_Y + .02; bot = -58.0
    p.ext("body", [[(-w/2, 0), (-w/2, -44), (-w/2 + 14, bot), (w/2 - 14, bot), (w/2, -44), (w/2, 0)]], 22, Frame((-11, 0, 0), (1, 0, 0), (0, 1, 0)))
    p.cyl("bore", R_MB, 24, (-12, 0, 0), (1, 0, 0), op="cut")
    if i == 1:
        for x in (-12, 9.6): p.cyl(f"thr{x > 0}", 48, 2.4, (x, 0, 0), (1, 0, 0), op="cut")
    F = Frame((0, 0, bot), (0, 0, -1), (1, 0, 0))
    p.hole("vin", [(0, MB_IN), (0, -MB_IN)], F, diameter="11 mm", depth="through_all")
    p.box("shl", (24, 24, 16), (-12, CAP_Y - 23, -62), op="cut"); p.box("shr", (24, 24, 16), (-12, -CAP_Y - 1, -62), op="cut")
    p.hole("vout", [(0, MB_OUT), (0, -MB_OUT)], Frame((0, 0, -46), (0, 0, -1), (1, 0, 0)), diameter="9 mm", depth="through_all")
    if i == 1: p.hole("stay", [(0, 0)], F, **tap(6, 10, 12))
    for s, nm in ((1, "sR"), (-1, "sL")):
        fr = Frame((0, s*w/2, 0), (0, s, 0), (1, 0, 0)); p.hole(nm, [(0, fr.inv((0, 0, SB_Z))[1])], fr, **tap(8, 9.5, 10.5))
    p.cs("seat", ID); p.cs("shl0", Frame((0, 0, 0), (1, 0, 0), (0, -1, 0)))
    if i == 1:
        for k, x in ((0, -9.6), (1, 9.6)): p.cs(f"thw{k}", Frame((x, 0, 0), (-1 if k == 0 else 1, 0, 0), (0, 1 if k == 0 else -1, 0)))
    return p

def rear_carrier():
    p = Part("seal-carrier", "EB35-1021", "Rear main seal carrier", "ADC12", "die cast, bored")
    p.ext("body", [[(-RAIL_Y, RAIL_Z), (RAIL_Y, RAIL_Z), (RAIL_Y, -50), (102, 30), (52, 74), (-52, 74), (-102, 30), (-RAIL_Y, -50)], ("C", 0, 0, 55.98)], 12, Frame((0, 0, 0), (1, 0, 0), (0, 1, 0)))
    p.hole("scr", REAR_BOLTS, Frame((12, 0, 0), (1, 0, 0), (0, 1, 0)), diameter="6.6 mm", depth="through_all")
    p.hole("pan", [(x - XR, -y) for x, y in PAN_REAR], Frame((0, 0, RAIL_Z), (0, 0, -1), (1, 0, 0)), **tap(6, 11, 13))
    p.cs("back", Frame((0, 0, 0), (1, 0, 0), (0, 1, 0))); p.cs("seal", Frame((0, 0, 0), (1, 0, 0), (0, 1, 0))); return p

def rear_seal():
    p = Part("rear-seal", "EB35-1022", "Rear main oil seal", "FKM / steel", "moulded", "buy")
    p.revz("body", [(56, 0), (56, 11), (54, 11), (54, 2), (47, 2), (47, 9), (44.01, 8), (44.01, 7), (45.5, 6), (45.5, 0)]); p.cs("seat", ID); return p

def _pan_loops():
    return rrect(PAN_X0, -RAIL_Y, PAN_X1, RAIL_Y, 10), rrect(PAN_X0 + 20, -94, XR, 94, 8)
PAN_ALL = PAN_BLOCK + PAN_COVER + PAN_REAR
DRAIN = (300.0, 0.0)
def pan_gasket():
    p = Part("pan-gasket", "EB35-1031", "Oil pan gasket", "Steel / FKM", "stamped, moulded bead", "buy"); o, i = _pan_loops()
    p.ext("body", [o, i] + [("C", x, y, 3.3) for x, y in PAN_ALL], 1.0, Frame((0, 0, -1.0))); p.cs("top", Frame((0, 0, 0), (0, 0, -1), (1, 0, 0))); p.cs("bot", Frame((0, 0, -1), (0, 0, -1), (1, 0, 0))); return p

def oil_pan():
    """Datum `top` on the rail face; z up."""
    p = Part("oil-pan", "EB35-1030", "Oil pan", "ADC12", "die cast, 2 deg draft, rail milled"); o, i = _pan_loops()
    p.box("sump", (394, 195, 106), (PAN_X0 + 18, -97.5, -106))
    side = p.faces(lambda f: f.t == "plane" and abs(f.z[2]) < .1)
    p.F.append({"id": "drf", "type": "draft", "targets": ["sump"], "neutral": "xy", "angle": "2 deg", "faces": side})
    p.fillet("fv", 12, lambda e: e.t == "line" and len(e.v) == 2 and abs(e.v[0][2] - e.v[1][2]) > 60)
    p.fillet("fb", 6, lambda e: len(e.v) == 2 and e.v[0][2] < -105.9 and e.v[1][2] < -105.9)
    p.ext("rail", [o], 12, Frame((0, 0, -12)), op="join")
    # cavity as a drafted core with its own radii
    p.box("cav", (386, 187, 101.5), (PAN_X0 + 21, -93.5, -101))
    f2 = p.faces(lambda f: f.t == "plane" and abs(f.z[2]) < .1, "cav")
    p.F.append({"id": "drc", "type": "draft", "targets": ["cav"], "neutral": "xy", "angle": "2 deg", "faces": f2})
    p.fillet("fc", 8, lambda e: e.t == "line" and len(e.v) == 2 and abs(e.v[0][2] - e.v[1][2]) > 60, "cav")
    p.boolean("core", "subtract", "cav")
    p.ext("cavr", [i], 9, Frame((0, 0, -8)), op="cut")
    p.hole("scr", [(x, -y) for x, y in PAN_ALL], Frame((0, 0, -12), (0, 0, -1), (1, 0, 0)), diameter="6.6 mm", depth="through_all")
    p.cyl("dboss", 14, 12, (*DRAIN, -106), op="join")
    p.hole("drain", [(DRAIN[0], -DRAIN[1])], Frame((0, 0, -106), (0, 0, -1), (1, 0, 0)), spec="M14x1.5-6H THRU")
    for k, y in enumerate((-60, 60)): p.box(f"baf{k}", (3, 50, 45), (170, y - 25, -103), op="join")
    p.cs("top", Frame((0, 0, 0), (0, 0, -1), (1, 0, 0))); return p

def ring_dowel():
    p = Part("dowel-head", "EB35-1041", "Ring dowel, head to block", "Steel", "turned", "buy")
    p.revz("body", [(6.7, 0), (7.5, 0), (8, .5), (8, 13), (7.5, 13.5), (6.7, 13.5)]); p.cs("mid", Frame((0, 0, 6.8))); return p
def gallery_plug():
    p = Part("plug-gallery", "EB35-1042", "Oil gallery cup plug", "Steel", "stamped", "buy")
    p.revz("body", [(0, 0), (7, 0), (7, 11.9), (5.5, 11.9), (5.5, 1.5), (0, 1.5)]); p.cs("out", Frame((0, 0, 12))); return p
def drain_plug():
    p = Part("plug-drain-m14", "EB35-1043", "Oil drain plug M14", "Steel", "cold headed", "buy")
    p.revz("body", [(0, -10.5), (6.4, -10.5), (7, -9.9), (7, 0), (11, 0), (11, 3), (0, 3)]); p.ext("hex", [[(8.7*math.cos(math.pi*k/3), 8.7*math.sin(math.pi*k/3)) for k in range(6)]], 6, Frame((0, 0, 2.5)), op="join")
    p.cs("seat", ID); return p
