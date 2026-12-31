"""gen.py <set> <kind> <starts> <pushes per start> <seed> <hidden> <reset error, m> [kinds of object]   makes recordings and keeps, for each released eye, the codes of the pictures.
usual: a new start each time, the robot's usual push. vary: a new start each time, varied pushes. same: one start, several varied pushes, put back by hand each time. play: one object in one scene, never put back, so each push starts where the last one ended. sim: like same, but in an ordinary simulator set up by hand, with some wrong guesses.
test: new starts, varied pushes (if only one per start: the usual push), 10 runs of each from exactly the pictured start. Keeps the first picture's codes and all ends, and where the hand-made simulator says that the push ends."""
import sys, os, json, hashlib, numpy as np, mujoco, sim as E
from multiprocessing import Pool
mujoco.set_mju_user_warning(lambda m: None); RUN = os.environ["RUN"]; EYES = [int(e) for e in os.environ.get("EYES", "1,2,3").split(",") if e]
CODE = hashlib.sha256(b"".join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), "rb").read() for f in ("sim.py", "gen.py"))).hexdigest()[:12]           # so that no set made by older code is used by mistake
row = lambda s: np.r_[s["obj"]["kind"], s["obj"]["size"], s["at"], s["yaw"], s["goal"], s["hid"]["mu"], s["hid"]["dens"], s["hid"]["load"], s["hid"]["high"]]
def spread(r, K):
    """K pushes, each number spread evenly over the same bell curve that single pushes are drawn from."""
    from scipy.stats import norm
    return np.stack([norm.ppf((r.permutation(K) + r.random(K)) / K) for _ in range(4)], 1)
def one(a):
    kind, seed, i, K, hid, slip, kinds, tool = a; r = np.random.default_rng([seed, i]); s = E.new_start(r, hid, kinds, tool); s = E.by_hand(s, r) if kind == "sim" else s; out = []
    if kind == "test":
        for q in r.normal(size=(K, 4)): u = E.push(s, q, 1. if K > 1 else .35); X = [E.run(s, u, r, slip, draw=(j == 0) * 2) for j in range(10)]; M = np.array([E.run(E.by_hand(s, r), u, r, 0)[0][-1] for _ in range(4)]); out.append((row(s), X[0][2][0], X[0][0][0], X[0][3], np.array([x[0][-1] for x in X]), M))
        return out
    Q = spread(r, K) if kind in ("same", "sim") and K > 1 else r.normal(size=(K, 4))
    for k in range(K):
        u = E.push(s, Q[k], .35 if kind == "usual" else 1.); P, A, I, _ = E.run(s, u, r, slip if kind != "play" or k == 0 else 0., True); out.append((row(s), P, A, I))
        if kind == "play":
            e = P[-1]; s = dict(s, yaw=float(e[4]) if e[3] > .8 else s["yaw"], at=e[:2].astype(float) if np.abs(e[:2]).max() < .10 else E.new_place(r)["at"])      # near the edge: put back anywhere
            while True:
                g = r.uniform(-.11, .11, 2)
                if .04 < np.linalg.norm(g - s["at"]) < .11: s["goal"] = g; break
    return out
def encode(name, I):
    import torch; from world import Eye, codes; torch.set_num_threads(int(os.environ.get("JOBS", 4)))
    for e in EYES: m = Eye(); m.load_state_dict(torch.load(f"{RUN}/eye_s{e}.pt")); m.eval(); yield e, codes(m, I.reshape(-1, 64, 64, 3)).numpy().reshape(*I.shape[:-3], -1)
if __name__ == "__main__":
    name, kind, G, K, seed, hid, slip = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]); kinds = [int(c) for c in sys.argv[8]] if len(sys.argv) > 8 else range(6); tool = float(sys.argv[9]) if len(sys.argv) > 9 else E.NEW; made = json.dumps([kind, G, K, seed, hid, slip, list(kinds), tool, CODE]); Z = {e: [] for e in EYES}; D = []; step = max(5, 2000 // K)
    with Pool(int(os.environ.get("JOBS", 4))) as p:
        for b in range(0, G, step):                                                   # in pieces, because the pictures don't fit
            R = p.map(one, [(kind, seed, i, K, hid, slip, kinds, tool) for i in range(b, min(G, b + step))], chunksize=5)
            if kind == "test": D.append([np.array([[y[j] for y in x] for x in R]) for j in (0, 2, 3, 4, 5)]); I = np.array([[y[1] for y in x] for x in R])
            else: q = [(b + i, *y) for i, x in enumerate(R) for y in x]; D.append([np.array([x[j] for x in q]) for j in (0, 1, 2, 3)]); I = np.stack([x[4] for x in q])
            for e, z in encode(name, I): Z[e].append(z)
            if not EYES: np.save(f"{RUN}/{name}_img.npy", I) if G <= step else Z.setdefault("img", []).append(I)
    c = lambda j: np.concatenate([d[j] for d in D]); names = ("start", "pose0", "act", "end", "simple") if kind == "test" else ("group", "start", "pose", "act"); X = {n: c(j) for j, n in enumerate(names)}
    if "img" in Z: np.save(f"{RUN}/{name}_img.npy", np.concatenate(Z.pop("img")))
    np.savez(f"{RUN}/{name}.npz", made=made, **{n: v if n in ("group",) else v.astype(np.float32) for n, v in X.items()})
    for e in EYES: np.save(f"{RUN}/z_{name}_s{e}.npy", np.concatenate(Z[e]).astype(np.float32))
    e, g = (X["end"], X["start"][..., None, 7:9]) if kind == "test" else (X["pose"][:, -1], X["start"][:, 7:9]); print(name, made, "works in", round(float(E.works(np.linalg.norm(e[..., :2] - g, axis=-1), e[..., 2], e[..., 3]).mean()), 3) if kind != "test" or name[0] == "P" or name[:2] == "RP" else "(not shown)", flush=True)
