"""Assembly order of the engine. One entry a step: title, the parts it adds (globs on instance paths of eb35-0000), the way they
come out again (a direction in engine axes, or "z" / "-z" for each part's own axis, or a list of offsets for a way with a corner), how far, and the crank angle it is done at.
checks/order.py proves each step by pulling the parts out in ryucad; build/deliver.py writes the sequence and the exploded view from it."""
import os, sys, fnmatch
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from interfaces import *
from parts import intake as I, exhaust as X
S = []; X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1); N = lambda v: tuple(-a for a in v)
def step(title, parts, way, dist, crank=0, flex=False, tool=""): S.append(dict(n=len(S) + 1, title=title, parts=parts.split(), way=way, dist=dist, crank=crank, flex=flex, tool=tool))
def inj_z(b): return I.inj_frame(b, 0).z
step("Block casting on the stand, upside down, with cast-in liners, gallery plug and head dowels", "block/block block/liner* block/galplug block/dw*", None, 0)
step("Upper main bearing shells and upper thrust washers", "block/shu* block/thu*", N(Z_), 60, tool="oil the shells")
step("Crankshaft", "crank/crank", N(Z_), 160)
step("Main caps with lower shells and thrust washers", "block/cap* block/shl* block/thl*", N(Z_), 90)
step("Main bolts, inner then outer", "block/mb*", "z", 110, tool="torque plus angle")
step("Side bolts through the skirt into the caps", "block/sb*", "z", 45)
step("Rear seal carrier with seal", "block/carrier block/rseal", X_, 60); step("Seal carrier bolts", "block/rcb*", "z", 40)
for c in range(1, 7): step(f"Piston {c} with rings, pin and rod, from the deck with the crank pin at top dead centre", f"piston{c}/* rod{c}/rod rod{c}/shu rod{c}/bush", bank_frame(BANK[c]).z, 260, crank=FIRE[c] % 720, tool="ring compressor")
for c in range(1, 7): step(f"Rod cap {c} with its shell, and rod bolts", f"rod{c}/cap rod{c}/shl rod{c}/bolt*", N(bank_frame(BANK[c]).z), 70, crank=(FIRE[c] + 180) % 720, tool="torque plus angle")
step("Oil pump with the inner rotor on the crank flats", "oilpump/* crank/oilrotor", N(X_), 60); step("Oil pump bolts", "opb*", "z", 60)
step("Flywheel with ring gear", "crank/flywheel crank/ringgear", X_, 60); step("Flywheel bolts", "crank/fwb*", "z", 50, tool="thread lock")
for b in "RL":
    l = b.lower(); up = head_frame(b).z
    step(f"Head gasket {b}H on the dowels", f"head{l}/gasket", up, 40)
    step(f"Cylinder head {b}H, built up on the bench with seats, guides, springs, valves, buckets and front cam towers", f"head{l}/head head{l}/seat-* head{l}/guide-* head{l}/seal-* head{l}/sseat-* head{l}/spring-* head{l}/tube* head{l}/tower-* " + " ".join(f"valve-{k}{c}{i}/*" for k in "ie" for c, i, x in valves(b, k)), up, 160)
    step(f"Head bolts {b}H", f"head{l}/hb*", "z", 150, tool="torque plus angle, middle outwards")
    step(f"Camshafts {b}H", f"cam-i{l}/cam cam-e{l}/cam", up, 70, tool="timed to the crank")
    step(f"Cam caps {b}H", f"head{l}/cap-*", up, 40); step(f"Cam cap and tower bolts {b}H", f"head{l}/cb* head{l}/tb-* head{l}/tbp-*", "z", 60)
step("Timing backplate", "backplate/plate", N(X_), 60); step("Backplate bolts", "backplate/pb*", "z", 40)
step("Primary tensioner with plunger, arm pivot and top guide", "backplate/tens backplate/plunger backplate/pivot backplate/gtop", N(X_), 60); step("Tensioner and guide bolts", "backplate/tb* backplate/gtb*", "z", 45)
step("Crank key", "crank/key", Z_, 20); # a link's plates straddle the teeth, so a chain cannot slide off along the shaft: sprockets and chains go on together. In the shop the
# chain is laid over the teeth with the tensioner pinned back; rigid links cannot show that.
step("Secondary chain tensioners, pinned back", "chainr/guide chainl/guide", N(X_), 60); step("Secondary tensioner bolts, before the primary chain covers them", "chainr/gb* chainl/gb*", "z", 45)
step("Timing set: crank sprocket, the four cam phasers with centre bolts, the chains and the taut-side guide", "crank/sprocket cam-*/stator cam-*/rotor cam-*/cbolt chainr/l* chainl/l* chainp/guide chainp/l* backplate/arm", N(X_), 70, tool="cams and crank locked at cylinder 1 top dead centre; pull the tensioner pins last")
step("Taut-side guide bolts", "chainp/gb*", "z", 45)
step("Phaser covers with bolts", "cam-*/pcover cam-*/pb*", N(X_), 40)
step("Oil pickup", "pickup", N(Z_), 150); step("Pickup bolts", "pkb* pks", "z", 40)
step("Front cover with crank seal", "cover/cover cover/seal", N(X_), 80); step("Front cover bolts", "cover/b*", "z", 40)
step("Oil pan with gasket and drain plug", "pan/pan pan/gasket pan/drain", N(Z_), 200); step("Oil pan bolts", "pan/bolt*", "z", 28)
step("Water pump with gasket, turning in the front cover", "wpump/*", N(X_), 80); step("Water pump bolts", "wpb*", "z", 35)
step("Belt tensioner with pulley", "tbase tarm tpul tarmb tpulb", N(X_), 70)
step("Crank damper", "crank/dhub crank/drub crank/dring crank/dwash", N(X_), 80); step("Damper bolt", "crank/dbolt", "z", 80, tool="torque plus angle")
step("High-pressure pump tappet", "hptap", head_frame("R").z, 60)
for b in "RL":
    l = b.lower(); up = head_frame(b).z
    step(f"Spark plugs {b}H", " ".join(f"plug{c}" for c in range(1, 7) if BANK[c] == b), "z", 130)
    step(f"Cam cover {b}H with gasket and plug tube seals", f"cover{l}/cover cover{l}/gasket cover{l}/seal* cover{l}/cap cover{l}/pcv", up, 80); step(f"Cam cover bolts {b}H", f"cover{l}/b cover{l}/bp:*", "z", 40)
    step(f"Coils {b}H", f"cover{l}/coil*", "z", 140); step(f"Coil bolts {b}H", f"cover{l}/cb*", "z", 30)
step("High-pressure fuel pump", "hpump", head_frame("R").z, 60); step("Fuel pump bolts", "hpb*", "z", 40)
for b in "RL": step(f"Injectors {b}H", " ".join(f"inj{c}" for c in range(1, 7) if BANK[c] == b), "z", 60)
for b in "RL": step(f"Intake gasket {b}H, before the rail: the rail's lugs stand in it", f"igask{b.lower()}", I.nrm(b), 20)
for b in "RL":
    step(f"Fuel rail {b}H", f"rail{b.lower()}", inj_z(b), 50); step(f"Fuel rail bolts {b}H", f"railb{b.lower()}*", "z", 40)
step("Fuel crossover pipe and pump pipe", "fpipex fpipep", Z_, 60)
step("Coolant return pipe along the valley", "cpipe", X_, 200); step("Coolant crossover with thermostat and outlet", "crossover/*", X_, 60); step("Crossover bolts", "xb*", "z", 30)
step("Intake manifold", "manifold", Z_, 150); step("Intake manifold bolts", "imb*", "z", 80)
step("Throttle body with shaft and plate", "tbody tplate", Z_, 60); step("Throttle body bolts", "tbb*", "z", 40)
for b in "RL":
    l = b.lower(); o = X.out(b); s = SGN[b]
    step(f"Exhaust studs {b}H", f"hst{l} hstp{l}*", "z", 50); step(f"Header gasket {b}H", f"hgask{l}", o, 40); step(f"Exhaust header {b}H", f"header{l}", o, 150); step(f"Header nuts {b}H", f"hnut{l} hnutp{l}*", "z", 17)
    step(f"Turbo oil feed pipe {b}H", f"tfeed{l}", (0, X.out(b)[1]/abs(X.out(b)[1]), 0), 60); step(f"Turbo {b}H with wastegate actuator and inlet gasket", f"tgask{l} turbo{l}/* tst{l} tstp{l}* wbr{l} wbb{l}* wbbp{l}* wcan{l} wcb{l}* wcbp{l}* wrod{l}", N(Z_), 120)
    step(f"Turbo flange nuts {b}H", f"tnut{l} tnutp{l}*", "z", 9.5); step(f"Turbo oil drain pipe {b}H", f"tdrain{l}", (0, o[1]/abs(o[1]), 0), 80); step(f"Oil pipe bolts {b}H", f"tfb{l}* tfc{l} tfc{l}p* tdb{l}* tdc{l}*", "z", 16)
    step(f"Downpipe {b}H", f"dpipe{l}", X_, 80); step(f"Downpipe V-band {b}H, opened over the flanges", f"dvb{l} dvbb{l} dvbn{l}", None, 0, flex=True)
for b in "RL":
    l = b.lower(); y = X.out(b)[1]/abs(X.out(b)[1])
    step(f"Engine mount bracket and isolator {b}H, up from below past the turbo, then in to its pad", f"mbr{l} iso{l} ison{l}", [(0, 3*y, 0), (0, 15*y, 0), (0, 30*y, 0), (0, 30*y, -40), (0, 30*y, -120), (0, 30*y, -260)], 0); step(f"Mount bolts {b}H", f"mbb{l}*", "z", 27)
step("Oil filter nipple", "nipple", "z", 40); step("Oil filter, full of oil", "filter/*", N(Y_), 120)
step("Starter with its pinion drawn back", "starter pinion", N(Z_), 80); step("Starter bolts", "stb*", "z", 50)
step("Alternator bracket", "altbr", Y_, 60); step("Alternator bracket bolts", "altbb*", "z", 40); step("Alternator", "alt altrot", N(X_), 60); step("Alternator bolts", "alteb*", "z", 60)
step("Accessory belt, sprung over the pulleys", "belt", None, 0, flex=True)
step("Intercooler with its tanks", "iccore ictankc ictankh", N(X_), 120)
step("Cold charge pipe", "cpcold", Z_, 120); step("Hot charge pipes and air inlet elbows", "cphot? airin?", N(Z_), 60)
step("Coupler hoses with their clamps, slid back over the pipes first", "hcold* hhot* hred* hin*", None, 0, flex=True)
step("Crankcase vent hoses with clamps", "pcvhose* brhose*", None, 0, flex=True)
def match(paths):
    """step index -> its paths; every path in exactly one step."""
    out = {}; seen = {}
    for s in S:
        got = [p for p in paths if any(fnmatch.fnmatchcase(p, g) or fnmatch.fnmatchcase(p, g + "/*") or (":" in p and "*" not in g and fnmatch.fnmatchcase(p, g + "p:*")) for g in s["parts"])]
        out[s["n"]] = got
        for p in got: seen.setdefault(p, []).append(s["n"])
        for g in s["parts"]:
            if not any(fnmatch.fnmatchcase(p, g) or fnmatch.fnmatchcase(p, g + "/*") for p in paths): print("   no part for", g, "in step", s["n"])
    miss = [p for p in paths if p not in seen]; twice = {p: v for p, v in seen.items() if len(v) > 1}; return out, miss, twice
