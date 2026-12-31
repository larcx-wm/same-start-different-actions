"""Practice, only with new-start recordings: how large may the old library be, so that new recordings with the new tool still matter? Same start is not run here, so the choice can't favour it."""
import sys, pickle, numpy as np, torch; from multiprocessing import Pool; from world import *; from marks import *; import arms
T = ("RPnewtool_test", "RPnewtool_usualtest"); S0 = {}
def small(e, L, steps):
    k = (e, L, steps)
    if k not in S0: S0[k] = train(e, 0, Set(["released"], e, scale(e), np.arange((e - 1) * L, e * L)), steps=steps, lr=2e-3)
    return S0[k]
at = lambda e, N, d: (e - 1) * (5760 // N // 3) + d                                # which piece of the recordings
def job(j):
    torch.set_num_threads(1); e, L, steps, runs = j; sc = scale(e); old = Set(["released"], e, sc, np.arange((e - 1) * L, e * L)); base = small(e, L, steps); out = []
    for arm, N, d, how in runs:
        how = dict(how)
        if how.pop("nothing", 0): f, r = base
        else: S = Set(["RPnewtool_new"], e, sc, np.arange(at(e, N, d) * N, (at(e, N, d) + 1) * N)); scratch = how.pop("scratch", 0); f, r = train(e, d, S, old, None if scratch else base, **how)
        out.append((f"{L} old, {steps} steps: {arm}", e, d, {t: predict(f, r, e, t, sc).astype(np.float32) for t in T}))
    return out
if __name__ == "__main__":
    J = [(e, L, s, [("nothing new", 960, 0, dict(nothing=1))] + ([("+960", 960, 0, {}), ("+960", 960, 1, {}), ("+960, 1,600 steps", 960, 0, dict(steps=1600)), ("+960, both from nothing", 960, 0, dict(scratch=1, steps=2000, lr=2e-3)), ("+1920", 1920, 0, {}), ("+1920, 1,600 steps", 1920, 0, dict(steps=1600))] if s == 1200 else [])) for L in (500, 1000, 2000) for e in (1, 2, 3) for s in (1200, 2500)]
    TWO = dict(scratch=1, steps=2000, lr=2e-3); LONG = dict(scratch=1, steps=3000, lr=2e-3)
    J += [(e, 2000, 1200, r) for r in ([("+960, both from nothing", 960, 0, TWO), ("+960, both from nothing", 960, 1, TWO)], [("+960, both from nothing, 3,000", 960, 0, LONG)], [("+960, both from nothing, 3,000", 960, 1, LONG)], [("+960", 960, 0, {}), ("+960", 960, 1, {})], [("+960, 1,600 steps", 960, 0, dict(steps=1600)), ("+960, 1,600 steps", 960, 1, dict(steps=1600))], [("+1920, both from nothing", 1920, 0, TWO)], [("+1920, both from nothing, 3,000", 1920, 0, LONG)], [("+5760, both from nothing, 3,000", 5760, 0, LONG)]) for e in (1, 2, 3)]
    with Pool(4) as p: res = []; [(res.extend(q), print(len(res), flush=True)) for q in p.imap_unordered(job, J, chunksize=1)]
    pickle.dump(res, open(f"{RUN}/library_size.pkl", "wb")); t, v = (truth(np.load(f"{RUN}/{x}.npz")) for x in T); st = lambda L: {k: np.stack([x[k] for x in L]) for k in L[0]}
    for a in sorted({r[0] for r in res}):
        R = sorted((r for r in res if r[0] == a), key=lambda r: r[1:3]); P = st([per_start(r[3][T[0]], t) for r in R]); W = st([per_start(r[3][T[1]], v) for r in R]); one = P["right"].sum(1) / P["pairs"].sum(1); print(f"{a:48s} order {100 * one.mean():.1f} {np.round(100 * one, 1)} second {100 * (P['right2'].sum() / P['pairs2'].sum()):.1f} diff {np.sqrt(P['diff'].mean()):.1f} usual {np.sqrt(W['end'].mean()):.1f}")
