"""Chain paths in the engine's (y, z) plane: signed circles joined by common tangents, with each roller's place as a ryucad expression of the crank angle."""
import math
class Path:
    """circles [(y, z, r, sign, k)]: sign +1 when the loop runs counterclockwise round it, k pitches per radian on it (None: arc length)."""
    def __init__(s, circles, pitch):
        s.p = pitch; m = len(circles); T = []
        for i in range(m):
            (x0, y0, r0, s0), (x1, y1, r1, s1) = circles[i][:4], circles[(i+1) % m][:4]
            d = math.hypot(x1-x0, y1-y0); a = math.atan2(y1-y0, x1-x0); q0, q1 = s0*r0, s1*r1
            b = math.asin((q0 - q1)/d) * -1                          # direction u with n = right of u: c + q n on both circles
            u = a - b*1.0; ok = None
            for cand in (a + math.asin((q0-q1)/d), a - math.asin((q0-q1)/d)):
                n = (math.sin(cand), -math.cos(cand)); P0 = (x0+q0*n[0], y0+q0*n[1]); P1 = (x1+q1*n[0], y1+q1*n[1])
                if abs((P1[0]-P0[0])*n[0] + (P1[1]-P0[1])*n[1]) < 1e-7: ok = (cand, P0, P1)
            T.append(ok)
        s.segs = []; at = 0.0
        for i in range(m):
            x, y, r, sg = circles[i][:4]; cin, cout = T[i-1], T[i]
            a0 = math.atan2(cin[2][1]-y, cin[2][0]-x); da = ((cout[0] - cin[0])*sg) % (2*math.pi); da = 0 if da > 2*math.pi - 1e-9 else da
            chord = 2*math.asin(s.p/2/r) / s.p                       # radians of this circle for a mm of chain counted in pitches
            L = da/chord; s.segs.append(("A", at, L, x, y, r, a0, sg*chord)); at += L
            L = math.dist(cout[1], cout[2]); s.segs.append(("L", at, L, *cout[1], math.cos(cout[0]), math.sin(cout[0]))); at += L
        s.L = at
    def pt(s, t):
        t %= s.L
        for g in s.segs:
            if t <= g[1] + g[2] + 1e-9:
                d = max(0, t - g[1])
                if g[0] == "L": return g[3] + d*g[5], g[4] + d*g[6]
                a = g[6] + d*g[7]; return g[3] + g[5]*math.cos(a), g[4] + g[5]*math.sin(a)
    def exprs(s, t):
        """(y, z) as text in mm for a chain coordinate expression t (a plain number of mm already wrapped to 0..L)."""
        f = lambda v: f"{v:.9f}"; Y, Z = s.segs[0][3] + s.segs[0][5]*math.cos(s.segs[0][6]), s.segs[0][4] + s.segs[0][5]*math.sin(s.segs[0][6]); ey, ez = [f(Y)], [f(Z)]
        for g in s.segs:
            if g[2] < 1e-9: continue
            d = f"max(0, min({f(g[2])}, {t} - {f(g[1])}))"
            if g[0] == "L": ey.append(f"({f(g[5])}) * {d}"); ez.append(f"({f(g[6])}) * {d}")
            else:
                a = f"(({f(g[6])} + ({f(g[7])}) * {d}) * 1 rad)"
                ey.append(f"{f(g[5])} * (cos{a} - ({f(math.cos(g[6]))}))"); ez.append(f"{f(g[5])} * (sin{a} - ({f(math.sin(g[6]))}))")
        return " + ".join(ey), " + ".join(ez)
