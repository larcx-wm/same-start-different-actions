"""charts.py <folder with the result files> <folder for the pictures>"""
import os, sys, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
SRC, OUT = sys.argv[1], sys.argv[2]; INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"; BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0, "ytick.major.pad": 9, "legend.frameon": False, "savefig.dpi": 200})
read = lambda f: json.load(open(f"{SRC}/{f}.json")) if os.path.exists(f"{SRC}/{f}.json") else None
def title(fig, head, sub): h = fig.get_figheight(); fig.text(.02, 1 - .12 / h, head, fontsize=14, weight="bold", va="top"); fig.text(.02, 1 - .42 / h, sub, fontsize=10.5, color=SOFT, va="top", linespacing=1.35)
def save(fig, name): os.makedirs(OUT, exist_ok=True); fig.savefig(f"{OUT}/{name}.png", facecolor="white"); plt.close(fig)
SETS = [("1", "Round 1, from nothing"), ("smalllab", "Small lab, new tool"), ("newtool", "Big library, new tool"), ("oldtool", "Big library, old tool"), ("none", "Nothing hidden"), ("much", "Much hidden"), ("exact", "Exact reset"), ("sloppy", "Sloppy reset"), ("few", "Few recordings (240)"), ("many", "Many recordings (3,840)")]


def main():
    """Same start against new start, in every setting: choosing, differences and the robot's usual pushes. Hollow: the repeat of the small lab, made after the results were seen."""
    S = [(n, read(f)["arms"]["new start"]["same start against it"], f) for f, n in [x for q, m in SETS for x in [(f"round{q}", m)] + [("repeat_smalllab", "Small lab, repeated afterwards")] * (q == "smalllab")] if read(f)]; y = [i + .35 * (i > 0) + .35 * (i > 4) for i in range(len(S))]
    fig, A = plt.subplots(1, 3, figsize=(11.6, 1.95 + .42 * len(S)), sharey=True); h = fig.get_figheight(); fig.subplots_adjust(.212, .68 / h, .985, 1 - 1.5 / h, .09)
    for ax, k, sign, mark, word, head, lab, wide in ((A[0], "order", 100, 2, "pass mark", "Choosing: which push works better?", "Points more pairs right", (-3.4, 3.4)), (A[1], "diff", -100, 5, "pass mark", "Differences between two pushes", "Change in error, %", (-3.6, 7.4)), (A[2], "usual end", -100, -5, "limit", "The robot's usual pushes", "Change in error, %", (-21, 7))):
        ax.grid(axis="x", color=GRID, lw=1); ax.axvline(0, color=SOFT, lw=1); ax.axvline(mark, color=SOFT, lw=1.5, dashes=(4, 2.7)); ax.text(mark, min(y) - .8, word, color=SOFT, fontsize=9.5, va="center", ha="center", bbox=dict(fc="white", ec="none", pad=1.5)); ax.set_title(head, loc="left", fontsize=11, color=INK, pad=6)
        if k == "order": ax.set_xlabel(lab)
        else: [ax.annotate(t, (0, 0), (d, -24), xycoords=("data", "axes fraction"), textcoords="offset points", ha=h_, va="center", color=SOFT, fontsize=10.5) for t, d, h_ in (("\u2190 more error, %", -7, "right"), ("less, % \u2192", 7, "left"))]
        for q, (n, o, f) in zip(y, S): v = sign * np.array(o[k]); again = f.startswith("repeat"); ax.plot([min(v[1:]), max(v[1:])], [q, q], color=BLUE, lw=2, solid_capstyle="round"); ax.plot(v[0], q, "o", color="white" if again else BLUE, ms=7 if again else 8, mec=BLUE if again else "white", mew=2, zorder=3)
        ax.set_ylim(max(y) + .6, min(y) - 1.2); ax.set_xlim(*wide); ax.xaxis.set_major_formatter((lambda v, _: f"{v:g}".replace("-", "\u2212")) if k == "order" else (lambda v, _: f"{abs(v):g}"))
    A[0].set_yticks(y, [s[0] for s in S], color=INK); title(fig, "Same start against new start, with the same number of recordings", "In simulation. Right of zero: same start is better. Line: 95% interval. To pass, the dot had to reach the pass mark and the whole line had to be\nright of zero. Usual pushes: the whole line had to stay right of the limit."); save(fig, "same_against_new")


def ways(q, name, head, sub):
    """All ways of a round, share of pairs of pushes in the right order."""
    R = read(f"round{q}"); N = {"same start": ("Same start", BLUE), "new start": ("New start", ORANGE), "usual pushes": ("Only usual pushes recorded", ORANGE), "new start, other training": ("New start, other training", ORANGE), "same object, not put back": ("Same object, not put back", ORANGE), "simulated same start": ("Same start, hand-made simulator", ORANGE), "rule of thumb, no recordings": ("Rule of thumb, no recordings", ORANGE), "new start, half as many": ("New start, half as many", AQUA), "new start, twice as many": ("New start, twice as many", AQUA), "new start, four times as many": ("New start, four times as many", AQUA), "engineer: 3,840 simulated first, then new start": ("3,840 simulated, then new start", AQUA), "only more training on the old recordings": ("Trained model, trained longer", AQUA), "doing nothing: the released model": ("Trained model, no new recordings", AQUA), "hand-made simulator, no world model": ("Hand-made simulator, no model", AQUA)}
    G = [[(n, R["arms"][a]["order"], c) for a, (n, c) in N.items() if a in R["arms"] and c == col] for col in (BLUE, ORANGE, AQUA)]; rows, y = [], []
    for i, g in enumerate(G):
        for r in sorted(g, key=lambda r: r[1][0]): y.append(len(rows) + .4 * i); rows.append(r)
    fig, ax = plt.subplots(figsize=(8.6, 1.75 + .38 * len(rows))); h = fig.get_figheight(); fig.subplots_adjust(.345, .62 / h, .93, 1 - 1.12 / h); ax.grid(axis="x", color=GRID, lw=1); right = max(r[1][2] for r in rows)
    for i, (n, v, c) in zip(y, rows): ax.plot(v[1:], [i, i], color=c, lw=2, solid_capstyle="round"); ax.plot(v[0], i, "o", color=c, ms=8, mec="white", mew=2, zorder=3); ax.text(v[2] + .005, i, f"{100 * v[0]:.0f}%", va="center", fontsize=10, bbox=dict(fc="white", ec="none", pad=1))
    ax.set_yticks(y, [r[0] for r in rows], color=INK); ax.set_ylim(max(y) + .6, -.7); ax.set_xlim(.6, max(1., right + .03)); ax.xaxis.set_major_formatter(lambda v, _: f"{100 * v:.0f}%"); ax.set_xlabel("Pairs of pushes in the right order (guessing: 50%)"); title(fig, head, sub); save(fig, name)


if read("round1"): main(); ways("1", "round1_ways", "Which push works better? Round 1, 960 recordings, from nothing", "In simulation. Blue: the idea. Orange: other ways it is compared with. Green: for comparison, with more,\nfewer, simulated or no new recordings. Line: 95% interval.")
for q, name, lib in (("smalllab", "small_lab_ways", "Small lab: new tool, 2,000"), ("newtool", "big_library_ways", "Big library: new tool, 8,000")):
    if read(f"round{q}"): ways(q, name, f"Which push works better? {lib} old recordings", "In simulation, 960 new recordings on top of the old ones" + (" (the eye learned from 8,000)" if q == "smalllab" else "") + ".\nBlue: the idea. Orange: other ways. Green: no new recordings, or more of them. Line: 95% interval.")


def scene():
    """What same start and new start look like. Drawn larger than what the world model gets (64 x 64 dots)."""
    import mujoco, sim as E; from gen import spread
    def draw(m, d):
        m.vis.global_.offwidth = m.vis.global_.offheight = 480; q = mujoco.Renderer(m, 480, 480); q.update_scene(d, camera="top"); x = q.render().copy(); q.close(); return x
    E._draw = draw; r = np.random.default_rng([3803, 17]); s = E.new_start(r, 1, range(6), E.OLD); Q = spread(r, 2); A = [E.run(s, E.push(s, q, 1.), r, .005, True)[2] for q in Q]; B = []
    for i in (20, 7): r = np.random.default_rng([3802, i]); t = E.new_start(r, 1, range(6), E.OLD); B.append(E.run(t, E.push(t, r.normal(size=4), 1.), r, .005, True)[2])
    fig, ax = plt.subplots(2, 4, figsize=(8.6, 5.95)); fig.subplots_adjust(.02, .02, .98, .76, .06, .33)
    for row, P, head in zip(ax, (A, B), ("Same start: the scene is put back, and the push is another one", "New start: another scene for every push")):
        for i, I in enumerate(P):
            for a, x, l in ((row[2 * i], I[0], f"Recording {i + 1}, before"), (row[2 * i + 1], I[-1], "after")): a.imshow(x); a.set_xticks([]); a.set_yticks([]); [v.set_visible(False) for v in a.spines.values()]; a.set_title(l, fontsize=9.5, color=SOFT, loc="left", pad=4)
        b = row[0].get_position(); fig.text(b.x0, b.y1 + .045, head, fontsize=11, weight="bold", va="bottom")
    title(fig, "Two ways to spend the same number of recordings", "In simulation, drawn larger than what the world model sees. The small red block is the paddle. It starts where its push starts.\nPutting the object back is never exact, here about 5 mm off."); save(fig, "two_ways")


if "scene" in sys.argv: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault("RUN", "."); scene()
