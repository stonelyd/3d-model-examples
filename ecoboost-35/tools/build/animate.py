"""Frames of the running engine: every picture is a ryucad render of tq-engine with the one `crank` parameter set.
python build/animate.py [STEP] [--jobs N] [--only VIEW]      frames go to the scratch folder, the film to export/"""
import os, sys, subprocess, glob
R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R_, os.path.join(R_, "lib"), os.path.join(R_, "checks")]
from interfaces import *
import check as CK
from multiprocessing import Pool
ASM = "tq-engine"; OUT = os.path.join(CK.SCR, "frames")
CAST = ["block/block", "headr/head", "headl/head", "cover/cover", "coverr", "coverl", "pan", "manifold", "backplate/plate"]
OUTER = ["cover", "wpump", "belt", "altbr", "altbb", "altbbp", "alt", "alteb", "altebp", "altrot", "tbase", "tarm", "tarmb", "tpul", "tpulb", "iccore", "ictankc", "ictankh", "cpcold", "cphotr", "cphotl", "airinr", "airinl", "hcold1", "hcold2", "hhotr", "hhotl", "hredr", "hredl", "hinr", "hinl", "brhose", "pcvhose", "crank/dhub", "crank/drub", "crank/dring", "crank/dwash", "crank/dbolt"] + [f"{h}c{k}" for h in ("hcold1", "hcold2", "hhotr", "hhotl", "hredr", "hredl", "hinr", "hinl", "brhose", "pcvhose") for k in "01"]
VIEWS = {
 "section": dict(args=["--section", f"yz,offset={bx('R')[0]} mm,flip", "--eye", "-1500,0,165", "--target", "60,0,165", "--up", "0,0,1", "--ortho", "800 mm"], hide=OUTER),
 "timing": dict(args=["--eye", "-1500,-330,330", "--target", "0,0,175", "--up", "0,0,1", "--ortho", "640 mm"], hide=OUTER + ["coverr", "coverl"]),
 "gear": dict(args=["--eye", "-915,975,700", "--target", "135,-25,120", "--up", "0,0,1", "--ortho", "690 mm"], hide=None)}
SIZE = (720, 720)
def moving(p): return p.startswith(("crank", "piston", "rod", "valve-", "cam-", "chain")) or p in ("oilpump/outer",)
def hidden(cad, v):
    """Paths to leave out; a pattern stands for its copies."""
    T = cad.call("assembly.tree", part=ASM)["instances"]; top = {i["id"]: [c["path"] for c in i["copies"]] if i.get("copies") else [i["id"]] for i in T}
    if VIEWS[v]["hide"] is None: return [p for t, ps in top.items() if not moving(t) for p in ps]
    return [p for h in VIEWS[v]["hide"] if h.split("/")[0] in top for p in (top[h] if h in top else [h])]
def work(a):
    k, angs, views = a; d = CK.copy_project(70 + k, asm=ASM); cad = ryucad.connect(d, as_="film"); H = {v: hidden(cad, v) for v in views}
    for c in angs:
        cad.call("param.set", scope="project", parameters={"crank": f"{c} deg", "turbo": f"{(c*7) % 360} deg"})
        for v in views:
            r = subprocess.run([EXE, "-C", d, "render", ASM, "--out", os.path.join(OUT, f"{v}-{c:03d}.png"), "--size", "%dx%d" % SIZE, "--no-datums", *VIEWS[v]["args"], *[x for h in H[v] for x in ("--hidden", ASM + "/" + h)]], capture_output=True, text=True)
            if r.returncode: print(v, c, r.stdout[:400], flush=True)
        print(c, flush=True)
    subprocess.run([EXE, "-C", d, "daemon", "stop"], capture_output=True)
def film(step, views):
    from PIL import Image, ImageDraw, ImageFont
    import imageio_ffmpeg
    font = ImageFont.truetype("arial.ttf", 26); small = ImageFont.truetype("arial.ttf", 20); W, H = SIZE; names = {"section": "Section through cylinder 1", "timing": "Timing drive, covers off", "gear": "Moving parts alone"}; D = os.path.join(R_, "deliverables"); os.makedirs(D, exist_ok=True)
    angs = list(range(0, 720, step)); out = os.path.join(D, "engine-motion.mp4"); w = imageio_ffmpeg.write_frames(out, (W*len(views), H + 60), fps=24, codec="libx264", quality=8, macro_block_size=2); w.send(None); gif = []
    seq = []
    for c in angs:
        im = Image.new("RGB", (W*len(views), H + 60), "white"); d = ImageDraw.Draw(im)
        for i, v in enumerate(views): im.paste(Image.open(os.path.join(OUT, f"{v}-{c:03d}.png")).convert("RGB"), (W*i, 60)); d.text((W*i + 14, 34), names[v], fill="#444", font=small)
        fire = [cy for cy in range(1, 7) if (c - FIRE[cy]) % 720 < 120]; d.text((14, 4), f"Crank {c:3d}\u00b0   last to fire: cylinder {fire[0]}" if fire else f"Crank {c}\u00b0", fill="black", font=font); seq.append(im)
    for _ in range(3):
        for im in seq:
            for _ in range(max(1, step//5)): w.send(im.tobytes())
    w.close(); s = [im.resize((im.width//2, im.height//2), Image.LANCZOS) for im in seq]; s[0].save(os.path.join(D, "engine-motion.gif"), save_all=True, append_images=s[1:], duration=max(40, 8*step), loop=0, optimize=True); print(out, len(angs), "frames")
if __name__ == "__main__":
    A = sys.argv[1:]; J = int(A.pop(A.index("--jobs") + 1)) if "--jobs" in A else 4; only = A.pop(A.index("--only") + 1).split(",") if "--only" in A else list(VIEWS); at = A.pop(A.index("--at") + 1) if "--at" in A else None; A = [x for x in A if not x.startswith("--")]; step = int(A[0]) if A else 10
    os.makedirs(OUT, exist_ok=True); angs = [int(x) for x in at.split(",")] if at else list(range(0, 720, step)); J = min(J, len(angs))
    if "FILM" not in A:
        with Pool(J) as P: P.map(work, [(k, angs[k::J], only) for k in range(J)])
    if not at: film(step, only)
