"""real.py facts | practice | rehearse | test    Real robot runs of another lab (Mulligan): a marker into a holder, a nut onto a peg. The question: which of two runs from the same start will succeed? A simple model learns it from the first seconds of the motion, from same-start or from new-start recordings, the same number of each. This step is reported and decides nothing: in rehearsals it could not see a gain of the size that counts.
facts: counts only, no outcome. practice: rounds 00 and 01. rehearse: the whole step on made-up outcomes, to see what it can find. test: rounds 02 to 05, once."""
import glob, os, sys, json, hashlib, numpy as np
D = os.environ.get("MULLIGAN", "."); TASKS = dict(marker=("pen", "holder"), square=("nut", "peg")); P, T = ("00", "01"), ("02", "03", "04", "05"); WINDOW = 105                # 7 seconds at 15 pictures a second
N, PAIR, GAIN, WEAK = 160, .5, .02, .55                                                 # runs to learn from, weight of the paired loss (both as in the simulation), smallest gain that counts, and the share of pairs that the better way must get right for the step to say anything
def rows(rounds, outcomes=True):
    """One row per run: which start, which program, what is known after 7 seconds, and did it succeed in the end."""
    import pandas as pd; out = {}
    for t, (o, goal) in TASKS.items():
        E, short, again = [], 0, 0
        for rd in rounds:
            d = f"{D}/real-{t}-d2-r{rd}-eval"; x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(d + "/data_*.parquet"))]); p = pd.read_parquet(d + "/meta_episode_provenance.parquet").set_index("episode_index"); first = p.groupby("start_key").session_id.min()
            for e, g in x.groupby("episode_index"):
                if len(g) < WINDOW + 5: short += 1; continue                            # it ended before the 7 seconds were over
                g = g.iloc[:WINDOW]; c1 = lambda k: np.stack(g[k]); one = lambda k: float(np.ravel(g[k].iloc[0])[0]); h = c1("observation.state.cartesian_position"); w = c1("observation.state.gripper_position").ravel(); u = c1("telemetry.franka.motor_torques_external"); v = c1("action.cartesian_velocity"); S = [one(k) for k in (f"{o}_x", f"{o}_y", f"{o}_yaw", f"{goal}_x", f"{goal}_y")]; k = np.linspace(0, WINDOW - 1, 9).astype(int); c = np.flatnonzero((w[1:] > .5) & (w[:-1] <= .5)); r = h[k][:, :3] - np.r_[.48 + S[0], S[1] - .05, 0]     # the hand against the object; .48 and -.05 is where the table's origin lies for the robot (from the practice rounds)
                E.append((f"{rd}|{S[0]:.4f}|{S[1]:.4f}|{S[2]:.4f}|{S[3]:.4f}|{S[4]:.4f}", p.policy_key[e], np.r_[S[0], S[1], np.sin(S[2]), np.cos(S[2]), S[3], S[4], r.ravel(), np.sin(h[k, 5]), np.cos(h[k, 5]), w[k], u[k[4:]].ravel(), np.abs(v).mean(0), v.std(0), (c[0] if len(c) else WINDOW) / WINDOW, len(c)], float(p.success[e]) if outcomes else np.nan))
        out[t] = dict(start=np.array([e[0] for e in E]), program=np.array([e[1] for e in E]), x=np.array([e[2] for e in E]), y=np.array([e[3] for e in E]), short=short)
    return out
def fit(X, y, pairs, pair, ridge=30., steps=12):
    """A straight-line model of the odds. pairs: runs from one start of which only the first succeeded. Their part of the loss compares the two runs, so what they share cancels out."""
    A = np.c_[X, np.ones(len(X))]; d = A[pairs[:, 0]] - A[pairs[:, 1]] if len(pairs) else np.zeros((0, A.shape[1])); b = np.zeros(A.shape[1]); R = np.eye(A.shape[1]) * ridge; R[-1, -1] = 1e-3; two = 1. / max(1, len(d)) * len(X) * pair * (2 * len(d) / len(X)); one = 1 - pair if len(d) else 1.
    for _ in range(steps): p = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30))); q = 1 / (1 + np.exp(-np.clip(d @ b, -30, 30))); g = one * A.T @ (p - y) - two * d.T @ (1 - q) + R @ b; H = one * (A * (p * (1 - p))[:, None]).T @ A + two * (d * (q * (1 - q))[:, None]).T @ d + R; b = b - np.linalg.solve(H, g)
    return lambda Z: np.c_[Z, np.ones(len(Z))] @ b
def twos(g, y): return np.array([(a, b) for v in np.unique(g) for i in [np.flatnonzero(g == v)] for a in i for b in i if y[a] > y[b]]).reshape(-1, 2)
def compare(R, n, r, folds=4, draw=False, reps=1):
    """Starts are split into parts. On each part, models are tested that learned from n runs of the other parts: two runs from each of n/2 starts, or one run from each of n starts, with the same share of each program. Returns, for all pairs of test runs from one start with different outcomes, how many each way puts in the right order. draw: draws the starts again first."""
    X, y, g, pol = R["x"], R["y"], R["start"], R["program"]; u = np.unique(g); by = {k: np.flatnonzero(g == k) for k in u}; us = r.choice(u, len(u)) if draw else u; name = {k: i for i, k in enumerate(u)}; right = np.zeros(2); count = 0
    for turn in range(folds * reps):
        q = turn % folds; part = r.permutation(len(u)) % folds if q == 0 else part
        tr = [k for k in us if part[name[k]] != q]; te = [k for k in us if part[name[k]] == q]; two = [k for k in tr if len(by[k]) > 1]; two = [two[i] for i in r.permutation(len(two))[:n // 2]]; S = [r.choice(by[k], 2, replace=False) for k in two]; want = np.unique(pol[np.concatenate(S)], return_counts=True); need = dict(zip(*want)); V = []
        for k in (tr[i] for i in r.permutation(len(tr))):                                # new starts, one run each, until every program has the same number of runs as in the same-start set
            c = [i for i in by[k] if need.get(pol[i], 0) > 0]
            if c: i = max(c, key=lambda i: (need[pol[i]], r.random())); need[pol[i]] -= 1; V.append(i)
        S = np.array(S); V = np.array(V); al = np.concatenate([by[k] for k in dict.fromkeys(tr)]); m, s = X[al].mean(0), X[al].std(0) + 1e-9; Z = np.clip((X - m) / s, -4, 4); d = np.array([(a, b) if y[a] > y[b] else (b, a) for a, b in S if y[a] != y[b]]).reshape(-1, 2); i = S.ravel(); at = {}; pos = np.array([np.arange(2 * j, 2 * j + 2) for j in range(len(S))]); dd = np.array([(p[0], p[1]) if y[a] > y[b] else (p[1], p[0]) for (a, b), p in zip(S, pos) if y[a] != y[b]]).reshape(-1, 2)
        fs, fv = fit(Z[i], y[i], dd, PAIR)(Z), fit(Z[V], y[V], np.zeros((0, 2), int), 0.)(Z)
        for k in te:
            for a in by[k]:
                for b in by[k]:
                    if y[a] > y[b]: count += 1; right += [fs[a] > fs[b], fv[a] > fv[b]]
    return right, count
def some(a): R, n, seed, reps, draw = a; r = np.random.default_rng(seed); return compare(R, n, r, reps=reps, draw=draw)
def both(R, n, reps=60, draws=400, inner=8, seed=0, jobs=4):
    """Share of pairs in the right order for each way, by task and together, and the difference with a 95% interval. For the interval all starts are drawn again, those to learn from too, and the whole step is repeated `inner` times on each draw."""
    from multiprocessing import Pool
    out = {}; tasks = list(R)
    with Pool(jobs) as p: A = p.map(some, [(R[t], n, [seed, k, i], 1, False) for k, t in enumerate(tasks) for i in range(reps)], chunksize=4); W = p.map(some, [(R[t], n, [seed, 9, k, i], inner, True) for k, t in enumerate(tasks) for i in range(draws)], chunksize=4)
    f = lambda Q: (np.array([q[0] for q in Q]), np.array([q[1] for q in Q], float)); q = [(*f(A[k * reps:(k + 1) * reps]), *f(W[k * draws:(k + 1) * draws])) for k in range(len(tasks))]
    def put(a, c, w, wc): d = (w[:, 0] - w[:, 1]) / np.maximum(wc, 1); s, v = a.sum(0) / c.sum(); return dict(pairs=int(c.mean()), same=float(s), new=float(v), more=[float(s - v), *(float(x) for x in np.quantile(d, (.025, .975)))])
    for t, v in zip(tasks, q): out[t] = put(*v)
    out["both tasks"] = put(*(sum(v[i] for v in q) for i in range(4))); return out
def state(b):
    x, lo, hi = b["more"]; return "too weak to say" if max(b["same"], b["new"]) < WEAK else "agrees" if x >= GAIN and lo > 0 else "disagrees" if hi < GAIN else "too weak to say"
def fixed(R):
    """How much of success is fixed by the start? Two runs from one start, by different programs or not: do they turn out alike more often than two runs from different starts of the same round and task?"""
    y, g, rd = R["y"], R["start"], np.array([k.split("|")[0] for k in R["start"]]); e = y - np.array([y[(rd == a) & (R["program"] == b)].mean() for a, b in zip(rd, R["program"])]); i = np.array([(a, b) for v in np.unique(g) for k in [np.flatnonzero(g == v)] for x, a in enumerate(k) for b in k[:x]]); r = np.random.default_rng(1); u = np.unique(g); w = np.searchsorted(u, g[i[:, 0]]); c = np.bincount(w, e[i[:, 0]] * e[i[:, 1]], len(u)); n = np.bincount(w, minlength=len(u)); f = lambda k: c[k].sum() / n[k].sum() / (e ** 2).mean(); return [float(f(np.arange(len(u)))), *(float(v) for v in np.quantile([f(r.integers(len(u), size=len(u))) for _ in range(4000)], (.025, .975)))]
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "facts":
        for t, v in rows(T, outcomes=False).items(): n = np.unique(v["start"], return_counts=True)[1]; print(t, len(v["start"]), "runs of 7 seconds or more,", v["short"], "shorter;", len(n), "starts,", int((n > 1).sum()), "with two or more runs;", dict(zip(*(q.tolist() for q in np.unique(n, return_counts=True)))), "programs", len(np.unique(v["program"])))
    if c == "practice": R = rows(P); print(json.dumps(both(R, 80), indent=1)); print("fixed by the start:", {t: np.round(fixed(v), 2).tolist() for t, v in R.items()})
    if c == "rehearse":
        # inputs of the test rounds, outcomes made up: odds from what a model learned on the practice rounds, plus a part that belongs to the start. How large that part is, as a share of what the motion doesn't explain
        Q, R = rows(P), rows(T, outcomes=False)
        for start in (0., .1, .25, .5):
            res = []
            for k in range(12):
                M = {}
                for t in R:
                    X = Q[t]["x"]; m, s = X.mean(0), X.std(0) + 1e-9; f = fit(np.clip((X - m) / s, -4, 4), Q[t]["y"], np.zeros((0, 2), int), 0.); g = np.random.default_rng([k, len(t)]); z = f(np.clip((R[t]["x"] - m) / s, -4, 4)); z = 1.5 * (z - z.mean()); u = np.unique(R[t]["start"], return_inverse=True)[1]; e = np.sqrt(start) * g.normal(size=u.max() + 1)[u] + np.sqrt(1 - start) * g.normal(size=len(z)); M[t] = dict(R[t], y=(z + 1.8 * e > .5).astype(float))
                v = both(M, N, reps=16, draws=60, inner=4, seed=k); v = v["square"]; res.append((v["more"], state(v), fixed(M["square"])[0], v["same"], v["new"]))
            print(f"nut task, made-up outcomes, {start:.0%} of the rest fixed by the start (measured as {np.mean([r[2] for r in res]):.2f}): same start {np.mean([r[3] for r in res]):.3f}, new start {np.mean([r[4] for r in res]):.3f}, difference {100 * np.mean([r[0][0] for r in res]):+.1f} points, scatter {100 * np.std([r[0][0] for r in res]):.1f}, interval {100 * np.mean([r[0][2] - r[0][1] for r in res]):.1f} wide;", {s: sum(r[1] == s for r in res) for s in ("agrees", "too weak to say", "disagrees")}, flush=True)
    if c == "test":
        from round import guard, OUT; files = sorted(f for t in TASKS for r in T for n in ("data_*.parquet", "meta_episode_provenance.parquet") for f in glob.glob(f"{D}/real-{t}-d2-r{r}-eval/{n}")); R = rows(T, outcomes=False); assert [len(R[t]["start"]) for t in TASKS] == [692, 883], "these are not the planned runs"; h = hashlib.sha256(b"".join(hashlib.sha256(open(f, "rb").read()).digest() for f in files)).hexdigest(); com = guard("real", f"{len(files)} files of rounds 02 to 05, checksum {h}"); R = rows(T); r = both(R, N); r["state"] = {t: state(r[t]) for t in (*TASKS, "both tasks")}; r["runs to learn from"] = N; r["fixed by the start"] = {t: fixed(v) for t, v in R.items()}; r["half as many runs, reported"] = both(R, N // 2, seed=1)
        r["order by the program's own success rate, reported"] = {t: float(np.mean([m[v["program"][a]] > m[v["program"][b]] for a, b in twos(v["start"], v["y"])])) for t, v in R.items() for m in [{k: v["y"][v["program"] == k].mean() for k in np.unique(v["program"])}]}
        np.savez_compressed(f"{OUT}/real_raw.npz", commit=com, **{f"{t}|{k}": v[k] for t, v in R.items() for k in ("x", "y", "start", "program")}); json.dump(r, open(f"{OUT}/real.json", "w"), indent=1); print("saved")
