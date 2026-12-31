"""chances.py    How often would the plan's answers come out? Made-up truths, drawn around what practice showed, with the scatter of practice. Needs the three practice rounds in RUN."""
import os, json, numpy as np; from marks import *; import round as R
RUN = os.environ["RUN"]; N = 200000; g = np.random.default_rng(1)
def scatter(q, runs, starts):
    """Points or %: how much same start minus new start, and same start minus the rule of thumb (choosing), scatter in a test with so many runs and test starts. From the runs and from the starts of practice."""
    X = dict(np.load(f"{RUN}/R{q}_predictions.npz")); D = np.load(f"{RUN}/R{q}_test.npz"); T = truth(D); A, B = (gather(X, f"R{q}_test", a, T)[0] for a in (R.MAIN, R.RIVAL)); C = {k: v[None] for k, v in per_start(R.rule(D).astype(np.float32), T).items()}; n = A["right"].shape[1]; r = len(A["right"]); h = np.random.default_rng(0)
    def val(a, b, k, m, w): f = (lambda G, m: (m @ G["right"] @ w) / (G["pairs"][0] @ w)) if k == "order" else (lambda G, m: (m @ G["right2"] @ w) / (G["pairs2"][0] @ w)) if k == "second" else (lambda G, m: np.sqrt((m @ G["diff"] @ w) / w.sum())); x, y = f(a, m), f(b, m if len(b["right"]) == r else np.ones(1)); return 100 * (x / y - 1 if k == "diff" else x - y)
    out = {}
    for name, b, k in (("order", B, "order"), ("second", B, "second"), ("diff", B, "diff"), ("rule", C, "order")): v = np.var([val(A, b, k, np.eye(r)[i], np.ones(n)) for i in range(r)], ddof=1); s = np.var([val(A, b, k, np.ones(r) / r, h.multinomial(n, np.full(n, 1 / n)).astype(float)) for _ in range(1000)]); out[name] = float(np.sqrt(v / runs + s * n / starts))
    return out
def test(order, diff, second, over_rule, s):
    """Each of the first three: (most likely truth, doubt). over_rule: how far new start is above the rule of thumb. Gives the answers of many tests."""
    t = lambda m: m[0] + m[1] * g.normal(size=N); o, d, z = t(order), t(diff), t(second); f = lambda x, k: x + s[k] * g.normal(size=N); O, DD, Z, Q = f(o, "order"), f(d, "diff"), f(z, "second"), f(o + over_rule, "rule"); return dict(better=(O >= 2) & (O > 1.96 * s["order"]) & (Q > 1.96 * s["rule"]), beats_new=(O >= 2) & (O > 1.96 * s["order"]), differences=(DD <= -5) & (Z > 1.96 * s["second"]), not_better=(O + 1.96 * s["order"] < 2) & (O - 1.96 * s["order"] <= 0), a_little=(O - 1.96 * s["order"] > 0) & (O < 2))
if __name__ == "__main__":
    a, b = scatter("P1", 24, 800), scatter("Psmalllab", 24, 800); r = {q: json.load(open(f"{RUN}/round{q}.json"))["arms"] for q in ("P1", "Psmalllab")}; above = {q: 100 * (v[R.RIVAL]["order"][0] - v[R.RULE]["order"][0]) for q, v in r.items()}; print("scatter, points or %: round 1", a, "small lab", b); other = scatter("Psmalllab", 18, 400); print("new start above the rule of thumb, points:", above)
    for name, s, q in (("round 1", a, "P1"), ("small lab", b, "Psmalllab")):
        for gain in (0, 2, 3): x = test((gain, 0), (0, 0), (0, 0), above[q], s); print(name, "true gain of", gain, "points at choosing:", {k: round(float(x[k].mean()), 3) for k in ("beats_new", "better", "a_little", "not_better")})
    n = r["Psmalllab"][R.MAIN]["against new start"]
    six = scatter("Psmalllab", 6, 800)["order"]
    def verdicts(title, one, two, others, room=(3.1, .8)):
        """one, two: truths of round 1 and the small lab for choosing, differences and second try, each with its doubt. others: the same for the other eight settings. room: what four times as many recordings give in the small lab."""
        one, two = test(*one, above["P1"], a), test(*two, above["Psmalllab"], b); good = two["better"].astype(int)
        for k in range(8): good += test(*others, above["P1"], other)["better"]
        room = room[0] + room[1] * g.normal(size=N) + six * g.normal(size=N) > 1.96 * six                      # are four times as many recordings clearly better in the small lab
        fails = room & one["not_better"] & two["not_better"] & ~one["differences"] & ~two["differences"] & (good <= 1); holds = one["better"] & one["differences"] & two["better"] & (good >= 4); print(f"{title}: fails {fails.mean():.2f}, mixed {1 - fails.mean() - holds.mean():.2f}, holds, before the conditions on the other ways, {holds.mean():.3f}")
    s = lambda *m: tuple((x, 0) for x in m)
    verdicts("as practice says", ((-.6, 1.3), (-4., .8), (1., .6)), ((100 * n["order"][0], 1.), (100 * n["diff"][0], 1.2), (100 * n["second"][0], .6)), ((0, 1.2), (-3, 1), (.7, .5)))
    verdicts("no difference anywhere", s(0, 0, 0), s(0, 0, 0), s(0, 0, 0)); verdicts("a true gain of 1 point and 3% everywhere", s(1, -3, .7), s(1, -3, .7), s(1, -3, .7)); verdicts("a true gain of 4 points and 8% everywhere", s(4, -8, 2), s(4, -8, 2), s(4, -8, 2))
