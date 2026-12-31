"""round.py make <round>      makes the recordings and tests of a round, trains everything and saves what the models predict. Shows no result.
round.py open <round>      once: compares the predictions with what really happened, and saves results/<round>.json and results/<round>_raw.npz
round.py verdict           applies the plan's one rule
Rounds: 1, and the settings of round 2a: none, much, exact, sloppy, few, many, boxes. Before the plan is frozen only practice rounds (P...) can be made. A round opens only if the plan is frozen, the code is still the frozen code and it was never opened before. The opening is a commit of its own, made before any result is worked out."""
import os, sys, json, subprocess, hashlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../results"; RUN = os.environ["RUN"]
IDEA = dict(K=2, how=dict(pair=.5))                                                     # chosen on practice recordings: pushes per start, and how much the paired loss counts
# setting: seed, hidden, reset error, recordings, draws per eye, kinds of object
SETTING = {"1": (5000, 1, .005, 960, 8, "012345"), "none": (5100, 0, .005, 960, 6, "012345"), "much": (5200, 2, .005, 960, 6, "012345"), "exact": (5300, 1, 0, 960, 6, "012345"), "sloppy": (5400, 1, .010, 960, 6, "012345"), "few": (5500, 1, .005, 240, 6, "012345"), "many": (5600, 1, .005, 3840, 2, "012345"), "boxes": (5700, 1, .005, 960, 6, "0"),
           "Ptry": (3800, 1, .005, 960, 1, "012345")}
HARD = ("none", "much", "exact", "sloppy", "few", "many", "boxes"); EYES = (1, 2, 3)
def git(*a):
    r = subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True)
    if r.returncode: sys.exit(f"git gave no answer: {r.stderr.strip()}")
    return r.stdout.strip()
def frozen():
    """The commit that froze the plan. Stops if there is none, or if any code changed since then."""
    c = git("log", "--reverse", "--format=%H", "-SFrozen: 20", "--", "../PLAN.md").split()
    if not c or not any(l.startswith("Frozen: 20") for l in open(f"{HERE}/../PLAN.md")): sys.exit("the plan is not frozen")
    if git("status", "--porcelain", "--", ".", "../PLAN.md"): sys.exit("code or plan are not committed")
    changed = [f for f in git("diff", "--name-only", c[0], "HEAD", "--", ".").split() if os.path.basename(f) not in ("charts.py", "afterwards.py")]
    if changed: sys.exit(f"changed after freezing: {changed}")
def guard(q, what):
    """Marks a set as opened, for good. Only a run that died before it saved a result may be repeated, with the same predictions."""
    frozen(); f, old = f"{OUT}/{q}_opened.txt", lambda x: git("log", "--all", "--format=%h", "--", os.path.abspath(f"{OUT}/{x}")).split()
    if any(os.path.exists(f"{OUT}/{x}") or old(x) for x in (f"{q}.json", f"{q}_raw.npz")): sys.exit(f"{q} was already opened")
    n = len(old(f"{q}_opened.txt"))
    if n and what not in git("log", "--all", "--format=", "-p", "--", os.path.abspath(f)): sys.exit(f"{q} was already opened, with other predictions")
    os.makedirs(OUT, exist_ok=True); open(f, "a").write(f"'{q}' was opened with commit {git('rev-parse', 'HEAD')}, try {n + 1}. {what}\n"); git("add", os.path.abspath(f)); git("commit", "-q", "-m", f"Open '{q}', once" + f" (try {n + 1}: the one before died without saving a result)" * (n > 0), *(["-m", os.environ["COMMIT_FOOTER"]] if "COMMIT_FOOTER" in os.environ else []), "--", os.path.abspath(f)); return git("rev-parse", "HEAD")
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
def plan(q):
    """All sets of recordings and all training runs of a round."""
    seed, hid, slip, N, draws, kinds = SETTING[q]; n = lambda x: f"R{q}_{x}"; k, how = IDEA["K"], IDEA["how"]; all_ = N * draws * len(EYES); S, J = [], []; full = q in ("1", "Ptry"); few = min(draws, 4)
    def make(name, kind, G, K, s, slip=slip): S.append([n(name), kind, G, K, seed + s, hid, slip, kinds])
    def arm(name, set_, N, K, how={}, draws=draws, **more): J.extend(dict(eye=e, draw=d, arm=name, set=n(set_), N=N, K=K, at=(e - 1) * draws + d, how=how, tests=[n("test"), n("usualtest")], **({a: dict(b, at=d) if a == "first" else b for a, b in more.items()})) for d in range(draws) for e in EYES)
    make("test", "test", 400 if full else 300, 8, 0, 0); make("usualtest", "test", 600 if full else 300, 1, 1, 0); make("vary", "vary", max(all_, 2 * N * few * len(EYES)) if full else all_, 1, 2); make(f"same{k}", "same", all_ // k, k, 10 + k); arm("new start", "vary", N, 1); arm("same start", f"same{k}", N, k, how)
    if not full: return S, J
    make("usual", "usual", all_, 1, 3); make("play4", "play", all_ // 4, 4, 4); make(f"sim{k}", "sim", all_ // k, k, 5); make("simvary", "sim", 3840 * few, 1, 6)
    arm("usual pushes", "usual", N, 1); arm("new start, other training", "vary", N, 1, dict(guess=.3)); arm("same object, never put back", "play4", N, 4, dict(pair=.5)); arm("simulated same start", f"sim{k}", N, k, how); arm("engineer: simulated first, then new start", "vary", N, 1, {}, few, first=dict(set=n("simvary"), N=3840, K=1)); arm("new start, half as many", "vary", N // 2, 1, {}, few); arm("new start, twice as many", "vary", 2 * N, 1, {}, few)
    for K in (2, 4, 8):
        if K != k: make(f"same{K}", "same", N * few * len(EYES) // K, K, 10 + K)
        for w, h in (("plain", {}), ("paired", dict(pair=.5))):
            if (K, h) != (k, how): arm(f"{K} per start, {w}", f"same{K}", N, K, h, few)
    return S, J
def make(q):
    if not q.startswith("P"):
        frozen()
        for l in open(f"{HERE}/eyes.sha256"): assert sha(f"{RUN}/{l.split()[1]}") == l.split()[0], "these are not the eyes named in eyes.sha256"
    S, J = plan(q); env = dict(os.environ, EYES="1,2,3")
    for s in S:
        f = f"{RUN}/{s[0]}.npz"; made = json.dumps([*s[1:5], float(s[5]), float(s[6]), [int(c) for c in s[7]]])
        if os.path.exists(f) and str(np.load(f)["made"]) == made and all(os.path.exists(f"{RUN}/z_{s[0]}_s{e}.npy") for e in EYES): continue
        subprocess.run([sys.executable, f"{HERE}/gen.py", *map(str, s)], check=True, env=env)
    from arms import run; run(J, f"{RUN}/R{q}_predictions.npz")
def judge(q):
    from marks import truth, gather, Boot, span; X = dict(np.load(f"{RUN}/R{q}_predictions.npz")); D, U = (np.load(f"{RUN}/R{q}_{t}.npz") for t in ("test", "usualtest")); T, V = truth(D), truth(U); arms = list(dict.fromkeys(j["arm"] for j in plan(q)[1])); G = {a: (*gather(X, f"R{q}_test", a, T), gather(X, f"R{q}_usualtest", a, V)[0]) for a in arms}; r = {"arms": {}}
    KEYS = {a: sorted(tuple(k.split("|")[2:]) for k in X if k.startswith(f"R{q}_test|{a}|")) for a in arms}; memo = {}
    def boots(n): return memo.setdefault(n, (Boot(len(T["ok"]), n), Boot(len(V["ok"]), n)))
    def scores(a, keys): i = [KEYS[a].index(k) for k in keys]; v, u = ({m: x[i] for m, x in g.items()} for g in (G[a][0], G[a][2])); B, C = boots(len(keys)); return {k: B.score(v, k) for k in ("order", "second", "diff", "end", "best")} | {"usual end": C.score(u, "end")}, v, u, [int(k[0]) for k in keys]
    def against(a, b):
        """a against b: points more right for order, second and best, share more error for the others. With the same for each eye. Uses the draws that both have."""
        keys = [k for k in KEYS[a] if k in KEYS[b]]; (Sa, va, ua, ey), (Sb, vb, ub, _) = scores(a, keys), scores(b, keys); o = {}
        for k in Sa:
            pct = k in ("diff", "end", "usual end"); o[k] = span(Sa[k][0] / Sb[k][0] - 1, Sa[k][1] / Sb[k][1] - 1) if pct else span(Sa[k][0] - Sb[k][0], Sa[k][1] - Sb[k][1])
            def eye(v, u, e): m = np.array(ey) == e; g = u if k == "usual end" else v; kk = "end" if k == "usual end" else k; return g["right"][m].sum() / g["pairs"][m].sum() if kk == "order" else g["right2"][m].sum() / g["pairs2"][m].sum() if kk == "second" else np.sqrt(g[kk][m].mean()) if pct else g[kk][m].mean()
            o[k + " by eye"] = [float(eye(va, ua, e) / eye(vb, ub, e) - 1 if pct else eye(va, ua, e) - eye(vb, ub, e)) for e in EYES]
        return o
    S = {a: scores(a, KEYS[a])[0] for a in arms}
    for a in arms: r["arms"][a] = {k: span(*v) for k, v in S[a].items()} | ({"against new start": against(a, "new start")} if a != "new start" else {}) | ({"same start against it": against("same start", a)} if a != "same start" else {})
    from marks import per_start; q0 = np.concatenate([D["simple"][..., :2].mean(2), D["simple"][..., 3:4].mean(2)], -1); v, w = per_start(q0, T), per_start(np.concatenate([U["simple"][..., :2].mean(2), U["simple"][..., 3:4].mean(2)], -1), V); r["hand-made simulator, no world model"] = dict(order=float(v["right"].sum() / v["pairs"].sum()), second=float(v["right2"].sum() / v["pairs2"].sum()), diff=float(np.sqrt(v["diff"].mean())), best=float(v["best"].mean()), **{"usual end": float(np.sqrt(w["end"].mean()))}); r["doing nothing"] = dict(order=.5, diff=float(np.sqrt(1e6 * 2 * T["end"].var(1, ddof=1).sum(-1).mean())), best=float(T["ok"].mean())); r["best possible choice"] = float(T["ok"].max(1).mean())
    e = np.stack([1000 * (X[f"R{q}_test|{a}"][..., :2] - T["one"]) for a in (k.split("|", 1)[1] for k in X if k.startswith(f"R{q}_test|new start|"))]).mean(0); K = e.shape[1]; within = e.var(1, ddof=1).sum(-1).mean(); between = e.mean(1); r["left-over shared by pushes from one start"] = float(max(0, (between ** 2).sum(-1).mean() - within / K) / ((e ** 2).sum(-1).mean())); r["pairs that count"] = int(next(iter(G.values()))[0]["pairs"][0].sum()); return r, X, D, U
MORE, LESS, AGAIN, WORSE = .02, .025, .01, .05                                          # the smallest gains that count: about what a quarter more recordings gave in practice. And how much worse it may be elsewhere
def marks(r, full):
    a = lambda b: r["arms"][b]["same start against it"]; up = lambda v, by: v[0][0] >= by and v[0][1] > 0 and min(v[1]) > 0; m = lambda b: up((a(b)["order"], a(b)["order by eye"]), MORE); d, de, u = a("new start")["diff"], a("new start")["diff by eye"], a("new start")["usual end"]; o = {"1 better at choosing": m("new start"), "2 better at what a push changes": d[0] <= -LESS and d[2] < 0 and max(de) < 0, "3 better at the second try": up((a("new start")["second"], a("new start")["second by eye"]), AGAIN), "4 not worse elsewhere": u[0] <= WORSE}
    if full: o |= {f"5 better than: {b}": m(b) for b in ("usual pushes", "new start, other training", "same object, never put back", "simulated same start")}
    return {k: bool(v) for k, v in o.items()}
def verdict(R, real):
    """R: round -> marks. real: agrees, disagrees or too weak to say."""
    one, hard = R["1"], {q: R[q]["1 better at choosing"] for q in HARD}; n = sum(hard.values()); first = any(one[k] for k in one if k[0] in "123")
    v = "holds" if all(one.values()) and n >= 4 and real != "disagrees" else "fails" if not first and n == 0 and real != "agrees" else "mixed"; return dict(verdict=v, round_1=one, better_at_choosing_in={q: bool(v) for q, v in hard.items()}, better_at_what_a_push_changes_in={q: R[q]["2 better at what a push changes"] for q in HARD}, better_at_the_second_try_in={q: R[q]["3 better at the second try"] for q in HARD}, real_robots=real)
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "make": make(sys.argv[2])
    if c == "open":
        q = sys.argv[2]; practice = q.startswith("P"); r = commit = None
        if not practice: commit = guard(f"round{q}", f"predictions: {sha(f'{RUN}/R{q}_predictions.npz')}, tests: {sha(f'{RUN}/R{q}_test.npz')} {sha(f'{RUN}/R{q}_usualtest.npz')}")
        r, X, D, U = judge(q); r["marks"] = marks(r, q in ("1", "Ptry")); out = RUN if practice else OUT; np.savez_compressed(f"{out}/round{q}_raw.npz", commit=str(commit), **X, **{f"{n}|{k}": np.asarray(d[k], np.float32) for n, d in (("test", D), ("usualtest", U)) for k in ("start", "end", "simple")}); json.dump(r, open(f"{out}/round{q}.json", "w"), indent=1); print("saved", q, json.dumps(r["marks"]) if practice else "")
    if c == "verdict": v = verdict({q: json.load(open(f"{OUT}/round{q}.json"))["marks"] for q in ("1", *HARD)}, json.load(open(f"{OUT}/real.json"))["state"]); json.dump(v, open(f"{OUT}/verdict.json", "w"), indent=1); print(json.dumps(v, indent=1))
