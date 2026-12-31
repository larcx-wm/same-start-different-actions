#!/bin/bash
# The whole test, in order. Needs: pip install -r requirements.txt, RUN=<an empty folder outside git>, MULLIGAN=<another empty folder outside git>, MUJOCO_GL=egl. About 9 hours on 4 processor cores, no graphics card.
# models.sha256 names the released eyes and forecasters of our run. Another processor makes slightly different ones, and results are opened only once.
# So to repeat the test: copy the folder without .git, empty results/, put your own checksums into models.sha256, then run git init and commit.
set -e; cd "$(dirname "$0")"; export MUJOCO_GL=${MUJOCO_GL:-egl} OMP_NUM_THREADS=1; P=${PYTHON:-python}
case $1 in
released) EYES= $P gen.py released usual 8000 1 100 1 .003 012345 .018; for s in 1 2 3; do OMP_NUM_THREADS=4 $P world.py eye $s; done; for s in 1 2 3; do $P world.py forecaster $s; $P world.py forecaster $s 2000; done;;
data) bash real_get.sh;;                      # 370 MB of motion files
practice) for q in P1 Pnewtool Psmalllab; do $P round.py make $q; $P round.py open $q; done; $P rival_tries.py; $P library_size.py; $P real.py rehearse;;
# from here on the plan has to be frozen
round1) $P round.py make 1; $P round.py open 1;;
round2a) for q in smalllab newtool oldtool none much exact sloppy few many; do [ -e ../results/round$q.json ] || { $P round.py make $q; $P round.py open $q; }; done;;
round2b) $P real.py test;;
verdict) $P round.py verdict;;
*) echo "released, data, practice, round1, round2a, round2b or verdict"; exit 1;;
esac
