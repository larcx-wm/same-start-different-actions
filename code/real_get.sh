#!/bin/bash
# Motion files and tables of the Mulligan evaluation runs (MIT licence, no account needed), always the same version. No films and no free text.
set -e; cd "${MULLIGAN:?set MULLIGAN to an empty folder outside git}"
while read -r d v; do mkdir -p "$d"; list=$(curl -sf "https://huggingface.co/api/datasets/mulligan/$d/tree/$v?recursive=true" | python3 -c "
import json, sys
for f in json.load(sys.stdin):
    p = f.get('path', '')
    if f.get('type') == 'file' and (p.startswith('data/') or p == 'meta/episode_provenance.parquet'): print(p)"); [ -n "$list" ] || { echo "no file list for $d"; exit 1; }
  for f in $list; do o=$d/$(echo "$f" | tr / _); [ -s "$o" ] || curl -sfL --retry 6 --retry-delay 20 -o "$o" "https://huggingface.co/datasets/mulligan/$d/resolve/$v/$f"; sleep 1; done; done <<'LIST'
real-marker-d2-r00-eval 4d576e0c40bb54a03b56c71277bf88a47d16e886
real-marker-d2-r01-eval 1aa930ebfd9771dd0ec2cae4ee248f5d33bd96c1
real-marker-d2-r02-eval e6572b8a301f4a6eb4e0cf641959a55c93c0a33a
real-marker-d2-r03-eval 1dc6f6000ffe461f045b6cd08ebcc0036d020f6d
real-marker-d2-r04-eval 96fb2901ed5dc3204fe5aa19464a48a580a69104
real-marker-d2-r05-eval 9fc8e10a78d4beae1b69d12d29d93594cf3c4f01
real-square-d2-r00-eval b3e25b92f0084c1725022b1b54ebd934dd5b892a
real-square-d2-r01-eval 49b2b7f6b970e66e97dcdac2eba3d65f42bb8558
real-square-d2-r02-eval 2de752c4f6eea69a354ded52b8b3ab3e77987a69
real-square-d2-r03-eval 7b27f4ef48f6f401454859c4e8bd9085cdd39c13
real-square-d2-r04-eval 939a3c1071871261ae4893b5747baa400acbdfd5
real-square-d2-r05-eval a3c2574da1094fff469ad56157439801074a1b25
LIST
