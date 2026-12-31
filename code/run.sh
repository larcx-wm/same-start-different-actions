#!/bin/bash
# The whole test, in order. Needs: pip install -r requirements.txt, RUN=<an empty folder outside git>, MUJOCO_GL=egl. About 7 hours on 4 processor cores, no graphics card.
set -e; cd "$(dirname "$0")"; export MUJOCO_GL=${MUJOCO_GL:-egl} OMP_NUM_THREADS=1; P=${PYTHON:-python}
case $1 in
eyes) EYES= $P gen.py released usual 8000 1 100 1 .003; for s in 1 2 3; do OMP_NUM_THREADS=4 $P world.py eye $s released 6000; done;;
practice) $P round.py make Ptry; $P round.py open Ptry;;
# from here on the plan has to be frozen
round1) $P round.py make 1; $P round.py open 1;;
round2a) for q in none much exact sloppy few many boxes; do [ -e ../results/round$q.json ] || { $P round.py make $q; $P round.py open $q; }; done;;
data) bash real_get.sh;;                      # 370 MB of motion files into MULLIGAN=<folder>
round2b) $P real.py test;;
verdict) $P round.py verdict;;
esac
