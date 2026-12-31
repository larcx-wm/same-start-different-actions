"""A table, an object, one push per recording. What nobody can see (how slippery and heavy the object is, where its weight sits, small shifts of the camera) belongs to the scene. It stays the same when the scene is reset to the same start."""
import numpy as np, mujoco, functools
KINDS = ["box", "disc", "bar", "tee", "can", "cup"]; OLD, NEW = .018, .008; DT, CTRL, HALF, RP, GOAL, T = .004, .2, .16, .006, .020, 8
f = lambda v: " ".join("%.6g" % x for x in np.atleast_1d(v))
def new_object(r, kinds=range(6)):
    k = int(r.choice(list(kinds))); w = r.uniform
    s = {0: lambda: [w(.018, .034), w(.018, .034), .015], 1: lambda: [w(.018, .034), .015, 0], 2: lambda: [w(.012, .018), w(.04, .06), .015], 3: lambda: [w(.012, .016), w(.03, .045), .015], 4: lambda: [w(.014, .020), w(.032, .050), 0], 5: lambda: [w(.020, .028), w(.028, .040), 0]}[k]()
    return dict(kind=k, size=np.array(s), rgb=np.array([w(.15, 1) for _ in range(3)]))
def parts(o):
    k, s = o["kind"], o["size"]
    if k in (0, 2): return [("box", s, (0, 0, 0))], s[2]
    if k == 3: return [("box", s, (0, -.412 * s[1], 0)), ("box", (s[1] * .7, s[0], s[2]), (0, .588 * s[1], 0))], s[2]
    return [("cylinder", (s[0], s[1]), (0, 0, 0))], s[1]
def reach(o): s = o["size"]; return {0: max(s[0], s[1]), 1: s[0], 2: s[1], 3: s[1] * 1.2, 4: s[0], 5: s[0]}[o["kind"]]
def new_hidden(r, hid=1.):
    """hid: how much differs that nobody can see. 0: nothing."""
    e = r.normal(size=5); c = np.clip(e[2:], -1.8, 1.8) / 1.8; return dict(mu=float(np.clip(.35 * np.exp(.45 * hid * e[0]), .1, 1.)), dens=float(np.exp(.35 * hid * e[1])), load=np.clip(.8 * hid * c[:2], -.9, .9), high=float(np.clip(.8 * hid * c[2], -.85, .85)))
def by_hand(s, r):
    """The same start in an ordinary simulator that an engineer set up: sizes measured with a 5% error, place within 2 mm and 2 degrees, friction guessed from a range that is too high on average, no load inside, and a paddle that grips more."""
    o = s["obj"]; return dict(s, obj=dict(o, size=o["size"] * r.normal(1, .05, 3)), at=s["at"] + r.normal(0, .002, 2), yaw=s["yaw"] + r.normal(0, .035), hid=dict(mu=float(r.uniform(.3, .8)), dens=1., load=np.zeros(2), high=0., pad=.6))
def new_scene(r):
    """The day: light, colour of the table, and a camera that sits a little differently."""
    return dict(light=r.uniform(.3, .6), table=np.clip(np.array([.72, .68, .60]) + r.normal(0, .06, 3), .3, .95), cam=r.normal(0, 1, 2) * .003)
def new_place(r):
    while True:
        a, b = r.uniform(-.075, .075, 2), r.uniform(-.11, .11, 2)
        if .04 < np.linalg.norm(a - b) < .11: return dict(at=a, goal=b)
def new_start(r, hid=1., kinds=range(6), tool=OLD): o = new_object(r, kinds); return dict(tool=tool, obj=o, hid=new_hidden(r, hid), scene=new_scene(r), yaw=float(r.uniform(-np.pi, np.pi)), **new_place(r))
def push(s, q, wide):
    """A push from four numbers q (standard normal), meant to bring the object to the goal. wide: how much it differs from the robot's usual push. angle, side (where it touches), speed (metres per step), how far."""
    d = s["goal"] - s["at"]; L = np.linalg.norm(d); return np.array([np.arctan2(d[1], d[0]) + wide * .12 * q[0], wide * .22 * q[1] * reach(s["obj"]), np.clip(.040 + wide * .009 * q[2], .026, .06), L * np.exp(wide * .15 * q[3])])
def xml(s):
    """tool: half the width of the paddle."""
    o, h, c = s["obj"], s["hid"], s["scene"]; g, z = parts(o); rgb = f([*o["rgb"], 1]); fr = f'friction="{h["mu"]:.5g} .003 .0002" condim="4"'; lx, ly = h["load"] * (o["size"][:2] if o["kind"] in (0, 2, 3) else o["size"][:1] * .7); vol = sum(8 * np.prod(q) if t == "box" else 2 * np.pi * q[0] ** 2 * q[1] for t, q, _ in g); d = 250 * h["dens"]; l = c["light"]
    body = f'<body name="obj" pos="0 0 {z + .0003}"><freejoint/>' + "".join(f'<geom type="{t}" size="{f(q)}" pos="{f(p)}" density="{d:.6g}" rgba="{rgb}" {fr}/>' for t, q, p in g) + f'<geom type="sphere" size=".004" pos="{lx:.6g} {ly:.6g} {h["high"] * z * .8:.6g}" mass="{d * vol:.6g}" contype="0" conaffinity="0" rgba="0 0 0 0"/></body>'      # the last one is the load inside. It is never drawn
    return f'''<mujoco><compiler angle="radian"/><option timestep="{DT}" integrator="Euler" cone="pyramidal" iterations="30" ls_iterations="20"/><visual><global offwidth="64" offheight="64"/><headlight ambient="{l:.3g} {l:.3g} {l:.3g}" diffuse=".5 .5 .5" specular="0 0 0"/><quality shadowsize="0"/></visual>
<worldbody><light pos=".2 .1 1" dir="-.2 -.1 -1" diffuse=".3 .3 .3" castshadow="false"/><camera name="top" pos="{c["cam"][0]:.5g} {-.075 + c["cam"][1]:.5g} .49" xyaxes="1 0 0 0 .988 .152" fovy="42"/>
<geom name="table" type="box" size="{HALF} {HALF} .02" pos="0 0 -.02" rgba="{f(c["table"])} 1" friction=".1 .003 .0002"/><geom type="plane" size="2 2 .1" pos="0 0 -.4" rgba=".12 .12 .14 1"/>
<body name="hand" pos="0 0 0" gravcomp="1"><joint name="x" type="slide" axis="1 0 0" damping="8"/><joint name="y" type="slide" axis="0 1 0" damping="8"/><body name="pad"><geom type="box" pos="0 0 .034" size=".006 {s.get("tool", OLD)} .026" mass=".4" rgba=".85 .1 .1 1" friction="{h.get("pad", .3)} .003 .0002" condim="4"/></body></body>{body}</worldbody>
<actuator><position joint="x" kp="400" dampratio="1" forcerange="-6 6"/><position joint="y" kp="400" dampratio="1" forcerange="-6 6"/></actuator></mujoco>'''
@functools.lru_cache(32)
def _model(key): return mujoco.MjModel.from_xml_string(key)
def works(miss, z, up): return (miss < GOAL) & (z > -.02) & (up > .8)
def moves(u):
    """The hand's planned moves for a push."""
    ang, side, v, far = u; w = np.array([np.cos(ang), np.sin(ang)]); left = far + .02; A = []
    for t in range(T): st = min(v, left); left -= st; A.append(w * st)
    return np.array(A, np.float32)
def run(s, u, r, slip=0., draw=False):
    """One recording: push u from start s. slip: how exact the object is put back (metres, one standard deviation in each direction). r: chance in this run. Returns poses (object x y z, up, turn, hand x y), the hand's moves, pictures."""
    o = s["obj"]; m = _model(xml(s)); d = mujoco.MjData(m); bid = m.body("obj").id; R = reach(o); z = parts(o)[1]; at = s["at"] + r.normal(size=2) * slip; yaw = s["yaw"] + r.normal() * slip * 15
    ang, side, v, far = u; w = np.array([np.cos(ang), np.sin(ang)]); n = np.array([-w[1], w[0]]); p0 = s["at"] - w * (R + RP + .02) + n * side; qa = m.jnt_qposadr[m.body("obj").jntadr[0]]
    m.body_quat[m.body("pad").id] = [np.cos(ang / 2), 0, 0, np.sin(ang / 2)]; d.qpos[:2] = p0; d.qpos[qa:qa + 7] = [*at, z + .0003, np.cos(yaw / 2), 0, 0, np.sin(yaw / 2)]; d.ctrl[:] = p0; mujoco.mj_forward(m, d); N = int(CTRL / DT); P, A, I = [], [], []; left = far + .02; hg = m.body_geomadr[m.body("pad").id]; m.geom_contype[hg] = m.geom_conaffinity[hg] = 1
    for t in range(T + 1):
        M = d.xmat[bid].reshape(3, 3); P.append(np.r_[d.xpos[bid], M[2, 2], np.arctan2(M[1, 0], M[0, 0]), d.qpos[:2]])
        if P[-1][2] < z - .006 or np.abs(P[-1][:2]).max() > HALF + .004: m.geom_contype[hg] = m.geom_conaffinity[hg] = 0
        if draw is True or (draw == 2 and t == 0): I.append(_draw(m, d))
        if t == T: break
        st = min(v, left); left -= st; a = w * st; A.append(a); new = np.clip(d.ctrl[:2] + a + r.normal(0, .001, 2) * (st > 0), -.3, .3); old = d.ctrl[:2].copy()
        for i in range(5): d.ctrl[:] = old + (new - old) * min(1, (i + 1) / 4); mujoco.mj_step(m, d, N // 5)
    plan = moves(u); return np.array(P, np.float32), np.array(A, np.float32), np.array(I, np.uint8), plan
_ren = {}
def _draw(m, d):
    if _ren.get("m") is not m:
        if "R" in _ren: _ren["R"].close()
        _ren["R"] = mujoco.Renderer(m, 64, 64); _ren["m"] = m
    _ren["R"].update_scene(d, camera="top"); return _ren["R"].render().copy()
