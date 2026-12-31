"""Every number that decides, from what the models predicted and what really happened. All intervals are 95%, from drawing the test starts and the training runs again 10,000 times."""
import numpy as np, sim as E
def truth(D): e, g = D["end"], D["start"][..., None, 7:9]; ok = E.works(np.linalg.norm(e[..., :2] - g, axis=-1), e[..., 2], e[..., 3]); return dict(end=e[..., :2].mean(2), one=e[:, :, 0, :2], ok=ok.mean(2), goal=D["start"][..., 7:9])
def looks(q, goal): return np.linalg.norm(q[..., :2] - goal, axis=-1) + (.05 * np.clip(.8 - q[..., 2], 0, 1) if q.shape[-1] > 2 else 0)            # how far from the goal the model sees the end. Falling over counts extra
def per_start(q, t):
    """q: predicted ends (starts, pushes, 2 or 3). For each start: squared error of the ends and of the difference between two pushes (mm2), how many pairs of pushes with clearly different odds are in the right order, and does the push that looks best work. second: the same order after seeing one real push from that start, which corrects the prediction for the others."""
    c = q[..., :2] - t["end"]; K = q.shape[1]; r = dict(end=1e6 * (c ** 2).sum(-1).mean(1))
    if K == 1: return r
    D = t["ok"][:, :, None] - t["ok"][:, None]; on = D >= .3 - 1e-9; m = looks(q, t["goal"]); better = lambda m: (m[:, None] > m[:, :, None]) + .5 * (m[:, None] == m[:, :, None]); r |= dict(diff=1e6 * 2 * ((c - c.mean(1, keepdims=True)) ** 2).sum(-1).sum(1) / (K - 1), right=(better(m) * on).sum((1, 2)), pairs=on.sum((1, 2)).astype(float), best=np.take_along_axis(t["ok"], m.argmin(1)[:, None], 1)[:, 0]); a = b = 0
    for k in range(K): o = np.arange(K) != k; p = q.copy(); p[..., :2] += (t["one"][:, k] - q[:, k, :2])[:, None]; w = on[:, o][:, :, o]; a = a + (better(looks(p[:, o], t["goal"][:, o])) * w).sum((1, 2)); b = b + w.sum((1, 2))
    return r | dict(right2=a, pairs2=b.astype(float))
class Boot:
    """Draws test starts and training runs (an eye and a draw of recordings) again."""
    def __init__(s, starts, runs, n=10000, seed=1): g = np.random.default_rng(seed); s.w = g.multinomial(starts, np.full(starts, 1 / starts), n).astype(float); s.m = g.multinomial(runs, np.full(runs, 1 / runs), n) / runs
    def rate(s, A, B): """A: (runs, starts), B: (starts,)."""; return float(A.sum(1).mean() / B.sum()), ((s.w @ A.T) * s.m).sum(1) / (s.w @ B)
    def score(s, R, k):
        """order, second (share of pairs), diff, end (mm, root of the mean square), best (share)."""
        one = np.ones(R["end"].shape[1])
        if k in ("order", "second"): x, v = s.rate(*((R["right"], R["pairs"][0]) if k == "order" else (R["right2"], R["pairs2"][0])))
        else: x, v = s.rate(R[k], one)
        return (np.sqrt(x), np.sqrt(v)) if k in ("diff", "end") else (x, v)
def span(x, v): return [float(x), *(float(q) for q in np.quantile(v, (.025, .975)))]
def gather(X, test, arm, t): K = sorted(k for k in X if k.startswith(f"{test}|{arm}|")); P = [per_start(X[k], t) for k in K]; return {m: np.stack([p[m] for p in P]) for m in P[0]}, [int(k.split("|")[2]) for k in K]
