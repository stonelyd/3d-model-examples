"""Turbos, headers, intake, fuel, charge air, front-end drive, starter and mounts, placed on the engine by joints."""
from interfaces import *
from fast import *
from parts import turbo as T, exhaust as X, intake as I, external as E
from assembly.turbo import sa_turbo
from chain import Path
SX = {"R": 1, "L": -1}
def bolts(a, iid, size, inst, hole):
    """Bolt in every hole of a feature of the part at `inst`."""
    a.add(iid, bolt(*size), "seat", inst, hole + "-cs")
    if len(a.parts[inst].holes[hole]) > 1: a.follow(iid + "p", iid, inst, hole)
def exhaust(a):
    st = X.stud(8, 34, 11, "EB35-8141", "Stud, exhaust, M8x34"); nt = T.nut(8)
    for b in "RL":
        a.add(f"hgask{b}", X.header_gasket(b), "hd", f"head{b}", "facee"); a.add(f"header{b}", X.header(b), "in", f"hgask{b}", "out")
        a.add(f"hst{b}", st, "f", f"head{b}", "mane-cs"); a.follow(f"hstp{b}", f"hst{b}", f"head{b}/head", "mane"); a.add(f"hnut{b}", nt, "seat", f"header{b}", "s-cs"); a.follow(f"hnutp{b}", f"hnut{b}", f"header{b}", "s")
        a.add(f"tgask{b}", X.inlet_gasket(), "top", f"header{b}", "t-face"); a.add(f"turbo{b}", sa_turbo(b), "tin", f"tgask{b}", "bot")
        a.add(f"tst{b}", X.stud(8, 28, 7.5, "EB35-8143", "Stud, turbine inlet, M8x28"), "f", f"turbo{b}", "st-cs"); a.follow(f"tstp{b}", f"tst{b}", f"turbo{b}/thouse", "st"); a.add(f"tnut{b}", nt, "seat", f"header{b}", "ts-cs"); a.follow(f"tnutp{b}", f"tnut{b}", f"header{b}", "ts")      # studs: a bolt this long could not be drawn out under the header tubes
        a.add(f"dpipe{b}", X.downpipe(b), "in", f"turbo{b}", "tout"); a.add(f"dvb{b}", T.vband(34.5, "EB35-7162", "v-band-69"), "j", f"turbo{b}", "tout"); a.add(f"dvbb{b}", bolt(6, 35), "seat", f"dvb{b}", "b"); a.add(f"dvbn{b}", T.nut(6), "seat", f"dvb{b}", "nt")
def turbo_oil(a, block="block"):
    for b in "RL":
        a.add(f"tfeed{b}", X.feed_line(b), "block", block, f"tfeed{b}"); bolts(a, f"tfb{b}", (6, 14), f"tfeed{b}", "b0"); bolts(a, f"tfc{b}", (5, 12), f"tfeed{b}", "b1")
        a.add(f"tdrain{b}", X.drain_line(b), "block", block, f"drain{b}"); bolts(a, f"tdb{b}", (6, 14), f"tdrain{b}", "b0"); bolts(a, f"tdc{b}", (6, 12), f"tdrain{b}", "b1")
def fuel(a):
    inj = I_injector()
    for b in "RL":
        for i in range(3): c = (1 if b == "R" else 4) + i; a.add(f"inj{c}", inj, "s", f"head{b}", f"inj{c}")
        a.add(f"rail{b}", I.fuel_rail(b), "inj", f"head{b}", "inj1" if b == "R" else "inj4"); bolts(a, f"railb{b}", (6, 22), f"rail{b}", "h")
    a.add("fpipex", I.fuel_pipe("x"), "w", "railR", "w"); a.add("fpipep", I.fuel_pipe("p"), "w", "railR", "w")
    a.add("hpump", I.hp_pump(), "face", "coverR", "pump"); bolts(a, "hpb", (6, 16), "hpump", "b")
    u = "(crank / 1 deg / 2 + 30)"; lift = f"14.5 * cos(({u} - 120 * floor(({u} + 60) / 120)) * 1 deg)"
    a.add("hptap", I.hp_tappet(), "f", "headR", "fp", form="slider", at={"d": hp_lift(0)}, distance=f"({lift} + {n(4.5 + film)}) * 1 mm")
def hp_lift(cr): w = cr/2 + 30; return 14.5*math.cos(math.radians(w - 120*math.floor((w + 60)/120))) + 4.5 + film
def I_injector():
    from parts.topend import injector; return injector()
def intake(a):
    for b in "RL": a.add(f"igask{b}", I.gasket(b), "in", f"head{b}", "facei")
    a.add("manifold", I.manifold(), "inR", "igaskR", "out")
    for b in "RL": bolts(a, f"imb{b}", (8, 35), "manifold", f"m{b}")
    a.add("tbody", I.throttle_body(), "face", "manifold", "throttle"); bolts(a, "tbb", (6, 14), "tbody", "b"); a.add("tplate", I.throttle_plate(), "ax", "tbody", "sh-c", form="revolute", angle="throttle")
def couple(a, iid, hs, to, to_cs, off, rs):
    """Hose on a joint datum, moved `off` along its z to the middle of the gap, with a clamp at each end."""
    a.add(iid, hs, "m", to, to_cs, off=off)
    for k, r in enumerate(rs): a.add(f"{iid}c{k}", I.clamp(r + 4.5), "m", iid, f"c{k}")
def charge(a):
    h1 = I.hose("hose-cold", "EB35-7341", "Coupler hose, 64 mm", 32, 60); h2 = I.hose("hose-hot", "EB35-7342", "Coupler hose, 44 mm", 22, 60); h3 = I.hose("hose-reducer", "EB35-7343", "Reducer hose, 31 to 44 mm", 15.5, 60, 22, 1.2); h4 = I.hose("hose-inlet", "EB35-7344", "Coupler hose, 47 mm", 23.5, 50, None, 1.2)
    a.add("cpcold", I.cold_pipe(), "a", "tbody", "top", off=I.G_, flip=True); couple(a, "hcold1", h1, "tbody", "top", I.G_/2, (32, 32))
    a.add("ictankc", I.ic_tank("cold"), "w", "cpcold", "w"); a.add("iccore", I.ic_core(), "w", "ictankc", "w"); a.add("ictankh", I.ic_tank("hot"), "w", "iccore", "w"); couple(a, "hcold2", h1, "ictankc", "n-c", I.G_/2, (32, 32))
    for b in "RL":
        a.add(f"cphot{b}", I.hot_pipe(b), "w", "ictankh", "w"); couple(a, f"hhot{b}", h2, "ictankh", f"n-{b}", I.G_/2, (22, 22)); couple(a, f"hred{b}", h3, f"turbo{b}", "cout", I.G_/2, (15.5, 22))
        a.add(f"airin{b}", E.inlet_elbow(b), "w", "ictankh", "w"); couple(a, f"hin{b}", h4, f"turbo{b}", "cin", 2, (23.5, 23.5))
def vents(a):
    a.add("pcvhose", E.vent_hose("pcv"), "w", "manifold", "w"); a.add("brhose", E.vent_hose("br"), "w", "manifold", "w"); cl = I.clamp(10)
    for h in ("pcvhose", "brhose"):
        for k in "01": a.add(f"{h}c{k}", cl, "m", h, "c" + k)
def actuators(a):
    """Wastegate canister on the compressor housing; the rod swings with the lever as the canister pulls."""
    can, rod = E.act_can(), E.act_rod()
    for b in "RL":
        br = E.act_bracket(b); t = f"turbo{b}"; a.add(f"wbr{b}", br, "pad", t, "act-c"); a.add(f"wbb{b}", bolt(5, 12), "seat", f"wbr{b}", "b-cs"); a.follow(f"wbbp{b}", f"wbb{b}", f"wbr{b}", "b")
        w = "wastegate"; d = f"({n(T.WL)} * (1 - cos({w})))"; tau = f"atan({d} / ({n(T.WS[2] - E.AX0_ + 13)} - {n(T.WL)} * sin({w})))"
        a.add(f"wrod{b}", rod, "pin", t, "pin-c", form="revolute", at={"a": 180.0}, angle=f"180 deg + {tau} + {w}" if b == "R" else f"180 deg - {tau} - {w}")
        a.add(f"wcan{b}", can, "f", f"wbr{b}", "can"); a.add(f"wcb{b}", bolt(5, 8), "seat", f"wbr{b}", "c-cs"); a.follow(f"wcbp{b}", f"wcb{b}", f"wbr{b}", "c")
def frontend(a, block="block"):
    P = Path([(y, z, r, 1) for y, z, r in E.BELT], 1.0)
    a.add("belt", E.belt(), "w", block, "world"); a.add("altbr", E.alt_bracket(), "pad-c", block, "altf"); bolts(a, "altbb", (8, 20), "altbr", "b"); a.add("alt", E.alternator(), "rear", "altbr", "alt"); bolts(a, "alteb", (8, 25), "alt", "b")
    a.add("altrot", E.alt_rotor(), "rear", "alt", "rear", form="revolute", angle=f"0 deg - crank * {n(PUL[0]/E.R_ALT)}")
    a.add("tbase", E.tens_base(), "back", "cover", "tens"); a.add("tarm", E.tens_arm(), "back", "tbase", "fr"); a.add("tarmb", bolt(10, 36), "seat", "tarm", "bolt")
    pu = E.tens_pulley(); a.add("tpul", pu, "back", "tarm", "pul", form="revolute", angle=f"0 deg - crank * {n(PUL[0]/E.R_TPL)}"); a.add("tpulb", bolt(8, 12 + pu.z1), "seat", "tpul", "fr")
def underside(a, block="block"):
    a.add("starter", E.starter(), "foot-c", block, "stmf"); bolts(a, "stb", (10, 25), "starter", "b"); a.add("pinion", E.pinion(), "ax", "starter", "ax", form="revolute", angle="0 deg")
    for b in "RL":
        a.add(f"mbr{b}", E.mount_bracket(b), "block", block, f"mnt{b}"); bolts(a, f"mbb{b}", (10, 25), f"mbr{b}", "b"); a.add(f"iso{b}", E.isolator(), "top", f"mbr{b}", "under", ) ; a.add(f"ison{b}", T.nut(12), "seat", f"mbr{b}", "top")
