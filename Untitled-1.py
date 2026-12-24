"""rose.py — a gift arrives, opens, and grows into a red rose that spells a message.
  --opt message="for you"   the words the petals form at the end
An 18 s seamless loop: it starts and ends on an empty night."""
import argparse
import math
import os
import shutil
import subprocess
import sys
import time
import wave
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFont


# =============================================================================
# Embedded asciivid engine (layout, math/rt, 3D point splatting, music, player)
# =============================================================================
def _find_mono_font():
    candidates = [
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationMono-Bold.ttf",
        "/usr/share/fonts/truetype/ubuntu/UbuntuMono-B.ttf",
        # macOS
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/SFNSMono.ttf",
        "/Library/Fonts/Courier New Bold.ttf",
        # Windows
        "C:/Windows/Fonts/consolab.ttf",
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/courbd.ttf",
        "C:/Windows/Fonts/lucon.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


class _Layout:
    W = 720
    TOP = 720
    COLS = 120
    ROWS = 60
    MONO = _find_mono_font()


class _Music:
    A3 = 220.00
    C4 = 261.63
    E4 = 329.63
    G4 = 392.00
    A4 = 440.00
    C5 = 523.25
    E5 = 659.25

    @staticmethod
    def synthesize(events, duration, sr=44100):
        """Render soft bell tones for (time_s, freq_hz, amp) note events."""
        n = int(round(duration * sr))
        buf = np.zeros(n, dtype=np.float64)
        for tt, freq, amp in events:
            i0 = int(round(tt * sr))
            if i0 >= n:
                continue
            note_len = min(int(round(2.4 * sr)), n - i0)
            t = np.arange(note_len, dtype=np.float64) / sr
            attack = np.minimum(t / 0.012, 1.0)
            env = attack * np.exp(-t * 2.1)
            sig = (
                0.70 * np.sin(2.0 * np.pi * freq * t)
                + 0.22 * np.sin(2.0 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.5)
                + 0.08 * np.sin(2.0 * np.pi * freq * 3.0 * t) * np.exp(-t * 4.5)
            )
            buf[i0 : i0 + note_len] += amp * 0.22 * env * sig
        peak = np.max(np.abs(buf))
        if peak >= 0.95:
            buf *= 0.95 / peak
        return (buf * 32767.0).astype(np.int16)


class _RT:
    @staticmethod
    def smooth(x):
        t = np.clip(x, 0.0, 1.0)
        return t * t * (3.0 - 2.0 * t)

    @staticmethod
    def unit(v):
        v = np.asarray(v, dtype=np.float64)
        return v / (np.linalg.norm(v) + 1e-12)

    class Stars:
        def __init__(self, n=90, seed=3):
            r = np.random.default_rng(seed)
            self.rows = r.integers(0, _Layout.ROWS, size=n)
            self.cols = r.integers(0, _Layout.COLS, size=n)
            self.phase = r.uniform(0.0, 2.0 * np.pi, size=n)
            self.speed = r.uniform(0.8, 2.4, size=n)
            self.base = r.uniform(0.12, 0.42, size=n)
            tint = r.uniform(0.85, 1.0, size=(n, 3))
            tint[:, 2] = np.clip(tint[:, 2] * 1.08, 0.0, 1.0)
            self.tint = tint

        def at(self, t):
            grid = np.zeros((_Layout.ROWS, _Layout.COLS, 3), dtype=np.float64)
            tw = self.base * (0.45 + 0.55 * np.sin(self.phase + self.speed * t))
            grid[self.rows, self.cols] = self.tint * tw[:, None]
            return grid


class _Pts:
    @staticmethod
    def rot_x(a):
        c, s = math.cos(a), math.sin(a)
        return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]], dtype=np.float64)

    @staticmethod
    def rot_y(a):
        c, s = math.cos(a), math.sin(a)
        return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]], dtype=np.float64)

    @staticmethod
    def rot_axis(axis, a):
        u = _RT.unit(axis)
        ux, uy, uz = u
        c, s = math.cos(a), math.sin(a)
        C = 1.0 - c
        return np.array(
            [
                [c + ux * ux * C, ux * uy * C - uz * s, ux * uz * C + uy * s],
                [uy * ux * C + uz * s, c + uy * uy * C, uy * uz * C - ux * s],
                [uz * ux * C - uy * s, uz * uy * C + ux * s, c + uz * uz * C],
            ],
            dtype=np.float64,
        )

    @staticmethod
    def splat(P, C, D, focal=1.62):
        grid = np.zeros((_Layout.ROWS, _Layout.COLS, 3), dtype=np.float64)
        if len(P) == 0:
            return grid
        lum = C.sum(axis=-1)
        z = P[:, 2] + D
        ok = (z > 0.2) & (lum > 1e-3)
        if not np.any(ok):
            return grid
        P = P[ok]
        C = C[ok]
        z = z[ok]
        sx = (P[:, 0] / z) * focal
        sy = (P[:, 1] / z) * focal
        cols = np.rint(_Layout.COLS * 0.5 + sx * (_Layout.COLS * 0.5)).astype(int)
        rows = np.rint(_Layout.ROWS * 0.5 - sy * (_Layout.ROWS * 0.5)).astype(int)
        inb = (rows >= 0) & (rows < _Layout.ROWS) & (cols >= 0) & (cols < _Layout.COLS)
        if not np.any(inb):
            return grid
        rows, cols, z, C = rows[inb], cols[inb], z[inb], C[inb]
        # Painter's order: farthest first so nearest point wins each cell
        order = np.argsort(-z)
        grid[rows[order], cols[order]] = C[order]
        return grid


class Frame:
    def __init__(self, grid, small=None, hud=(), colour=None):
        self.grid = grid
        self.small = small
        self.hud = hud
        self.colour = grid if colour is None else colour


L = _Layout
M = _Music
pts = _Pts
rt = _RT


# =============================================================================
# rose.py — exact animation code from the video
# =============================================================================
DURATION, D = 18.0, 5.2                   # seconds, camera distance
ease = rt.smooth
LIGHT = rt.unit([-.5, .8, -.6])
BOXLIGHT = rt.unit([-.9, 1.0, -.15])      # a different light so the box faces differ
stars = rt.Stars(n=90, seed=3)
GOLD, VIOLET, GREEN = np.array([1, .78, .22]), np.array([.5, .18, .85]), np.array([.22, .8, .38])
RED_DARK, RED_LIGHT = np.array([.2, 0, .03]), np.array([1, .12, .2])
YREST, YBOT, YHEAD = -1.2, -1.1, .9       # box rest height, stem base, flower height
rng = np.random.default_rng(2)

# ---- the rose: 24 petals on a golden-angle spiral, innermost first
PN, NU, NW = 24, 22, 16
fr = np.arange(PN) / (PN - 1)
theta = np.arange(PN) * 2.39996
size = .34 + .66 * fr
u = np.linspace(0, 1, NU)[None, :, None]
w = np.linspace(-1, 1, NW)[None, None, :]
width = np.sin(np.pi * (.1 + .8 * u)) ** .6
tint = .85 + .3 * rng.random(PN)
rhat = np.stack([np.cos(theta), 0 * theta, np.sin(theta)], -1)
that = np.stack([-np.sin(theta), 0 * theta, np.cos(theta)], -1)
yhat = np.array([0, 1, 0])
FALLERS = np.arange(PN - 8, PN)           # the eight outer petals drift away
AXES = [rt.unit(rng.normal(size=3)) for _ in FALLERS]


def rose(b, scale, psi, head, t):
    """petal surface points (PN, NU, NW, 3) and their colours for bloom 0..1"""
    op = ease((b - .08 - .72 * (1 - fr)) / .3)                 # outer petals open first
    phi = np.radians(6 + 12 * fr + op * (14 + 30 * fr))
    curl = (op * (.1 + .75 * fr))[:, None, None]
    Lp, Wm = (.95 * size)[:, None, None], (.62 * size)[:, None, None]
    a, h = w * width * Wm, u * Lp
    n = curl * u ** 3 * Lp - .25 * a ** 2 / Wm * (1 - .6 * op)[:, None, None]
    d = np.cos(phi)[:, None] * yhat + np.sin(phi)[:, None] * rhat     # along the petal
    nn = np.cos(phi)[:, None] * rhat - np.sin(phi)[:, None] * yhat    # out of the petal
    base = (.02 + .22 * fr)[:, None] * rhat + (.3 * (1 - fr))[:, None] * yhat
    sl = (slice(None), None, None)
    pos = (base[sl] + that[sl] * a[..., None] + d[sl] * h[..., None] + nn[sl] * n[..., None])
    R = pts.rot_x(-.6) @ pts.rot_y(psi)                        # spin, then tip toward camera
    pos = (pos * scale) @ R.T + head
    fade = np.ones(PN)
    for j, i in enumerate(FALLERS):                            # outer petals let go
        tau = t - (11.9 + .25 * j)
        if tau > 0:
            c = pos[i].mean((0, 1))
            pos[i] = (pos[i] - c) @ pts.rot_axis(AXES[j], (2 + j % 3) * tau).T + c \
                + [.35 * math.sin(1.7 * tau + j), -(.5 * tau + .55 * tau ** 2),
                   .25 * math.cos(1.3 * tau + j)]
            fade[i] = 1 - ease((tau - 1.6) / 1.0)
    nrm = np.cross(np.gradient(pos, axis=2), np.gradient(pos, axis=1))
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-9
    lam = np.abs(nrm @ LIGHT)
    col = (RED_DARK + (RED_LIGHT - RED_DARK) * (u ** 1.4)[..., None]) * tint[:, None, None, None]
    deep = (.3 + .7 * fr ** .6)[:, None, None, None]           # the heart is dark
    rim = (abs(w) > .75) * (u > .3) * .7 + (u > .9) * .6       # lit petal edges
    col = (col * (.2 + 1.05 * lam)[..., None] * deep
           + np.array([1, .45, .5]) * rim[..., None] * (.5 + .5 * lam)[..., None])
    return pos.reshape(-1, 3), (col * fade[:, None, None, None]).reshape(-1, 3)



# ---- the gift box: body, lid, bow
def faces(half, y0, y1, top, bottom, n=20):
    g = np.linspace(-half, half, n)
    A, Y = np.meshgrid(g, np.linspace(y0, y1, max(5, int(n * (y1 - y0) / (2 * half)))))
    full = lambda v: np.full_like(A, v)
    fs = [((A, Y, full(half)), (0, 0, 1)), ((A, Y, full(-half)), (0, 0, -1)),
          ((full(half), Y, A), (1, 0, 0)), ((full(-half), Y, A), (-1, 0, 0))]
    X, Z = np.meshgrid(g, g)
    if top:
        fs.append(((X, np.full_like(X, y1), Z), (0, 1, 0)))
    if bottom:
        fs.append(((X, np.full_like(X, y0), Z), (0, -1, 0)))
    P = np.concatenate([np.stack([f[0][0].ravel(), f[0][1].ravel(), f[0][2].ravel()], -1) for f in fs])
    near = lambda v, lo, hi: (np.abs(v - lo) < .08) | (np.abs(v - hi) < .08)
    edge = (near(P[:, 0], -half, half).astype(int) + near(P[:, 1], y0, y1) + near(P[:, 2], -half, half)) >= 2
    N = np.concatenate([np.tile(f[1], (f[0][0].size, 1)) for f in fs]).astype(float)
    return P, N, edge


def ribbon(P, N):
    band = (np.abs(P[:, 0]) < .1) & (np.abs(N[:, 2]) > .5)
    band |= (np.abs(P[:, 2]) < .1) & (np.abs(N[:, 0]) > .5)
    band |= ((np.abs(P[:, 0]) < .1) | (np.abs(P[:, 2]) < .1)) & (N[:, 1] > .5)
    return band


def bow():
    """two loops and a knot, as three separate pieces"""
    th = np.linspace(0, 2 * np.pi, 110)
    loop = lambda sx: np.concatenate([np.stack([sx * (.3 + .26 * np.cos(th)) + sx * .03 * k,
                                                .86 + .17 * np.sin(th), 0 * th + .03 * k], -1)
                                      for k in (-1, 0, 1)])
    ball = rng.normal(size=(60, 3))
    ball = .11 * ball / np.linalg.norm(ball, axis=1, keepdims=True) + [0, .88, 0]
    return [loop(-1), loop(1), ball]


BODY_P, BODY_N, BODY_E = faces(.85, -.45, .45, True, True)
LID_P, LID_N, LID_E = faces(.92, .42, .8, True, False)
BOW = bow()
BOW_V = [rt.unit([-1, .9, .2]), rt.unit([1, .9, -.2]), rt.unit([0, 1.4, .5])]
SPARKS = rng.normal(size=(80, 3))


def box_y(t):
    return 4.6 + (YREST - 4.6) * (1 - (1 - ease(t / 2.8)) ** 3)  # floats down, settles


def gift(t):
    R = pts.rot_x(-.5) @ pts.rot_y(.8 + .5 * t)
    out_p, out_c = [], []
    fade = 1 - ease((t - 5.2) / 2.2)                             # dissolves into night

    def add(P, N, E, tint):
        lam = np.clip((N @ R.T) @ BOXLIGHT, 0, 1)
        gold = ribbon(P, N)
        col = np.where(gold[:, None], GOLD * (.3 + .9 * lam[:, None]),
                       VIOLET * (.12 + 1.1 * lam[:, None]))
        col = np.where(E[:, None], np.maximum(col, .5) * 1.2 + .15, col) * tint
        out_p.append(1.25 * P @ R.T + [0, box_y(t), 0]); out_c.append(col)

    add(BODY_P, BODY_N, BODY_E, fade)
    lt = t - 3.4                                                 # the lid lifts
    lift, tilt = 1.4 * ease(lt / 1.4), .5 * ease(lt / 1.6)
    c, s = math.cos(tilt), math.sin(tilt)
    Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    lid = (LID_P - [0, .6, 0]) @ Rz.T + [1.2 * ease(lt / 1.6), .6 + lift, 0]
    add(lid, LID_N @ Rz.T, LID_E, fade * (1 - ease((t - 4.2) / 1.2)))
    for piece, v in zip(BOW, BOW_V):                             # bow flies off
        bt = max(t - 3.2, 0)
        p = piece + v * 1.6 * bt ** 1.5
        out_p.append(1.25 * p @ R.T + [0, box_y(t), 0])
        out_c.append(np.tile(GOLD * 1.1 * (1 - ease(bt / 1.3)), (len(p), 1)))
    return out_p, out_c


def trail(t):
    """gold sparks shed while the box floats down"""
    s = np.arange(80) / 80 * 2.8
    age = t - s
    ok = (age > 0) & (age < 1.1)
    p = np.stack([SPARKS[:, 0] * .35 * age, box_y(s) + .3 - age * .5 + SPARKS[:, 1] * .2,
                  SPARKS[:, 2] * .2], -1)
    return p[ok], np.tile(GOLD, (ok.sum(), 1)) * (1 - age[ok] / 1.1)[:, None]


# ---- stem and leaves
def tip(g):
    return np.array([.16 * math.sin(2.4 * g), YBOT + g * (YHEAD - YBOT), 0.])


def stem(g, fade):
    v = np.linspace(0, 1, 90)[:, None] * g
    ph = np.linspace(0, 2 * np.pi, 7)[None, :]
    c = np.stack([.16 * np.sin(2.4 * v), YBOT + v * (YHEAD - YBOT), 0 * v], -1)
    ring = .045 * np.stack([np.cos(ph), 0 * ph, np.sin(ph)], -1)
    nrm = np.stack([np.cos(ph), 0 * ph, np.sin(ph)], -1)
    col = GREEN * (.25 + .8 * np.clip(nrm @ LIGHT, 0, 1))[..., None] * fade
    return (c + ring).reshape(-1, 3), np.broadcast_to(col, (90, 7, 3)).reshape(-1, 3)


def leaf(v_at, side, grow, fade):
    if grow <= 0:
        return np.zeros((0, 3)), np.zeros((0, 3))
    lu, lw = np.meshgrid(np.linspace(0, 1, 16), np.linspace(-1, 1, 9), indexing="ij")
    base = tip(v_at)
    h, a = lu * .9 * grow, lw * .22 * grow * np.sin(np.pi * lu) ** .8
    p = np.stack([base[0] + side * .8 * h, base[1] + .45 * h - .35 * h ** 2, a], -1).reshape(-1, 3)
    col = GREEN * (.3 + .45 * lu.reshape(-1, 1)) * (.7 + .3 * np.abs(lw.reshape(-1, 1))) * fade
    return p, col


# ---- the words, made of particles
def setup(ctx):
    ctx.loop = True
    msg = ctx.opts.get("message", "for you")
    size_px = 150
    for _ in range(2):
        if L.MONO:
            try:
                font = ImageFont.truetype(L.MONO, size_px, index=1)       # bold
            except OSError:
                font = ImageFont.truetype(L.MONO, size_px)
        else:
            font = ImageFont.load_default(size=size_px)
        size_px = int(size_px * min(1, 620 / max(1, font.getlength(msg))))
    mask = Image.new("L", (L.W, L.TOP), 0)
    ImageDraw.Draw(mask).text((L.W / 2, L.TOP * .5), msg, font=font, fill=255, anchor="mm")
    cov = np.asarray(mask.resize((L.COLS, L.ROWS), Image.BOX)) / 255
    cells = np.argwhere(cov > .35)
    ctx.msg, ctx.cells = msg, cells[rng.permutation(len(cells))]
    k = len(ctx.cells)
    ctx.launch = 12.6 + 1.5 * rng.random(k)
    ctx.start = np.array([25., 60.]) + rng.normal(size=(k, 2)) * [4, 8]
    ctx.swirl = rng.normal(size=k) * 12
    ctx.rise = 10 + 14 * rng.random(k)
    halo = np.zeros_like(cov, bool)
    solid = cov > .35
    for dr in (-1, 0, 1):
        for dc in (-2, -1, 0, 1, 2):
            halo |= np.roll(np.roll(solid, dr, 0), dc, 1)
    ctx.halo = halo & ~solid
    # soft bells: sparse at first, climbing as the rose opens, falling as petals fall
    A3, C4, E4, G4, A4, C5, E5 = M.A3, M.C4, M.E4, M.G4, M.A4, M.C5, M.E5
    ev = [(tt, f, .5) for tt, f in zip(np.arange(.6, 5.5, 1.4), [A3, E4, A3, E4])]
    arp = [A3, E4, A4, C5, E5, C5, A4, E4]
    ev += [(5.5 + .55 * i, arp[i % 8], .5 + .3 * i / 12) for i in range(13)]
    ev += [(12.4 + .35 * i, f, .6) for i, f in enumerate([E5, C5, A4, G4, E4, C4])]
    ev += [(14.6, f, .55) for f in (A3, C4, E4, A4)] + [(16.9, A3, .4)]
    ctx.music = ev


def words(t, ctx):
    """the particles: leave the dying rose, spell the message, drift away"""
    e = ease((t - ctx.launch) / 1.5)
    vis = (t > ctx.launch)
    d = ctx.cells - ctx.start
    perp = np.stack([-d[:, 1], d[:, 0]], -1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-6)
    pos = ctx.start + d * e[:, None] + perp * (ctx.swirl * 4 * e * (1 - e))[:, None]
    gone = ease((t - 16.2) / 1.8)
    pos = pos - np.stack([ctx.rise * gone, -6 * gone * np.sin(ctx.rise)], -1)
    col = np.stack([np.ones_like(e), .2 + .65 * e, .2 + .3 * e], -1) * (1 - gone)
    return pos, col, vis & (gone < 1)


def frame(t, k, ctx):
    P, C = [], []
    gp, gc = gift(t)
    P += gp
    C += gc
    if t < 3.9:
        tp, tc = trail(t)
        P.append(tp); C.append(tc)
    g = ease((t - 4.6) / 2.9)                                 # stem growth
    vanish = ease((t - 13.2) / 1.2)
    if t > 4.6 and vanish < 1:
        sp, sc = stem(max(g, .01), 1 - vanish)
        P.append(sp); C.append(sc)
        for v_at, side, start in ((.35, -1, 5.6), (.6, 1, 6.2)):
            lp, lc = leaf(v_at * g, side, ease((t - start) / 1.4), 1 - vanish)
            P.append(lp); C.append(lc)
        head = tip(g)
        if t < 8.0:                                           # the seed-spark
            P.append(head + SPARKS[:40] * .09)
            C.append(np.tile(GOLD * 1.3, (40, 1)) * (1 - ease((t - 6.0) / 2.0)))
        s = ease((t - 5.6) / 2.2) * 1.5 * (1 - vanish)
        if s > .02:
            rp, rc = rose(ease((t - 6.6) / 5.0), s, .4 * t, head, t)
            P.append(rp); C.append(rc * (1 - vanish))
    grid = pts.splat(np.concatenate(P), np.clip(np.concatenate(C), 0, 1), D)
    empty = grid.sum(-1) < 1e-3
    grid = np.where(empty[..., None], stars.at(t), grid)
    # the message
    pos, col, vis = words(t, ctx)
    r, c = np.rint(pos[:, 0]).astype(int), np.rint(pos[:, 1]).astype(int)
    ok = vis & (r >= 0) & (r < L.ROWS) & (c >= 0) & (c < L.COLS)
    grid[r[ok], c[ok]] = np.clip(col[ok] * 1.2, 0, 1)
    lit = np.zeros_like(empty)
    lit[r[ok], c[ok]] = True                                  # word cells: full
    tint = grid.copy()
    tint[r[ok], c[ok]] = col[ok] * [.62, .3, .24]             # rose-gold, not white
    glow = ease((t - 14.8) / 1.0) * (1 - ease((t - 16.2) / 1.8)) * .3
    grid = np.where(ctx.halo[..., None] & (grid.sum(-1, keepdims=True) < .05),
                    np.array([1, .6, .3]) * glow, grid)
    stage = ("sending..." if t < 2.8 else "delivered" if t < 4.6 else "growing" if t < 6.6 else
             f"blooming {int(ease((t - 6.6) / 5.0) * 100):3d}%" if t < 12.4 else
             "petals falling" if t < 14.6 else f'"{ctx.msg}"' if t < 16.2 else "...")
    return Frame(np.clip(grid, 0, 1), small=empty & ~lit, hud=(stage,), colour=np.clip(tint, 0, 1))


# =============================================================================
# ASCII Renderer (PIL image + live window + ANSI terminal + MP4 export)
# =============================================================================
# Paul Bourke luminance ramp (dark -> bright), matching the exact characters in the video
RAMP = " .,-:;i1lIrxnuvczoahkbdpqwmZO0QLCJUYX8BMW&%S@$"
SMALL_RAMP = " .,-:;"


class ASCIIRenderer:
    def __init__(self, width=720, height=720, handle="@samluvsronaldinho"):
        self.width = width
        self.height = height
        self.handle = handle
        self.cw = width / L.COLS
        self.ch = height / L.ROWS
        font_size = max(8, int(round(self.ch * 0.92)))
        hud_size = max(10, int(round(self.ch * 1.05)))
        if L.MONO:
            try:
                self.font = ImageFont.truetype(L.MONO, font_size)
                self.hud_font = ImageFont.truetype(L.MONO, hud_size)
            except OSError:
                self.font = ImageFont.load_default()
                self.hud_font = ImageFont.load_default()
        else:
            self.font = ImageFont.load_default()
            self.hud_font = ImageFont.load_default()
        self._glyphs = self._prerender_glyphs(font_size)

    def _prerender_glyphs(self, font_size):
        cw = int(round(self.cw))
        ch = int(round(self.ch))
        glyphs = {}
        all_chars = set(RAMP) | set(SMALL_RAMP)
        for ch_str in all_chars:
            im = Image.new("L", (cw, ch), 0)
            draw = ImageDraw.Draw(im)
            draw.text((cw / 2, ch / 2), ch_str, font=self.font, fill=255, anchor="mm")
            glyphs[ch_str] = np.asarray(im, dtype=np.float32) / 255.0
        return glyphs

    def render_image(self, fr_obj, t):
        cw = int(round(self.cw))
        ch = int(round(self.ch))
        canvas = np.zeros((L.ROWS * ch, L.COLS * cw, 3), dtype=np.float32)

        grid = fr_obj.grid
        col = fr_obj.colour
        small = fr_obj.small if fr_obj.small is not None else np.zeros((L.ROWS, L.COLS), dtype=bool)

        lum = 0.2126 * grid[..., 0] + 0.7152 * grid[..., 1] + 0.0722 * grid[..., 2]
        # Slight brightness lift & pastel saturation matching the video's look
        rgb = np.clip(col, 0.0, 1.0)
        rgb = np.power(rgb, 0.62)
        rgb = np.clip(0.82 * rgb + 0.18 * lum[..., None], 0.0, 1.0)

        active = lum > 0.015
        rs, cs = np.where(active)
        letter_count = len(rs)

        ramp_len = len(RAMP) - 1
        small_len = len(SMALL_RAMP) - 1
        for r, c in zip(rs, cs):
            lv = float(lum[r, c])
            if small[r, c]:
                idx = max(1, min(small_len, int(round(lv * small_len * 1.8))))
                ch_str = SMALL_RAMP[idx]
            else:
                idx = max(1, min(ramp_len, int(round((lv ** 0.75) * ramp_len))))
                ch_str = RAMP[idx]
            g_mask = self._glyphs[ch_str]
            y0, x0 = r * ch, c * cw
            canvas[y0 : y0 + ch, x0 : x0 + cw] = g_mask[..., None] * rgb[r, c]

        img = Image.fromarray((np.clip(canvas, 0.0, 1.0) * 255.0).astype(np.uint8))
        draw = ImageDraw.Draw(img)

        # Top-right timer HUD
        draw.text((img.width - 14, 12), f"t {t:05.2f}s", font=self.hud_font, fill=(145, 145, 155), anchor="ra")

        # Bottom-left HUD (@ascii.verse, stage, letters count)
        stage = fr_obj.hud[0] if fr_obj.hud else ""
        hud_lines = [self.handle, stage, f"letters {letter_count:,}"]
        y_base = img.height - 14 - len(hud_lines) * 16
        for i, line in enumerate(hud_lines):
            fill = (165, 165, 175) if i == 0 else (130, 130, 140)
            draw.text((14, y_base + i * 16), line, font=self.hud_font, fill=fill)

        return img

    @staticmethod
    def render_ansi(fr_obj, t, handle="@samluvsronaldinho"):
        grid = fr_obj.grid
        col = fr_obj.colour
        small = fr_obj.small if fr_obj.small is not None else np.zeros((L.ROWS, L.COLS), dtype=bool)
        lum = 0.2126 * grid[..., 0] + 0.7152 * grid[..., 1] + 0.0722 * grid[..., 2]
        rgb = np.clip(0.82 * np.power(np.clip(col, 0.0, 1.0), 0.62) + 0.18 * lum[..., None], 0.0, 1.0)
        rgb_u8 = (rgb * 255).astype(np.uint8)
        ramp_len = len(RAMP) - 1
        small_len = len(SMALL_RAMP) - 1

        lines = ["\x1b[H"]
        letter_count = 0
        for r in range(L.ROWS):
            row_chars = []
            for c in range(L.COLS):
                lv = float(lum[r, c])
                if lv <= 0.015:
                    row_chars.append(" ")
                else:
                    letter_count += 1
                    if small[r, c]:
                        ch_str = SMALL_RAMP[max(1, min(small_len, int(round(lv * small_len * 1.8))))]
                    else:
                        ch_str = RAMP[max(1, min(ramp_len, int(round((lv ** 0.75) * ramp_len))))]
                    R, G, B = int(rgb_u8[r, c, 0]), int(rgb_u8[r, c, 1]), int(rgb_u8[r, c, 2])
                    row_chars.append(f"\x1b[38;2;{R};{G};{B}m{ch_str}")
            lines.append("".join(row_chars) + "\x1b[0m")
        stage = fr_obj.hud[0] if fr_obj.hud else ""
        lines.append(f"\x1b[38;2;150;150;160m{handle}  |  {stage:<16}  |  letters {letter_count:,}  |  t {t:05.2f}s\x1b[0m")
        return "\n".join(lines)


def play_window(ctx, fps=30):
    import tkinter as tk
    from PIL import ImageTk

    renderer = ASCIIRenderer(L.W, L.TOP)
    root = tk.Tk()
    root.title("rose.py — @samluvsronaldinho")
    root.configure(bg="black")
    label = tk.Label(root, bg="black", bd=0)
    label.pack()

    t0 = time.perf_counter()
    state = {"k": 0, "photo": None}

    def tick():
        elapsed = time.perf_counter() - t0
        t = elapsed % DURATION if ctx.loop else min(elapsed, DURATION)
        fr_obj = frame(t, state["k"], ctx)
        img = renderer.render_image(fr_obj, t)
        photo = ImageTk.PhotoImage(img)
        label.configure(image=photo)
        state["photo"] = photo
        state["k"] += 1
        root.after(max(1, int(1000 / fps)), tick)

    root.after(0, tick)
    root.mainloop()


def play_terminal(ctx, fps=30):
    sys.stdout.write("\x1b[?1049h\x1b[?25l\x1b[2J")
    sys.stdout.flush()
    t0 = time.perf_counter()
    k = 0
    try:
        while True:
            elapsed = time.perf_counter() - t0
            t = elapsed % DURATION if ctx.loop else min(elapsed, DURATION)
            fr_obj = frame(t, k, ctx)
            sys.stdout.write(ASCIIRenderer.render_ansi(fr_obj, t))
            sys.stdout.flush()
            k += 1
            next_t = t0 + k / fps
            sleep_s = next_t - time.perf_counter()
            if sleep_s > 0:
                time.sleep(sleep_s)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[?25h\x1b[?1049l\x1b[0m")
        sys.stdout.flush()


def export_video(ctx, out_path, fps=30):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to export MP4 videos.")
    renderer = ASCIIRenderer(L.W, L.TOP)
    n_frames = int(round(DURATION * fps))

    wav_path = out_path + ".tmp.wav"
    pcm = M.synthesize(ctx.music, DURATION)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(44100)
        wf.writeframes(pcm.tobytes())

    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{L.W}x{L.TOP}", "-r", str(fps),
        "-i", "-",
        "-i", wav_path,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        out_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for k in range(n_frames):
            t = k / fps
            img = renderer.render_image(frame(t, k, ctx), t)
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        proc.wait()
    finally:
        if os.path.exists(wav_path):
            os.remove(wav_path)


def main():
    parser = argparse.ArgumentParser(description="rose.py — ASCII gift box & blooming rose animation")
    parser.add_argument("--opt", action="append", default=[], help='Key=value option, e.g. --opt message="for you"')
    parser.add_argument("--terminal", action="store_true", help="Render in ANSI 24-bit truecolor terminal")
    parser.add_argument("--export", metavar="FILE.mp4", help="Export 18s loop with soft bell audio to MP4")
    parser.add_argument("--fps", type=int, default=30, help="Frame rate (default: 30)")
    args = parser.parse_args()

    opts = {}
    for item in args.opt:
        if "=" in item:
            k, v = item.split("=", 1)
            opts[k.strip()] = v.strip()

    ctx = SimpleNamespace(opts=opts)
    setup(ctx)

    if args.export:
        export_video(ctx, args.export, fps=args.fps)
        print(f"Saved {args.export}")
    elif args.terminal:
        play_terminal(ctx, fps=args.fps)
    else:
        try:
            play_window(ctx, fps=args.fps)
        except Exception:
            play_terminal(ctx, fps=args.fps)


if __name__ == "__main__":
    main()