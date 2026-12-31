"""world.py eye <seed>         trains a released eye on the 8,000 old recordings: a small JEPA. An encoder turns each picture into 96 numbers. It learns by predicting its own later codes from the code now and the hand's moves, and by reading off what the recordings also tell.
world.py forecaster <seed> [n]  trains the released forecaster on the same recordings (or on n of them: a small library), on top of the fixed eye. It rolls a whole push forward from the first code, with a read-out (code -> where the object is, its height, does it stand).
The forecasters of the test are trained by train(), on new recordings, from nothing or going on from the released one."""
import os, sys, time, copy, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
RUN = os.environ["RUN"]; DZ, H, A_, P_ = 96, 256, .03, .09; torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", 1)))
class Eye(nn.Module):
    def __init__(s, c=(24, 48, 64, 64)):
        super().__init__(); L, i = [], 5
        for o in c: L += [nn.Conv2d(i, o, 4, 2, 1), nn.GroupNorm(8, o), nn.SiLU()]; i = o
        s.c = nn.Sequential(*L); s.o = nn.Sequential(nn.Flatten(), nn.Linear(i * 16, 256), nn.SiLU(), nn.Linear(256, DZ)); g = torch.linspace(-1, 1, 64); s.register_buffer("xy", torch.stack(torch.meshgrid(g, g, indexing="ij"))[None])
    def forward(s, x):
        x = x.permute(0, 3, 1, 2).float() / 127.5 - 1
        with torch.autocast("cpu", torch.bfloat16): y = s.c(torch.cat([x, s.xy.expand(len(x), -1, -1, -1)], 1))
        return s.o(y.float())
class Roll(nn.Module):
    """Code and hand position now + move -> code and hand position next. o: what the read-out says now."""
    def __init__(s): super().__init__(); s.i = nn.Sequential(nn.Linear(DZ + 10, H), nn.LayerNorm(H), nn.SiLU()); s.g = nn.GRUCell(H, H); s.o = nn.Sequential(nn.Linear(2 * H, H), nn.SiLU(), nn.Linear(H, H), nn.SiLU(), nn.Linear(H, DZ + 2)); nn.init.zeros_(s.o[-1].weight); nn.init.zeros_(s.o[-1].bias)
    def forward(s, z, p, a, h, o=None): i = s.i(torch.cat([z, p, a, torch.zeros(len(z), 6) if o is None else torch.cat([(o[:, :2] - p) * 4, ((o[:, :2] - p) * 12).clamp(-3, 3), o[:, 2:4]], -1)], -1)); h = s.g(i, h); d = s.o(torch.cat([i, h], -1)); return z + d[:, :DZ], p + d[:, DZ:], h
def reader(): return nn.Sequential(nn.Linear(DZ, 128), nn.SiLU(), nn.Linear(128, 4))
def adam(ps, lr, n): o = torch.optim.AdamW(ps, lr, weight_decay=1e-4); return o, torch.optim.lr_scheduler.LambdaLR(o, lambda i: min(1, (i + 1) / 100) * (.5 + .5 * np.cos(np.pi * min(1, i / n))))
def codes(e, I):
    with torch.no_grad(): return torch.cat([e(torch.from_numpy(np.array(I[i:i + 512]))) for i in range(0, len(I), 512)])
def target(P): return np.concatenate([P[..., :2] / P_, np.clip(P[..., 2:3], -.05, .1) / .05, P[..., 3:4]], -1).astype(np.float32)
def labels(D):
    """What the recordings also tell: place, height, does it stand, size, how it is turned (a bar looks the same after half a turn, a box nearly after a quarter), kind. Last: which turns count for which kind."""
    P, S = D["pose"], D["start"]; k = S[:, 0].astype(int); y = P[..., 4]; turn = np.concatenate([np.stack([np.sin(m * y), np.cos(m * y)], -1) for m in (1, 2, 4)], -1); longer = np.abs(S[:, 1] - S[:, 2]) / (S[:, 1] + S[:, 2]) * 3; w = np.stack([k == 3, np.where(k == 2, 1, np.where(k == 0, np.minimum(1, longer), 0)), k == 0], 1).astype(np.float32); return np.concatenate([target(P), np.repeat(S[:, None, 1:3] / .03, P.shape[1], 1), turn], -1).astype(np.float32), k, np.repeat(w, 2, 1)
def eye(seed, name, n, B=56, K=5):
    torch.manual_seed(seed); np.random.seed(seed); D = np.load(f"{RUN}/{name}.npz"); I = np.load(f"{RUN}/{name}_img.npy", mmap_mode="r"); e, f, w = Eye(), Roll(), nn.Linear(DZ, 18); t = copy.deepcopy(e); o, sch = adam([*e.parameters(), *f.parameters(), *w.parameters()], 1.5e-3, n); Y, kind, long = labels(D); Y, kind = torch.tensor(Y), torch.tensor(kind); pose, act = torch.tensor(D["pose"][..., 5:7] / P_), torch.tensor(D["act"] / A_); T = act.shape[1]; T0 = time.time()
    for it in range(n):
        r = np.random.randint(len(I), size=B); s = np.random.randint(0, T - K + 1, B); s = np.where(np.random.rand(B) < .5, np.minimum(s, 4), s); x = torch.from_numpy(np.stack([I[i, j:j + K + 1] for i, j in zip(r, s)])).reshape(-1, 64, 64, 3); x = (x.float() * (1 + .1 * (torch.rand(B, 1, 1, 1).repeat_interleave(K + 1, 0) - .5))).clamp(0, 255); ix = s[:, None] + np.arange(K + 1)
        z = e(x).view(B, K + 1, DZ)
        with torch.no_grad(): zt = t(x).view(B, K + 1, DZ)
        p, a = pose[r[:, None], ix], act[r[:, None], ix[:, :K]]; h = torch.zeros(B, H); q, qp = z[:, 0], p[:, 0]; l = 0
        for k in range(K):
            if k and np.random.rand() < .3: q, qp = z[:, k], p[:, k]
            q, qp, h = f(q, qp, a[:, k], h); l = l + F.smooth_l1_loss(q, zt[:, k + 1]) + F.smooth_l1_loss(qp, p[:, k + 1])
        zz = z.reshape(-1, DZ); u = w(zz); y = Y[r[:, None], ix].reshape(-1, 12); kk = kind[r].repeat_interleave(K + 1); lo = torch.tensor(long[r]).repeat_interleave(K + 1, 0)
        lab = 5 * F.smooth_l1_loss(u[:, :2], y[:, :2], beta=.05) + F.mse_loss(u[:, 2:6], y[:, 2:6]) + 3 * ((u[:, 6:12] - y[:, 6:12]) ** 2 * lo).mean() + .3 * F.cross_entropy(u[:, 12:], kk); zz = zz - zz.mean(0); v = F.relu(1 - (zz.var(0) + 1e-4).sqrt()).mean(); c = zz.T @ zz / (len(zz) - 1); c = (c - torch.diag(torch.diag(c))).pow(2).sum() / DZ; loss = l / K + v + .04 * c + lab
        o.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_([*e.parameters(), *f.parameters()], 1.); o.step(); sch.step(); m = .99 + .009 * it / n
        with torch.no_grad():
            for old, new in zip(t.parameters(), e.parameters()): old.lerp_(new, 1 - m)
        if it % 200 == 0 or it == n - 1: print(it, f"pred {l.item() / K:.4f} var {v.item():.3f} cov {c.item():.3f} labels {lab.item():.3f} turn {((u[:, 6:12] - y[:, 6:12]) ** 2 * lo).sum().item() / max(1, lo.sum().item()):.3f} place off {1000 * P_ * (u[:, :2] - y[:, :2]).norm(dim=1).median().item():.1f} mm {time.time() - T0:.0f}s", flush=True)
    torch.save(t.state_dict(), f"{RUN}/eye_s{seed}.pt")
def rollout(f, r, z, p, act):
    """From the first code and hand position through all moves. Returns codes, hand positions and read-outs for steps 1 to T."""
    h, q, qp, Z, Q, O = torch.zeros(len(z), H), z, p, [], [], []
    for t in range(act.shape[1]): q, qp, h = f(q, qp, act[:, t], h, r(q)); Z.append(q); Q.append(qp); O.append(r(q))
    return torch.stack(Z, 1), torch.stack(Q, 1), torch.stack(O, 1)
def parts_of_loss(Z, Q, O, z, p, y, w):
    """w: weight of each recording."""
    on = (y[..., 2:3] > -.5).float(); m = lambda x: (x.flatten(1).mean(1) * w).sum() / w.sum()
    return m(F.smooth_l1_loss(Z, z, reduction="none")) + 3 * m(F.smooth_l1_loss(Q, p, reduction="none")) + 10 * m(F.smooth_l1_loss(O[..., :2], y[..., :2], reduction="none", beta=.05) * on) + m((O[..., 2:] - y[..., 2:]) ** 2)
class Set:
    """Recordings as codes, hand positions, moves and what the read-out should say, on the scale of the released model."""
    def __init__(s, names, seed, scale=None, pick=None):
        D = [np.load(f"{RUN}/{n}.npz") for n in names]; Z = np.concatenate([np.load(f"{RUN}/z_{n}_s{seed}.npy") for n in names]); g, off = [], 0
        for d in D: g.append(d["group"] + off); off += int(d["group"].max()) + 1
        s.m, s.s = (Z.mean((0, 1)), Z.std((0, 1)) + 1e-3) if scale is None else scale; Z = (Z - s.m) / s.s; c = lambda k: np.concatenate([d[k] for d in D]); P = c("pose"); s.g = np.concatenate(g); i = np.arange(len(Z)) if pick is None else pick; s.g = s.g[i]
        s.z, s.p, s.a, s.y = torch.tensor(Z[i]).float(), torch.tensor(P[i][..., 5:7] / P_).float(), torch.tensor(c("act")[i] / A_).float(), torch.tensor(target(P[i])); s.groups = [np.flatnonzero(s.g == k) for k in np.unique(s.g)]
    def batch(s, i): return s.z[i], s.p[i], s.a[i], s.y[i]
def scale(seed): Z = np.load(f"{RUN}/z_released_s{seed}.npy"); return Z.mean((0, 1)).round(4), (Z.std((0, 1)) + 1e-3).round(4)
def library(seed, n): return np.arange((seed - 1) * n, seed * n) if n < 8000 else None                      # which old recordings a lab with a small library has. Another piece for each eye
def released(seed, n=8000): q = torch.load(f"{RUN}/forecaster{'' if n == 8000 else n}_s{seed}.pt"); f, r = Roll(), reader(); f.load_state_dict(q["f"]); r.load_state_dict(q["r"]); return f, r
def train(seed, rep, S, old=None, start=None, pair=0., guess=0., steps=800, lr=1e-3, B=64, wd=.2):
    """Trains a forecaster on the recordings S, on top of the fixed eye. start: the forecaster to go on from (none: from nothing). old: older recordings, which then fill half of every batch, so that nothing is forgotten. pair: weight of the paired loss, which compares the errors of pushes from the same start (or with the same object). guess: weight of a loss that makes the predicted change of the picture tell which move was made."""
    torch.manual_seed(1000 * seed + rep); g = np.random.default_rng([seed, rep]); f, r, G = Roll(), reader(), nn.Sequential(nn.Linear(DZ, 128), nn.SiLU(), nn.Linear(128, 2)); start and (f.load_state_dict(start[0].state_dict()), r.load_state_dict(start[1].state_dict())); ps = [*f.parameters(), *r.parameters(), *G.parameters()]; o, sch = adam(ps, lr, steps); o.param_groups[0]["weight_decay"] = wd; K = max(len(x) for x in S.groups) if S else 1; new = 0 if S is None else B // 2 if old else B
    for it in range(steps):
        i = np.zeros(0, int) if new == 0 else np.concatenate([S.groups[k] for k in g.permutation(len(S.groups))[:new // K]]) if pair > 0 else g.choice(len(S.z), min(new, len(S.z)), replace=False); n = len(i); part = [S.batch(i)] if n else []
        if old: part.append(old.batch(g.integers(len(old.z), size=B - n)))
        z, p, a, y = (torch.cat(v) for v in zip(*part)); w = torch.ones(len(z)); w[:n] = 1 - pair; Z, Q, O = rollout(f, r, z[:, 0], p[:, 0], a); u = r(z[:, ::2]); l = parts_of_loss(Z, Q, O, z[:, 1:], p[:, 1:], y[:, 1:], w) * w.sum() / len(z) + 10 * F.smooth_l1_loss(u[..., :2], y[:, ::2, :2], beta=.05) + F.mse_loss(u[..., 2:], y[:, ::2, 2:])
        if pair > 0:
            _, q = np.unique(S.g[i], return_inverse=True); q = torch.tensor(q); c = torch.bincount(q).float(); d = lambda e: (e - (torch.zeros(len(c), *e.shape[1:]).index_add_(0, q, e) / c[:, None, None])[q]) * (c[q] / (c[q] - 1).clamp(min=1)).sqrt()[:, None, None]; hub = lambda e, b=1.: F.smooth_l1_loss(e, torch.zeros_like(e), beta=b); on = (y[:n, 1:, 2:3] > -.5).float(); l = l + pair * n / len(z) * (hub(d(Z[:n] - z[:n, 1:])) + 10 * hub(d((O[:n, :, :2] - y[:n, 1:, :2]) * on), .05) + (d(O[:n, :, 2:] - y[:n, 1:, 2:]) ** 2).mean() + 3 * hub(Q[:n] - p[:n, 1:]))
        if guess > 0: l = l + guess * F.mse_loss(G(torch.diff(torch.cat([z[:, :1], Z], 1), dim=1)), a)
        o.zero_grad(); l.backward(); nn.utils.clip_grad_norm_(ps, 1.); o.step(); sch.step()
    return f, r
def predict(f, r, seed, name, scale):
    """Where each push of a test set ends, says the model: place (m) and does it stand. Shape (starts, pushes, 3)."""
    c = f"{RUN}/z_{name}_s{seed}.npy"; D = np.load(f"{RUN}/{name}.npz"); sh = D["act"].shape[:2]; z = torch.tensor((np.load(c).reshape(-1, DZ) - scale[0]) / scale[1]).float(); a = torch.tensor(D["act"].reshape(-1, D["act"].shape[2], 2) / A_).float(); p = torch.tensor(D["pose0"].reshape(-1, 7)[:, 5:7] / P_).float()
    with torch.no_grad(): _, _, O = rollout(f, r, z, p, a)
    return np.concatenate([O[:, -1, :2].numpy() * P_, O[:, -1, 3:4].numpy()], 1).reshape(*sh, 3)
if __name__ == "__main__":
    what, s = sys.argv[1], int(sys.argv[2])
    if what == "eye": eye(s, "released", 6000); e = Eye(); e.load_state_dict(torch.load(f"{RUN}/eye_s{s}.pt")); e.eval(); I = np.load(f"{RUN}/released_img.npy", mmap_mode="r"); np.save(f"{RUN}/z_released_s{s}.npy", codes(e, I.reshape(-1, 64, 64, 3)).numpy().reshape(*I.shape[:2], -1).astype(np.float32))
    if what == "forecaster": n = int(sys.argv[3]) if len(sys.argv) > 3 else 8000; f, r = train(s, 0, Set(["released"], s, scale(s), library(s, n)), steps=3000 if n == 8000 else 1200, lr=2e-3); torch.save(dict(f=f.state_dict(), r=r.state_dict()), f"{RUN}/forecaster{'' if n == 8000 else n}_s{s}.pt")
