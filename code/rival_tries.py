"""Extra tries for the main rival, on practice recordings."""
import numpy as np, torch; from multiprocessing import Pool; from world import *; import arms, round as R; from marks import *
def match(S, how, seed):
    g = np.random.default_rng(seed); n = len(S.z)
    if how == "random": p = g.permutation(n).reshape(-1, 2)
    else:
        z = S.z[:, 0]; D = torch.cdist(z, z); D.fill_diagonal_(1e9); left = np.ones(n, bool); p = []
        for i in torch.argsort(D.min(1).values).numpy():
            if not left[i] or left.sum() < 2: continue
            left[i] = False; d = D[i].clone(); d[torch.tensor(~left)] = 1e9; j = int(d.argmin()); left[j] = False; p.append((i, j))
        p = np.array(p)
    S.groups = [np.array(q) for q in p]; S.g = np.zeros(n, int); [S.g.__setitem__(q, k) for k, q in enumerate(p)]
FORMS = {"new start": {}, "random pairs": dict(pair=.5, match="random"), "look-alike pairs": dict(pair=.5, match="near"), "guess .1": dict(guess=.1), "guess 1": dict(guess=1.), "2,000 steps": dict(steps=2000), "batch of 128": dict(B=128), "slower": dict(lr=1e-3, steps=2000)}
def job(a):
    torch.set_num_threads(1); e, d, name = a; sc = scale(e); h = dict(arms.FRESH, **FORMS[name]); m = h.pop("match", None); S = Set(["RP1_new"], e, sc, arms.piece(960, (e - 1) * 2 + d)); m and match(S, m, d); f, r = train(e, d, S, **h); return name, e, d, predict(f, r, e, "RP1_test", sc)
if __name__ == "__main__":
    with Pool(4) as p: res = p.map(job, [(e, d, n) for d in (0, 1) for e in (1, 2, 3) for n in FORMS], chunksize=1)
    t = truth(np.load(f"{RUN}/RP1_test.npz")); b = Boot(len(t["ok"]), 6); G = {n: [per_start(q[3].astype(np.float32), t) for q in sorted((r for r in res if r[0] == n), key=lambda r: r[1:3])] for n in FORMS}; S = {n: {k: b.score({m: np.stack([p[m] for p in P]) for m in P[0]}, k) for k in ("order", "second", "diff")} for n, P in G.items()}
    for n in FORMS: print(f"{n:18s}", " | ".join(f"{k} {S[n][k][0]:.3f} " + (("%+.1f [%+.1f, %+.1f]" % tuple(100 * v for v in span(S[n][k][0] - S["new start"][k][0], S[n][k][1] - S["new start"][k][1]))) if k != "diff" else "%+.1f%% [%+.1f, %+.1f]" % tuple(100 * v for v in span(S[n][k][0] / S["new start"][k][0] - 1, S[n][k][1] / S["new start"][k][1] - 1))) for k in S[n]), flush=True)
