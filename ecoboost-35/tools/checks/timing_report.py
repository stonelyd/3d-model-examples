"""Valve events, ratio and firing order from the poses ryucad solved (checks/results/function-timing.json)."""
import os, sys, json, math
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib")]
from interfaces import *
D = json.load(open(os.path.join(R_, "checks", "results", "function-timing.json"))); N = len(D); ST = D[1]["crank"] - D[0]["crank"]
print(f"{N} crank angles, every {ST:g} deg, 0 to {D[-1]['crank']:g}")
def ang(v): return math.degrees(math.atan2(v[2], v[1])) if abs(v[0]) < .5 else 0
cr = [ang(d["x"]["crank"]) for d in D]
for k in sorted(D[0]["x"]):
    a = [ang(d["x"][k]) for d in D]; t = sum((q - p + 180) % 360 - 180 for p, q in zip(a, a[1:])); print(f"  {k}: turns {t:.3f} deg while the crank parameter goes {D[-1]['crank']:.0f} deg, ratio {D[-1]['crank']/t if t else float("nan"):.6f}")
print("cyl  piston TDC (firing)  piston TDC (overlap)  stroke mm   exh opens closes peak  lift   int opens closes peak  lift")
order = []
for c in range(1, 7):
    b = BANK[c]; ax = bank_frame(b).z; h = [dot(d["z"][f"piston{c}"], ax) for d in D]; tops = [D[i]["crank"] for i in range(N) if h[i] >= max(h) - 1e-3]; ev = {}
    for k in "ei":
        f = head_frame(b)*vframe(b, k, 0); s = [dot(d["z"][f"valve-{k}{c}1"], f.z) for d in D]; L = [max(s) - v for v in s]; pk = max(range(N), key=lambda i: L[i]); w = L[pk]
        # parabola through the peak for its angle; openings interpolated at 1 mm lift
        y0, y1, y2 = L[pk-1], L[pk], L[(pk+1) % N]; p = D[pk]["crank"] + ST*(y0 - y2)/(2*(y0 - 2*y1 + y2)); o = cl = None
        for i in range(N):
            u, v = L[i-1], L[i]
            if u < 1 <= v: o = (D[i]["crank"] - ST + ST*(1-u)/(v-u)) % 720
            if u >= 1 > v: cl = (D[i]["crank"] - ST + ST*(u-1)/(u-v)) % 720
        ev[k] = (o, cl, p % 720, w)
    fire = next(t for t in tops if abs((t - ev["i"][2]) % 720 - 360) < 200 and min(abs((t - ev["e"][2]) % 720), 720 - abs((t - ev["e"][2]) % 720)) > 200); order.append((fire, c)); ov = [t for t in tops if t != fire]
    print(f"{c}    {fire:5.0f}                {ov[0]:5.0f}               {max(h)-min(h):7.3f}   " + "   ".join("%6.1f %6.1f %6.1f %6.3f" % ev[k] for k in "ei"))
print("firing order from the poses:", "-".join(str(c) for _, c in sorted(order)), " spec:", "-".join(map(str, firing)), " intervals", [round(b - a) for (a, _), (b, _) in zip(sorted(order), sorted(order)[1:])])
print("events at 1 mm lift, crank degrees; intake peak after overlap TDC", cl_i - 360 if cl_i > 180 else cl_i, "design")
f = os.path.join(R_, "checks", "results", "function-pv.json")
if os.path.exists(f):
    E = json.load(open(f)); best = {}
    for d in E:
        for v, g in d["pv"].items():
            if v not in best or g < best[v][0]: best[v] = (g, d["crank"])
    print("piston-to-valve, ryucad clearance:", {k: (round(a, 3), b) for k, (a, b) in sorted(best.items())}, "over", E[0]["crank"], "to", E[-1]["crank"])
