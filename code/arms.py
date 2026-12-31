"""Trains and tests. A job: eye, draw, arm, the set of recordings and which piece of it, how many recordings, pushes per start, settings, tests. No two draws of an arm share a start. Saves only what the models predict."""
import os, time, warnings, numpy as np; warnings.filterwarnings("ignore")
from multiprocessing import Pool; from world import *
FRESH, ON = dict(steps=1200, lr=2e-3), dict(steps=800, lr=1e-3)                         # training from nothing, and going on from a trained forecaster
def piece(N, at): return np.arange(at * N, (at + 1) * N)
def job(j):
    torch.set_num_threads(1); e, d = j["eye"], j["draw"]; sc = KEEP.get(("scale", e)) or KEEP.setdefault(("scale", e), scale(e)); t = time.time(); base = j.get("base"); old = start = None
    if base: old = KEEP.get(("old", e, base)) or KEEP.setdefault(("old", e, base), Set(["released"], e, sc, library(e, base))); start = released(e, base)     # base: how many old recordings the lab has. They fill half of every batch
    how = dict(ON if base else FRESH, **({} if base or j["N"] < 2000 else dict(steps=2000)), **j["how"])
    if "first" in j: q = j["first"]; start = train(e, d, Set([q["set"]], e, sc, piece(q["N"], q["at"])), **dict(FRESH, steps=2000)); how.update(ON)
    if j["set"] is None and not base: raise ValueError("nothing to learn from")
    if how.pop("nothing", 0): f, r = start
    else:
        S = Set([j["set"]], e, sc, piece(j["N"], j["at"])) if j["set"] else None
        if S: assert len(S.groups) == j["N"] // j["K"], "a start is cut in two"
        f, r = train(e, d, S, old, start, **how)
    return f'{j["arm"]}|{e}|{d}', {n: predict(f, r, e, n, sc).astype(np.float32) for n in j["tests"]}, time.time() - t
KEEP = {}
def run(J, out):
    X = {}; t = time.time()
    with Pool(int(os.environ.get("JOBS", 4))) as p:
        for i, (k, q, s) in enumerate(p.imap_unordered(job, J, chunksize=1)):
            for n, v in q.items(): X[f"{n}|{k}"] = v
            if i % 20 == 19 or i == len(J) - 1: print(f"{i + 1} of {len(J)}, {time.time() - t:.0f} s so far", flush=True)
    np.savez_compressed(out, **{k: X[k] for k in sorted(X)})        # always the same order, so that the same numbers give the same checksum
