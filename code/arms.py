"""arms.py <job file> <out>   trains and tests. A job: eye, draw, arm, sets of recordings, how many recordings, pushes per start, settings, tests. Draw d of an arm uses recordings d x N to (d + 1) x N of its set, so no two draws share a start. Saves only what the models predict."""
import sys, json, time, warnings, numpy as np; warnings.filterwarnings("ignore")
from multiprocessing import Pool; from world import *
BASE = dict(steps=1200, lr=2e-3, B=64, wd=.2)
def steps(N): return 1200 if N < 2000 else 2000
def pick(N, K, at): return np.arange(at * N, (at + 1) * N)
def job(j):
    torch.set_num_threads(1); sc = SC.get(j["eye"]) or SC.setdefault(j["eye"], scale(j["eye"])); t = time.time(); kw = dict(BASE, steps=steps(j["N"]), **{k: v for k, v in j.get("how", {}).items()}); start = None
    if "first" in j: q = j["first"]; S = Set([q["set"]], j["eye"], sc, pick(q["N"], q["K"], q.get("at", 0))); start = train(j["eye"], j["draw"], S, **dict(BASE, steps=steps(q["N"]))); kw.update(steps=800, lr=1e-3)
    S = Set([j["set"]], j["eye"], sc, pick(j["N"], j["K"], j["at"])); assert len(S.groups) == j["N"] // j["K"], "a start is cut in two"; f, r = train(j["eye"], j["draw"], S, start=start, **kw); return f'{j["arm"]}|{j["eye"]}|{j["draw"]}', {n: predict(f, r, j["eye"], n, sc).astype(np.float32) for n in j["tests"]}, time.time() - t
SC = {}
def run(J, out):
    X = {}; t = time.time()
    with Pool(int(os.environ.get("JOBS", 4))) as p:
        for i, (k, q, s) in enumerate(p.imap_unordered(job, J, chunksize=1)):
            for n, v in q.items(): X[f"{n}|{k}"] = v
            if i % 10 == 9 or i == len(J) - 1: print(f"{i + 1} of {len(J)}, {s:.0f} s each, {time.time() - t:.0f} s so far", flush=True)
    np.savez_compressed(out, **X)
if __name__ == "__main__": run(json.load(open(sys.argv[1])), sys.argv[2])
