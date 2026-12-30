"""Short block subassemblies. Every part is placed by a mate to a named datum."""
from interfaces import *
from fast import *
from parts import block as B, rotating as T
def sa_block():
    a = Asm("sa-block", "EB35-0100", "Cylinder block assembly"); blk = B.block(); a.fix("block", blk)
    ln, rd, gp = B.liner(), B.ring_dowel(), B.gallery_plug()
    for c in range(1, 7): a.add(f"liner{c}", ln, "bot", "block", f"lin{c}")
    su, sl, _ = T.shells(); th = T.thrust(); b10 = bolt(10, 90); b8 = bolt(8, 65); s8 = bolt(8, 28)
    for i in range(4):
        cap = B.main_cap(i); a.add(f"cap{i+1}", cap, "seat", "block", f"cap{i}")
        a.add(f"shu{i+1}", su, "c", "block", f"shu{i}"); a.add(f"shl{i+1}", sl, "c", f"cap{i+1}", "shl0")
        a.add(f"mbi{i+1}", b10, "seat", f"cap{i+1}", "vin-cs"); a.follow(f"mbip{i+1}", f"mbi{i+1}", f"cap{i+1}", "vin")
        a.add(f"mbo{i+1}", b8, "seat", f"cap{i+1}", "vout-cs"); a.follow(f"mbop{i+1}", f"mbo{i+1}", f"cap{i+1}", "vout")
    for k in (0, 1): a.add(f"thu{k}", th, "back", "block", f"thw{k}"); a.add(f"thl{k}", th, "back", "cap2", f"thw{k}")
    for s in "RL": a.add(f"sb{s}", s8, "seat", "block", f"sb{s}-cs"); a.follow(f"sbp{s}", f"sb{s}", "block", f"sb{s}")
    for b in "RL": a.add(f"dw{b}", rd, "mid", "block", f"dw{b}-cs"); a.follow(f"dwp{b}", f"dw{b}", "block", f"dw{b}")
    a.add("galplug", gp, "out", "block", "galp-cs")
    a.add("carrier", B.rear_carrier(), "back", "block", "rearface"); a.add("rseal", B.rear_seal(), "seat", "carrier", "seal")
    b6 = bolt(6, 25); a.add("rcb", b6, "seat", "carrier", "scr-cs"); a.follow("rcbp", "rcb", "carrier", "scr")
    a.cs("front", "block", "fface")
    for k in ("crank", "eng") + tuple(f"cyl{c}" for c in range(1, 7)) + ("deckR", "deckL", "panface", "filter", "tfeedR", "tfeedL", "drainR", "drainL", "mntR", "mntL", "altf", "stmf", "world"): a.cs(k, "block")
    return a
def sa_pan():
    a = Asm("sa-pan", "EB35-0110", "Oil pan assembly"); pan = B.oil_pan(); a.fix("pan", pan)
    a.add("gasket", B.pan_gasket(), "bot", "pan", "top"); a.add("drain", B.drain_plug(), "seat", "pan", "drain-cs")
    b = bolt(6, 20); a.add("bolt", b, "seat", "pan", "scr-cs"); a.follow("boltp", "bolt", "pan", "scr")
    a.cs("top", "gasket"); return a
def sa_crank(extra="front"):
    a = Asm("sa-crank", "EB35-0200", "Crankshaft assembly"); c = T.crank(); a.fix("crank", c)
    a.add("flywheel", T.flywheel(), "face", "crank", "rear"); a.add("ringgear", T.ring_gear(), "face", "flywheel", "face")
    b = bolt(10, 30); a.add("fwb", b, "seat", "flywheel", "b-cs"); a.follow("fwbp", "fwb", "flywheel", "b")
    a.add("key", T.crank_key(), "s", "crank", "keyseat")
    if extra == "front": from assembly.timing import crank_front as extra
    if extra: extra(a)
    for k in ["axis"] + [f"pin{i}" for i in range(1, 7)]: a.cs(k, "crank")
    return a
def sa_rod():
    a = Asm("sa-rod", "EB35-0210", "Connecting rod assembly"); r = T.rod(); a.fix("rod", r); sh = T.shells()[2]
    a.add("cap", T.rod_cap(), "joint", "rod", "joint"); a.add("shu", sh, "c", "rod", "shc"); a.add("shl", sh, "c", "cap", "shc")
    a.add("bush", T.bushing(), "c", "rod", "small-c")
    a.add("bolt", T.rod_bolt(), "seat", "cap", "bolt-cs"); a.follow("boltp", "bolt", "cap", "bolt")
    for k in ("big-c", "small-c"): a.cs(k, "rod")
    return a
def sa_piston():
    a = Asm("sa-piston", "EB35-0220", "Piston assembly"); p = T.piston(); a.fix("piston", p)
    for i, r in enumerate(T.rings()): a.add(f"ring{i+1}", r, "bot", "piston", f"gr{i}")
    a.add("pin", T.wrist_pin(), "c", "piston", "pin-c"); cl = T.pin_clip()
    for k in (0, 1): a.add(f"clip{k}", cl, "c", "piston", f"cl{k}")
    for k in ("pin-c", "ax", "axl"): a.cs(k, "piston")
    return a
def movers(a, block="block", crank_expr="crank"):
    """Crank, rods and pistons at the top level, all driven by the one `crank` parameter."""
    C, Rd, P = sa_crank(), sa_rod(), sa_piston()
    a.add("crank", C, "axis", block, "crank", form="revolute", angle=crank_expr)
    for c in range(1, 7):
        f = a.pose[block] * a.parts[block].cs_frames[f"cyl{c}"]; h = piston_h(c, 0)
        a.add(f"piston{c}", P, "ax" if c > 3 else "axl", block, f"cyl{c}", form="slider", at={"d": h})
        y, z = pin_yz(c); o = (CYL_X[c], y, z); w = f.pt((0, 0, h)); fr = Frame(o, unit(sub(w, o)), (1, 0, 0))
        a.F.append({"id": f"rod{c}", "type": "instance", "of": Rd.id, "placement": fr.json()}); a.pose[f"rod{c}"] = fr; a.parts[f"rod{c}"] = Rd
        a.F.append({"id": f"m-rod{c}", "type": "mate", "form": "revolute", "a": f"{a.id}/crank/{C.alias[f'pin{c}']}", "b": f"{a.id}/rod{c}/{Rd.alias['big-c']}"})
        a.F.append({"id": f"m-wrist{c}", "type": "mate", "form": "ball", "a": f"{a.id}/rod{c}/{Rd.alias['small-c']}", "b": f"{a.id}/piston{c}/{P.alias['pin-c']}"})
    return [C, Rd, P]
def tq_short():
    a = Asm("tq-short", "EB35-T200", "Check assembly: short block"); a.fix("block", sa_block()); a.add("pan", sa_pan(), "top", "block", "panface"); movers(a); return a
