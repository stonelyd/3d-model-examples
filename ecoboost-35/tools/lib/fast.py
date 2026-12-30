"""Fasteners and other parts made from a size. Flange bolts: seat datum under the head, z out of the head."""
from kit import *
PITCH = {5: .8, 6: 1.0, 7: 1.0, 8: 1.25, 9: 1.25, 10: 1.5, 11: 1.5, 12: 1.75, 14: 1.5, 16: 2.0, 20: 1.5}
REG = {}; THIN = False      # THIN: shanks at 0.05 mm under the tap drill, for the alignment gauge (checks/gauge.py)
def bolt(d, L, thread=None, grade="Steel 10.9", number=None, name=None, head=None):
    """Hex flange bolt M d x L; thread length thread (from the tip). Modelled at major diameter."""
    pid = f"bolt-m{d}x{n(L).replace('.', 'p')}"
    if pid in REG: return REG[pid]
    af = {5: 8, 6: 8, 7: 10, 8: 10, 9: 12, 10: 13, 11: 15, 12: 16, 14: 18, 16: 21}[d]; fl = {5: 11, 6: 13, 7: 15, 8: 17, 9: 19, 10: 21, 11: 23, 12: 25, 14: 29, 16: 33}[d]
    if head: fl = head
    p = Part(pid, number or f"EB35-9{d:02d}{int(L):03d}", name or f"Bolt, hex flange, M{d}x{n(L)}", grade, "cold headed, rolled thread", "buy")
    h = d * 0.95; ds = (d - PITCH[d])/2 - .05 if THIN else d/2
    p.revz("body", [(0, -L), (ds-.6*PITCH[d], -L), (ds, -L+.6*PITCH[d]), (ds, 0), (fl/2, 0), (fl/2, 1.2), (af/2*1.02, 2.2), (0, 2.2)])
    r = af/2/math.cos(math.pi/6)
    p.ext("hex", [[(r*math.cos(math.pi*k/3), r*math.sin(math.pi*k/3)) for k in range(6)]], h-2.2+.5, Frame((0, 0, 1.7)), op="join")
    p.cs("seat", ID)
    p.d, p.L, p.thread = d, L, thread or min(L, 2*d+6); REG[pid] = p; return p
def tap(d, depth, drill=None):
    """Hole arguments for a tapped hole."""
    pt = PITCH[d]; return dict(spec=f"M{d}x{pt}-6H {n(depth)} DEEP, DRILL {n(drill or depth+3*pt)} DEEP 118DEG")
CLEAR = {5: 5.5, 6: 6.6, 7: 7.6, 8: 9.0, 9: 9.6, 10: 11.0, 11: 11.8, 12: 13.5, 14: 15.5, 16: 17.5}
