"""Oil pump, pickup, filter, water pump, crossover: subassemblies and their places on the engine."""
from interfaces import *
from fast import *
from parts import oil as O, coolant as C
def sa_oil_pump():
    a = Asm("sa-oil-pump", "EB35-0600", "Oil pump assembly"); b = O.pump_body(); a.fix("body", b); a.add("cover", O.pump_cover(), "back", "body", "front")
    a.add("outer", O.outer_rotor(), "ax", "body", "o2", form="revolute", at={"a": O_PH}, angle=f"crank * {n(O.G_N/(O.G_N+1))} + {n(O_PH)} deg")
    a.add("plunger", O.relief_plunger(), "top", "body", "rel"); a.add("rspring", O.relief_spring(), "top", "plunger", "sp"); a.add("rplug", O.relief_plug(), "seat", "body", "relp-cs"); a.cs("back", "body"); a.cs("suction", "body"); a.cs("bolt", "cover", "b-cs"); return a
O_PH = 90.0/(O.G_N + 1)                          # outer rotor at crank 0, rotor centres offset along +z
def sa_filter():
    a = Asm("sa-oil-filter", "EB35-0610", "Oil filter assembly"); a.fix("can", O.filter_can()); a.add("gasket", O.filter_gasket(), "f", "can", "f"); a.add("element", O.filter_element(), "f", "can", "f"); a.cs("f", "can"); return a
def oil(a, block="block", cap2="block"):
    a.add("oilpump", sa_oil_pump(), "back", block, "front"); a.add("opb", bolt(6, 28), "seat", "oilpump", "bolt"); a.follow("opbp", "opb", "oilpump/cover", "b")
    a.add("pickup", O.pickup(), "f", "oilpump", "suction"); a.add("pkb", bolt(6, 14), "seat", "pickup", "b-cs"); a.follow("pkbp", "pkb", "pickup", "b"); a.add("pks", bolt(6, 12), "seat", "pickup", "stay")
    a.add("nipple", O.nipple(), "f", block, "filter"); a.add("filter", sa_filter(), "f", block, "filter")
def sa_water_pump():
    a = Asm("sa-water-pump", "EB35-0500", "Water pump assembly"); h = C.pump_housing(); a.fix("housing", h); a.add("gasket", C.pump_gasket(), "front", "housing", "back"); a.add("bearing", C.pump_bearing(), "f", "housing", "bf"); a.add("seal", C.pump_seal(), "f", "housing", "ax")
    k = dict(form="revolute", angle="crank * 1.418"); sh = C.pump_shaft(); a.add("shaft", sh, "ax", "housing", "ax", **k)
    for i, p in (("impeller", C.impeller()), ("pulley", C.pump_pulley())): a.add(i, p, "ax", "shaft", "ax")
    a.cs("back", "gasket"); a.cs("bolt", "housing", "b-cs"); a.cs("neck", "housing", "neck-c"); return a
def sa_crossover():
    a = Asm("sa-crossover", "EB35-0510", "Coolant crossover assembly"); x = C.crossover(); a.fix("body", x); a.add("tstat", C.thermostat(), "rim", "body", "top"); a.add("outlet", C.outlet(), "face", "body", "top"); a.add("b", bolt(6, 14), "seat", "outlet", "b-cs"); a.follow("bp", "b", "outlet", "b")
    for k in ("inR", "inL"): a.cs(k, "body")
    a.cs("hR", "body", "hR-cs"); a.cs("hL", "body", "hL-cs"); a.cs("out", "outlet"); return a
def coolant(a, cover="cover", plate="backplate"):
    a.add("wpump", sa_water_pump(), "back", cover, "face"); a.add("wpb", bolt(6, 16), "seat", "wpump", "bolt"); a.follow("wpbp", "wpb", "wpump/housing", "b")
    a.add("crossover", sa_crossover(), "inR", "headR", "wout"); b = bolt(6, 16)
    for s in "RL": a.add(f"xb{s}", b, "seat", "crossover", f"h{s}"); a.follow(f"xbp{s}", f"xb{s}", "crossover/body", f"h{s}")
    a.add("cpipe", C.valley_pipe(), "fr", plate, "tun-c")
