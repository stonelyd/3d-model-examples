"""The engine, and the check assemblies cut from it."""
from interfaces import *
from fast import *
from assembly import shortblock as SB, heads as HD, timing as TM
def moving(a, springs=False):
    a.fix("block", SB.sa_block())
    for b in "RL": a.add(f"head{b}", HD.sa_head(b, springs), "bot", "block", f"deck{b}")
    SB.movers(a); HD.valve_gear(a); TM.drive(a); a.add("cover", TM.sa_cover(), "back", "backplate", "front"); a.add("pan", SB.sa_pan(), "top", "block", "panface"); return a
def tq_moving(): return moving(Asm("tq-moving", "EB35-T500", "Check assembly: everything that moves, valve springs left out"))
def tq_top():
    from assembly import topend as TE
    a = Asm("tq-top", "EB35-T301", "Check assembly: heads with covers"); a.fix("block", SB.sa_block())
    for b in "RL": a.add(f"head{b}", HD.sa_head(b, False), "bot", "block", f"deck{b}")
    HD.valve_gear(a); TM.drive(a, chains=False); a.add("tcover", TM.sa_cover(), "back", "backplate", "front"); TE.topend(a); return a
def tq_fluids():
    from assembly import fluids as FL
    a = moving(Asm("tq-fluids", "EB35-T501", "Check assembly: moving gear with oil and coolant hardware")); FL.oil(a); FL.coolant(a); return a
def dress(a):
    """Everything outside the short block, heads and timing case, on an assembly that has moving() in it."""
    from assembly import fluids as FL, topend as TE, induction as IN
    TE.topend(a); FL.oil(a); FL.coolant(a)
    for f in (IN.exhaust, IN.turbo_oil, IN.fuel, IN.intake, IN.charge, IN.vents, IN.actuators, IN.frontend, IN.underside): f(a)
    return a
def engine(): return dress(moving(Asm("eb35-0000", "EB35-0000", "EcoBoost 3.5 V6, Gen 1, complete engine"), springs=True))
def tq_engine(): return dress(moving(Asm("tq-engine", "EB35-T503", "Check assembly: complete engine for the motion sweep, valve springs left out")))
def tq_dress():
    """The outside of the engine on a static core, for quick checks: no crank train, chains or valves."""
    from assembly import topend as TE, fluids as FL, induction as IN
    a = Asm("tq-dress", "EB35-T502", "Check assembly: outside of the engine"); a.fix("block", SB.sa_block())
    for b in "RL": a.add(f"head{b}", HD.sa_head(b, False), "bot", "block", f"deck{b}")
    TM.drive(a, chains=False); a.add("cover", TM.sa_cover(), "back", "backplate", "front"); a.add("pan", SB.sa_pan(), "top", "block", "panface")
    a.add("crank", SB.sa_crank(), "axis", "block", "crank", form="revolute", angle="crank")
    for k in "ie": a.add(f"cam-{k}R", HD.sa_cam("R", k), "axis", "headR", f"cam{k}", form="revolute", angle="crank / 2")
    return dress(a)
def tq_seal():
    """The engine with every valve shut and the fluid volumes in place: what the sealing check runs on."""
    from parts import fluid as FV
    a = Asm("tq-seal", "EB35-T600", "Check assembly: engine with fluid volumes, valves shut"); moving(a); dress(a)
    for f in a.F:
        if f["type"] == "mate" and f["id"].startswith("m-valve-"): f["distance"] = "0 mm"
    for c, fn in FV.CIRCUITS.items():
        for p in fn(): a.fix("fv-" + p.id[6:], p)
    return a
def tq_pv():
    """Pistons, crank train and valves alone: valve timing and piston-to-valve clearance."""
    a = Asm("tq-pv", "EB35-T210", "Check assembly: pistons and valves"); a.fix("block", SB.sa_block())
    for b in "RL": a.add(f"head{b}", HD.sa_head(b, False), "bot", "block", f"deck{b}")
    SB.movers(a); HD.valve_gear(a); return a
