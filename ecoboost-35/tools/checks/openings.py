"""Openings that should be open: for points listed on planar faces, the mesh of the part must leave the point uncovered.
Finds cores that stop flush with a face, which leave the opening partly covered though ryucad reports ok."""
import os, sys
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib")]
from interfaces import *
import numpy as np
def ring(fr, r, k=12): return [fr.pt((.8*r*math.cos(2*math.pi*i/k + .1), .8*r*math.sin(2*math.pi*i/k + .1), 0)) for i in range(k)]
def covered(T, pts, z, tol=.02):
    """Points covered by a triangle lying in the plane through them with normal z."""
    z = np.array(z); out = 0; N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); L = np.linalg.norm(N, axis=1) + 1e-12
    for p in pts:
        d = np.abs((T - np.array(p)) @ z).max(axis=1); F = T[(d < tol) & (np.abs(N @ z)/L > .99)]
        if not len(F): continue
        c = [np.cross(F[:, (i+1) % 3]-F[:, i], np.array(p)-F[:, i]) @ z for i in range(3)]; c = np.array(c)
        out += bool(((c >= 0).all(0) | (c <= 0).all(0)).any())
    return out
def openings(pid):
    P = pid[-1].upper(); O = []
    if pid.startswith("head-") and pid[5:] in "rl":
        s = SGN[P]
        for k in "ie":
            q, h = PORT_EXIT[k]
            for c, i, x in valves(P, k): O.append((f"port {k}{c}{i}", Frame((x, s*q, h), (0, 1, 0)), PORT_R[k]))
        D = lambda x, y: Frame((x, y, 0), (0, 0, 1))
        O += [(f"coolant {i}{e}", D(x, 21*e), 4.5) for i, x in enumerate(bolt_rows(P)[1:3]) for e in (1, -1)] + [("bleed", D(bx(P)[0]-54.6, 0), 3), ("oil", D(hf_x(P), s*HF_Q), 2.5), ("water out", Frame((XH, s*WOUT[0], WOUT[1]), (1, 0, 0)), WOUT[2])]
    if pid == "block":
        for b in "RL":
            f = bank_frame(b); s = SGN[b]; z = f.z
            for c, x in zip("123", bx(b)): O += [(f"jacket {b}{c}{a}", Frame(f.pt((x + 54.6*math.cos(math.radians(a)), 54.6*math.sin(math.radians(a)), deck)), z), 2.5) for a in (70, 110, 250, 290)]
            O += [(f"head oil {b}", Frame(f.pt((hf_x(b), s*HF_Q, deck)), z), 2.5), (f"coolant in {b}", Frame(f.pt((XF, -s*CP[0], CP[1])), (1, 0, 0)), CP[2]), (f"turbo feed {b}", Frame((TURBO_FEED[b][0], -s*TURBO_FEED[b][1], TURBO_FEED[b][2]), (0, 1, 0)), 5), (f"turbo drain {b}", Frame((DRN[0], -s*SKIRT_Y, DRN[1]), (0, 1, 0)), 6)]
        O.append(("pump feed", Frame((XF, *PUMP_OUT), (1, 0, 0)), 5))
    return O
if __name__ == "__main__":
    c = connect()
    for pid in sys.argv[1:] or ["head-r", "head-l", "block"]:
        T = stl(c, pid); bad = [(n_, covered(T, ring(f, r), f.z)) for n_, f, r in openings(pid)]; print(pid, len(bad), "openings, covered:", [x for x in bad if x[1]])
