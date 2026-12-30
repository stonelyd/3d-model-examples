"""Cylinder heads with their valve gear, and the moving valves and cams."""
from interfaces import *
from fast import *
from parts import head as H, valvetrain as V
def lift_expr(k, c):
    v = VALVE[k]; u = f"(crank / 1 deg + {n(360 - FIRE[c] - v['cl'] + 720)})"
    w = f"min(1, abs({u} - 720 * floor({u} / 720) - 360) / {n(dur/2)})"
    return f"max(0 mm, {n(v['lift'])} mm * (1 - ({w})^2)^2 * (1 + {n(cam_a)} * ({w})^2) - {n(lash - film)} mm)"
def rest_springs():
    """Spring variants for the lifts of the pose drawn at crank 0."""
    out = {}
    for c in range(1, 7):
        for k in "ie":
            L = round(valve_lift(k, c, 0), 3); out[(k, c)] = V.spring() if L <= film else V.spring(f"{k}{c}", L)
    return out
def sa_head(b, springs=True):
    lb = b.lower(); a = Asm(f"sa-head-{lb}" + ("" if springs else "-ns"), f"EB35-030{H.N[b]}" + ("" if springs else "-T"), f"Cylinder head assembly, {b}H" + ("" if springs else ", springs left out for sweeps"))
    hd = H.head(b); a.fix("head", hd); a.add("gasket", H.head_gasket(b), "top", "head", "deckup"); st = {k: H.seat(k) for k in "ie"}; ss = {k: V.spring_seat(k) for k in "ie"}; gd, sl, tb, cap = H.guide(), H.stem_seal(), H.plug_tube(), H.cam_cap(); sp = rest_springs()
    for k in "ie":
        for c, i, x in valves(b, k):
            t = f"{k}{c}{i}"; a.add("seat-" + t, st[k], "face", "head", "v" + t); a.add("guide-" + t, gd, "face", "head", "v" + t); a.add("seal-" + t, sl, "face", "head", "v" + t); a.add("sseat-" + t, ss[k], "face", "head", "v" + t)
            if springs: a.add("spring-" + t, sp[(k, c)], "bot", "sseat-" + t, "top")
        tw = H.cam_tower(k); a.add(f"tower-{k}", tw, "foot", "head", f"foot{k}"); a.add(f"cap-{k}0", cap, "seat", f"tower-{k}", "top")
        a.add(f"tb-{k}", bolt(6, 45), "seat", f"cap-{k}0", "b-cs"); a.follow(f"tbp-{k}", f"tb-{k}", f"cap-{k}0", "b")
        for i in (1, 2, 3):
            a.add(f"cap-{k}{i}", cap, "seat", "head", f"cap{k}{i}"); a.add(f"cb-{k}{i}", bolt(6, 25), "seat", f"cap-{k}{i}", "b-cs"); a.follow(f"cbp-{k}{i}", f"cb-{k}{i}", f"cap-{k}{i}", "b")
    for i, x in enumerate(bx(b)): c = (1 if b == "R" else 4) + i; a.add(f"tube{c}", tb, "bot", "head", f"tube{c}")
    a.add("hb", bolt(12, 110, head=20), "seat", "head", "hb-cs"); a.follow("hbp", "hb", "head", "hb")
    a.cs("bot", "gasket")
    for q in ("deckup", "camI", "camE", "rail", "front", "faceI", "faceE", "wout") : a.cs(q.replace("I", "i").replace("E", "e"), "head", q.replace("I", "i").replace("E", "e"))
    a.cs("mane-cs", "head")
    if b == "R": a.cs("fp", "head")
    for k in "ie":
        for c, i, x in valves(b, k): a.cs(f"v{k}{c}{i}", "head")
    for i in range(3): c = (1 if b == "R" else 4) + i; a.cs(f"inj{c}", "head"); a.cs(f"plug{c}", "head"); a.cs(f"tube{c}", "tube" + str(c), "bot")
    return a
def sa_valve(k):
    a = Asm(f"sa-valve-{k}", f"EB35-031{1 if k == 'i' else 2}", f"Valve assembly, {V.NM[k]}"); v = V.valve(k); a.fix("valve", v); kp = V.keeper(k)
    a.add("retainer", V.retainer(k), "face", "valve", "face"); a.add("bucket", V.bucket(k), "face", "valve", "face")
    a.add("keeper1", kp, "face", "valve", "face"); a.add("keeper2", kp, "face2", "valve", "face"); a.cs("face", "valve"); return a
def sa_cam(b, k, extra="phaser"):
    a = Asm(f"sa-cam-{k}-{b.lower()}", f"EB35-032{'RL'.index(b)*2 + (1 if k == 'i' else 2)}", f"Camshaft assembly, {V.NM[k]}, {b}H"); c = V.camshaft(b, k); a.fix("cam", c)
    if extra == "phaser": from assembly.timing import phaser as extra
    if extra: extra(a, b, k)
    a.cs("axis", "cam"); return a
def valve_gear(a, heads={"R": "headR", "L": "headL"}, extra="phaser"):
    sv = {k: sa_valve(k) for k in "ie"}
    for b in "RL":
        for k in "ie":
            for c, i, x in valves(b, k): a.add(f"valve-{k}{c}{i}", sv[k], "face", heads[b], f"v{k}{c}{i}", form="slider", at={"d": -valve_lift(k, c, 0)}, distance="0 mm - " + lift_expr(k, c))
            a.add(f"cam-{k}{b}", sa_cam(b, k, extra), "axis", heads[b], f"cam{k}", form="revolute", angle="crank / 2")
def tq_heads(springs=True):
    from assembly import shortblock as SB
    a = Asm("tq-heads" + ("" if springs else "-ns"), "EB35-T300" + ("" if springs else "-T"), "Check assembly: block, heads and moving gear"); a.fix("block", SB.sa_block())
    for b in "RL": a.add(f"head{b}", sa_head(b, springs), "bot", "block", f"deck{b}")
    SB.movers(a); valve_gear(a); return a
def tq_heads_ns(): return tq_heads(False)
