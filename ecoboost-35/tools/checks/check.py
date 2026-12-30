"""Interference with the intended overlaps told apart, at one crank angle or over a sweep.

python checks/check.py ASM [--at DEG,DEG | --sweep FROM TO STEP] [--jobs N] [--copy DIR]
Sweeps run in copies of the project under the scratch folder, each with its own daemon.
An overlap is intended when a rule in INTENDED names the two parts and the volume lies in its range (mm3 a pair)."""
import os, sys, time, json, shutil, tempfile, collections, math
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, os.path.join(R, "lib")]
import ryucad
from fast import PITCH
from kit import CAD, EXE
SCR = os.environ.get("EB35_SCR") or os.path.join(tempfile.gettempdir(), "eb35-sweep")
import re, fnmatch
# part a, part b (patterns), reason, min and max volume
INTENDED = [
    ("liner", "block", "liner cast in, 0.02 mm press", 400, 1000),
    ("main-cap-*", "block", "cap snap fit, 0.01 mm a side", 0, 60),
    ("rod-bushing", "con-rod", "bushing press, 0.02 mm", 5, 60),
    ("ring-gear", "flywheel", "ring gear shrink, 0.02 mm", 0, 400),
    ("rear-seal", "seal-carrier", "seal press, 0.02 mm", 20, 150),
    ("plug-gallery", "block", "cup plug press, 0.02 mm", 2, 40),
    ("dowel-head", "block", "dowel press, 0.02 mm", 2, 20),
    ("valve-seat-*", "head-*", "seat insert press, 0.02 mm", 5, 40),
    ("valve-guide", "head-*", "guide press, 0.02 mm", 3, 40),
    ("plug-tube", "head-*", "plug tube press, 0.02 mm", 5, 40),
    ("dowel-head", "head-*", "dowel press, 0.02 mm", 2, 20),
    ("front-seal", "front-cover", "seal press, 0.02 mm", 5, 80),
    ("water-pump-seal", "water-pump-housing", "seal press, 0.02 mm", 2, 20),
    ("water-pump-bearing", "water-pump-housing", "bearing press, 0.01 mm", 5, 60),
    ("engine-mount-isolator", "nut-m12", "M12 stud in its nut", 100, 500),
    ("compressor-nut", "turbine-wheel-shaft-*", "M6 left-hand thread", 20, 80),
    ("wastegate-bush", "turbine-housing-*", "bush press, 0.01 mm", 2, 30),
    ("plug-tube-seal", "cam-cover-*", "seal press, 0.02 mm", 5, 40),
    ("rear-seal", "crankshaft", "seal lip on the journal", 0, 60),
]
def drill(d): return d - PITCH[d]
FAST = re.compile(r"(?:bolt|stud|plug|screw)-.*?m(\d+)"); OFF = 0.3   # mm: a thread overlap must be centred on its fastener's axis this well
SLANT = [("bolt-m8x35", "head-*"), ("bolt-m6x22", "head-*")]     # vertical bolts entering the 30 deg intake face: the overlap is lopsided by nature, and checks/gauge.py proves the alignment
def rule(pa, pb, v, off=(0, 0)):
    """(kind, detail) for an overlap, kind None when nothing allows it."""
    for a, b, o in ((pa, pb, off[0]), (pb, pa, off[1])):
        m = FAST.match(a)
        if m and not b.startswith("bolt"):
            d = int(m.group(1)); full = math.pi/4*(d*d - drill(d)**2); L = v/full
            if o > (3.5 if any(fnmatch.fnmatch(a, x) and fnmatch.fnmatch(b, y) for x, y in SLANT) else OFF): return None, f"M{d} thread overlap is {o:.2f} mm off the fastener's axis"
            if .55*d <= L <= 6*d: return "thread", f"M{d} engaged {L:.1f} mm"
            return None, f"M{d} overlap means {L:.1f} mm of thread, outside 0.55 d to 6 d"
    for a, b, why, lo, hi in INTENDED:
        for x, y in ((pa, pb), (pb, pa)):
            if fnmatch.fnmatch(x, a) and fnmatch.fnmatch(y, b): return ("fit", why) if lo <= v <= hi else (None, f"{why}: volume {v:.1f} outside {lo} to {hi}")
    return None, "not intended"
POSE = {}
def leafs(cad, asm):
    out = {}
    def go(ins, pre):
        for i in ins:
            if i.get("copies"): go(i["copies"], pre); continue
            if "part" not in i: continue
            p = i.get("path") or pre + i["id"]; out[f"{asm}/{p}"] = i["part"]
            if i.get("pose"): POSE[f"{asm}/{p}"] = i["pose"]
            if i.get("instances"): go(i["instances"], p + "/")
    go(cad.call("assembly.tree", part=asm)["instances"], ""); return out
def part_of(ref, L):
    while ref and ref not in L: ref = ref.rpartition("/")[0]
    return L.get(ref, "?")
def off_axis(ref, L, box):
    """Distance in mm from the middle of the overlap's box to the z axis of the part that holds ref."""
    while ref and ref not in L: ref = ref.rpartition("/")[0]
    q = POSE.get(ref)
    if not q or not box: return 0
    c = [500*(a + b) - 1000*o for a, b, o in zip(box["min_m"], box["max_m"], q["origin_m"])]; z = q["z"]; t = sum(a*b for a, b in zip(c, z)); return math.dist(c, [t*a for a in z])
def loose(L, ok, asm):
    """Fasteners with no thread engaged in anything: a bolt too short to reach its hole makes no overlap, so interference alone never shows it."""
    got = set()
    for x in ok:
        if x["kind"] == "thread":
            for k in "ab":
                ref = x[k]
                while ref and ref not in L: ref = ref.rpartition("/")[0]
                got.add(ref)
    return [p for p, q in L.items() if FAST.match(q) and p not in got]
def interf(cad, asm, L=None, **kw):
    L = leafs(cad, asm); r = cad.call("interference", part=asm, **kw); ok, bad = [], []
    for x in r["interferences"]:
        pa, pb = part_of(x["a"], L), part_of(x["b"], L); v = (x.get("volume_m3") or 0)*1e9
        k, why = rule(pa, pb, v, (off_axis(x["a"], L, x.get("box")), off_axis(x["b"], L, x.get("box")))); (ok if k else bad).append(dict(a=x["a"], b=x["b"], pa=pa, pb=pb, v=v, kind=k, why=why, box=x.get("box")))
    return ok, bad, r
def show(ok, bad, r, brief=False):
    print("pairs", r["pairs"], "clear", r["clear"], "touching", len(r["touching"]), "intended", len(ok), "UNINTENDED", len(bad), "unchecked", len(r["unchecked"]))
    if r["unchecked"]: print("  unchecked:", json.dumps(r["unchecked"])[:600])
    if not brief:
        g = collections.defaultdict(list)
        for x in ok: g[(x["kind"], *sorted((x["pa"], x["pb"])), x["why"].split(",")[0] if x["kind"] == "fit" else "")].append(x)
        for k, v in sorted(g.items()): print("  ok ", k[0], k[1], "/", k[2], k[3], f"x{len(v)}", f"{min(x['v'] for x in v):.1f}..{max(x['v'] for x in v):.1f} mm3", v[0]["why"] if k[0] == "thread" else "")
    g = collections.defaultdict(list)
    for x in bad: g[tuple(sorted((x["pa"], x["pb"])))].append(x)
    for k, v in sorted(g.items(), key=lambda t: -max(x["v"] for x in t[1])):
        b = v[0]["box"]; print("  BAD", *k, f"x{len(v)}", f"max {max(x['v'] for x in v):.3f} mm3", v[0]["why"], "| first", v[0]["a"], v[0]["b"], "box", [round(1000*c, 2) for c in b["min_m"]], [round(1000*c, 2) for c in b["max_m"]])
def closure(src, asm):
    """Every part an assembly needs, from the feature files."""
    need, todo = set(), [asm]
    while todo:
        p = todo.pop()
        if p in need: continue
        need.add(p); d = os.path.join(src, "parts", p, "features")
        for f in os.listdir(d): todo += re.findall(r'"part":\s*"([^"/]+)', open(os.path.join(d, f), encoding="utf8").read())
    return need
def copy_project(k, src=None, asm=None):
    """A private copy: a sweep changes the crank parameter, and the real project keeps its own."""
    d = os.path.join(SCR, f"w{k}"); src = src or CAD; os.makedirs(d, exist_ok=True)
    for sub in ("parts",): shutil.rmtree(os.path.join(d, sub), ignore_errors=True)
    keep = closure(src, asm) if asm else None; pd = os.path.join(src, "parts")
    shutil.copytree(src, d, dirs_exist_ok=True, ignore=lambda f, names: [x for x in names if x in (".ryucad", ".git", "tools", "images", "export") or (keep and os.path.normcase(f) == os.path.normcase(pd) and x not in keep)]); return d
WG_MAX = 30
def drives(c):
    """The crank, and with it the free turbo rotors, the wastegates over their 0 to WG_MAX deg and the throttle over its 0 to 85 deg, so one sweep covers all."""
    tri = lambda period: 1 - abs((c % period)/(period/2) - 1)
    return {"crank": f"{c} deg", **({"turbo": f"{(c*7.3) % 360:.2f} deg", "wastegate": f"{WG_MAX*tri(480):.2f} deg", "throttle": f"{85*tri(360):.2f} deg"} if ALL else {})}
ALL = "--all" in sys.argv
def worker(args):
    k, asm, angles, stop = args; d = copy_project(k, asm=asm); cad = ryucad.connect(d, as_="sweep"); out = []; L = None
    for c in angles:
        cad.call("param.set", scope="project", parameters=drives(c)); L = L or leafs(cad, asm); t = time.time()
        rb = cad.call("rebuild", part=asm); fails = [f for p in rb["parts"] for f in p.get("features", []) if f.get("error")]
        ok, bad, r = interf(cad, asm, L); out.append((c, ok, bad, dict(pairs=r["pairs"], touching=len(r["touching"]), unchecked=len(r["unchecked"]), fails=len(fails)), time.time() - t))
        print(f"  {c:6.1f} deg: intended {len(ok)}, unintended {len(bad)}, unchecked {len(r['unchecked'])}, failed {len(fails)}  {time.time()-t:.1f}s", flush=True)
    import subprocess; subprocess.run([EXE, "-C", d, "daemon", "stop"], capture_output=True)
    return out
def sweep(asm, angles, jobs):
    from multiprocessing import Pool
    with Pool(jobs) as P: res = P.map(worker, [(k, asm, angles[k::jobs], False) for k in range(jobs) if angles[k::jobs]])
    return sorted((x for r in res for x in r), key=lambda x: x[0])
if __name__ == "__main__":
    A = [x for x in sys.argv[1:] if x != "--all"]; asm = A[0]; jobs = int(A[A.index("--jobs") + 1]) if "--jobs" in A else 8; t = time.time()
    if "--sweep" in A or "--at" in A:
        if "--at" in A: ang = [float(x) for x in A[A.index("--at") + 1].split(",")]
        else:
            i = A.index("--sweep"); lo, hi, st = map(float, A[i+1:i+4]); ang = [lo + st*k for k in range(int(round((hi - lo)/st)) + 1)]
        res = sweep(asm, ang, min(jobs, len(ang))); allbad = [dict(x, crank=c) for c, ok, bad, r, dt in res for x in bad]
        g = collections.defaultdict(list)
        for x in allbad: g[tuple(sorted((x["pa"], x["pb"])))].append(x)
        for k, v in g.items(): m = max(v, key=lambda x: x["v"]); print("  BAD", *k, f"at {len({x['crank'] for x in v})} angles, max {m['v']:.3f} mm3 at {m['crank']} deg", m["a"], m["b"], [round(1000*c, 2) for c in m["box"]["min_m"]], [round(1000*c, 2) for c in m["box"]["max_m"]], m["why"])
        print(f"{asm}: {len(res)} angles, {len(allbad)} unintended overlaps, {sum(r['unchecked'] for *_, r, _ in res)} unchecked, {sum(r['fails'] for *_, r, _ in res)} failed features, {time.time()-t:.0f}s")
        sys.exit(1 if allbad or any(r["fails"] or r["unchecked"] for *_, r, _ in res) else 0)
    from kit import connect
    cad = connect(); ok, bad, r = interf(cad, asm); show(ok, bad, r); L = leafs(cad, asm); lo = loose(L, ok, asm); n_ = sum(1 for q in L.values() if FAST.match(q)); print(f"fasteners {n_}, without an engaged thread {len(lo)}")
    g = collections.defaultdict(list)
    for p in lo: g[L[p]].append(p)
    for q, v in sorted(g.items()): print("  LOOSE", q, f"x{len(v)}", v[:3])
    print(f"{time.time()-t:.1f}s"); sys.exit(1 if bad or lo else 0)
