"""real.py facts | practice | rehearse | test   Real robot runs of another lab (Mulligan). The question: what does closing the gripper do, given where the object lies, how the arm stands and where the hand closes? A small network learns it from same-start or from new-start recordings, the same number of each.
facts: counts only. practice: rounds 00 and 01. rehearse: the whole step on made-up outcomes, to see what it can find. test: rounds 02 to 05, once."""
import glob, os, sys, json, warnings, numpy as np, pandas as pd, torch, torch.nn as nn; warnings.filterwarnings("ignore"); torch.set_num_threads(1)
D = os.environ.get("MULLIGAN", "."); GRIP = (.48, -.05, .107)                              # from the practice rounds: where the table's origin lies for the robot, and how far in front of the wrist the gripper holds
def events(d):
    x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(d + "/data_*.parquet"))]); p = pd.read_parquet(d + "/meta_episode_provenance.parquet").set_index("episode_index"); R = []; o = "pen" if "pen_x" in x else "nut"
    for e, g in x.groupby("episode_index"):
        c1 = lambda k: np.stack(g[k]); w = c1("observation.state.gripper_position").ravel(); a = c1("action.gripper_position").ravel(); h = c1("observation.state.cartesian_position"); u = c1("telemetry.franka.motor_torques_external"); q = c1("observation.state.joint_position"); c = np.flatnonzero((a[1:] > .5) & (a[:-1] <= .5))
        if not len(c) or c[0] + 30 >= len(w) or c[0] < 10: continue                    # no closing, or too close to the ends of the film
        c = c[0]; R.append(dict(start=f"{os.path.basename(d)}|{p.session_id[e]}|{p.start_id[e]}", policy=p.policy_key[e], S=[float(np.ravel(g[f"{o}_{k}"].iloc[0])[0]) for k in ("x", "y", "yaw")], H=h[c + 3], q=q[c + 3], before=u[c - 10:c].mean(0), y=np.r_[w[c + 15], u[c + 10:c + 20].mean(0) - u[c - 10:c].mean(0)]))
    return R
def table(R):
    S, H, q, B, Y = (np.array([r[k] for r in R]) for k in ("S", "H", "q", "before", "y")); hy = H[:, 5]; c, s = np.cos(hy), np.sin(hy); o = H[:, :2] - S[:, :2] - np.array(GRIP[:2]) - GRIP[2] * np.c_[c, s]; cy, sy = np.cos(S[:, 2]), np.sin(S[:, 2]); along = np.c_[o[:, 0] * cy + o[:, 1] * sy, -o[:, 0] * sy + o[:, 1] * cy]; d = hy - S[:, 2]
    return np.c_[S[:, :2], sy, cy, along, H[:, 2], np.sin(H[:, 3]), np.cos(H[:, 3]), H[:, 4], s, c, np.sin(d), np.cos(d), q, B], Y, np.array([r["start"] for r in R]), np.array([r["policy"] for r in R])
def net(X, Y, g, pair, seed, steps=400):
    torch.manual_seed(seed); X, Y = torch.tensor(X).float(), torch.tensor(Y).float(); f = nn.Sequential(nn.Linear(X.shape[1], 64), nn.SiLU(), nn.Dropout(.2), nn.Linear(64, 64), nn.SiLU(), nn.Dropout(.2), nn.Linear(64, Y.shape[1])); o = torch.optim.AdamW(f.parameters(), 3e-3, weight_decay=.1); sch = torch.optim.lr_scheduler.CosineAnnealingLR(o, steps); _, q = np.unique(g, return_inverse=True); q = torch.tensor(q); c = torch.bincount(q).float()
    for _ in range(steps):
        e = f(X + .05 * torch.randn_like(X)) - Y; l = (e ** 2).mean()
        if pair: m = torch.zeros(len(c), e.shape[1]).index_add_(0, q, e) / c[:, None]; d = (e - m[q])[c[q] > 1]; l = (1 - pair) * l + pair * 2 * (d ** 2).mean()
        o.zero_grad(); l.backward(); o.step(); sch.step()
    f.eval(); return lambda Z: f(torch.tensor(Z).float()).detach().numpy()
def compare(X, Y, g, N, reps, pair, seed=0, folds=4):
    """Starts are split into parts. On each part, networks are tested that learned from N runs of the other parts: two runs from each of N/2 starts, or one run from each of N starts. Returns per test start: squared error of the difference between its runs, squared error itself, and what knowing nothing gives."""
    r = np.random.default_rng(seed); u = np.unique(g); by = {k: np.flatnonzero(g == k) for k in u}; E = {k: np.zeros((len(u), 2)) for k in ("same", "new")}; base = np.zeros((len(u), 2)); n = np.zeros(len(u))
    for rep in range(reps):
        part = r.permutation(len(u)) % folds
        for p in range(folds):
            tr = [k for k, q in zip(u, part) if q != p]; two = [k for k in tr if len(by[k]) > 1]; assert len(tr) >= N and len(two) >= N // 2, (len(tr), len(two)); S = np.concatenate([r.choice(by[k], 2, replace=False) for k in r.permutation(two)[:N // 2]]); V = np.array([r.choice(by[k]) for k in r.permutation(tr)[:N]]); allr = np.concatenate([by[k] for k in tr]); m, s, my, sy = X[allr].mean(0), X[allr].std(0) + 1e-6, Y[allr].mean(0), Y[allr].std(0); z = np.clip((X - m) / s, -4, 4); y = np.clip((Y - my) / sy, -4, 4)
            P = {"same": net(z[S], y[S], g[S], pair, rep)(z), "new": net(z[V], y[V], g[V], 0., rep)(z)}
            for i in np.flatnonzero(part == p):
                t = by[u[i]]
                if len(t) < 2: continue
                d = lambda e: 2 * ((e - e.mean(0)) ** 2).sum(0).mean() / (len(t) - 1); n[i] += 1; base[i] += d(y[t]), (y[t] ** 2).mean()
                for k in P: e = P[k][t] - y[t]; E[k][i] += d(e), (e ** 2).mean()
    on = n > 0; return {k: v[on] / n[on, None] for k, v in E.items()}, base[on] / n[on, None]
def ratio(E, base, seed=1):
    """Error of same-start against new-start training, minus 1, with a 95% interval from drawing the test starts again. First for differences, then for the result itself."""
    g = np.random.default_rng(seed); n = len(base); w = g.multinomial(n, np.full(n, 1 / n), 10000).astype(float); out = {}
    for j, k in enumerate(("difference", "itself")): a, b, c = E["same"][:, j], E["new"][:, j], base[:, j]; v = np.sqrt((w @ a) / (w @ b)) - 1; out[k] = dict(same=float(1 - a.sum() / c.sum()), new=float(1 - b.sum() / c.sum()), more_error=[float(np.sqrt(a.sum() / b.sum()) - 1), *(float(q) for q in np.quantile(v, (.025, .975)))])
    return out
N, REPS, PAIR, LESS = 160, 12, .5, .025                                                 # runs to learn from, repeats, weight of the paired loss (as in the simulation), smallest gain that counts
def state(v): return "agrees" if v[0] <= -LESS and v[2] < 0 else "disagrees" if v[1] > -LESS else "too weak to say"
def rows(rounds): return {t: table([e for r in rounds for e in events(f"{D}/real-{t}-d2-r{r}-eval")]) for t in ("marker", "square")}
def both(R, N, reps, seed=0, jobs=4):
    """Both tasks together: the test starts of both are drawn again."""
    from multiprocessing import Pool
    with Pool(jobs) as p: Z = p.starmap(compare, [(X, Y, g, N, 1, PAIR, 100 * seed + i) for X, Y, g, _ in R.values() for i in range(reps)])
    out, E, B = {}, {"same": [], "new": []}, []
    for k, t in enumerate(R): z = Z[k * reps:(k + 1) * reps]; e = {a: np.mean([q[0][a] for q in z], 0) for a in E}; b = np.mean([q[1] for q in z], 0); out[t] = ratio(e, b) | {"starts": len(b)}; [E[a].append(e[a]) for a in E]; B.append(b)
    out["both tasks"] = ratio({a: np.concatenate(v) for a, v in E.items()}, np.concatenate(B)) | {"starts": sum(map(len, B))}; return out
def shared(X, Y, g, seed=0):
    """How much of what a network gets wrong is the same for all runs from one start? That is what is hidden but fixed."""
    r = np.random.default_rng(seed); u = np.unique(g); part = dict(zip(u, r.permutation(len(u)) % 5)); q = np.array([part[k] for k in g]); m, s, my, sy = X.mean(0), X.std(0) + 1e-6, Y.mean(0), Y.std(0); z, y = np.clip((X - m) / s, -4, 4), np.clip((Y - my) / sy, -4, 4); e = np.zeros_like(y)
    for p in range(5): e[q == p] = np.mean([net(z[q != p], y[q != p], g[q != p], 0., i)(z[q == p]) for i in range(5)], 0) - y[q == p]
    e = e - e.mean(0); a = [np.array([e[i] * e[j] for x, i in enumerate(k) for j in k[:x]]).mean(0) for k in (np.flatnonzero(g == v) for v in u) if len(k) > 1]; g2 = np.random.default_rng(1); a = np.array(a); t = lambda v: v.mean() / (e ** 2).mean(); return [float(t(a)), *(float(x) for x in np.quantile([t(a[g2.integers(len(a), size=len(a))]) for _ in range(2000)], (.025, .975)))]
if __name__ == "__main__":
    c = sys.argv[1]; P, T = ("00", "01"), ("02", "03", "04", "05")
    if c == "facts":
        for t, (X, Y, g, pol) in rows(T).items(): n = np.unique(g, return_counts=True)[1]; print(t, "test rounds:", len(g), "runs with a closing,", len(n), "starts,", (n > 1).sum(), "with two or more; runs per start", dict(zip(*map(lambda v: v.tolist(), np.unique(n, return_counts=True)))), "programs", len(np.unique(pol)))
    if c == "practice": R = rows(P); print(json.dumps(both(R, 40, 12), indent=1)); print({t: np.round(shared(*v[:3]), 2).tolist() for t, v in R.items()})
    if c == "rehearse":
        # inputs of the test rounds, outcomes made up: what a network says that learned from the practice rounds, plus noise of the size it leaves over there. part: how much of the noise is the same for all runs from one start
        Q, R = rows(P), rows(T)
        for part in (0., .25, .5, .8):
            res = []
            for k in range(12):
                M = {}
                for t in R:
                    X, Y, g, _ = Q[t]; m, s, my, sy = X.mean(0), X.std(0) + 1e-6, Y.mean(0), Y.std(0); f = net(np.clip((X - m) / s, -4, 4), np.clip((Y - my) / sy, -4, 4), g, 0., k, 800); Z, h = np.clip((R[t][0] - m) / s, -4, 4), R[t][2]; y = f(Z); r = np.random.default_rng(k); u = np.unique(h, return_inverse=True)[1]; left = .7; y = y + left * (np.sqrt(part) * r.normal(size=(u.max() + 1, y.shape[1]))[u] + np.sqrt(1 - part) * r.normal(size=y.shape)); M[t] = (R[t][0], y, h, None)
                v = both(M, N, 3, k)["both tasks"]["difference"]["more_error"]; res.append((v[0], state(v), v[2] - v[1]))
            print(f"made-up outcomes, {part:.0%} of the noise fixed by the start: same start has {100 * np.mean([r[0] for r in res]):+.1f}% more error in differences, interval {100 * np.mean([r[2] for r in res]):.1f} wide;", {s: sum(r[1] == s for r in res) for s in ("agrees", "too weak to say", "disagrees")}, flush=True)
    if c == "test":
        from round import guard, OUT; Rt = {t: [f"{D}/real-{t}-d2-r{r}-eval" for r in T] for t in ("marker", "square")}; assert all(glob.glob(d + "/data_*.parquet") for v in Rt.values() for d in v), "data missing"; com = guard("real", "rounds 02 to 05 of the marker and the nut task"); R = rows(T); r = both(R, N, REPS); r["state"] = state(r["both tasks"]["difference"]["more_error"]); r["runs to learn from"] = N; r["left-over shared by runs from one start"] = {t: shared(*v[:3]) for t, v in R.items()}
        r["half as many and other training, reported"] = {f"{n} runs": both(R, n, 6, 7)["both tasks"] for n in (80,)}; np.savez_compressed(f"{OUT}/real_raw.npz", commit=com, **{f"{t}|{k}": v[i] for t, v in R.items() for i, k in enumerate(("in", "out", "start", "program"))}); json.dump(r, open(f"{OUT}/real.json", "w"), indent=1); print("saved")
