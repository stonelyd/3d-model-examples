# Rebuild the engine from the scripts, then check it at rest. Run in this folder (tools/):
#   PY=<python 3.12+ with the ryucad client, numpy, scipy, trimesh>  EB35_CAD=<empty folder>  bash build/all.sh
# Without EB35_CAD it updates the project one folder up. EB35_LAB and EB35_SCR move the scratch projects.
set -e
: "${PY:=python3}"
bash build/cores.sh
"$PY" build/asm.py engine:engine; "$PY" build/fluids.py; "$PY" build/asm.py engine:tq_seal engine:tq_engine engine:tq_pv
"$PY" build/materials.py
"$PY" checks/check.py eb35-0000
