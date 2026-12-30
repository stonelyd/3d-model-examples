"""Derived geometry every part reads: frames, positions and shared interfaces.

Engine frame: X rearward (front main centre at 0), Z up, crank axis = X. Right bank (cylinders 1-3) at +Y.
Crank turns positive about +X (clockwise seen from the front). Bank frame: x along the crank, z up the bore axis,
y across; q = s*y is distance toward the valley, h = z - deck - gasket is height above the head's face."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from spec import *
from kit import *

R = stroke / 2
XF, XR = -28.0, 346.0                       # block, head: front and rear faces
XH = 354.0                                  # rear face of the heads
MAINS = [0.0, 106.0, 212.0, 318.0]
CYL_X = {k + 1: 53 + 106 * (k % 3) + (-15.5 if k < 3 else 15.5) for k in range(6)}
BANK = {k: ("R" if k <= 3 else "L") for k in range(1, 7)}
SGN = {"R": -1, "L": 1}                     # y = SGN*q in the bank frame
def bank_frame(b):                          # bank frame in the engine frame
    a = -30.0 if b == "R" else 30.0
    return Frame((0, 0, 0), rotx((0, 0, 1), a), (1, 0, 0))
def head_frame(b): return bank_frame(b) * Frame((0, 0, deck + gasket_t))
# crankpin angles at crank 0 (angle about +X from +Z) and firing angles
FIRE = {c: 120.0 * i for i, c in enumerate(firing)}
PIN = {c: ((-30.0 if c <= 3 else 30.0) - FIRE[c]) % 360 for c in range(1, 7)}
def pin_yz(c, ang=0): v = rotx((0, 0, R), PIN[c] + ang); return v[1], v[2]
def piston_h(c, crank):
    """Wrist pin height up the bore axis."""
    t = math.radians(crank - FIRE[c]); return R*math.cos(t) + math.sqrt(rod_len**2 - (R*math.sin(t))**2)

# ---- valves, in (q, h) of a bank
TA = math.tan(math.radians(valve_ang)); SA, CA = math.sin(math.radians(valve_ang)), math.cos(math.radians(valve_ang))
HR = 1.0 + bore/2*TA                        # roof ridge above the head face (1 mm wall at the bore edge)
def face_pt(q): return (q, HR - abs(q)*TA)
def _cam(q, L, sgn):
    f = face_pt(q); k = L + bucket_t + lash + base_r
    return (f[0] + sgn*SA*k, f[1] + CA*k)
cam_i = _cam(q_i, valve_i_l, 1)
def _solve():
    lo, hi = -26.0, -14.0
    for _ in range(80):
        m = (lo+hi)/2; c = _cam(m, valve_e_l, -1); d = math.dist(c, cam_i)
        if d > cam_c: lo = m
        else: hi = m
    return m
q_e = _solve(); cam_e = _cam(q_e, valve_e_l, -1)
VALVE = {"i": dict(q=q_i, x=vx_i, d=valve_i_d, L=valve_i_l, lift=lift_i, cl=cl_i, cam=cam_i, t=(SA, CA)),
         "e": dict(q=q_e, x=vx_e, d=valve_e_d, L=valve_e_l, lift=lift_e, cl=cl_e, cam=cam_e, t=(-SA, CA))}
def lift_cam(kind, th):
    """Cam lift at crank angle th past the lobe's peak."""
    w = min(1.0, abs(th) / (dur/2)); return VALVE[kind]["lift"] * (1-w*w)**2 * (1+cam_a*w*w)
def valve_lift(kind, cyl, crank):
    th = (crank - FIRE[cyl] - VALVE[kind]["cl"] + 360) % 720 - 360
    return max(0.0, lift_cam(kind, th) - lash + film)


# ---- block interfaces (engine frame unless said)
QV, QO = 70.0, 64.0                         # bank half widths: valley side, outer side
def bx(b): return [CYL_X[k] for k in ((1, 2, 3) if b == "R" else (4, 5, 6))]
def bolt_rows(b): return [bx(b)[0] - 53 + 106*i for i in range(4)]
HB_Q = 47.0                                 # head bolt rows, q = +-47
HB = {b: [(x, SGN[b]*q) for x in bolt_rows(b) for q in (HB_Q, -HB_Q)] for b in "RL"}
JR_IN, JR_OUT, J_BOT = 51.25, 58.0, 147.0   # block jacket radii, bottom (height up the bore axis)
LINER_BOT = 95.0
R_MAIN = main_d/2; R_MB = R_MAIN + oil_gap + main_shell     # main journal, main housing bore
R_ROD = rodj_d/2; R_RB = R_ROD + oil_gap + rod_shell
RAIL_Z, RAIL_Y, SKIRT_Y, CASE_R, CAP_Y = -72.0, 114.0, 104.0, 93.0, 84.0
MB_IN, MB_OUT, SB_Z = 47.0, 71.0, -24.0     # main bolts: inner and outer rows, side bolt height
PAN_X0, PAN_X1 = -84.0, 358.0
PAN_BLOCK = [(x, y) for x in (-10, 60, 130, 200, 270, 330) for y in (-106.0, 106.0)]
PAN_COVER = [(-74.0, -60.0), (-74.0, 60.0), (-47.0, -106.0), (-47.0, 106.0)]
PAN_REAR = [(352.0, -60.0), (352.0, 60.0)]
GAL = (0.0, 122.0, 6.5)                     # main gallery y, z, r
HF_Q = 61.0                                 # head oil feed, q; x = first cylinder + 53
def hf_x(b): return bx(b)[0] + 51.6           # midway between a rail bolt and a manifold bolt
CP = (28.0, 205.0, 8.0)                     # coolant port in the block front: lateral outward, height, r
FILT = (14.0, -118.0, 20.0)                 # oil filter pad centre
PUMP_OUT = (-97.0, -10.0)                   # oil pump delivery at the block front face, y z
PUMP_B = [(62.0, 12.0), (-60.0, 20.0), (94.0, -32.0), (-95.0, -34.0)]   # oil pump bolts, y z
TURBO_FEED = {b: (bx(b)[0] + 159.0, 104.0, 45.0) for b in "RL"}     # x, |y|, z of the turbo oil feed ports: in the gap between two bores
DRN = (236.0, -44.0)                          # turbo oil drain ports in the skirt: x, z
ALT_B = [(22.0, -38.0), (65.0, -38.0), (40.0, 24.0)]            # alternator bracket bolts on the right skirt pad: x, z
STM_B = [(284.0, 4.0), (328.0, 4.0)]            # starter bolts on the left skirt pad: x, z
TENS_B = (-78.0, 58.0)                       # belt tensioner boss on the front cover: y, z
RAIL_H, MAN_H = 22.0, 36.0                    # fuel rail and manifold bolts enter the intake face here (h); both are vertical in the engine
def rail_x(b): return [x + 53 - 8.5 for x in bx(b)]
def man_x(b): return [bx(b)[0] - 46.5] + [x + 53 + 6.5 for x in bx(b)]
def valley_pt(b, x, h, d=0.0): return head_frame(b).pt((x, SGN[b]*(QV + d), h))   # a point on (or d off) the intake face
AX = lambda o: Frame(o, (1, 0, 0), (0, 1, 0))   # sketch in (y, z), extrude along +X
def BX(b, x0): f = bank_frame(b); return Frame((x0, 0, 0), (1, 0, 0), f.y)   # sketch in bank (y, h)
def HX(b, x0): f = head_frame(b); return Frame(f.pt((x0, 0, 0)), (1, 0, 0), f.y)
REAR_BOLTS = [(-94.0, -50.0), (94.0, -50.0), (-94.0, 20.0), (94.0, 20.0), (-40.0, 62.0), (40.0, 62.0)]

# ---- head, bank frame above the head face: q toward the valley, h up
H_RAIL, H_FLOOR, H_BOLT = 104.0, 100.0, 62.0        # cover rail, cam gallery floor, head bolt seat
RAIL_I, RAIL_E = (78.0, 90.0), (83.0, 95.0)         # rail inner and outer |q|, intake and exhaust side
S_SPRING, S_SEAT, S_THROAT = 50.0, 7.0, 6.9         # along a valve axis from its face
SEAT_ID = {"i": 15.5, "e": 12.5}; PORT_R = {"i": 14.5, "e": 11.5}
PORT_EXIT = {"i": (70.0, 45.0), "e": (-64.0, 31.0)}
FP_X = 300.0                                        # fuel pump lobe, right intake cam
CAP_B = 22.0                                        # cam cap bolts off the cam centre
FRONT_J = -16.0                                     # front cam journal x
PLUG_Q, PLUG_H = -2.5, 32.0                         # spark plug axis and seat
INJ = ((43.5, 4.6), (70.0, 13.2))                   # injector axis: tip, and where it leaves the head
OILG_I, OILG_E, OILG_H = 62.0, -72.0, 92.0          # head oil galleries
def cross_x(b): return 328.0 if b == "R" else -6.0
J_X = lambda b: [FRONT_J] + bx(b)
STUD_X, STUD_H = {"i": 46.0, "e": 42.0}, 32.0                         # manifold fasteners beside each cylinder
WOUT = (0.0, 34.0, 8.0)                             # coolant outlet in the head's rear face: q, h, r
def vt(k, s): v = VALVE[k]; f = face_pt(v["q"]); return (f[0] + s*v["t"][0], f[1] + s*v["t"][1])
def vframe(b, k, x):                                # valve frame in head coordinates: z up the stem from the face
    s = SGN[b]; q, h = vt(k, 0); return Frame((x, s*q, h), (0, s*VALVE[k]["t"][0], VALVE[k]["t"][1]), (1, 0, 0))
def valves(b, k): return [(c, i, x0 + d*VALVE[k]["x"]) for c, x0 in zip((1, 2, 3) if b == "R" else (4, 5, 6), bx(b)) for i, d in ((1, -1), (2, 1))]
def HP(b): return lambda x, q, h: (x, SGN[b]*q, h)  # head coordinates from x, q, h
COVER_X = {"R": (6.0, 90.5, 196.5, 292.0, 334.0), "L": (8.0, 121.5, 227.5, 332.0)}
COVER_BOLTS = {b: [(x, q) for x in COVER_X[b] for q in (84.0, -89.0)] for b in "RL"}

# ---- timing drive, engine (y, z) plane
from chain import Path
def pitch_r(p, z): return p/2/math.sin(math.pi/z)
X_SEC, X_PRI = -40.0, -54.0
RC, RCAM, RSEC = pitch_r(p_prim, z_crank), pitch_r(p_prim, z_cam), pitch_r(p_sec, z_sec)
def cam_yz(b, k): return head_frame(b).pt((0, SGN[b]*VALVE[k]["cam"][0], VALVE[k]["cam"][1]))[1:]
SHOE_R, N_PRI, N_SEC = 260.0, 156, 72
def _prim(off):
    c = cam_yz("R", "i"); a = math.atan2(c[1], c[0]); k = SHOE_R + (RC + RCAM)/2 - off; o = (c[0]/2 + math.sin(a)*k, c[1]/2 - math.cos(a)*k)
    return Path([(0, 0, RC, 1), (*o, SHOE_R, -1), (*c, RCAM, 1), (*cam_yz("L", "i"), RCAM, 1)], p_prim), o
def _fit():
    lo, hi = 20.0, 60.0
    for _ in range(60):
        m = (lo + hi)/2
        if _prim(m)[0].L < N_PRI*p_prim: lo = m
        else: hi = m
    return m
PRIM, SHOE_C = _prim(_fit())
def sec_path(b):                                     # counterclockwise: the rightmost sprocket first
    c = sorted([cam_yz(b, "i"), cam_yz(b, "e")]); return Path([(*c[1], RSEC, 1), (*c[0], RSEC, 1)], p_sec)
SEC = {b: sec_path(b) for b in "RL"}
def gap_phase(path, seg_circle, off=0.0):
    """Angle of a roller on a sprocket's arc at crank 0: the sprocket's gap must point there."""
    for g in path.segs:
        if g[0] == "A" and math.dist(g[3:5], seg_circle) < 1e-6: return g[6] + (math.ceil((g[1] - off)/path.p)*path.p + off - g[1])*g[7]

def FY(x): return Frame((x, 0, 0), (-1, 0, 0), (0, 1, 0))      # looking at a front face: sketch x = +Y, sketch y = -Z
PL = 6.0; X_PL = XF - PL                             # timing backplate thickness, front face
X_CI, X_CO = -79.0, -84.0                            # front cover: inside and outside of its front wall
def cp_yz(b): o, h, r = CP; f = bank_frame(b); p_ = f.pt((0, -SGN[b]*o, h)); return p_[1], p_[2]
def _tan(px, py, cx, cy, r, side_):
    d = math.hypot(cx-px, cy-py); a = math.atan2(cy-py, cx-px) + side_*math.asin(r/d); L = math.sqrt(d*d - r*r); return px + L*math.cos(a), py + L*math.sin(a)
def front_outline(o=0.0, bot=RAIL_Z):
    """Timing cover outline, inset by o."""
    e, i = cam_yz("R", "e"), cam_yz("R", "i"); re, ri = 53.0 - o, 65.0 - o; v = (116.0 - o, 46.0 + .33*o); t0 = _tan(*v, *e, re, -1)
    d = (i[0]-e[0], i[1]-e[1]); L = math.hypot(*d); a = math.atan2(d[1], d[0]) - math.acos((re - ri)/L); n_ = (math.cos(a), math.sin(a))
    if n_[1] < 0: a = math.atan2(d[1], d[0]) + math.acos((re - ri)/L); n_ = (math.cos(a), math.sin(a))
    P1, P2 = (e[0] + re*n_[0], e[1] + re*n_[1]), (i[0] + ri*n_[0], i[1] + ri*n_[1]); top = (i[0], i[1] + ri); m = lambda p: (-p[0], p[1])
    return [(-v[0], bot), (v[0], bot), v, t0, ("A", *e, *P1, 1), P2, ("A", *i, *top, 1), m(top), ("A", -i[0], i[1], *m(P2), 1), m(P1), ("A", -e[0], e[1], *m(t0), 1), m(v)]
PLATE_BOLTS = [head_frame(b).pt((0, SGN[b]*q, h))[1:] for b in "RL" for q, h in ((22, 72), (59, 30), (-57, 30))] + [(50.0, 75.0), (-50.0, 75.0)]
def along(loop, k, skip0, skip1):
    """k points evenly spaced along a loop from its second point on, leaving out the first and last bits."""
    P = []; prev = end_of(loop[1])
    for sg in loop[2:] + [loop[0]]:
        e = end_of(sg)
        if sg[0] == "A":
            c = sg[1:3]; r = math.dist(c, e); a0 = math.atan2(prev[1]-c[1], prev[0]-c[0]); d = (math.atan2(e[1]-c[1], e[0]-c[0]) - a0) % (2*math.pi)
            P += [(c[0] + r*math.cos(a0 + d*i/200), c[1] + r*math.sin(a0 + d*i/200)) for i in range(200)]
        else: P += [(prev[0] + (e[0]-prev[0])*i/200, prev[1] + (e[1]-prev[1])*i/200) for i in range(200)]
        prev = e
    P.append(prev); L = [0]
    for u, v in zip(P, P[1:]): L.append(L[-1] + math.dist(u, v))
    out = []
    for i in range(k):
        t = skip0 + (L[-1] - skip0 - skip1)*i/(k-1); j = max(0, next(m for m, x in enumerate(L) if x >= t) - 1); f = (t - L[j])/(L[j+1] - L[j]); out.append((P[j][0] + f*(P[j+1][0]-P[j][0]), P[j][1] + f*(P[j+1][1]-P[j][1])))
    return out
COVER_PTS = along(front_outline(-7.4), 22, 14, 14)
TUN = (0.0, 215.0, 13.0)                         # coolant return tunnel through the timing cover: y, z, r
WP = (0.0, 150.0)                                # water pump axis y, z
WP_BOLTS = [(s*y, z) for s in (1, -1) for y, z in ((118, 180), (145, 148), (52, 114), (40, 232))]
PUL = (78.0, -152.0, -126.0)                     # crank pulley r, belt grooves front and rear x
ARM = dict(r0=246.0, r1=SHOE_R - 3.35, a0=135.0, a1=167.0, piv=131.0, pr=243.5)
def shoe_pt(r, a): return SHOE_C[0] + r*math.cos(math.radians(a)), SHOE_C[1] + r*math.sin(math.radians(a))
if __name__ == "__main__":
    print("deck", deck, "HR", HR, "q_e", q_e, "cams", cam_i, cam_e, "spacing", math.dist(cam_i, cam_e))
    print("PIN", PIN, "CYL_X", CYL_X)
    for b in "RL":
        f = head_frame(b); s = SGN[b]
        print(b, "cam_i", [round(c, 2) for c in f.pt((0, s*cam_i[0], cam_i[1]))], "cam_e", [round(c, 2) for c in f.pt((0, s*cam_e[0], cam_e[1]))])
    print("primary", PRIM.L/p_prim, [round(g[2], 1) for g in PRIM.segs], "shoe", SHOE_C, "secondary", {b: SEC[b].L/p_sec for b in "RL"})
