"""Fluid volumes of the sealed circuits (EB35-T6xx), engine axes, crank 0. Segments of a circuit meet face to face.
Each is what the parts leave open: passage volumes trimmed at the faces they open through, less the parts standing in them."""
from interfaces import *
from fast import *
from parts import coolant as C, oil as O, exhaust as X, intake as I, turbo as T, external as E, front as FR
from assembly.fluids import O_PH
SX = {"R": 1, "L": -1}
_tree = {}
def pose(path):
    """Frame of an instance of the engine at crank 0, from ryucad's own tree."""
    if not _tree:
        def go(ins, pre):
            for i in ins:
                if i.get("copies"): go(i["copies"], pre); continue
                p = i.get("path") or pre + i["id"]; q = i["pose"]; _tree[p] = (i.get("part"), Frame([1000*c for c in q["origin_m"]], q["z"], q["x"]))
                if i.get("instances"): go(i["instances"], p + "/")
        go(connect().call("assembly.tree", part="eb35-0000")["instances"], "")
    return _tree[path.lower()]
class Seg(Part):
    def __init__(s, pid, num, name, medium): super().__init__("fluid-" + pid, "EB35-T" + num, "Fluid volume: " + name, medium, "check volume"); s.k = 0
    def less(s, paths, target=None):
        """Take the parts at these engine paths out of a volume."""
        for p in paths:
            pid, fr = pose(p); s.k += 1; s.insert(f"x{s.k}", pid, fr); b = connect().call("inspect", part=pid)["bodies"][0]; s.boolean(f"xs{s.k}", "subtract", f"x{s.k}/{b.get('solid') or b.get('feature')}", target)
    def core(s, pid, fr, solid, fid="c"): s.insert(fid, pid, fr); return f"{fid}/{solid}"
    def trim(s, fid, fr, target, d=40.0, w=1200.0):
        """Cut away everything on the +z side of a frame's xy plane."""
        s.box(fid, (w, w, d), op="cut", target=target, fr=Frame(fr.pt((-w/2, -w/2, 0)), fr.z, fr.x))
HF = {b: head_frame(b) for b in "RL"}; BF = {b: bank_frame(b) for b in "RL"}
TF = {b: Frame((X.XT[b], SX[b]*X.YT, X.ZT)) for b in "RL"}
def lc(b): return b.lower()
# ---- coolant
def cool_pump():
    p = Seg("coolant-pump", "601", "coolant, pump and front passages", "Coolant"); C.pump_ways(p); X_ = lambda i, r, x0, x1, y, z: p.cyl(i, r, x1 - x0, (x0, y, z), (1, 0, 0), op="join", target="wch")
    X_("g0", C.R_CH, XG_ := C.XG, X_CO, C.YC, C.ZC); X_("tun", TUN[2], XG_, X_PL, TUN[0], TUN[1])
    for b, (y, z) in zip("RL", C.CPS): X_("gp" + b, C.ARMR, XG_, X_CO, y, z); X_("cv" + b, CP[2], X_CO, XF, y, z)
    p.less(["wpump/shaft", "wpump/impeller", "wpump/seal"], "wch"); return p
def cool_block(b):
    p = Seg(f"coolant-block-{lc(b)}", f"60{2 + 'RL'.index(b)}", f"coolant, block jacket {b}H", "Coolant"); t = p.core(f"core-jacket-{lc(b)}", ID, "o0")
    p.trim("td", Frame(BF[b].pt((0, 0, deck)), BF[b].z, (1, 0, 0)), t); p.trim("tf", Frame((XF, 0, 0), (-1, 0, 0), (0, 1, 0)), t); return p
def cool_head(b):
    p = Seg(f"coolant-head-{lc(b)}", f"60{4 + 'RL'.index(b)}", f"coolant, head {b}H and gasket passages", "Coolant"); t = p.core(f"core-water-{lc(b)}", HF[b], "b0")
    p.trim("td", Frame(HF[b].pt((0, 0, -gasket_t)), mul(HF[b].z, -1), (1, 0, 0)), t); p.trim("tr", Frame((XH, 0, 0), (1, 0, 0), (0, 1, 0)), t); return p
def cool_rear():
    p = Seg("coolant-rear", "606", "coolant, crossover, thermostat chamber and return pipe", "Coolant"); C.rear_ways(p); C.pipe_way(p, 0); p.boolean("uw", "unite", "w", "cx")
    p.cyl("bell", 16.52, .5, (XH - 12.5, 0, C.ZW), (1, 0, 0), op="join", target="cx"); p.less(["crossover/tstat"], "cx"); return p
def cool_out():
    p = Seg("coolant-out", "607", "coolant, thermostat outlet elbow", "Coolant"); t = pose("crossover/outlet")[1]; q = Part(p.id, "", "", ""); C.outlet_way(q); p.F = q.F; p.founder = "ow"; _move(p, t); p.less(["crossover/tstat"], "ow"); return p
def _move(p, fr):
    """Carry features drawn in a part's own axes into the engine's."""
    for f in p.F:
        if "placement" in f:
            g = f["placement"]; F0 = Frame([float(c.split()[0]) for c in g["origin"]], g["z"], g["x"]); f["placement"] = (fr * F0).json()
# ---- oil
SHAFT_CUT = lambda p, t: p.cyl("mb" + t.replace("/", "-"), R_MB, 420, (XF - 20, 0, 0), (1, 0, 0), op="cut", target=t)
def oil_suction():
    p = Seg("oil-suction", "611", "oil, strainer to pump rotors", "Engine oil"); O.ways(p); p.F = [f for f in p.F if not f["id"].startswith("dlv")]; y, z, r = O.SUC
    p.tube("pt", [(O.XS, y, z), (O.XS, y, -112), (O.PKX, y, -112), (O.PKX, y, O.PKZ + 14)], r, op="join", target="suc", bend=20)
    p.revz("bell", [(0, O.PKZ), (30.5, O.PKZ), (30.5, O.PKZ + 4.2), (r, O.PKZ + 20.5), (0, O.PKZ + 20.5)], (O.PKX, y, 0), op="join", target="suc"); p.less(["pickup"], "suc"); return p
def oil_chamber():
    p = Seg("oil-chamber", "612", "oil, pockets between the pump rotors", "Engine oil"); a = math.radians(O_PH); y0, z0 = O.O2
    c, s = math.cos(a), math.sin(a); f = lambda u, v: (y0 + u*c - v*s, z0 + u*s + v*c); p.ext("ch", [xform(O.outer_loop(), f)], 10, AX((XB_ := O.XB1, 0, 0)))
    p.ext("ic", [O.inner_loop()], 12, AX((XB_ - 1, 0, 0)), op="cut"); return p
def oil_delivery():
    p = Seg("oil-delivery", "613", "oil, pump to filter element", "Engine oil"); O.ways(p); p.F = [f for f in p.F if not f["id"].startswith("suc")]; p.founder = "dlv"
    t = p.core("core-oil-block", ID, "feed"); p.trim("tf", Frame((XF, 0, 0), (-1, 0, 0), (0, 1, 0)), t); p.boolean("u", "unite", t, "dlv"); p.F.append({"id": "dg", "type": "delete_body", "solids": ["c/gal"]})
    fr = Frame(FILT, (0, -1, 0), (1, 0, 0)); H = O.FH; p.revz("pad", [(10, 0), (31, 0), (31, 4), (10, 4)], fr.o, fr.z, op="join", target="dlv")
    for i in range(8): a = math.pi*i/4; p.cyl(f"fh{i}", 3, 6, fr.pt((22*math.cos(a), 22*math.sin(a), 3)), fr.z, op="join", target="dlv")
    p.revz("can", [(14, 8), (36.8, 8), (36.8, H - 8.5), (29.5, H - 1.2), (0, H - 1.2), (0, H - 12.5), (31, H - 12.5), (31, 10.5), (14, 10.5)], fr.o, fr.z, op="join", target="dlv"); return p
def oil_clean():
    p = Seg("oil-gallery", "614", "oil, filter centre, main gallery, main, head and turbo feeds", "Engine oil"); t = p.core("core-oil-block", ID, "gal"); p.founder = t; p.F.append({"id": "dg", "type": "delete_body", "solids": ["c/feed"]})
    for b in "RL": p.trim("td" + b, Frame(BF[b].pt((0, 0, deck)), BF[b].z, (1, 0, 0)), t); p.trim("ts" + b, Frame((TURBO_FEED[b][0], SX[b]*SKIRT_Y, TURBO_FEED[b][2]), (0, SX[b], 0), (1, 0, 0)), t, w=60, d=10)
    p.F[-1], p.F[-2] = p.F[-1], p.F[-2]; SHAFT_CUT(p, t); fr = Frame(FILT, (0, -1, 0), (1, 0, 0)); H = O.FH
    p.cyl("nb", 5.995, 19, fr.pt((0, 0, -1)), fr.z, op="join", target=t); p.cyl("nh", 9.2, 3, fr.pt((0, 0, -17)), fr.z, op="join", target=t); p.cone("nc", 9.2, .02, 5.5, fr.pt((0, 0, -16.99)), mul(fr.z, -1), op="join", target=t); p.revz("el", [(0, 18), (9.4, 18), (10, 17.4), (10, 17), (12, 17), (12, 12), (17, 12), (17, H - 14), (0, H - 14)], fr.o, fr.z, op="join", target=t); return p
def oil_head(b):
    p = Seg(f"oil-head-{lc(b)}", f"61{5 + 'RL'.index(b)}", f"oil, head {b}H galleries to the cam bearings", "Engine oil"); t = p.core(f"core-oil-{lc(b)}", HF[b], "gi")
    p.trim("td", Frame(HF[b].pt((0, 0, -gasket_t)), mul(HF[b].z, -1), (1, 0, 0)), t)
    for k in "ie": c = VALVE[k]["cam"]; p.cyl("cb" + k, cam_j_r + .02, 420, HF[b].pt((XF - 20, SGN[b]*c[0], c[1])), (1, 0, 0), op="cut", target=t)
    return p
def oil_turbo(b):
    p = Seg(f"oil-turbo-{lc(b)}", f"61{7 + 'RL'.index(b)}", f"oil, turbo feed {b}H", "Engine oil"); T.oil_ways(p); _move(p, TF[b]); P = X.feed_pts(b); p.tube("ti", P, 2.5, op="join", target="of0", bend=10)
    p.cyl("br", T.BR, 60, TF[b].pt((-30, 0, 0)), (1, 0, 0), op="cut", target="of0"); return p
def oil_drain(b):
    p = Seg(f"oil-drain-{lc(b)}", f"62{'RL'.index(b)}", f"oil, turbo drain {b}H", "Engine oil"); T.drain_ways(p); _move(p, TF[b]); p.tube("ti", X.drain_pts(b), 6, op="join", target="dr0", bend=16); s = SX[b]
    p.cyl("dk", 6, SKIRT_Y - CASE_R, (DRN[0], s*SKIRT_Y, DRN[1]), (0, -s, 0), op="join", target="dr0"); p.cyl("br", T.BR, 60, TF[b].pt((-30, 0, 0)), (1, 0, 0), op="cut", target="dr0"); return p
# ---- gas
def ports(p, b, k):
    """Port volumes of one side of a head, less stems, guides and seats; ends in the valve throats."""
    ids = []; s = SGN[b]; q1 = PORT_EXIT[k][0]; t0 = f"p{valves(b, k)[0][0]}1"; p.insert("c", f"core-port-{k}-{lc(b)}", HF[b]); o = 1 if k == "i" else -1
    for c, i, x in valves(b, k):
        t = f"c/p{c}{i}"; ids.append(t); f = HF[b] * vframe(b, k, x); p.trim(f"tf{c}{i}", Frame(HF[b].pt((x, s*q1, 45)), HF[b].vec((0, o*s, 0)), (1, 0, 0)), t, d=20, w=60)
        p.cyl(f"gd{c}{i}", 5.48, 24, f.pt((0, 0, 14)), f.z, op="join", target=t); h = f"head{b}/"
        p.insert(f"v{c}{i}", f"valve-{k}", f); p.boolean(f"vs{c}{i}", "subtract", f"v{c}{i}/body", t); p.insert(f"g{c}{i}", "valve-guide", f); p.boolean(f"gs{c}{i}", "subtract", f"g{c}{i}/body", t)
    return ids
def exh_ports(b):
    p = Seg(f"exhaust-ports-{lc(b)}", f"63{'RL'.index(b)}", f"exhaust ports, {b}H", "Exhaust gas"); ports(p, b, "e"); return p
def exh_header(b):
    p = Seg(f"exhaust-header-{lc(b)}", f"63{2 + 'RL'.index(b)}", f"exhaust header, {b}H", "Exhaust gas"); e = add(X.face(b, bx(b)[2]), mul(X.out(b), X.LOG_D)); p.sphere("balli", X.RL_, e); X.tubes(p, b); o = X.out(b)
    for i, x in enumerate(bx(b)):
        for d in (-1, 1): p.cyl(f"g{i}{d > 0:d}", X.RB + .5, X.GT, X.face(b, x + d*VALVE["e"]["x"]), o, op="join")
    p.cyl("tg", X.RP + .3, X.GT, (e[0], e[1], X.ZT + T.T_IN), op="join"); return p
def exh_turbine(b):
    p = Seg(f"exhaust-turbine-{lc(b)}", f"63{4 + 'RL'.index(b)}", f"turbine scroll and wheel space, {b}H", "Exhaust gas"); T.turbine_ways(p, b); p.F = [f for f in p.F if not f["id"].startswith("tw")]
    p.F = [f if f["id"] != "wg" else {**f, "params": {**f["params"], "height": mm(T.XSEAT - T.TX1 + 4)}} for f in p.F]
    T.revx(p, "tw", [(0, 33), (28.05, 33), (28.05, 42), (22.9, 42), (21.4, 44), (21.4, T.XSEAT), (0, T.XSEAT)], op="join", target="ts"); _move(p, TF[b]); p.less([f"turbo{b}/rotor"], "ts"); return p
def exh_outlet(b):
    p = Seg(f"exhaust-outlet-{lc(b)}", f"63{6 + 'RL'.index(b)}", f"turbine outlet, wastegate cup and downpipe, {b}H", "Exhaust gas"); s = SX[b]; T.outlet_ways(p, b); y, z, x = T.WS
    p.cyl("swc", 9, 24, (x, s*(y - 12), z), (0, s, 0), op="join", target="oc"); p.cyl("sw", 6.02, 2, (x, s*(y + 11), z), (0, s, 0), op="join", target="oc")
    p.tube("dp", [add(q, (T.XOUT, 0, 0)) for q in ((0, 0, 0), (55, 0, 0), (95, 0, -75), (95, 0, -150))], 24, op="join", target="oc", bend=40); _move(p, TF[b])
    p.cyl("film", 10.5, .02, TF[b].pt((T.XSEAT, s*T.WG[0], T.WG[1])), (1, 0, 0), op="cut", target="oc"); p.less([f"turbo{b}/wgvalve"], "oc"); return p
def air_comp(b):
    p = Seg(f"air-compressor-{lc(b)}", f"64{'RL'.index(b)}", f"air inlet elbow and compressor, {b}H", "Air"); s = SX[b]; T.comp_ways(p, b); p.F = [f for f in p.F if not f["id"].startswith(("cw", "cd"))]; xm = (T.CX0 + T.CX1)/2
    T.revx(p, "cw", [(0, -88), (19.35, -88), (19.35, -50), (26, -38.3), (39, -38.3), (39, -34), (0, -34)], op="join", target="cs"); p.cyl("cd", T.CR, -T.C_END, (xm, s*T.CY, 0), (0, 0, -1), op="join", target="cs"); _move(p, TF[b])
    P = E.inlet_pts(b); p.tube("el", P, E.T_IN_R, op="join", target="cs", bend=30); p.cyl("gp", 23.52, 4, P[0], (1, 0, 0), op="join", target="cs"); p.less([f"turbo{b}/{q}" for q in ("cwheel", "cnut", "collar", "rotor")], "cs"); return p
def air_hot(b):
    p = Seg(f"air-hot-{lc(b)}", f"64{2 + 'RL'.index(b)}", f"hot charge pipe, {b}H", "Air"); P = I.hot_pts(b); p.tube("ti", P, I.HOT_R, bend=[45, 40, 40]); q = add(P[0], (0, 0, I.G_)); g = .02
    p.cone("red", 15.5 + g, 22 + g, 4, q, (0, 0, -1), op="join"); e = P[-1]; p.cyl("gp", 22 + g, I.G_, (e[0] - I.G_, e[1], e[2]), (1, 0, 0), op="join"); return p
def air_ic():
    p = Seg("air-intercooler", "644", "intercooler tanks and channels", "Air"); q = Part(p.id, "", "", ""); x, hx = I.IC["x"], I.IC["hx"]; I.ic_ways(q, "hot"); p.F = q.F; p.founder = "tk"
    for f in p.F:
        if f["id"].startswith("nk"): f["params"]["height"] = "58 mm"; f["targets"] = ["tk"]
    q = Part(p.id, "", "", ""); I.ic_ways(q, "cold"); 
    for f in q.F: p.F.append({**f, "id": "c" + f["id"], **({"targets": ["ctk"]} if "targets" in f else {}), **({"params": {**f["params"], "height": "61 mm"}} if f["id"] == "nk" else {})})
    q = Part(p.id, "", "", ""); I.ic_ways(q, "core"); p.F += q.F; p.boolean("u", "unite", [f"ch{i}" for i in range(30)] + ["ctk"], "tk"); return p
def air_cold():
    p = Seg("air-cold", "645", "cold charge pipe and throttle bore", "Air"); P = I.cold_pts(); p.tube("ti", P, 30, bend=48); g = .02; z = I.PZ[1] + 6
    p.cyl("g0", 32 + g, I.G_, (I.THR[0], 0, z + 60), op="join"); p.cyl("g1", 32 + g, I.G_, (I.IC["x"], 0, I.IC["z1"] + 95), op="join"); p.cyl("tb", 30, 60, (I.THR[0], 0, z), op="join"); p.less(["tplate"], "ti"); return p
def air_plenum():
    p = Seg("air-plenum", "646", "plenum, runners and gasket holes", "Air"); I.air_ways(p)
    for b in "RL":
        for c, i, x in valves(b, "i"): p.cyl(f"g{c}{i}", 15, I.GT, valley_pt(b, x, 45), I.nrm(b), op="join", target="pl")
    return p
def air_ports(b): p = Seg(f"air-ports-{lc(b)}", f"64{7 + 'RL'.index(b)}", f"intake ports, {b}H", "Air"); ports(p, b, "i"); return p
# ---- crankcase ventilation
def vent(which):
    p = Seg(f"vent-{which}", "65" + "01"[which == "br"], "crankcase vent, " + ("left cover to plenum" if which == "pcv" else "right cover to air inlet"), "Crankcase gas"); P, n0, u = E.vent_pts(which); p.tube("ti", P, 7.02, bend=[16]*(len(P) - 2))
    for i, (c, d) in enumerate(((P[0], n0), (P[-1], u))): p.cyl(f"g{i}", 7.9, 2, add(c, mul(d, 13)), d, op="join")
    if which == "pcv":
        p.less(["coverL/pcv", "manifold"]); a = E.cover_pt("L", E.PCV[0], E.PCV[1], 6); p.cyl("v0", 3.5, 42, add(a, mul(n0, -12)), n0, op="join"); p.cyl("v1", 4.5, 22, (*I.NIP, I.PZ[1] - 4), op="join")
    else:
        p.less(["coverR/cover", "airinR"]); a = E.cover_pt("R", E.BREATHER[0], E.BREATHER[1], 0); p.cyl("v0", 4.5, 32, add(a, mul(n0, -4)), n0, op="join"); e = E.inlet_pts("R")[-1]; p.cyl("v1", 4.5, 27, (e[0], e[1] - 24, e[2] + E.T_IN_R - 3), op="join"); p.cyl("vk", E.T_IN_R, 60, (e[0], e[1] - 54, e[2]), (0, 1, 0), op="cut")
    return p
CIRCUITS = {"coolant": lambda: [cool_pump(), cool_block("R"), cool_block("L"), cool_head("R"), cool_head("L"), cool_rear(), cool_out()],
            "oil": lambda: [oil_suction(), oil_chamber(), oil_delivery(), oil_clean(), oil_head("R"), oil_head("L"), oil_turbo("R"), oil_turbo("L"), oil_drain("R"), oil_drain("L")],
            "exhaust": lambda: [f(b) for f in (exh_ports, exh_header, exh_turbine, exh_outlet) for b in "RL"],
            "air": lambda: [f(b) for f in (air_comp, air_hot, air_ports) for b in "RL"] + [air_ic(), air_cold(), air_plenum()], "vent": lambda: [vent("pcv"), vent("br")]}
