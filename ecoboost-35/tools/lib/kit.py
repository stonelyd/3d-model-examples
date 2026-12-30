"""Helpers over the ryucad Python client. Every length is mm, every angle degrees.

A Part collects features as part.ensure takes them. Edges and faces are chosen by a
query on `inspect`: that needs the solid as it stands, so `Part.pick` builds the part so
far in a scratch 'lab' project (same part and feature ids give the same entity names) and
the final list goes to the real project in one ensure.
"""
import json, math, os, shutil, sys, tempfile, time, hashlib
import ryucad

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAD = os.environ.get("EB35_CAD") or os.path.dirname(ROOT)      # the ryucad project; EB35_CAD builds into another folder
EXE = shutil.which("ryucad") or os.path.expanduser("~/.ryucad/bin/ryucad")
LAB = os.environ.get("EB35_LAB") or os.path.join(tempfile.gettempdir(), "eb35-lab")

_conn = {}
def connect(which="cad"):
    if which not in _conn:
        folder = CAD if which == "cad" else LAB
        if not os.path.exists(os.path.join(folder, "ryucad.json")):
            os.makedirs(folder, exist_ok=True)
            import subprocess
            subprocess.run([EXE, "-C", folder, "init", "--unit", "mm"], check=True, capture_output=True)
        _conn[which] = ryucad.connect(folder, as_="eb35")
    return _conn[which]

def n(v):
    """A number as ryucad text in mm."""
    if isinstance(v, str): return v
    s = f"{v:.12f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s
def mm(v): return v if isinstance(v, str) else n(v) + " mm"
def deg(v): return v if isinstance(v, str) else n(v) + " deg"

# ---- vectors
def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def mul(a, k): return tuple(x * k for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    k = norm(a); return tuple(x / k for x in a)
def perp(z):
    """Some unit vector across z: x when it can be."""
    c = (1, 0, 0) if abs(z[0]) < 0.9 * norm(z) else (0, 1, 0)
    z = unit(z); return unit(sub(c, mul(z, dot(c, z))))
def rotx(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0], c*v[1]-s*v[2], s*v[1]+c*v[2])

class Frame:
    """origin, z, x; world = o + x*X + y*Y + z*Z."""
    def __init__(s, o=(0, 0, 0), z=(0, 0, 1), x=None):
        s.o = tuple(float(c) for c in o); s.z = unit(z)
        x = perp(s.z) if x is None else x
        s.x = unit(sub(x, mul(s.z, dot(x, s.z)))); s.y = cross(s.z, s.x)
    def pt(s, p):
        p = tuple(p) + (0,) * (3 - len(p))
        return add(s.o, add(mul(s.x, p[0]), add(mul(s.y, p[1]), mul(s.z, p[2]))))
    def vec(s, p): return add(mul(s.x, p[0]), add(mul(s.y, p[1]), mul(s.z, p[2])))
    def inv(s, w):
        d = sub(w, s.o); return (dot(d, s.x), dot(d, s.y), dot(d, s.z))
    def ivec(s, w): return (dot(w, s.x), dot(w, s.y), dot(w, s.z))
    def __mul__(s, f): return Frame(s.pt(f.o), s.vec(f.z), s.vec(f.x))
    def inverse(s):
        return Frame(s.inv((0, 0, 0)), s.ivec((0, 0, 1)), s.ivec((1, 0, 0)))
    def json(s):
        return {"origin": [mm(c) for c in s.o], "z": [round(c, 15) for c in s.z], "x": [round(c, 15) for c in s.x]}
ID = Frame()

# ---- sketch loops: ("C",cx,cy,r) or [start, seg, seg...], seg = (x,y) line | ("A",cx,cy,x,y,ccw)
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def rrect(x0, y0, x1, y1, r):
    return [(x0+r, y0), (x1-r, y0), ("A", x1-r, y0+r, x1, y0+r, 1), (x1, y1-r), ("A", x1-r, y1-r, x1-r, y1, 1),
            (x0+r, y1), ("A", x0+r, y1-r, x0, y1-r, 1), (x0, y0+r), ("A", x0+r, y0+r, x0+r, y0, 1)]
def slot(x0, y0, x1, y1, r):
    dx, dy = unit((x1-x0, y1-y0)); nx, ny = -dy*r, dx*r
    return [(x0-nx, y0-ny), (x1-nx, y1-ny), ("A", x1, y1, x1+nx, y1+ny, 1), (x0+nx, y0+ny), ("A", x0, y0, x0-nx, y0-ny, 1)]
def end_of(seg): return seg[-3:-1] if seg[0] == "A" else seg
def hull(circles):
    """Convex outline round circles [(x,y,r)] given in counterclockwise order: outer tangents and arcs."""
    k = len(circles); tang = []
    for i in range(k):
        x0, y0, r0 = circles[i]; x1, y1, r1 = circles[(i+1) % k]
        dx, dy = x1-x0, y1-y0; d = math.hypot(dx, dy); a = math.atan2(dy, dx) - math.pi/2 + math.asin((r1-r0)/d) * -1
        a = math.atan2(dy, dx) - math.acos((r0-r1)/d)
        c, s = math.cos(a), math.sin(a)
        tang.append(((x0+r0*c, y0+r0*s), (x1+r1*c, y1+r1*s)))
    out = [tang[0][0]]
    for i in range(k):
        out.append(tang[i][1]); j = (i+1) % k; nxt = tang[j][0]
        x, y, r = circles[j]
        if math.dist(tang[i][1], nxt) > 1e-6: out.append(("A", x, y, nxt[0], nxt[1], 1))
    return out
def xform(loop, f):
    """Loop through a 2D point map (rigid; f(x,y)->(x,y)); keeps arc sense unless f mirrors."""
    a = f(0, 0); b = f(1, 0); c = f(0, 1)
    flip = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]) < 0
    if loop[0] == "C": return ("C", *f(loop[1], loop[2]), loop[3])
    out = []
    for s in loop:
        if s[0] == "A": out.append(("A", *f(s[1], s[2]), *f(s[3], s[4]), (0 if s[5] else 1) if flip else s[5]))
        else: out.append(f(*s))
    return out

def sketch_ops(loops, points=(), axis=None):
    ops = []; k = [0]
    def P(x, y, pid=None):
        k[0] += 1; pid = pid or f"v{k[0]}"
        ops.append({"op": "add", "type": "point", "id": pid, "at": [mm(x), mm(y)]}); return pid
    e = 0
    for loop in loops:
        if loop[0] == "C":
            c = P(loop[1], loop[2]); e += 1
            ops.append({"op": "add", "type": "circle", "id": f"e{e}", "center": c, "r": mm(loop[3])}); continue
        start = end_of(loop[0]); p0 = P(*start); prev, prevxy = p0, start
        segs = list(loop[1:])
        if math.dist(end_of(segs[-1]), start) > 1e-7: segs.append(start)
        for i, s in enumerate(segs):
            xy = end_of(s); last = i == len(segs) - 1
            if not last and math.dist(xy, prevxy) < 1e-7: continue
            q = p0 if last else P(*xy); e += 1
            if s[0] == "A":
                c = P(s[1], s[2]); a, b = (prev, q) if s[5] else (q, prev)
                ops.append({"op": "add", "type": "arc", "id": f"e{e}", "center": c, "start": a, "end": b})
            else: ops.append({"op": "add", "type": "line", "id": f"e{e}", "start": prev, "end": q})
            prev, prevxy = q, xy
    for i, p in enumerate(points): P(p[0], p[1], f"p{i+1}")
    if axis:
        a, b = P(*axis[0]), P(*axis[1])
        ops.append({"op": "add", "type": "line", "id": "axis", "start": a, "end": b, "construction": True})
    return ops

_REF = {"id", "targets", "tools", "sketch", "sections", "path", "segments", "features", "edges", "faces", "open", "neutral",
        "instances", "on", "from", "a", "b", "plane", "axis", "groups", "solids", "bodies", "tool", "solid"}
def low(f, key=None):
    """Feature with every id and reference lower case: ryucad ids take a-z, 0-9, _ and - only."""
    if isinstance(f, dict): return {k: (low(v, k) if isinstance(v, (dict, list)) or k in _REF else v) for k, v in f.items()}
    if isinstance(f, (list, tuple)): return [low(v, key) for v in f]
    return f.lower() if isinstance(f, str) and key in _REF else f

class Part:
    def __init__(s, pid, number, name, material, process="", make="make", **kw):
        s.id, s.number, s.name, s.material, s.process, s.make = pid, number, name, material, process, make
        s.F = []; s.founder = None; s.cs_frames = {}; s.holes = {}; s.params = kw.get("params")
    # -- plumbing
    def _add(s, fid, typ, op=None, target=None, **kw):
        f = {"id": fid, "type": typ, **kw}
        if op and op != "new":
            f["operation"] = op; t = target or s.founder
            f["targets"] = [t] if isinstance(t, str) else list(t)
        elif op == "new" and s.founder is None: s.founder = fid
        s.F.append(f); return fid
    def box(s, fid, size, o=(0, 0, 0), op="new", target=None, fr=None, align=None):
        f = Frame(o) if fr is None else fr
        kw = {"align": align} if align else {}
        return s._add(fid, "box", op, target, params=dict(zip("xyz", map(mm, size))), placement=f.json(), **kw)
    def cyl(s, fid, r, h, o=(0, 0, 0), z=(0, 0, 1), op="new", target=None):
        return s._add(fid, "cylinder", op, target, params={"radius": mm(r), "height": mm(h)}, placement=Frame(o, z).json())
    def cone(s, fid, r, r2, h, o=(0, 0, 0), z=(0, 0, 1), op="new", target=None):
        return s._add(fid, "cone", op, target, params={"radius": mm(r), "top_radius": mm(r2), "height": mm(h)}, placement=Frame(o, z).json())
    def sphere(s, fid, r, o=(0, 0, 0), op="new", target=None):
        return s._add(fid, "sphere", op, target, params={"radius": mm(r)}, placement=Frame(o).json())
    def torus(s, fid, R, r, o=(0, 0, 0), z=(0, 0, 1), op="new", target=None):
        return s._add(fid, "torus", op, target, params={"major_radius": mm(R), "minor_radius": mm(r)}, placement=Frame(o, z).json())
    def sketch(s, fid, loops, fr=ID, points=(), axis=None):
        s.F.append({"id": fid, "type": "sketch", "placement": fr.json(), "ops": sketch_ops(loops, points, axis)}); return fid
    def ext(s, fid, loops, h, fr=ID, op="new", target=None, sym=False, **kw):
        """Sketch and extrude along fr.z (from 0 to h, or -h/2..h/2)."""
        s.sketch(fid + "-sk", loops, fr)
        return s._add(fid, "extrude", op, target, sketch=fid + "-sk",
                      extent={"type": "symmetric" if sym else "blind", "length": mm(h)}, **kw)
    def rev(s, fid, loops, fr=ID, op="new", target=None, angle="full", axis=((0, 0), (0, 1))):
        """Revolve a profile (r, h) about the sketch's y axis; fr.y is the axis, fr.x the radius."""
        s.sketch(fid + "-sk", loops, fr, axis=axis)
        return s._add(fid, "revolve", op, target, sketch=fid + "-sk", axis="axis", angle=angle if angle == "full" else deg(angle))
    def revz(s, fid, prof, o=(0, 0, 0), z=(0, 0, 1), x=None, **kw):
        """Revolve [(r,h)...] about an axis through o along z."""
        f = Frame(o, z, x); return s.rev(fid, [prof] if prof[0] != "multi" else prof[1], Frame(o, cross(f.x, f.z), f.x), **kw)
    def loft(s, fid, sections, op="new", target=None, **kw):
        ids = []
        for i, (loops, fr) in enumerate(sections): ids.append(s.sketch(f"{fid}-s{i}", loops, fr))
        return s._add(fid, "loft", op, target, sections=ids, **kw)
    def tube(s, fid, pts, r, op="new", target=None, bend=None, section=None, x=None, segs=None, **kw):
        """Sweep a circle (or section loops) along a polyline with rounded corners. pts 3D; bend radius."""
        segs = segs or route(pts, bend or 1.5 * r)
        for i, (kind, d) in enumerate(segs):
            if kind == "L": s.sketch(f"{fid}-p{i}", [], Frame(d[0], perp(unit(sub(d[1], d[0]))), unit(sub(d[1], d[0]))))
            else: s.sketch(f"{fid}-p{i}", [], Frame(d["c"], d["z"], sub(d["a"], d["c"])))
            ops = s.F[-1]["ops"]
            if kind == "L":
                L = norm(sub(d[1], d[0]))
                ops += [{"op": "add", "type": "point", "id": "a", "at": ["0 mm", "0 mm"]}, {"op": "add", "type": "point", "id": "b", "at": [mm(L), "0 mm"]},
                        {"op": "add", "type": "line", "id": "l", "start": "a", "end": "b"}]
            else:
                R, t = d["r"], d["t"]
                ops += [{"op": "add", "type": "point", "id": "c", "at": ["0 mm", "0 mm"]}, {"op": "add", "type": "point", "id": "a", "at": [mm(R), "0 mm"]},
                        {"op": "add", "type": "point", "id": "b", "at": [mm(R*math.cos(t)), mm(R*math.sin(t))]},
                        {"op": "add", "type": "arc", "id": "l", "center": "c", "start": "a", "end": "b"}]
        s._add(fid + "-path", "path", segments=[f"{s.id}/{fid}-p{i}/l" for i in range(len(segs))])
        d0 = unit(sub(pts[1], pts[0]))
        s.sketch(fid + "-sk", section or [("C", 0, 0, r)], Frame(pts[0], d0, x))
        return s._add(fid, "sweep", op, target, sketch=fid + "-sk", path=f"{s.id}/{fid}-path", **kw)
    def hole(s, fid, pts, fr, target=None, cs=True, **kw):
        """Holes at 2D points of frame fr, drilled along -fr.z. Also records them and a datum at the first."""
        s.sketch(fid + "-sk", [], fr, points=pts)
        d = kw.get("depth")
        if isinstance(d, (int, float)) or (isinstance(d, str) and not d.startswith("through")): kw["depth"] = {"blind": mm(d)}
        t = target or s.founder
        s._add(fid, "hole", None, None, sketch=fid + "-sk", targets=[t] if isinstance(t, str) else t, **kw)
        s.holes[fid] = [fr.pt(p) for p in pts]
        if cs: s.cs(fid + "-cs", Frame(fr.pt(pts[0]), fr.z, fr.x))
        return fid
    def cs(s, fid, fr):
        X, Y, Z = fr.x, fr.y, fr.z; b = -math.asin(max(-1, min(1, X[2])))
        if abs(X[2]) > 1 - 1e-12: a, c = 0.0, math.atan2(Y[0] * (1 if X[2] < 0 else -1), Y[1])
        else: a, c = math.atan2(X[1], X[0]), math.atan2(Y[2], Z[2])
        rot = [{"about": k, "angle": f"{math.degrees(v):.12f} deg"} for k, v in (("z", a), ("y", b), ("x", c)) if abs(v) > 1e-13]
        f = {"id": fid, "type": "coordinate_system", "by": "offset", "from": "world"}
        if any(abs(c) > 1e-9 for c in fr.o) or not rot: f["translate"] = [mm(c) for c in fr.o]
        if rot: f["rotate"] = rot
        s.F.append(f); s.cs_frames[fid] = fr; return fid
    def boolean(s, fid, op, tools, target=None):
        s.F.append({"id": fid, "type": "boolean", "op": op, "targets": [target or s.founder], "tools": tools if isinstance(tools, list) else [tools]}); return fid
    def insert(s, fid, of, fr=ID): return s._add(fid, "insert", of=of, placement=fr.json())
    def pattern(s, fid, seeds, **kw): return s._add(fid, "pattern", features=seeds, **kw)
    def circ(s, fid, seeds, count, axis="z", angle=360): return s.pattern(fid, seeds, form="circular", axis=axis, count=count, angle=deg(angle))
    def mirror(s, fid, seeds, plane): return s.pattern(fid, seeds, form="mirror", plane=plane)
    # -- queries, resolved in the lab project
    def body(s, solid=None):
        cad = connect("lab"); s.push("lab", quiet=True)
        b = cad.call("inspect", part=s.id)["bodies"]
        for x in b:
            V = {v["name"]: tuple(1000 * c for c in (v.get("point") or v.get("point_m"))) for v in x.get("vertices", [])}
            for e in x["edges"]: e["_v"] = [V[k] for k in (e.get("start"), e.get("end")) if k in V]
        solid = (solid or s.founder).lower()
        return next((x for x in b if (x.get("solid") or x.get("key") or x.get("founder") or x.get("feature")) == solid), b[0])
    def edges(s, q, solid=None):
        r = [f"{s.id}/{(solid or s.founder).lower()}/{e['name']}" for e in s.body(solid)["edges"] if q(Ed(e))]
        if not r: raise SystemExit(f"{s.id}: edge query matched nothing")
        return r
    def faces(s, q, solid=None):
        r = [f"{s.id}/{(solid or s.founder).lower()}/{e['name']}" for e in s.body(solid)["faces"] if q(Fa(e))]
        if not r: raise SystemExit(f"{s.id}: face query matched nothing")
        return r
    def fillet(s, fid, r, q, solid=None):
        e = q if isinstance(q, list) else s.edges(q, solid)
        return s._add(fid, "fillet", groups=[{"radius": mm(r), "edges": e}])
    def chamfer(s, fid, d, q, solid=None):
        e = q if isinstance(q, list) else s.edges(q, solid)
        return s._add(fid, "chamfer", d=mm(d), edges=e)
    def try_(s, fn, *a, **k):
        """A blend that may refuse: kept when it builds, else dropped and noted."""
        m = len(s.F)
        try:
            fn(*a, **k); s.push("lab", quiet=True); return True
        except (SystemExit, ryucad.Error) as e:
            s.F = s.F[:m]; print(f"   ~ {s.id}: {a[0]} dropped: {str(e)[:200]}"); return False
    def op(s):
        props = {"number": s.number, "name": s.name, "material": s.material}
        d = dict(part=s.id, features=[low(f) for f in s.F])
        if s.params: d["params"] = s.params
        return ryucad.op("part.ensure", **d, props=props)
    def push(s, which="cad", quiet=False):
        t = time.time(); cad = connect(which)
        op = s.op()
        if which == "lab": op["params"].pop("props")
        a = cad.batch([op]); fails = failures(a)
        if fails: raise SystemExit(f"{s.id}: " + "; ".join(fails)[:1500])
        if not quiet: print(f"{s.id}: {a['parts'][s.id]['status']} {len(s.F)} features {time.time()-t:.1f}s", warn(a))
        return a

def failures(a):
    out = []
    for p in (a.get("rebuild") or {}).get("parts", []):
        if p.get("error"): out.append(f"{p.get('part')}: {json.dumps(p['error'])[:600]}")
        for f in p.get("features", []):
            if f.get("error"): out.append(f"{p.get('part')}/{f.get('id') or f.get('feature')}: {json.dumps(f['error'])[:600]}")
    return out
def warn(a):
    w = a.get("warnings") or []
    return ("WARN " + json.dumps(w)[:600]) if w else ""

class Ed:
    """An edge as inspect gives it, in mm."""
    def __init__(s, e):
        c = e["curve"]; s.raw = e; s.t = c["type"]; s.feature = e.get("origin", {}).get("feature")
        s.r = c.get("radius", 0) * 1000 if "radius" in c else None
        f = c.get("frame"); s.o = tuple(1000*v for v in (f["origin"] if f else c.get("origin", (0, 0, 0))))
        s.z = tuple(f["z"]) if f else None; s.dir = tuple(c["dir"]) if "dir" in c else None
        s.v = e.get("_v", []); s.faces = e.get("faces")
class Fa:
    def __init__(s, e):
        c = e["surface"]; s.raw = e; s.t = c["type"]; s.feature = e.get("origin", {}).get("feature"); s.entity = e.get("origin", {}).get("entity")
        s.r = c["radius"] * 1000 if "radius" in c else None
        f = c.get("frame"); s.o = tuple(1000*v for v in f["origin"]) if f else None; s.z = tuple(f["z"]) if f else None
def near(a, b, tol=1e-3): return abs(a - b) < tol

def route(pts, bend):
    """Polyline to alternating lines and arcs with the given corner radius (or a list of them)."""
    out = []; cur = pts[0]; m = len(pts)
    for i in range(1, m - 1):
        a, p, b = pts[i-1], pts[i], pts[i+1]
        u, v = unit(sub(p, a)), unit(sub(b, p)); ang = math.acos(max(-1, min(1, dot(u, v))))
        if ang < 1e-6: continue
        R = bend[i-1] if isinstance(bend, (list, tuple)) else bend
        t = R * math.tan(ang / 2)
        s0, s1 = sub(p, mul(u, t)), add(p, mul(v, t)); z = unit(cross(u, v)); c = add(s0, mul(cross(z, u), R))
        if norm(sub(s0, cur)) > 1e-6: out.append(("L", (cur, s0)))
        out.append(("A", {"c": c, "z": z, "a": s0, "r": R, "t": ang})); cur = s1
    if norm(sub(pts[-1], cur)) > 1e-6: out.append(("L", (cur, pts[-1])))
    return out

# ---- assemblies
class Asm:
    def __init__(s, aid, number, name):
        s.id, s.number, s.name = aid, number, name; s.F = []; s.pose = {}; s.cs_frames = {}; s.parts = {}; s.alias = {}; s.params = {}
    def fix(s, iid, part, fr=ID):
        s.F.append({"id": iid, "type": "instance", "of": part.id, "placement": fr.json(), "fixed": True}); s.pose[iid] = fr; s.parts[iid] = part
    def add(s, iid, part, my_cs, to, to_cs, form="fastened", flip=False, off=0.0, **kw):
        """Place `part` with its datum my_cs on instance `to`'s datum to_cs. flip turns z over (about x)."""
        A = s.pose[to] * s.parts[to].cs_frames[to_cs]
        if off or flip: A = A * Frame((0, 0, off), (0, 0, -1 if flip else 1), (1, 0, 0))
        d0 = kw.pop("at", None)                      # driven start value, for the first pose
        if d0:
            A = A * Frame((0, 0, d0.get("d", 0)), (0, 0, 1), (math.cos(math.radians(d0.get("a", 0))), math.sin(math.radians(d0.get("a", 0))), 0))
        fr = A * part.cs_frames[my_cs].inverse()
        s.F.append({"id": iid, "type": "instance", "of": part.id, "placement": fr.json()}); s.pose[iid] = fr; s.parts[iid] = part
        m = {"id": "m-" + iid, "type": "mate", "form": form, "a": f"{s.id}/{to}/{s.path(s.parts[to], to_cs)}", "b": f"{s.id}/{iid}/{s.path(part, my_cs)}", **kw}
        if off or flip: m["a_offset"] = {**({"origin": ["0 mm", "0 mm", mm(off)]} if off else {}), **({"rotate": [{"about": "x", "angle": "180 deg"}]} if flip else {})}
        s.F.append(m); return iid
    def follow(s, iid, seed, on_inst, hole, seed_pt="p1"):
        """Copies of `seed` at every other point of a hole's sketch in on_inst's part."""
        s.F.append({"id": iid, "type": "instance_pattern", "form": "points", "instances": [seed], "on": f"{s.id}/{on_inst}/{hole}-sk", "from": seed_pt})
    def cs(s, name, inst, of=None):
        """Name an instance's datum as this assembly's own (assemblies hold no datums): a path into the instance."""
        p = s.parts[inst]; of = of or name
        s.cs_frames[name] = s.pose[inst] * p.cs_frames[of]; s.alias[name] = f"{inst}/{s.path(p, of)}"
    @staticmethod
    def path(part, cs): return part.alias[cs] if isinstance(part, Asm) else cs
    def op(s): return ryucad.op("part.ensure", part=s.id, kind="assembly", **({"params": s.params} if s.params else {}), features=[low(f) for f in s.F], props={"number": s.number, "name": s.name})
    def push(s, which="cad"):
        t = time.time(); a = connect(which).batch([s.op()]); f = failures(a)
        print(f"{s.id}: {a['parts'][s.id]['status']} {len(s.F)} features {time.time()-t:.1f}s", warn(a)[:900], "FAIL " + "; ".join(f)[:1500] if f else ""); return a

# ---- mesh volume: exact `mass` takes minutes on lofted and helical faces, a mesh takes a moment
def stl(cad, part, chord="0.05 mm", **kw):
    import numpy as np
    d = cad.call("export", part=part, format="stl", chord=chord, **kw).data
    k = int.from_bytes(d[80:84], "little")
    a = np.frombuffer(d[84:84+50*k], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    return a["v"].astype(float)
def mesh_volume(cad, part, **kw):
    import numpy as np
    v = stl(cad, part, **kw); return float(np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() / 6)
