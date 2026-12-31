#!/bin/bash
# Motion files and tables of the Mulligan evaluation runs (MIT licence, no account needed). No films and no free text.
set -e; cd "${MULLIGAN:?set MULLIGAN to an empty folder outside git}"
for t in marker square; do for r in 00 01 02 03 04 05; do d=real-$t-d2-r$r-eval; mkdir -p $d
  for f in $(curl -sf "https://huggingface.co/api/datasets/mulligan/$d/tree/main?recursive=true" | python3 -c "
import json, sys
for f in json.load(sys.stdin):
    p = f.get('path', '')
    if f.get('type') == 'file' and (p.startswith('data/') or p == 'meta/episode_provenance.parquet'): print(p)"); do
    o=$d/$(echo $f | tr / _); [ -s $o ] || curl -sfL --retry 6 --retry-delay 20 -o $o "https://huggingface.co/datasets/mulligan/$d/resolve/main/$f"; sleep 1; done; done; done
