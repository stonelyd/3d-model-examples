"""Material library of the project (handbook densities, kg/m3) and a colour for every part from its material."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from interfaces import *
# first keyword that a material's name holds decides: density, colour
RULES = [("Coolant", 1070, "#2fae66"), ("Engine oil", 850, "#d99a1c"), ("Exhaust gas", 1, "#d9572b"), ("Crankcase gas", 1, "#9b6fc4"), ("Air", 1, "#4c9be8"), ("Gas", 1, "#d9572b"),
    ("AL-380 / copper / steel", 4500, "#b9bec4"), ("AL-380 / spring", 3600, "#b9bec4"), ("Steel / AL-380 / copper", 5500, "#7d838b"), ("Aluminium core", 1900, "#33373c"), ("PA66 / bearing", 3000, "#33373c"), ("PA66", 1400, "#2f3338"), ("PBT / copper", 2500, "#2f3338"), ("PPS", 1650, "#33373c"),
    ("Silicone rubber", 1200, "#3b5f8f"), ("Silicone", 1250, "#274b7a"), ("EPDM", 1200, "#202326"), ("NBR", 1250, "#24272b"), ("Natural rubber / steel", 2500, "#24272b"), ("Cellulose", 900, "#d8c48f"),
    ("FKM", 4000, "#5b4636"), ("Leaded bronze", 8900, "#b98b45"), ("Bronze", 8700, "#b98b45"), ("CuSn8", 8800, "#b98b45"), ("Brass", 7900, "#c0a050"), ("Al-Sn", 7000, "#c2b9a5"), ("SiC", 4000, "#4a4d52"), ("alumina", 6000, "#e4e2da"),
    ("Cobalt", 8400, "#8d8f96"), ("Inconel", 7910, "#a08f7c"), ("D5S", 7600, "#7a6a5e"), ("Ductile iron", 7100, "#6a6d72"), ("Grey iron", 7150, "#66696e"), ("Chilled iron", 7200, "#7d8187"), ("Cast iron", 7200, "#6a6d72"),
    ("Stainless 321", 7900, "#b89a78"), ("Stainless 409", 7700, "#a9917a"), ("Stainless", 7900, "#b7bbc0"), ("ADC12", 2740, "#c9ced3"), ("AL-", 2700, "#d0d4d8"), ("Alum", 2700, "#c4cad0"),
    ("nitrided", 7850, "#747b84"), ("12.9", 7850, "#3f444a"), ("10.9", 7850, "#4a5057"), ("Spring steel", 7850, "#5f7388"), ("Sintered", 6900, "#8a8580"), ("Bearing steel", 7800, "#9aa1a9"), ("Steel", 7850, "#8a919a")]
def rule(m): return next((r for r in RULES if r[0].lower() in m.lower()), None)
if __name__ == "__main__":
    c = connect(); parts = {}
    import re, json
    for d in sorted(os.listdir(os.path.join(CAD, "parts"))):
        for f in os.listdir(os.path.join(CAD, "parts", d)):
            if f.endswith(".json"):
                k = re.search(r'"material": *"([^"]*)"', open(os.path.join(CAD, "parts", d, f), encoding="utf8").read())
                if k: parts[d] = k.group(1); break
    ops = []
    for m in sorted(set(parts.values())):
        r = rule(m); 
        if not r: print("no rule", m); continue
        ops.append(ryucad.op("materials.set", name=m, density=f"{r[1]} kg/m^3", colour=r[2]))
    ops += [ryucad.op("appearance.set", entities=[p], material=True, **({"opacity": .55} if p.startswith("fluid-") else {})) for p in parts]
    a = c.batch(ops); print(len(ops), "ops", str(a)[:300])
