"""afterwards.py: everything that was asked after the results were seen. Not in the plan, and it replaces none of the plan's answers.

python afterwards.py            works everything out from the files in results/ and saves results/afterwards.json
python afterwards.py <step>     makes the files that it needs, with RUN and MULLIGAN set as in run.sh:
  train     small lab, more training runs: the same pairs with ordinary training, and both ways trained twice as long
  repeat    the whole small lab again, with new recordings, new test starts and new training runs. Needs a RUN of its own that holds only the released files
  random    same start with two random pushes instead of two that are spread out: round 1 and the small lab
  count     how often a person had to help when the object was not put back, and two facts about the real runs

The repeat and the random pushes were first made by two of the independent checkers."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../results"; os.environ.setdefault("RUN", "."); sys.path.insert(0, HERE)
from marks import truth, per_start, Boot, span
import round as R
SAME, NEW, TWICE, FOUR, PUSHED = R.MAIN, R.RIVAL, R.DOUBLE, R.FOUR, "same object, not put back"
PLAIN, LONG, LONGSAME, RANDOM = "2 per start, ordinary training", "new start, trained twice as long", "same start, trained twice as long", "same start, two random pushes"
KINDS = {"choosing": "order", "second try": "second", "differences": "diff", "differences, plain average": "diff plain", "usual pushes": "end", "usual pushes, plain average": "end plain"}


# ---------- what the models predicted, scored ----------
def scored(q, t):
    """per_start of marks.py, and the same errors as plain average distances. The plan's scores take the root of the mean square, which counts big misses more."""
    r = per_start(q, t); c = 1000 * (q[..., :2] - t["end"]); K = c.shape[1]; r["end plain"] = np.linalg.norm(c, axis=-1).mean(1)
    if K > 1: r["diff plain"] = np.linalg.norm(c[:, :, None] - c[:, None], axis=-1).sum((1, 2)) / (K * (K - 1))
    return r
class Lab:
    """One setting. runs: way -> (eye, draw) -> scores for each test start with varied pushes, and for each one with the usual push."""
    def __init__(s, q, files):
        X = {}
        for f in files: X.update(np.load(f"{OUT}/{f}"))
        D, U = ({k.split("|")[1]: X[k] for k in X if k.startswith(t + "|")} for t in ("test", "usualtest")); T, V = truth(D), truth(U); s.size = len(T["ok"]), len(V["ok"]); s.runs = {}
        for k in X:
            if k.startswith(f"R{q}_test|"): a, e, d = k.split("|")[1:]; s.runs.setdefault(a, {})[int(e), int(d)] = scored(X[k], T), scored(X[k.replace("_test|", "_usualtest|", 1)], V)
        s.runs[R.RULE] = {k: (scored(R.rule(D), T), scored(R.rule(U), V)) for k in s.runs[NEW]}
        for a in s.runs:
            if a.startswith(("doing nothing", "only more")): s.runs[a] = {k: s.runs[a][k[0], 0] for k in s.runs[NEW]}      # one model per eye, beside every draw
    def draws(s, a, keys, name, boot): P = [s.runs[a][k][name.startswith("usual")] for k in keys]; return boot.score({m: np.stack([p[m] for p in P]) for m in P[0]}, KINDS[name])
    def against(s, a, b, name):
        """a against b on the runs that both have, drawn as in the main test. Points more right, or share more error. Returns the value and its 10,000 draws."""
        ks = sorted(set(s.runs[a]) & set(s.runs[b])); B = Boot(s.size[name.startswith("usual")], len(ks)); x, y = s.draws(a, ks, name, B), s.draws(b, ks, name, B); return [x[i] - y[i] if name in ("choosing", "second try") else x[i] / y[i] - 1 for i in (0, 1)]
    def worth(s, name):
        """Gains over new start of same start and of half, twice and four times as many new-start recordings. With all runs: those of each way are drawn on their own, inside each eye."""
        g = np.random.default_rng(5); n = s.size[0]; B = Boot.__new__(Boot); B.w = g.multinomial(n, np.full(n, 1 / n), 10000).astype(float); v = {}
        for a in (NEW, SAME, TWICE, FOUR, "new start, half as many"):
            if a in s.runs: ks = sorted(s.runs[a]); eye = [sum(k[0] == e for k in ks) for e in R.EYES]; B.m = np.concatenate([g.multinomial(x, np.full(x, 1 / x), 10000) / x / len(eye) for x in eye], 1); v[a] = s.draws(a, ks, name, B)
        gain = lambda a: [v[a][i] - v[NEW][i] if name == "choosing" else 1 - v[a][i] / v[NEW][i] for i in (0, 1)]; return {a: gain(a) for a in v if a != NEW}
def recordings(W):
    """What 960 same-start recordings are worth, counted in new-start ones: straight lines between 480, 960, 1,920 and 3,840 on a doubling scale."""
    def at(i):
        s, two = W[SAME][i], W[TWICE][i]; half = W.get("new start, half as many"); four = W.get(FOUR); up = np.where(s <= two, s / two, 1 + (np.clip((s - two) / (four[i] - two), 0, 1) if four else 0)); down = -np.clip(s / half[i], 0, 1) if half else s / two; return 960 * 2 ** np.where(s >= 0, up, down)
    return span(at(0), at(1))
both = lambda x, y: [(x[i] + y[i]) / 2 for i in (0, 1)]                                # the average of two labs that share no recording


# ---------- the questions ----------
def simulated():
    L = {q: Lab(q, [f"round{q}_raw.npz"] + ["afterwards_smalllab_raw.npz"] * (q == "smalllab") + ["afterwards_random_raw.npz"] * (q in ("1", "smalllab"))) for q in ("1", *R.HARD)}; L["repeat"] = Lab("smalllab", ["repeat_smalllab_raw.npz"]); o = {}
    # 1. both ways of averaging the errors, and the plan's answers and verdict with the plain average
    o["same start against new start"] = {q: {n: span(*L[q].against(SAME, NEW, n)) for n in KINDS} for q in L}; files = {q: json.load(open(f"{OUT}/round{q}.json"))["answers"] for q in ("1", *R.HARD)}; plain = {q: dict(files[q]) for q in files}
    for q in plain:
        def case(b): m = L[q].against(SAME, b, "differences, plain average"); return {"diff": span(*m), "second": span(*L[q].against(SAME, b, "second try")), "diff by eye": [float(np.mean([L[q].runs[SAME][k][0]["diff plain"].mean() for k in L[q].runs[SAME] if k[0] == e]) / np.mean([L[q].runs[b][k][0]["diff plain"].mean() for k in L[q].runs[b] if k[0] == e]) - 1) for e in R.EYES]}
        plain[q]["differences"] = R.differences(case(NEW), [case(x) for x in ([R.RULE, R.NOTHING] if R.SETTING[q][5] else [R.RULE])]); plain[q]["gain in differences"] = case(NEW)["diff"]
    o["answers for differences with the plain average"] = {q: plain[q]["differences"] for q in plain}
    # 2. what the verdict hangs on
    rep = json.load(open(f"{OUT}/repeat_smalllab.json"))["answers"]; less = {q: dict(files[q], choosing="not better" if files[q]["choosing"] == "a little better" else files[q]["choosing"]) for q in files}; v = lambda x: R.verdict(x)["verdict"]
    o["the repeat's answers"] = {k: rep[k] for k in ("choosing", "differences", "elsewhere", "choosing, against the other ways")}
    o["verdict"] = {"as planned": v(files), "if 'a little better' did not rule out 'fails'": v(less), "with the repeat in place of the small lab": v(files | {"smalllab": rep}), "with the plain average": v(plain), "with the plain average and the repeat's answer at choosing": v(plain | {"smalllab": dict(plain["smalllab"], choosing=rep["choosing"])})}
    # 3. all ten settings together
    o["average of all ten settings"] = {n: span(*[np.mean([x[i] for x in X], 0) for i in (0, 1)]) for n in ("choosing", "differences") for X in [[L[q].against(SAME, NEW, n) for q in files]]}; o["settings where same start was ahead at choosing"] = sum(x["choosing"][0] > 0 for q, x in o["same start against new start"].items() if q in files)
    # 4. one way against another. The two small labs also together
    P = [(SAME, NEW), (PLAIN, NEW), (SAME, PLAIN), (RANDOM, NEW), (SAME, RANDOM), (LONG, NEW), (SAME, LONG), (LONGSAME, LONG), (TWICE, NEW), (SAME, TWICE), (FOUR, NEW), (FOUR, LONG), (PUSHED, NEW), (SAME, PUSHED), ("usual pushes", NEW)]; o["pairs of ways"] = {}
    for q in ("1", "smalllab", "repeat", "newtool"): o["pairs of ways"][q] = {f"{a} against {b}": {n: span(*L[q].against(a, b, n)) for n in KINDS} for a, b in P if a in L[q].runs and b in L[q].runs}
    o["pairs of ways"]["both small labs"] = {f"{a} against {b}": {n: span(*both(L["smalllab"].against(a, b, n), L["repeat"].against(a, b, n))) for n in KINDS} for a, b in P if f"{a} against {b}" in o["pairs of ways"]["repeat"]}
    # 5. what 960 same-start recordings are worth
    W3 = ("choosing", "differences", "usual pushes"); W = {(q, n): L[q].worth(n) for q in ("1", "smalllab", "repeat") for n in W3}; W |= {("both small labs", n): {a: both(W["smalllab", n][a], W["repeat", n][a]) for a in W["smalllab", n]} for n in W3}
    o["960 same-start recordings are worth this many new-start ones"] = {q: {n: recordings(W[q, n]) for n in W3} for q in ("1", "smalllab", "repeat", "both small labs")}; return o
def job(a): from_, n, seed, reps, draw = a; from real import compare; return compare(from_, n, np.random.default_rng(seed), reps=reps, draw=draw)
def alike(y, start, program, **_):
    """Do two runs from one start end alike more often than the success rates of their programs in that round alone would give?"""
    rd = np.array([k.split("|")[0] for k in start]); rate = np.array([y[(rd == a) & (program == b)].mean() for a, b in zip(rd, program)]); two = [(a, b) for v in np.unique(start) for i in [np.flatnonzero(start == v)] for x, a in enumerate(i) for b in i[:x]]
    return dict(pairs=len(two), share=float(np.mean([y[a] == y[b] for a, b in two])), expected=float(np.mean([rate[a] * rate[b] + (1 - rate[a]) * (1 - rate[b]) for a, b in two])))
def robots():
    """The real-robot step with 64 repeats on each draw instead of 8. Then without the runs that had already ended and without pairs from two sessions."""
    from multiprocessing import Pool; from real import state, twos, N; Z, C = np.load(f"{OUT}/real_raw.npz"), np.load(f"{OUT}/afterwards_real_rows.npz"); T = ("marker", "square"); full = {t: {k: Z[f"{t}|{k}"] for k in ("x", "y", "start", "program")} for t in T}; clean = {}; o = {}
    for t in T: keep = ~C[f"{t}|over"]; clean[t] = {k: v[keep] for k, v in full[t].items()}; clean[t]["start"] = np.array([f"{a}|{b}" for a, b in zip(clean[t]["start"], C[f"{t}|session"][keep])])
    with Pool(int(os.environ.get("JOBS", 4))) as p:
        for name, Q, draws in (("as planned, more repeats", full, 200), ("without the two slips", clean, 200)):
            A = [p.map(job, [(Q[t], N, [3, k, i], 1, False) for i in range(400)], chunksize=8) for k, t in enumerate(T)]; W = [p.map(job, [(Q[t], N, [4, k, i], 64, True) for i in range(draws)], chunksize=1) for k, t in enumerate(T)]; f = lambda x: (np.array([y[0] for y in x]), np.array([y[1] for y in x], float)); A, W = [f(x) for x in A], [f(x) for x in W]; o[name] = {}
            for t, (a, c), (w, d) in zip((*T, "both tasks"), A + [tuple(A[0][i] + A[1][i] for i in (0, 1))], W + [tuple(W[0][i] + W[1][i] for i in (0, 1))]): s, n = a.sum(0) / c.sum(); b = dict(pairs=int(c.mean()), same=float(s), new=float(n), more=[float(s - n), *(float(x) for x in np.quantile((w[:, 0] - w[:, 1]) / d, (.025, .975)))], runs=int(sum(len(Q[x]["y"]) for x in ((t,) if t in T else T)))); o[name][t] = b | dict(answer=state(b))
    o["two runs from one start end alike"] = {t: alike(**full[t]) for t in T}
    o["runs that had already ended"] = {t: int(C[f"{t}|over"].sum()) for t in T}; o["pairs from two sessions"] = {t: int(sum(C[f"{t}|session"][a] != C[f"{t}|session"][b] for a, b in twos(full[t]["start"], full[t]["y"]))) for t in T}; return o


# ---------- making the files ----------
def train():
    from arms import run; P = R.plan("smalllab")[1]; S, N = ([j for j in P if j["arm"] == a] for a in (SAME, NEW)); f = f"{os.environ['RUN']}/Asmalllab_predictions.npz"
    run([dict(j, arm=PLAIN, how={}) for j in S] + [dict(j, arm=LONG, how=dict(steps=1600)) for j in N] + [dict(j, arm=LONGSAME, how=dict(j["how"], steps=1600)) for j in S], f); np.savez_compressed(f"{OUT}/afterwards_smalllab_raw.npz", **np.load(f))
def repeat():
    """The small lab with seed 27100 and with other random numbers in training. Same eyes, same old recordings, same forecaster to start from."""
    import arms; RUN = os.environ["RUN"]; R.SETTING["smalllab"] = (27100, *R.SETTING["smalllab"][1:]); old = arms.train; arms.train = lambda e, d, *a, **k: old(e, d + 100, *a, **k); R.make("smalllab"); extra = f"{RUN}/extra_predictions.npz"
    arms.run([dict(j, arm=PLAIN, how={}) for j in R.plan("smalllab")[1] if j["arm"] == SAME], extra); r, X, D, U = R.judge("smalllab"); r["answers"] = R.answers(r, 2000); json.dump(r, open(f"{OUT}/repeat_smalllab.json", "w"), indent=1)
    np.savez_compressed(f"{OUT}/repeat_smalllab_raw.npz", **X, **np.load(extra), **{f"{n}|{k}": np.asarray(d[k], np.float32) for n, d in (("test", D), ("usualtest", U)) for k in ("start", "act", "end", "simple")})
def random_pair(a):
    import gen, sim as E; seed, i, hid, slip, tool = a; r = np.random.default_rng([seed, i]); s = E.new_start(r, hid, range(6), tool); Q = r.normal(size=(2, 4)); out = []
    for q in Q: u = E.push(s, q, 1.); P, A, I, _ = E.run(s, u, r, slip, True); out.append((i, gen.row(s), P, A, I))
    return out
def random():
    """The same starts as the same-start recordings, but both pushes of a pair are drawn on their own, as new start draws them."""
    from multiprocessing import Pool; import torch; from arms import run; from world import Eye, codes; RUN = os.environ["RUN"]; X = {}
    for q, sets in (("1", 8), ("smalllab", 4)):
        seed, hid, slip, N, draws, base, tool = R.SETTING[q]; name = f"R{q}_random2"; idx = [i for e in R.EYES for d in range(sets) for i in range(((e - 1) * draws + d) * N // 2, ((e - 1) * draws + d + 1) * N // 2)]; D, Z = [], {e: [] for e in R.EYES}
        for b in range(0, len(idx), 480):
            with Pool(int(os.environ.get("JOBS", 4))) as p: y = [x for w in p.map(random_pair, [(seed + 3, i, hid, slip, tool) for i in idx[b:b + 480]], chunksize=8) for x in w]
            D.append([np.array([x[j] for x in y]) for j in range(4)]); I = np.stack([x[4] for x in y])
            for e in R.EYES: m = Eye(); m.load_state_dict(torch.load(f"{RUN}/eye_s{e}.pt")); m.eval(); Z[e].append(codes(m, I.reshape(-1, 64, 64, 3)).numpy().reshape(*I.shape[:-3], -1))
        np.savez(f"{RUN}/{name}.npz", **{n: np.concatenate([d[j] for d in D]).astype(int if j == 0 else np.float32) for j, n in enumerate(("group", "start", "pose", "act"))})
        for e in R.EYES: np.save(f"{RUN}/z_{name}_s{e}.npy", np.concatenate(Z[e]).astype(np.float32))
        f = f"{RUN}/{name}_predictions.npz"; run([dict(j, arm=RANDOM, set=name, at=(j["eye"] - 1) * sets + j["draw"]) for j in R.plan(q)[1] if j["arm"] == SAME and j["draw"] < sets], f); X |= dict(np.load(f))
    np.savez_compressed(f"{OUT}/afterwards_random_raw.npz", **X)
def count():
    import glob, pandas as pd; from real import TASKS, T, WINDOW; RUN, D = os.environ["RUN"], os.environ["MULLIGAN"]; o, rows = {}, {}
    for q in ("1", "smalllab", "newtool"): X = np.load(f"{RUN}/R{q}_play4.npz"); P, S = X["pose"].reshape(-1, 4, 9, 7), X["start"].reshape(-1, 4, 14); moved = np.linalg.norm(S[:, 1:, 4:6] - P[:, :-1, -1, :2], axis=-1) > 1e-5; turned = np.abs(np.angle(np.exp(1j * (S[:, 1:, 6] - P[:, :-1, -1, 4])))) > 1e-4; h = (moved | turned).mean(); o[q] = {"objects": len(P), "a person helped in this share of the gaps": float(h), "objects handled per 960 recordings": float(240 + 720 * h)}
    for t in TASKS:                                                                      # the same runs in the same order as in real_raw.npz. over: the run had ended before the 7 seconds were over. session: only a number
        v = []
        for rd in T: d = f"{D}/real-{t}-d2-r{rd}-eval"; n = pd.concat([pd.read_parquet(f, columns=["episode_index"]) for f in sorted(glob.glob(d + "/data_*.parquet"))]).groupby("episode_index").size(); p = pd.read_parquet(d + "/meta_episode_provenance.parquet").set_index("episode_index"); v += [(p.num_steps[e] < WINDOW, f"{rd} {p.session_id[e]}") for e, k in n.items() if k >= WINDOW + 5]
        rows |= {f"{t}|over": np.array([x[0] for x in v]), f"{t}|session": np.unique([x[1] for x in v], return_inverse=True)[1]}
    json.dump(o, open(f"{OUT}/afterwards_handling.json", "w"), indent=1); np.savez_compressed(f"{OUT}/afterwards_real_rows.npz", **rows)
if __name__ == "__main__":
    if len(sys.argv) > 1: dict(train=train, repeat=repeat, random=random, count=count)[sys.argv[1]]()
    else: o = dict(simulated=simulated(), robots=robots(), handling=json.load(open(f"{OUT}/afterwards_handling.json"))); json.dump(o, open(f"{OUT}/afterwards.json", "w"), indent=1); print(json.dumps(o, indent=1))
