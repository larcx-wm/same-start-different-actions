"""round.py make <round>      makes the recordings and tests of a round, trains everything and saves what the models predict. Shows no result.
round.py open <round>      once: compares the predictions with what really happened, and saves results/round<X>.json and results/round<X>_raw.npz
round.py verdict           applies the plan's one rule
Rounds: 1, and the settings of round 2a: smalllab, newtool, oldtool, none, much, exact, sloppy, few, many. Names that start with P are practice. A round opens only if the plan is frozen, the code is still the frozen code and it was never opened before. The opening is a commit of its own, made before any result is worked out."""
import os, sys, json, subprocess, hashlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../results"; RUN = os.environ["RUN"]; EYES = (1, 2, 3); ALL = "012345"; OLD, NEW = .018, .008
PAIRED = dict(pair=.5); K = 2                                                           # the form of the idea, chosen on practice recordings: 2 pushes per start, half the forecast loss is the paired loss
# seed, hidden, reset error, recordings, draws per eye, how many old recordings the lab has (0: it starts from nothing, else it goes on from a forecaster that learned from those), tool
SETTING = {"1": (5000, 1, .005, 960, 8, 0, OLD), "smalllab": (5900, 1, .005, 960, 8, 2000, NEW), "newtool": (5100, 1, .005, 960, 6, 8000, NEW), "oldtool": (5200, 1, .005, 960, 6, 8000, OLD), "none": (5300, 0, .005, 960, 6, 0, OLD), "much": (5400, 2, .005, 960, 6, 0, OLD), "exact": (5500, 1, 0, 960, 6, 0, OLD), "sloppy": (5600, 1, .010, 960, 6, 0, OLD), "few": (5700, 1, .005, 240, 6, 0, OLD), "many": (5800, 1, .005, 3840, 4, 0, OLD),
           "P1": (3800, 1, .005, 960, 2, 0, OLD), "Pnewtool": (3900, 1, .005, 960, 2, 8000, NEW), "Psmalllab": (4000, 1, .005, 960, 2, 2000, NEW)}
TEST = {"1": (800, 800), "smalllab": (800, 800), "P1": (400, 600), "Pnewtool": (300, 300), "Psmalllab": (300, 300)}                 # test starts with varied pushes, and with usual pushes. All others: 400 and 400
HARD = ("smalllab", "newtool", "oldtool", "none", "much", "exact", "sloppy", "few", "many"); MAIN = "same start"; RIVAL = "new start"; RULE = "rule of thumb, no recordings"; NOTHING = "doing nothing: the released model"; DOUBLE, FOUR = "new start, twice as many", "new start, four times as many"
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
    if any(os.path.exists(f"{OUT}/{x}") or old(x) for x in (f"{q}.json",)): sys.exit(f"{q} was already opened")
    n = len(old(f"{q}_opened.txt"))
    if n and what not in git("log", "--all", "--format=", "-p", "--", os.path.abspath(f)): sys.exit(f"{q} was already opened, with other predictions")
    os.makedirs(OUT, exist_ok=True); open(f, "a").write(f"'{q}' was opened with commit {git('rev-parse', 'HEAD')}, try {n + 1}. {what}\n"); git("add", os.path.abspath(f)); git("commit", "-q", "-m", f"Open '{q}', once" + f" (try {n + 1}: the one before died without saving a result)" * (n > 0), *(["-m", os.environ["COMMIT_FOOTER"]] if "COMMIT_FOOTER" in os.environ else []), "--", os.path.abspath(f)); return git("rev-parse", "HEAD")
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
def plan(q):
    """All sets of recordings and all training runs of a round."""
    seed, hid, slip, N, draws, base, tool = SETTING[q]; n = lambda x: f"R{q}_{x}"; few = min(draws, 4); S, J = [], []; one, new = q in ("1", "P1"), q.endswith(("newtool", "smalllab")); size = N * draws * len(EYES)
    def make(name, kind, starts, k, s, slip=slip): S.append([n(name), kind, starts, k, seed + s, hid, slip, ALL, tool])
    def arm(name, set_, N, k, how={}, d_=few, main=False, **more):
        """main: uses the same piece of the recordings as the two main ways, so that only the training differs."""
        for d in range(d_):
            for e in EYES: J.append(dict(eye=e, draw=d, arm=name, set=set_ and n(set_), N=N, K=k, at=(e - 1) * (draws if main else d_) + d, how=how, base=more.get("base", base), tests=[n("test"), n("usualtest")], **({"first": dict(set=n("simnew"), N=3840, at=d)} if more.get("first") else {})))
    a, b = TEST.get(q, (400, 400)); make("test", "test", a, 8, 0, 0); make("usualtest", "test", b, 1, 1, 0); make("new", "vary", max(size, 2 * N * few * len(EYES) if one else 0) , 1, 2); make("same2", "same", size // 2, 2, 3); arm(RIVAL, "new", N, 1, {}, draws, True); arm(MAIN, "same2", N, 2, PAIRED, draws, True)
    if base: arm("doing nothing: the released model", None, 0, 1, dict(nothing=1), 1); arm("only more training on the old recordings", None, 0, 1, {}, 1); arm(DOUBLE, "new", 2 * N, 1, {}, draws // 2); q.startswith("P") or arm(FOUR, "new", 4 * N, 1, dict(steps=1600), 2 if q == "smalllab" else 1)
    if one or new: make("usual", "usual", N * few * len(EYES), 1, 4); make("play4", "play", N * few * len(EYES) // 4, 4, 5); arm("usual pushes", "usual", N, 1); arm("same object, not put back", "play4", N, 4, PAIRED)
    if one:
        arm("doing nothing: the released model", None, 0, 1, dict(nothing=1), 1, base=8000); make("sim2", "sim", N * few * len(EYES) // 2, 2, 6); make("simnew", "sim", 3840 * few, 1, 7); arm("new start, other training", "new", N, 1, dict(guess=.3), few, True); arm("simulated same start", "sim2", N, 2, PAIRED)
        arm("engineer: 3,840 simulated first, then new start", "new", N, 1, {}, few, True, first=True); arm("new start, half as many", "new", N // 2, 1); arm(DOUBLE, "new", 2 * N, 1); arm("2 per start, ordinary training", "same2", N, 2, {}, few, True)
        for k in (4, 8): make(f"same{k}", "same", N * few * len(EYES) // k, k, 6 + k); arm(f"{k} per start, ordinary training", f"same{k}", N, k); arm(f"{k} per start, paired", f"same{k}", N, k, PAIRED)
    return S, J
def make(q):
    if not q.startswith("P"):
        frozen()
        for l in open(f"{HERE}/models.sha256"): assert sha(f"{RUN}/{l.split()[1]}") == l.split()[0], "these are not the eyes and forecasters named in models.sha256"
    from gen import CODE; S, J = plan(q)
    for s in S:
        f = f"{RUN}/{s[0]}.npz"; made = json.dumps([*s[1:5], float(s[5]), float(s[6]), [int(c) for c in s[7]], s[8], CODE])
        if os.path.exists(f) and str(np.load(f)["made"]) == made and all(os.path.exists(f"{RUN}/z_{s[0]}_s{e}.npy") for e in EYES): continue
        subprocess.run([sys.executable, f"{HERE}/gen.py", *map(str, s)], check=True, env=dict(os.environ, EYES="1,2,3"))
    from arms import run; run(J, f"{RUN}/R{q}_predictions.npz")
def rule(D):
    """What anybody can say without a recording: the object ends as far along the push as the paddle still moves after the touch. When it touches follows from the object's size and turn: the paddle starts 2 cm before the longest side."""
    a = D["act"].sum(-2); L = np.linalg.norm(a, axis=-1, keepdims=True); S = D["start"]; k, x, y = S[..., 0], S[..., 1], S[..., 2]; t = np.arctan2(a[..., 1], a[..., 0]) - S[..., 6]; c, n = np.abs(np.cos(t)) + 1e-9, np.abs(np.sin(t)) + 1e-9
    late = np.select([(k == 0) | (k == 2), k == 3], [np.maximum(x, y) - np.minimum(x / c, y / n), 1.2 * y - np.minimum(.7 * y / c, 1.2 * y / n)], 0); return S[..., 4:6] + a / L * np.maximum(0, L - .02 - np.maximum(late, 0)[..., None])
SCORES = ("order", "second", "diff", "end", "best"); PCT = ("diff", "end", "usual end")
def judge(q):
    from marks import truth, per_start, gather, Boot, span; X = dict(np.load(f"{RUN}/R{q}_predictions.npz")); D, U = (np.load(f"{RUN}/R{q}_{t}.npz") for t in ("test", "usualtest")); T, V = truth(D), truth(U); full = sorted((k.split("|")[2], k.split("|")[3]) for k in X if k.startswith(f"R{q}_test|{RIVAL}|")); arms = list(dict.fromkeys(j["arm"] for j in plan(q)[1])); fixed = {}
    for t, d in (("test", D), ("usualtest", U)):
        p, w = rule(d).astype(np.float32), np.concatenate([d["simple"][..., :2].mean(2), d["simple"][..., 3:4].mean(2)], -1).astype(np.float32); fixed |= {f"R{q}_{t}|{RULE}|{e}|{i}": p for e, i in full} | {f"R{q}_{t}|hand-made simulator, no world model|{e}|{i}": w for e, i in full}
        for a in arms:                                                                      # one model per eye: stands beside every draw
            if a.startswith("doing nothing") or a.startswith("only more"): fixed |= {f"R{q}_{t}|{a}|{e}|{i}": X[f"R{q}_{t}|{a}|{e}|0"] for e, i in full}
    Y = {**X, **fixed}; arms = [RULE, *arms, "hand-made simulator, no world model"]; keys = {a: sorted(tuple(k.split("|")[2:]) for k in Y if k.startswith(f"R{q}_test|{a}|")) for a in arms}; G = {a: tuple(gather(Y, f"R{q}_{t}", a, w)[0] for t, w in (("test", T), ("usualtest", V))) for a in arms}; memo = {}
    def scores(a, ks):
        i = [keys[a].index(k) for k in ks]; v, u = ({m: x[i] for m, x in g.items()} for g in G[a]); B, C = memo.setdefault(len(ks), (Boot(len(T["ok"]), len(ks)), Boot(len(V["ok"]), len(ks)))); return {k: B.score(v, k) for k in SCORES} | {"usual end": C.score(u, "end")}, v, u
    def eye(v, u, m, k): g = u if k == "usual end" else v; kk = "end" if k == "usual end" else k; return g["right"][m].sum() / g["pairs"][m].sum() if kk == "order" else g["right2"][m].sum() / g["pairs2"][m].sum() if kk == "second" else np.sqrt(g[kk][m].mean()) if k in PCT else g[kk][m].mean()
    def against(a, b):
        """a against b: points more right for order, second and best, share more error for the others, and the same for each eye. Uses the draws that both have."""
        ks = [k for k in keys[a] if k in keys[b]]; (A, va, ua), (B, vb, ub) = scores(a, ks), scores(b, ks); o = {}; ey = np.array([int(k[0]) for k in ks])
        for k in A: d = (lambda x, y: x / y - 1) if k in PCT else (lambda x, y: x - y); o[k] = span(d(A[k][0], B[k][0]), d(A[k][1], B[k][1])); o[k + " by eye"] = [float(d(eye(va, ua, ey == e, k), eye(vb, ub, ey == e, k))) for e in EYES]
        return o
    r = {"arms": {a: {k: span(*v) for k, v in scores(a, keys[a])[0].items()} | {"runs": len(keys[a])} | ({"against new start": against(a, RIVAL)} if a != RIVAL else {}) | ({"same start against it": against(MAIN, a)} if a != MAIN else {}) for a in arms}, "two pushes from one start end apart by, mm": float(np.sqrt(1e6 * 2 * T["end"].var(1, ddof=1).sum(-1).mean())), "a push chosen at random works": float(T["ok"].mean()), "the best of 8 works": float(T["ok"].max(1).mean()), "pairs that count": int(G[RIVAL][0]["pairs"][0].sum())}
    e = np.stack([1000 * (X[k][..., :2] - T["one"]) for k in X if k.startswith(f"R{q}_test|{RIVAL}|")]).mean(0); n = e.shape[1]; r["error that all pushes from one start share"] = float(max(0, (e.mean(1) ** 2).sum(-1).mean() - e.var(1, ddof=1).sum(-1).mean() / n) / (e ** 2).sum(-1).mean()); return r, X, D, U
MORE, LESS, WORSE = .02, .05, .05                                                       # the smallest gains that count, as first written down: 2 points more pairs right, 5% less error in differences. And how much worse it may be elsewhere
FREE = "better than new start, but not than a way without new recordings"
def choosing(o, free=()):
    """o: same start against another way. free: same start against the ways that need no new recording."""
    x, by = o["order"], o["order by eye"]; return (FREE if any(f["order"][1] <= 0 for f in free) else "better" if x[0] >= MORE and min(by) > 0 else "a little better") if x[1] > 0 else "worse" if x[2] < 0 else "not better" if x[2] < MORE else "too close to say"
def differences(o, free):
    x, by = o["diff"], o["diff by eye"]; return (FREE if any(f["diff"][2] >= 0 for f in free) else "better" if x[0] <= -LESS and max(by) < 0 and o["second"][1] > 0 else "a little better") if x[2] < 0 else "worse" if x[1] > 0 else "not better" if x[1] > -LESS else "too close to say"
def answers(r, base=False):
    a = lambda b: r["arms"][b]["same start against it"]; n = a(RIVAL); free = [a(RULE)] + ([a(NOTHING)] if base else []); e = n["usual end"]; skip = (RIVAL, MAIN, RULE)
    return {"choosing": choosing(n, free), "differences": differences(n, free), "elsewhere": "at most 5% worse" if e[2] <= WORSE else "worse" if e[1] > 0 else "not shown", "choosing, against the other ways": {b: choosing(a(b)) for b in r["arms"] if b not in skip and "per start" not in b and "as many" not in b}, "gain in differences": n["diff"]} | {n.split(", ")[1] + " against new start": {k: r["arms"][n]["against new start"][k] for k in SCORES[:3]} for n in (DOUBLE, FOUR) if n in r["arms"]}
def hidden(much, none):
    """Does same start gain more when more is hidden? On the error in differences: its gain with much hidden minus its gain with nothing hidden. The two settings share nothing, so the squares of the half widths add up."""
    x = none[0] - much[0]; h = float(np.hypot(none[2] - none[1], much[2] - much[1]) / 2); return dict(more_gain=[x, x - h, x + h], answer="yes" if x - h > 0 else "no, the other way round" if x + h < 0 else "too close to say")
WAYS = ("usual pushes", "new start, other training", "same object, not put back", "simulated same start")
def verdict(R):
    """R: round -> answers."""
    one, real = R["1"], R["smalllab"]; good = [q for q in HARD if R[q]["choosing"] == "better"]; gain = lambda x: "better" in (x["choosing"], x["differences"])
    holds = one["choosing"] == one["differences"] == "better" and one["elsewhere"] == "at most 5% worse" and all(one["choosing, against the other ways"][w] == "better" for w in WAYS) and "smalllab" in good and len(good) >= 4
    fails = not gain(one) and not gain(real) and len(good) <= 1 and all(x["choosing"] in ("not better", "worse") for x in (one, real)) and real["four times as many against new start"]["order"][1] > 0; return dict(verdict="holds" if holds else "fails" if fails else "mixed", round_1=one, small_lab=real, because_of_what_is_hidden=hidden(R["much"]["gain in differences"], R["none"]["gain in differences"]), **{k: {q: R[q][k] for q in HARD} for k in ("choosing", "differences", "elsewhere")})
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "make": make(sys.argv[2])
    if c == "open":
        q = sys.argv[2]; practice = q.startswith("P"); com = None
        if not practice: com = guard(f"round{q}", f"predictions: {sha(f'{RUN}/R{q}_predictions.npz')}, tests: {sha(f'{RUN}/R{q}_test.npz')} {sha(f'{RUN}/R{q}_usualtest.npz')}")
        r, X, D, U = judge(q); r["answers"] = answers(r, SETTING[q][5]); out = RUN if practice else OUT; np.savez_compressed(f"{out}/round{q}_raw.npz", commit=str(com), **X, **{f"{n}|{k}": np.asarray(d[k], np.float32) for n, d in (("test", D), ("usualtest", U)) for k in ("start", "act", "end", "simple")}); json.dump(r, open(f"{out}/round{q}.json", "w"), indent=1); print("saved", q, json.dumps(r["answers"]) if practice else "")
    if c == "verdict": v = verdict({q: json.load(open(f"{OUT}/round{q}.json"))["answers"] for q in ("1", *HARD)}); json.dump(v, open(f"{OUT}/verdict.json", "w"), indent=1); print(json.dumps(v, indent=1))
