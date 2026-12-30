"""Combustion chamber volume at firing TDC, valves shut (cylinder 1), and the piston bowl that gives the compression ratio."""
from interfaces import *
from parts import head as H, valvetrain as V, rotating as R, topend as E
def chamber():
    p = Part("chamber-c1", "EB35-T131", "Combustion chamber volume at TDC, cylinder 1", "Gas", "check volume"); x = bx("R")[0]; HRr = HR
    p.cyl("v", bore/2, HR + 13, (x, 0, -12)); roof = [(-50, -13), (50, -13), (50, HR - 50*TA), (0, HR), (-50, HR - 50*TA)]
    p.ext("rf", [roof], 100, AX((x - 50, 0, 0)), op="intersect"); s = SGN["R"]
    for k in "ie":
        for c, i, vx in valves("R", k):
            if c == 1: p.insert(f"v{k}{i}", f"valve-{k}", vframe("R", k, vx)); p.boolean(f"b{k}{i}", "subtract", f"v{k}{i}/body")
    p.insert("pl", "plug-spark-m12", Frame((x, s*PLUG_Q, PLUG_H))); p.boolean("bpl", "subtract", "pl/body")
    p.insert("pis", "piston", Frame((x, 0, -gasket_t - comp_h), (0, 0, 1), (-1, 0, 0))); p.boolean("bpi", "subtract", "pis/body"); return p
