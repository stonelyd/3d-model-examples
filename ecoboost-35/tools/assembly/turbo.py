"""One turbocharger, complete: tq-turbo-r/l are used as subassemblies of the engine."""
from interfaces import *
from fast import *
from parts import turbo as T
def sa_turbo(b):
    a = Asm(f"sa-turbo-{b.lower()}", f"EB35-070{T.N[b]}", f"Turbocharger assembly, {b}H"); ch = T.center_housing(); a.fix("chra", ch)
    a.add("thouse", T.turbine_housing(b), "chra", "chra", "t"); a.add("chouse", T.compressor_housing(b), "chra", "chra", "c"); vb = T.vband(); b6, n6 = bolt(6, 35), T.nut(6)
    for k in "tc": a.add("vb" + k, vb, "j", "chra", "tv" if k == "t" else k); a.add("vbb" + k, b6, "seat", "vb" + k, "b"); a.add("vbn" + k, n6, "seat", "vb" + k, "nt")
    jb = T.journal()
    for i in (0, 1): a.add(f"jb{i}", jb, "f", "chra", f"b{i}")
    a.add("thrust", T.thrust_bearing(), "ax", "chra", "ax"); a.add("splate", T.seal_plate(), "ax", "chra", "ax")
    a.add("rotor", T.shaft_wheel(b), "ax", "chra", "ax", form="revolute", angle="turbo"); a.add("collar", T.thrust_collar(), "ax", "rotor", "ax"); a.add("cwheel", T.comp_wheel(b), "ax", "rotor", "ax"); a.add("cnut", T.wheel_nut(), "ax", "rotor", "ax")
    a.add("wgbush", T.wg_bush(), "f", "thouse", "wgs"); a.add("wgvalve", T.wg_flap(b), "f", "thouse", "wgs", form="revolute", angle="wastegate" if b == "L" else "0 deg - wastegate"); a.add("wglever", T.wg_lever(b), "f", "wgvalve", "f")
    for n_, i in (("in", "thouse"), ("out", "thouse"), ("feed", "chra"), ("drain", "chra")): a.cs("t" + n_ if i == "thouse" else n_, i, n_)
    a.cs("st-cs", "thouse"); a.cs("act-c", "chouse"); a.cs("pin-c", "wglever"); a.cs("cout", "chouse", "out"); a.cs("cin", "chouse", "in"); a.cs("ax", "chra"); return a
def sa_turbo_r(): return sa_turbo("R")
def sa_turbo_l(): return sa_turbo("L")
