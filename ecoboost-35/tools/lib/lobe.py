"""Cam lobe outline for a flat follower, as biarcs (ryucad sketches have lines and arcs, no splines)."""
import math
def outline(base, lift, half, step=6.5):
    """Loop [(x,y), ("A",cx,cy,x,y,ccw)...]; lift(phi) for cam angle phi deg off the peak, zero past half; peak on +y."""
    def P(phi):
        h = 1e-4; L = lift(phi); d = (lift(phi+h) - lift(phi-h))/(2*math.radians(h)); a = math.radians(phi)
        n, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); r = base + L
        return (r*n[0] + d*t[0], r*n[1] + d*t[1]), t           # contact point and tangent, peak on +x
    k = max(2, round(2*half/step)); ph = [-half + 2*half*i/k for i in range(k+1)]; arcs = []
    for a, b in zip(ph, ph[1:]): arcs += biarc(*P(a), *P(b))
    rot = lambda p: (-p[1], p[0])
    s0 = P(-half)[0]; out = [rot(s0)] + [("A", *rot(c), *rot(e), 1) for c, e in arcs]; out.append(("A", 0.0, 0.0, *rot(s0), 1))
    err = 0
    for i in range(400):
        p, _ = P(-half + 2*half*i/399); err = max(err, min(abs(math.dist(p, c) - math.dist(c, e)) for c, e in arcs))
    return out, err
def biarc(p0, t0, p1, t1):
    v = (p1[0]-p0[0], p1[1]-p0[1]); t = (t0[0]+t1[0], t0[1]+t1[1])
    vt = v[0]*t[0]+v[1]*t[1]; vv = v[0]**2+v[1]**2; den = 2*(1 - (t0[0]*t1[0]+t0[1]*t1[1]))
    d = (-vt + math.sqrt(vt*vt + den*vv))/den if den > 1e-12 else vv/(2*vt)
    q0 = (p0[0]+d*t0[0], p0[1]+d*t0[1]); q1 = (p1[0]-d*t1[0], p1[1]-d*t1[1]); m = ((q0[0]+q1[0])/2, (q0[1]+q1[1])/2)
    return [(_c(p0, t0, m), m), (_c(p1, t1, m), p1)]
def _c(p, t, m):
    n = (-t[1], t[0]); d = (m[0]-p[0], m[1]-p[1]); k = (d[0]**2+d[1]**2)/(2*(d[0]*n[0]+d[1]*n[1])); return (p[0]+k*n[0], p[1]+k*n[1])
