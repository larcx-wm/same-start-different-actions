#!/bin/bash
# The whole test, in order. Needs: pip install -r requirements.txt, RUN=<an empty folder outside git>, MUJOCO_GL=egl. About 8 hours on 4 processor cores, no graphics card.
# models.sha256 names the released eyes and forecasters of our run. Another processor makes slightly different ones. To repeat the test with those, put their checksums there in a copy of this repo.
set -e; cd "$(dirname "$0")"; export MUJOCO_GL=${MUJOCO_GL:-egl} OMP_NUM_THREADS=1; P=${PYTHON:-python}
case $1 in
released) EYES= $P gen.py released usual 8000 1 100 1 .003 012345 .018; for s in 1 2 3; do OMP_NUM_THREADS=4 $P world.py eye $s; done; for s in 1 2 3; do $P world.py forecaster $s; done;;
practice) for q in P1 Pnewtool; do $P round.py make $q; $P round.py open $q; done; $P rival_tries.py; $P real.py rehearse;;
# from here on the plan has to be frozen
round1) $P round.py make 1; $P round.py open 1;;
round2a) for q in newtool oldtool none much exact sloppy few many; do [ -e ../results/round$q.json ] || { $P round.py make $q; $P round.py open $q; }; done;;
data) bash real_get.sh;;                      # 370 MB of motion files into MULLIGAN=<folder>
round2b) $P real.py test;;
verdict) $P round.py verdict;;
*) echo "released, practice, round1, round2a, data, round2b or verdict"; exit 1;;
esac
