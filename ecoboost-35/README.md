# 3.5 L EcoBoost V6 (ryucad 0.13.4)

A complete twin-turbo V6 laid out like the first-generation Ford 3.5 EcoBoost: 230 different parts, 1,214 in all,
placed by mates and driven by one crank angle. Bore 92.5 mm, stroke 86.7 mm, 60 deg, four cams with direct-acting
buckets. Published dimensions were used where they could be found. The rest is derived or assumed, and
`tools/spec.py` marks each value VERIFIED, DERIVED or ASSUMED with its source.

This is an independent modelling exercise. It is not Ford data, it is not connected with Ford, and it is not for making parts.
**No power, stress, cooling or flow was calculated.**

![engine](images/hero.png)

![one engine cycle: section, timing drive, moving parts](images/motion.gif)

| Section through cylinder 1 | Moving parts |
|---|---|
| ![](images/section.png) | ![](images/moving-parts.png) |
| **Timing drive** | **Fluid volumes** |
| ![](images/timing-drive.png) | ![](images/fluids.png) |

![exploded view](images/exploded.png)

## What is in it
- **Short block:** block with cast-in liners, main caps with side bolts, crankshaft, split rods, pistons with three rings, bearing shells, oil pan, flywheel
- **Heads:** four valves per cylinder with seats, guides, springs, keepers and buckets; cams on bearing towers; coils, plugs, injectors, fuel rails
- **Timing:** one primary and two secondary roller chains (300 links), four phasers, guides, tensioners
- **Induction and exhaust:** two turbos with wastegates, intercooler, charge pipes, throttle, intake manifold, tubular headers (the production engine has cast manifolds)
- **Oil, coolant and vent circuits**, each also modelled as a fluid volume
- **Outside:** alternator, starter, belt drive, mounts, and 338 bolts, studs and nuts

Mass: 175.9 kg, from mesh volumes and handbook densities.

## Moving it
The project parameter `crank` drives the whole engine. `throttle`, `wastegate` and `turbo` move on their own.

    ryucad param set --project "crank=90 deg"
    ryucad assembly solve eb35-0000
    ryucad open

ryucad has no gear, cam or chain mate, so the 2:1 cam drive, the valve lift curves and the place of each chain link are
expressions of `crank` on the mates. The valve springs are drawn for crank 0, so `tq-engine` (the engine without
them) is the assembly to move.

## Verified
- **`ryucad check`:** 0 errors, 22 warnings: 18 cuts that meet no metal and are skipped, 2 pairs of faces within
  0.01 mm of each other, and 2 fluid volumes with a face pair it could not measure
- **Rebuild:** `tools/build/all.sh` run in an empty folder gives the same part files byte for byte (the exploded views come from `tools/build/deliver.py explode`)
- **Interference at rest:** 10,164 pairs, 0 unintended overlaps, 0 unchecked. `ryucad interference` lists 433 overlaps
  that are meant to be there: threads (bolts are drawn at major diameter, holes at tap drill) and press fits.
  `tools/checks/check.py` accepts each one only if its size and place are right.
- **Interference in motion:** 72 crank angles over 720 deg, with turbos, wastegates and throttle moving: 0 unintended overlaps
- **Timing:** cams turn at exactly half crank speed, firing order 1-4-2-5-3-6, smallest piston-to-valve gap 3.70 mm
- **Compression ratio:** 9.998, against 10.0 published
- **Sealing:** air, exhaust, coolant, oil and vent volumes are closed except at their inlets and outlets
- **Build order:** 126 steps in `export/assembly-sequence.md`. Of these and 61 bench steps, all 166 that could be checked can be drawn straight out
- **Fasteners:** all 318 threaded fasteners engage; every hole has one, except six in the flywheel for the clutch cover
- **Planted faults:** the checks were tried on faults put in on purpose, such as a shifted bolt row and a missing gasket

After the full sweep, the ends of the intake ports were lengthened, which only takes metal off the heads. Interference at rest, the air
circuit, the bolt positions, `ryucad check` and a sweep every 90 deg were run again after that. The 72-angle sweep, piston-to-valve
gap, build order, open-hole check and the other four circuits were not.

## Not verified / simplifications
- Cam phasing: the phasers are modelled, but clearances were only checked at base timing
- Rings, clips, keepers, V-bands, belt, chains and hoses are drawn as fitted, so their fitting was not checked (21 steps)
- Intercooler, charge pipes and air inlets are own designs; the turbos are oil cooled only
- The high-pressure fuel pump is an outside shape; fuel passages are not modelled
- The belt stands still while its pulleys turn; the starter pinion is drawn retracted

## Files
- `tools/`: the scripts that wrote the project (`spec.py` dimensions, `parts/`, `assembly/`, `build/`) and the checks (`checks/`, with logs in `checks/results/`)
- `export/`: bill of materials and assembly sequence. The STEP file is 118 MB, over GitHub's 100 MB limit, so it is
  not here. To write it: `ryucad export eb35-0000 --out eb35-0000.step`

## Rebuild from scratch
Needs ryucad 0.13.4 or later with its Python client, numpy, scipy and trimesh, and a POSIX shell (Git Bash on Windows, where it was run).

    cd tools
    PY=python3 EB35_CAD=<empty folder> bash build/all.sh
