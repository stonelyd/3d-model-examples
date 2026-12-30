"""Timing drive assemblies. Every chain link is placed by its own mate, whose offsets are the chain path as expressions of `crank`."""
from interfaces import *
from fast import *
from parts import timing as T, front as F
def chain(aid, num, name, root, kind, path, count, blen):
    a = Asm(aid, num, name); a.fix("guide", root); io = [T.link(kind, False), T.link(kind, True)]; pt = path.p; a.params["s0"] = f"crank / 18 deg * {n(pt)}"
    for j in range(count):
        a.params[f"t{j}"] = f"{n(j*pt)} + s0 - {n(path.L)} * floor(({n(j*pt)} + s0) / {n(path.L)})"; y, z = path.exprs(f"t{j}"); a.params[f"y{j}"] = f"({y}) * 1 mm"; a.params[f"z{j}"] = f"({z}) * 1 mm"
    lk = a.parts["guide"].cs_frames["lk"]
    for j in range(count):
        k = (j + 1) % count; p0, p1 = path.pt(j*pt), path.pt(k*pt); d = (p1[0]-p0[0], p1[1]-p0[1]); fr = lk * Frame((*p0, 0), (0, 0, 1), (*d, 0)); iid = f"l{j}"
        a.F.append({"id": iid, "type": "instance", "of": io[j % 2].id, "placement": fr.json()}); a.pose[iid] = fr; a.parts[iid] = io[j % 2]
        a.F.append({"id": "m" + iid, "type": "mate", "form": "revolute", "a": f"{a.id}/guide/lk", "a_offset": {"origin": [f"y{j}", f"z{j}", "0 mm"]}, "b": f"{a.id}/{iid}/a", "angle": f"atan2(z{k} - z{j}, y{k} - y{j})"})
    a.add("gb", bolt(6, blen), "seat", "guide", "b-cs"); a.follow("gbp", "gb", "guide", "b"); a.cs("back", "guide"); return a
def chain_primary(): return chain("sa-chain-pri", "EB35-0410", "Primary chain and taut-side guide", F.guide_taut(), "p", PRIM, N_PRI, 30)
def chain_sec(b): return chain(f"sa-chain-{b.lower()}", f"EB35-041{'RL'.index(b)+1}", f"Secondary chain and tensioner, {b}H", F.sec_tensioner(b), "s", SEC[b], N_SEC, 14)
def tq_chain(): return chain_primary()
def tq_chain_r(): return chain_sec("R")
def phaser(a, b, k):
    """Phaser on a cam nose, for sa_cam."""
    st = T.stator(b, k); ro = T.rotor(); a.add("stator", st, "ax", "cam", "axis"); a.add("rotor", ro, "ax", "stator", "axe"); a.add("pcover", T.phaser_cover(), "back", "stator", "fr")
    a.add("pb", bolt(5, 12), "seat", "pcover", "b-cs"); a.follow("pbp", "pb", "pcover", "b"); a.add("cbolt", bolt(12, 30), "seat", "rotor", "b-cs")
def crank_front(a):
    """Sprocket, damper and bolt on the crank nose, for sa_crank."""
    a.add("sprocket", T.crank_sprocket(), "back", "crank", "shoulder"); a.add("dhub", F.damper_hub(), "back", "sprocket", "fr"); a.add("drub", F.damper_rubber(), "f", "dhub", "rim-c"); a.add("dring", F.damper_ring(), "f", "drub", "f")
    from parts.oil import inner_rotor; a.add("oilrotor", inner_rotor(), "ax", "crank", "axisx")
    a.add("dwash", F.damper_washer(), "bot", "dhub", "end"); a.add("dbolt", bolt(16, 45), "seat", "dwash", "top")
def sa_backplate():
    a = Asm("sa-backplate", "EB35-0400", "Timing backplate assembly"); bp = F.backplate(); a.fix("plate", bp)
    a.add("pb", bolt(6, 16), "seat", "plate", "b-cs"); a.follow("pbp", "pb", "plate", "b")
    a.add("gtop", F.guide_top(), "back", "plate", "front"); b30 = bolt(6, 30); a.add("gtb", b30, "seat", "gtop", "b-cs"); a.follow("gtbp", "gtb", "gtop", "b")
    a.add("pivot", F.pivot(), "seat", "plate", "piv-cs"); a.add("arm", F.arm(), "piv", "plate", "piv-cs")
    a.add("tens", F.tensioner(), "back", "plate", "front"); a.add("tb", bolt(6, 28), "seat", "tens", "b-cs"); a.follow("tbp", "tb", "tens", "b"); a.add("plunger", F.plunger(), "b", "tens", "bore-c")
    a.cs("back", "plate"); a.cs("front", "plate"); a.cs("tun-c", "plate"); return a
def sa_cover():
    a = Asm("sa-front-cover", "EB35-0420", "Front cover assembly"); c = F.cover(); a.fix("cover", c); a.add("seal", F.front_seal(), "seat", "cover", "seal")
    a.add("b", bolt(6, 14), "seat", "cover", "b-cs"); a.follow("bp", "b", "cover", "b"); a.cs("back", "cover"); a.cs("face", "cover"); a.cs("tens", "cover"); return a
def drive(a, block="block", chains=True):
    a.add("backplate", sa_backplate(), "back", block, "front")
    if chains:
        a.add("chainP", chain_primary(), "back", "backplate", "front")
        for b in "RL": a.add(f"chain{b}", chain_sec(b), "back", "backplate", "front")
def tq_timing(chains=True, cover=True):
    from assembly import shortblock as SB, heads as HD
    a = Asm("tq-timing", "EB35-T400", "Check assembly: timing drive"); blk = SB.sa_block(); a.fix("block", blk)
    for b in "RL": a.add(f"head{b}", HD.sa_head(b, False), "bot", "block", f"deck{b}")
    a.add("crank", SB.sa_crank(crank_front), "axis", "block", "crank", form="revolute", angle="crank")
    for b in "RL":
        for k in "ie": a.add(f"cam-{k}{b}", HD.sa_cam(b, k, phaser), "axis", f"head{b}", f"cam{k}", form="revolute", angle="crank / 2")
    drive(a); a.add("cover", sa_cover(), "back", "backplate", "front"); return a
