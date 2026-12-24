import math
import sys
import numpy as np
import pygame


LOOP_DURATION = 24.0

GRID_W = 136          # Columns of ASCII characters
GRID_H = 66           # Rows of ASCII characters
CELL_W = 8            # Pixel width per character
CELL_H = 12           # Pixel height per character
WIN_W = GRID_W * CELL_W   # 1088 px
WIN_H = GRID_H * CELL_H   # 792 px

# Timeline keyframes (seconds)
T_STEM_START = 3.2
T_STEM_END = 5.8
T_LEAF_START = 4.6
T_LEAF_END = 7.0
T_PAPER_START = 5.2
T_PAPER_END = 7.8
T_BLOOM_START = 5.8
T_BLOOM_END = 15.0
T_BABYS_START = 6.4
T_BABYS_END = 12.0
T_FALL_START = 13.0
T_MSG_START = 16.5
T_MSG_FULL = 19.0
T_FADE_OUT = 22.6

SHADE_CHARS = np.array(list(" .,:;irsXA253hMHGS#9B&@"))


def smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0 + 1e-9)))
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0 + 1e-9)))
    return 1.0 - (1.0 - t) ** 3


def make_basis(normal):
    n = np.asarray(normal, dtype=np.float32)
    n /= np.linalg.norm(n) + 1e-8
    ref = np.array([0.0, 1.0, 0.0], dtype=np.float32) if abs(n[1]) < 0.9 else np.array([1.0, 0.0, 0.0], dtype=np.float32)
    u = np.cross(ref, n)
    u /= np.linalg.norm(u) + 1e-8
    v = np.cross(n, u)
    return u, v, n


class RoseBouquetScene:
    def __init__(self, seed=42):
        self.rng = np.random.default_rng(seed)

        L = np.array([-0.28, 0.60, 0.75], dtype=np.float32)
        self.light_dir = L / np.linalg.norm(L)

        # 13 overlapping roses: (x, y, z, normal, scale, delay, tint, color_type)
        # Balanced mix of crimson red, soft light pink, and creamy white
        raw_specs = [
            # Prominent central hero rose
            ( 0.00,  0.46,  0.30, ( 0.00,  0.42,  0.91), 1.48, 0.00,  0.00, "red"),
            # Inner ring
            (-0.38,  0.54,  0.18, (-0.30,  0.60,  0.74), 1.32, 0.35,  0.03, "white"),
            ( 0.38,  0.53,  0.18, ( 0.30,  0.60,  0.74), 1.32, 0.45, -0.02, "pink"),
            (-0.26,  0.20,  0.38, (-0.22,  0.24,  0.94), 1.28, 0.55,  0.02, "pink"),
            ( 0.26,  0.19,  0.38, ( 0.22,  0.24,  0.94), 1.28, 0.65, -0.03, "white"),
            ( 0.00,  0.78,  0.02, ( 0.00,  0.80,  0.60), 1.26, 0.75,  0.04, "pink"),
            # Outer dome crown & lush sides
            (-0.68,  0.34,  0.18, (-0.58,  0.42,  0.70), 1.20, 0.90, -0.02, "red"),
            ( 0.68,  0.33,  0.18, ( 0.58,  0.42,  0.70), 1.20, 1.00,  0.03, "red"),
            (-0.48,  0.74, -0.08, (-0.42,  0.80,  0.42), 1.16, 1.10,  0.00, "pink"),
            ( 0.48,  0.73, -0.08, ( 0.42,  0.80,  0.42), 1.16, 1.20, -0.04, "white"),
            (-0.56,  0.08,  0.26, (-0.50,  0.16,  0.85), 1.12, 1.25,  0.04, "white"),
            ( 0.56,  0.08,  0.26, ( 0.50,  0.16,  0.85), 1.12, 1.35, -0.02, "pink"),
            ( 0.00,  0.02,  0.44, ( 0.00,  0.10,  0.99), 1.10, 0.85,  0.02, "red"),
        ]

        self.rose_specs = []
        for rx, ry, rz, norm, scale, delay, tint, ctype in raw_specs:
            u, v, n = make_basis(norm)
            self.rose_specs.append((
                np.float32(rx), np.float32(ry), np.float32(rz),
                u, v, n, np.float32(scale), float(delay), np.float32(tint), ctype
            ))

        self._cached_full_roses = None

        self._init_stars()
        self._init_rose_template()
        self._init_stems()
        self._init_leaves()
        self._init_paper()
        self._init_ribbon()
        self._init_babys_breath()
        self._init_sparkles()
        self._init_falling_petals()

    def _init_stars(self):
        n = 190
        self.star_x = self.rng.uniform(0.01, 0.99, n).astype(np.float32)
        self.star_y = self.rng.uniform(0.01, 0.99, n).astype(np.float32)
        self.star_phase = self.rng.uniform(0.0, 2 * np.pi, n).astype(np.float32)
        self.star_speed = self.rng.uniform(1.6, 4.4, n).astype(np.float32)
        self.star_bright = self.rng.uniform(0.55, 1.0, n).astype(np.float32)
        # ~22% of stars are hero "shining" stars that flare with cross rays at peak
        self.star_is_hero = self.rng.random(n) < 0.22
        # Subtle warm-white vs cool-blue-white star tints
        self.star_tint = self.rng.uniform(-1.0, 1.0, n).astype(np.float32)

    def _init_rose_template(self):
        n_petals = 36
        golden_angle = 2.399963229728653

        s_vals = np.linspace(0.04, 1.0, 14, dtype=np.float32)
        w_vals = np.linspace(-1.0, 1.0, 13, dtype=np.float32)
        S, W = np.meshgrid(s_vals, w_vals, indexing="ij")
        S, W = S.ravel(), W.ravel()

        mask = (W ** 2) <= (np.sin(S * np.pi) ** 0.62 + 0.06)
        S, W = S[mask], W[mask]

        all_f, all_phi, all_s, all_w = [], [], [], []
        for k in range(n_petals):
            f = np.float32(k / (n_petals - 1))
            phi = np.float32(k * golden_angle)
            all_f.append(np.full_like(S, f))
            all_phi.append(np.full_like(S, phi))
            all_s.append(S)
            all_w.append(W)

        self.pf = np.concatenate(all_f)
        self.ps = np.concatenate(all_s)
        self.pw = np.concatenate(all_w)
        phi_arr = np.concatenate(all_phi)
        self.p_cos = np.cos(phi_arr)
        self.p_sin = np.sin(phi_arr)

        self.p_sin_s = np.sin(self.ps * np.float32(np.pi))
        self.p_s_pow24 = self.ps ** np.float32(2.4)
        self.p_cup = np.float32(1.0) - self.pw ** 2
        self.p_rim = np.clip((self.ps ** 2.1) * (0.55 + 0.45 * np.abs(self.pw)), 0.0, 1.0)
        self.p_ao = np.clip(0.14 + 0.86 * ((0.30 + 0.70 * self.pf) * (0.22 + 0.78 * self.ps)), 0.10, 1.0)

    def _init_stems(self):
        xs, ys, zs, rs, gs, bs, s_all, chs = [], [], [], [], [], [], [], []
        waist_y = -0.34
        cut_y = -1.08
        w_s = 0.36

        for (rx, ry, rz, _, _, _, _, _, _, _) in self.rose_specs:
            s = np.linspace(0.0, 1.0, 72, dtype=np.float32)
            cut_x = -rx * 0.24
            cut_z = -rz * 0.16

            px = np.empty_like(s)
            py = np.empty_like(s)
            pz = np.empty_like(s)

            below = s <= w_s
            above = ~below

            u_b = s[below] / w_s
            px[below] = cut_x * (1.0 - u_b) + (rx * 0.06) * u_b
            py[below] = cut_y * (1.0 - u_b) + waist_y * u_b
            pz[below] = cut_z * (1.0 - u_b) + (rz * 0.06) * u_b

            u_a = (s[above] - w_s) / (1.0 - w_s)
            mid_x, mid_y, mid_z = rx * 0.44, (waist_y + ry) * 0.5, rz * 0.44
            px[above] = (1 - u_a) ** 2 * (rx * 0.06) + 2 * (1 - u_a) * u_a * mid_x + u_a ** 2 * rx
            py[above] = (1 - u_a) ** 2 * waist_y + 2 * (1 - u_a) * u_a * mid_y + u_a ** 2 * (ry - 0.08)
            pz[above] = (1 - u_a) ** 2 * (rz * 0.06) + 2 * (1 - u_a) * u_a * mid_z + u_a ** 2 * rz

            for off, shade in ((-0.010, 0.70), (0.0, 1.0), (0.010, 0.78)):
                g_grad = (0.45 + 0.55 * s) * shade
                xs.append(px + off)
                ys.append(py)
                zs.append(pz)
                rs.append((16.0 + 42.0 * g_grad).astype(np.float32))
                gs.append((92.0 + 135.0 * g_grad).astype(np.float32))
                bs.append((28.0 + 44.0 * g_grad).astype(np.float32))
                s_all.append(s)

                ch = np.full(len(s), "|", dtype="<U1")
                if rx < -0.18:
                    ch[above] = "\\"
                elif rx > 0.18:
                    ch[above] = "/"
                chs.append(ch)

        self.stem_x = np.concatenate(xs)
        self.stem_y = np.concatenate(ys)
        self.stem_z = np.concatenate(zs)
        self.stem_r = np.concatenate(rs)
        self.stem_g = np.concatenate(gs)
        self.stem_b = np.concatenate(bs)
        self.stem_s = np.concatenate(s_all)
        self.stem_ch = np.concatenate(chs)

    def _init_leaves(self):
        xs, ys, zs, rs, gs, bs, order, chs = [], [], [], [], [], [], [], []
        n_fronds = 38
        for i in range(n_fronds):
            ang = (i / n_fronds) * 2 * np.pi + self.rng.uniform(-0.07, 0.07)
            base_r = self.rng.uniform(0.18, 0.46)
            bx = base_r * np.cos(ang)
            by = self.rng.uniform(-0.06, 0.28)
            bz = base_r * np.sin(ang) * 0.60 - 0.08

            length = self.rng.uniform(0.60, 0.96)
            tilt_y = self.rng.uniform(-0.18, 0.50)
            dx = np.cos(ang)
            dz = np.sin(ang) * 0.62

            for t_step in np.linspace(0.0, 1.0, 22):
                cx = bx + dx * length * t_step
                cy = by + tilt_y * length * t_step - 0.18 * (t_step ** 2)
                cz = bz + dz * length * t_step

                span = np.sin(t_step * np.pi) * 0.20
                for side in (-1.0, -0.65, -0.33, 0.0, 0.33, 0.65, 1.0):
                    xs.append(cx - dz * side * span)
                    ys.append(cy + 0.025 * (1.0 - abs(side)))
                    zs.append(cz + dx * side * span)

                    edge_boost = 0.24 * abs(side)
                    shade = 0.36 + 0.54 * t_step + edge_boost
                    rs.append(min(255.0, 12.0 + 52.0 * shade))
                    gs.append(min(255.0, 68.0 + 155.0 * shade))
                    bs.append(min(255.0, 22.0 + 58.0 * shade))
                    order.append(t_step)

                    if abs(side) > 0.75:
                        chs.append("*" if t_step > 0.58 else "v")
                    elif side == 0.0:
                        chs.append("|")
                    else:
                        chs.append("#" if t_step > 0.45 else "+")

        self.leaf_x = np.array(xs, dtype=np.float32)
        self.leaf_y = np.array(ys, dtype=np.float32)
        self.leaf_z = np.array(zs, dtype=np.float32)
        self.leaf_r = np.array(rs, dtype=np.float32)
        self.leaf_g = np.array(gs, dtype=np.float32)
        self.leaf_b = np.array(bs, dtype=np.float32)
        self.leaf_order = np.array(order, dtype=np.float32)
        self.leaf_ch = np.array(chs, dtype="<U1")

    def _init_paper(self):
        u = np.linspace(0.0, 1.0, 44, dtype=np.float32)
        theta = np.linspace(0.0, 2 * np.pi, 110, endpoint=False, dtype=np.float32)
        U, TH = np.meshgrid(u, theta, indexing="ij")
        U, TH = U.ravel(), TH.ravel()

        back_factor = 0.5 * (1.0 - np.sin(TH))
        pleat = 0.042 * np.sin(TH * 10.0) * (U ** 1.2)
        scallop = 0.048 * np.sin(TH * 5.0) * back_factor

        max_h = 0.44 + 1.06 * (back_factor ** 0.85) + scallop
        y = -0.46 + U * max_h
        r = 0.14 + (U ** 1.12) * (0.62 + 0.48 * back_factor) + pleat

        keep = ~((np.sin(TH) > 0.46) & (U > 0.38))
        U_k, TH_k = U[keep], TH[keep]

        self.paper_x = (r[keep] * np.cos(TH_k)).astype(np.float32)
        self.paper_y = y[keep].astype(np.float32)
        self.paper_z = (r[keep] * np.sin(TH_k) * 0.72 - 0.10).astype(np.float32)

        is_rim = U_k > 0.94
        fold_hi = np.abs(np.cos(TH_k * 10.0)) > 0.90
        bright = np.where(is_rim, 210.0, np.where(fold_hi, 118.0, 66.0))
        self.paper_base_bright = bright.astype(np.float32)
        self.paper_ch = np.where(is_rim, "+", np.where(fold_hi, ":", "."))

    def _init_ribbon(self):
        xs, ys, zs, rs, gs, bs, chs = [], [], [], [], [], [], []

        ang = np.linspace(0, 2 * np.pi, 56, endpoint=False, dtype=np.float32)
        band_y = np.linspace(-0.41, -0.29, 6, dtype=np.float32)
        A, BY = np.meshgrid(ang, band_y, indexing="ij")
        A, BY = A.ravel(), BY.ravel()
        rad = 0.172
        bx, by, bz = rad * np.cos(A), BY, rad * np.sin(A) * 0.82
        sheen = 0.52 + 0.48 * np.maximum(0.0, np.sin(A))
        xs.append(bx); ys.append(by); zs.append(bz)
        rs.append(168.0 + 87.0 * sheen)
        gs.append(18.0 + 50.0 * (sheen ** 2))
        bs.append(38.0 + 58.0 * (sheen ** 2))
        chs.append(np.where(sheen > 0.84, "#", "="))

        t_loop = np.linspace(0, 2 * np.pi, 44, dtype=np.float32)
        for sign in (-1.0, 1.0):
            lx = sign * (0.04 + 0.18 * np.sin(t_loop * 0.5) ** 2 * np.abs(np.cos(t_loop * 0.5))) * 2.2
            ly = -0.35 + 0.085 * np.sin(t_loop)
            lz = np.full_like(t_loop, 0.185) + 0.02 * np.cos(t_loop)
            xs.append(lx); ys.append(ly); zs.append(lz)
            rs.append(np.full_like(t_loop, 242.0))
            gs.append(np.full_like(t_loop, 50.0))
            bs.append(np.full_like(t_loop, 78.0))
            chs.append(np.full(len(t_loop), "@", dtype="<U1"))

        s = np.linspace(0.0, 1.0, 28, dtype=np.float32)
        for sign, length in ((-1.0, 0.38), (1.0, 0.34)):
            for w_off in (-0.014, 0.0, 0.014):
                tx = sign * (0.04 + 0.14 * s) + 0.025 * np.sin(s * 5.0) + w_off
                ty = -0.36 - length * s
                tz = np.full_like(s, 0.18)
                xs.append(tx); ys.append(ty); zs.append(tz)
                rs.append(np.full_like(s, 228.0))
                gs.append(np.full_like(s, 34.0))
                bs.append(np.full_like(s, 60.0))
                chs.append(np.full(len(s), "~", dtype="<U1"))

        self.rib_x = np.concatenate(xs).astype(np.float32)
        self.rib_y = np.concatenate(ys).astype(np.float32)
        self.rib_z = np.concatenate(zs).astype(np.float32)
        self.rib_r = np.concatenate(rs).astype(np.float32)
        self.rib_g = np.concatenate(gs).astype(np.float32)
        self.rib_b = np.concatenate(bs).astype(np.float32)
        self.rib_ch = np.concatenate(chs)

    def _init_babys_breath(self):
        xs, ys, zs, delays = [], [], [], []
        for _ in range(65):
            ang = self.rng.uniform(0, 2 * np.pi)
            rad = self.rng.uniform(0.26, 1.04)
            cx = rad * np.cos(ang)
            cy = self.rng.uniform(0.04, 0.92)
            cz = rad * np.sin(ang) * 0.55 + 0.06
            delay = self.rng.uniform(0.0, 1.0)
            for _ in range(4):
                xs.append(cx + self.rng.normal(0, 0.026))
                ys.append(cy + self.rng.normal(0, 0.022))
                zs.append(cz + self.rng.normal(0, 0.026))
                delays.append(delay)

        self.bb_x = np.array(xs, dtype=np.float32)
        self.bb_y = np.array(ys, dtype=np.float32)
        self.bb_z = np.array(zs, dtype=np.float32)
        self.bb_delays = np.array(delays, dtype=np.float32)

    def _init_sparkles(self):
        xs, ys, zs, vxs, vys, vzs, t0s = [], [], [], [], [], [], []
        for (rx, ry, rz, _, _, _, _, delay, _, _) in self.rose_specs:
            t_burst = T_BLOOM_START + delay + 4.5
            for _ in range(10):
                d = self.rng.normal(0, 1, 3)
                d /= np.linalg.norm(d) + 1e-8
                spd = self.rng.uniform(0.10, 0.30)
                xs.append(rx); ys.append(ry); zs.append(rz)
                vxs.append(d[0] * spd); vys.append(d[1] * spd + 0.08); vzs.append(d[2] * spd)
                t0s.append(t_burst + self.rng.uniform(-0.8, 1.0))

        self.sp_pos = np.vstack([xs, ys, zs]).astype(np.float32)
        self.sp_vel = np.vstack([vxs, vys, vzs]).astype(np.float32)
        self.sp_t0 = np.array(t0s, dtype=np.float32)

    def _init_falling_petals(self):
        n = 42
        self.fp_x0 = self.rng.uniform(-0.82, 0.82, n).astype(np.float32)
        self.fp_y0 = self.rng.uniform(0.04, 0.56, n).astype(np.float32)
        self.fp_z0 = self.rng.uniform(-0.18, 0.45, n).astype(np.float32)
        self.fp_t0 = self.rng.uniform(T_FALL_START, T_FADE_OUT - 2.0, n).astype(np.float32)
        self.fp_vy = self.rng.uniform(0.12, 0.22, n).astype(np.float32)
        self.fp_sway_amp = self.rng.uniform(0.06, 0.16, n).astype(np.float32)
        self.fp_sway_freq = self.rng.uniform(1.3, 2.8, n).astype(np.float32)
        self.fp_phase = self.rng.uniform(0, 2 * np.pi, n).astype(np.float32)
        # 0 = crimson, 1 = light pink, 2 = white petals drifting down
        self.fp_type = self.rng.integers(0, 3, n)

    def build_roses(self, t):
        if t < T_BLOOM_START:
            return None

        fully_bloomed = t >= (T_BLOOM_END + 0.2)
        if fully_bloomed and self._cached_full_roses is not None:
            return self._cached_full_roses

        xs, ys, zs, rs, gs, bs, chs = [], [], [], [], [], [], []
        f = self.pf
        s = self.ps
        w = self.pw
        c_phi = self.p_cos
        s_phi = self.p_sin
        sin_s = self.p_sin_s
        s24 = self.p_s_pow24
        cup = self.p_cup
        rim = self.p_rim
        ao = self.p_ao
        Lx, Ly, Lz = self.light_dir
        n_chars = np.float32(len(SHADE_CHARS) - 1)

        for (rx, ry, rz, u_vec, v_vec, n_vec, scale, delay, tint, ctype) in self.rose_specs:
            b = np.float32(ease_out_cubic(T_BLOOM_START + delay, T_BLOOM_END - 1.4 + delay, t))
            if b <= 0.004:
                continue

            p_open = np.clip(b * np.float32(1.32) - np.float32(0.32) * (np.float32(1.0) - f), 0.0, 1.0)
            bud_scale = (np.float32(0.24) + np.float32(0.76) * (b ** np.float32(0.62))) * scale

            tilt = (np.float32(0.10) + np.float32(0.24) * f) + p_open * (np.float32(0.40) + np.float32(0.80) * f)
            sin_t = np.sin(tilt)
            cos_t = np.cos(tilt)

            petal_len = (np.float32(0.16) + np.float32(0.18) * f) * bud_scale
            petal_wid = sin_s * (np.float32(0.095) + np.float32(0.105) * f) * bud_scale
            r_base = (np.float32(0.015) + np.float32(0.075) * f) * bud_scale
            curl = s24 * (np.float32(0.090) * f * p_open) * bud_scale

            r_loc = r_base + s * petal_len * sin_t + curl
            h_loc = s * petal_len * cos_t - curl * np.float32(0.55) + cup * np.float32(0.024) * bud_scale
            t_loc = w * petal_wid

            lx = r_loc * c_phi - t_loc * s_phi
            ly = r_loc * s_phi + t_loc * c_phi
            lz = h_loc

            wx = rx + lx * u_vec[0] + ly * v_vec[0] + lz * n_vec[0]
            wy = ry + lx * u_vec[1] + ly * v_vec[1] + lz * n_vec[1]
            wz = rz + lx * u_vec[2] + ly * v_vec[2] + lz * n_vec[2]

            nr = cos_t + s24 * np.float32(0.75) * p_open
            nh = sin_t - s24 * np.float32(0.35) * p_open
            lnx = nr * c_phi - w * np.float32(0.35) * s_phi
            lny = nr * s_phi + w * np.float32(0.35) * c_phi
            lnz = nh

            wnx = lnx * u_vec[0] + lny * v_vec[0] + lnz * n_vec[0]
            wny = lnx * u_vec[1] + lny * v_vec[1] + lnz * n_vec[1]
            wnz = lnx * u_vec[2] + lny * v_vec[2] + lnz * n_vec[2]
            nlen = np.sqrt(wnx * wnx + wny * wny + wnz * wnz) + np.float32(1e-6)

            ndotl = np.maximum(np.float32(0.0), (wnx * Lx + wny * Ly + wnz * Lz) / nlen)
            velvet_rim = rim * (np.float32(0.35) + np.float32(0.65) * f) * (np.float32(0.45) + np.float32(0.55) * p_open)

            lum = np.clip(
                (np.float32(0.14) + np.float32(0.72) * ndotl) * ao
                + np.float32(0.32) * velvet_rim,
                0.05,
                1.0,
            )

            if ctype == "white":
                # Soft silver-cream core shadow -> pure ivory -> luminous white rims
                red = np.clip(np.float32(88.0) + np.float32(167.0) * (lum ** np.float32(0.78)), 0.0, 255.0)
                green = np.clip(np.float32(84.0) + np.float32(168.0) * (lum ** np.float32(0.80)), 0.0, 255.0)
                blue = np.clip(np.float32(94.0) + np.float32(156.0) * (lum ** np.float32(0.82)), 0.0, 255.0)
            elif ctype == "pink":
                # Dusty rose shadow -> pastel blush pink -> delicate baby-pink tips
                hi = np.maximum(np.float32(0.0), lum - np.float32(0.55)) * np.float32(2.22)
                red = np.clip(np.float32(105.0) + np.float32(150.0) * (lum ** np.float32(0.75)), 0.0, 255.0)
                green = np.clip(np.float32(42.0) + np.float32(142.0) * (lum ** np.float32(0.95)) + np.float32(42.0) * hi, 0.0, 255.0)
                blue = np.clip(np.float32(62.0) + np.float32(145.0) * (lum ** np.float32(0.92)) + np.float32(38.0) * hi, 0.0, 255.0)
            else:
                # Deep maroon core -> rich velvet crimson -> subtle warm-rose tip highlights
                hi = np.maximum(np.float32(0.0), lum - np.float32(0.68)) * np.float32(3.125)
                red = np.clip(np.float32(48.0) + np.float32(207.0) * (lum ** np.float32(0.85)) + tint * np.float32(90.0), 0.0, 255.0)
                green = np.clip(np.float32(4.0) + np.float32(24.0) * (lum ** 2) + np.float32(68.0) * (hi ** np.float32(1.5)), 0.0, 255.0)
                blue = np.clip(np.float32(8.0) + np.float32(28.0) * (lum ** 2) + np.float32(76.0) * (hi ** np.float32(1.45)), 0.0, 255.0)

            idx = np.clip((lum * n_chars).astype(np.int32), 1, len(SHADE_CHARS) - 1)
            xs.append(wx); ys.append(wy); zs.append(wz)
            rs.append(red); gs.append(green); bs.append(blue)
            chs.append(SHADE_CHARS[idx])

        if not xs:
            return None

        result = (
            np.concatenate(xs), np.concatenate(ys), np.concatenate(zs),
            np.concatenate(rs), np.concatenate(gs), np.concatenate(bs),
            np.concatenate(chs),
        )
        if fully_bloomed:
            self._cached_full_roses = result
        return result

    def compute_grid(self, t, width, height):
        master_fade = np.float32(1.0 - smoothstep(T_FADE_OUT, LOOP_DURATION - 0.15, t))

        cbuf = np.full((height, width), " ", dtype="<U1")
        rbuf = np.zeros((height, width), dtype=np.uint8)
        gbuf = np.zeros((height, width), dtype=np.uint8)
        bbuf = np.zeros((height, width), dtype=np.uint8)

        # 1. Twinkling & shining starfield with peak cross-flare rays
        sx = np.clip((self.star_x * (width - 1)).astype(np.int32), 0, width - 1)
        sy = np.clip((self.star_y * (height - 1)).astype(np.int32), 0, height - 1)
        # Sharp sparkle curve: dim most of the time, then flashes bright
        raw_tw = 0.5 + 0.5 * np.sin(np.float32(t) * self.star_speed + self.star_phase)
        tw = (0.12 + 0.88 * (raw_tw ** 2.6)) * self.star_bright

        s_r = np.clip((tw * 255.0 + self.star_tint * 18.0), 0, 255).astype(np.uint8) & 0xF8
        s_g = np.clip((tw * 255.0), 0, 255).astype(np.uint8) & 0xF8
        s_b = np.clip((tw * 255.0 - self.star_tint * 22.0 + 16.0), 0, 255).astype(np.uint8) & 0xF8

        # Dynamic character based on live brightness
        s_ch = np.where(tw > 0.82, "*", np.where(tw > 0.58, "+", np.where(tw > 0.34, "·", ".")))
        cbuf[sy, sx] = s_ch
        rbuf[sy, sx] = s_r
        gbuf[sy, sx] = s_g
        bbuf[sy, sx] = s_b

        # Add soft 4-way shine rays around hero stars when they peak
        shining = np.flatnonzero(self.star_is_hero & (tw > 0.78))
        for idx in shining:
            cx, cy = int(sx[idx]), int(sy[idx])
            ray_v = int(min(255, tw[idx] * 145)) & 0xF8
            ray_b = int(min(255, ray_v + 24)) & 0xF8
            for dx, dy, rch in ((-1, 0, "-"), (1, 0, "-"), (0, -1, "|"), (0, 1, "|")):
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < width and 0 <= ny < height and cbuf[ny, nx] == " ":
                    cbuf[ny, nx] = rch
                    rbuf[ny, nx] = ray_v
                    gbuf[ny, nx] = ray_v
                    bbuf[ny, nx] = ray_b

        # 2. Active 3D layers
        layers = []

        p_prog = np.float32(smoothstep(T_PAPER_START, T_PAPER_END, t))
        if p_prog > 0.0:
            br = self.paper_base_bright * p_prog
            layers.append((self.paper_x, self.paper_y, self.paper_z, br, br, br * np.float32(1.05), self.paper_ch))

        s_prog = np.float32(ease_out_cubic(T_STEM_START, T_STEM_END, t))
        if s_prog > 0.0:
            m = self.stem_s <= s_prog
            if np.any(m):
                layers.append((self.stem_x[m], self.stem_y[m], self.stem_z[m],
                               self.stem_r[m], self.stem_g[m], self.stem_b[m], self.stem_ch[m]))

        l_prog = np.float32(ease_out_cubic(T_LEAF_START, T_LEAF_END, t))
        if l_prog > 0.0:
            m = self.leaf_order <= l_prog
            if np.any(m):
                layers.append((self.leaf_x[m], self.leaf_y[m], self.leaf_z[m],
                               self.leaf_r[m], self.leaf_g[m], self.leaf_b[m], self.leaf_ch[m]))

        r_prog = np.float32(smoothstep(T_PAPER_START + 0.4, T_PAPER_END + 0.5, t))
        if r_prog > 0.0:
            layers.append((self.rib_x, self.rib_y, self.rib_z,
                           self.rib_r * r_prog, self.rib_g * r_prog, self.rib_b * r_prog, self.rib_ch))

        roses = self.build_roses(t)
        if roses is not None:
            layers.append(roses)

        bb_prog = np.float32(smoothstep(T_BABYS_START, T_BABYS_END, t))
        if bb_prog > 0.0:
            m = self.bb_delays <= bb_prog
            if np.any(m):
                tw_b = np.float32(0.76) + np.float32(0.24) * np.sin(np.float32(t * 3.8) + self.bb_delays[m] * np.float32(14.0))
                layers.append((self.bb_x[m], self.bb_y[m], self.bb_z[m],
                               np.float32(252.0) * tw_b, np.float32(250.0) * tw_b, np.float32(242.0) * tw_b,
                               np.where(tw_b > 0.86, "*", ".")))

        dt_sp = np.float32(t) - self.sp_t0
        m_sp = (dt_sp > 0.0) & (dt_sp < 2.2)
        if np.any(m_sp):
            a = dt_sp[m_sp]
            fade = np.sin((a / np.float32(2.2)) * np.float32(np.pi))
            pos = self.sp_pos[:, m_sp] + self.sp_vel[:, m_sp] * a
            layers.append((pos[0], pos[1], pos[2],
                           np.float32(255.0) * fade, np.float32(230.0) * fade, np.float32(195.0) * fade,
                           np.where(fade > 0.65, "+", ".")))

        dt_fp = np.float32(t) - self.fp_t0
        m_fp = (dt_fp > 0.0) & (dt_fp < 7.5)
        if np.any(m_fp):
            a = dt_fp[m_fp]
            fx = self.fp_x0[m_fp] + np.sin(a * self.fp_sway_freq[m_fp] + self.fp_phase[m_fp]) * self.fp_sway_amp[m_fp]
            fy = self.fp_y0[m_fp] - self.fp_vy[m_fp] * a
            fz = self.fp_z0[m_fp] + np.float32(0.05) * np.cos(a * np.float32(2.0))
            iv = fy > -1.32
            if np.any(iv):
                fx, fy, fz = fx[iv], fy[iv], fz[iv]
                pt = self.fp_type[m_fp][iv]
                fd = np.clip((fy + np.float32(1.32)) / np.float32(0.32), 0.0, 1.0)
                # Crimson, light pink, and white falling petals
                pr = np.where(pt == 0, 215.0, np.where(pt == 1, 248.0, 248.0)) * fd
                pg = np.where(pt == 0,  22.0, np.where(pt == 1, 165.0, 244.0)) * fd
                pb = np.where(pt == 0,  38.0, np.where(pt == 1, 192.0, 246.0)) * fd
                layers.append((fx, fy, fz, pr.astype(np.float32), pg.astype(np.float32), pb.astype(np.float32),
                               np.where(pt == 1, "~", "*")))

        # 3. 3D Rotation & Perspective Projection
        if layers and master_fade > 0.01:
            xs = np.concatenate([L[0] for L in layers])
            ys = np.concatenate([L[1] for L in layers])
            zs = np.concatenate([L[2] for L in layers])
            rs = np.concatenate([L[3] for L in layers]) * master_fade
            gs = np.concatenate([L[4] for L in layers]) * master_fade
            bs = np.concatenate([L[5] for L in layers]) * master_fade
            chs = np.concatenate([L[6] for L in layers])

            sway_y = np.float32(0.16 * math.sin(t * 0.52))
            sway_z = np.float32(0.035 * math.sin(t * 0.80))
            tilt_x = np.float32(0.16)

            cy, sy_r = np.cos(sway_y), np.sin(sway_y)
            cz, sz_r = np.cos(sway_z), np.sin(sway_z)
            cx, sx_r = np.cos(tilt_x), np.sin(tilt_x)

            x1 = xs * cy + zs * sy_r
            z1 = -xs * sy_r + zs * cy
            y2 = ys * cx - z1 * sx_r
            z2 = ys * sx_r + z1 * cx
            xr = x1 * cz - y2 * sz_r
            yr = x1 * sz_r + y2 * cz
            zr = z2

            cam_dist = np.float32(3.3)
            persp = cam_dist / (cam_dist - zr)
            scale = np.float32(min(width * 0.45, height * 0.90))
            aspect = np.float32(CELL_W / CELL_H)

            px = np.round(width * 0.5 + xr * persp * scale).astype(np.int32)
            py = np.round(height * 0.50 - yr * persp * scale * aspect).astype(np.int32)

            valid = (px >= 0) & (px < width) & (py >= 0) & (py < height)
            px, py, zr = px[valid], py[valid], zr[valid]
            rs, gs, bs, chs = rs[valid], gs[valid], bs[valid], chs[valid]

            order = np.argsort(zr)
            px, py = px[order], py[order]
            cbuf[py, px] = chs[order]
            rbuf[py, px] = np.clip(rs[order], 0, 255).astype(np.uint8) & 0xF8
            gbuf[py, px] = np.clip(gs[order], 0, 255).astype(np.uint8) & 0xF8
            bbuf[py, px] = np.clip(bs[order], 0, 255).astype(np.uint8) & 0xF8

        # 4. Centered "I love you so much Ridhi" fade-in
        msg_alpha = float(smoothstep(T_MSG_START, T_MSG_FULL, t)) * float(master_fade)
        if msg_alpha > 0.02:
            msg = "I LOVE YOU SO MUCH RIDHI!"
            row = min(height - 3, int(height * 0.89))
            start_col = max(0, (width - len(msg)) // 2)
            mv = int(248 * msg_alpha) & 0xF8
            for i, c in enumerate(msg):
                if c != " " and start_col + i < width:
                    cbuf[row, start_col + i] = c
                    rbuf[row, start_col + i] = mv
                    gbuf[row, start_col + i] = int(mv * 0.92) & 0xF8
                    bbuf[row, start_col + i] = int(mv * 0.94) & 0xF8

        return cbuf, rbuf, gbuf, bbuf


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("For Ridhi")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("consolas,couriernew,dejavusansmono,monospace", CELL_H, bold=False)
    glyph_cache = {}

    scene = RoseBouquetScene()
    elapsed = 0.0
    paused = False
    fullscreen = False

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    elapsed = 0.0
                elif event.key in (pygame.K_f, pygame.K_F11):
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((WIN_W, WIN_H), pygame.FULLSCREEN | pygame.SCALED)
                    else:
                        screen = pygame.display.set_mode((WIN_W, WIN_H))

        if not paused:
            elapsed = (elapsed + dt) % LOOP_DURATION

        cbuf, rbuf, gbuf, bbuf = scene.compute_grid(elapsed, GRID_W, GRID_H)

        ys, xs = np.nonzero(cbuf != " ")
        chars = cbuf[ys, xs].tolist()
        rs = rbuf[ys, xs].tolist()
        gs = gbuf[ys, xs].tolist()
        bs = bbuf[ys, xs].tolist()
        pxs = (xs * CELL_W).tolist()
        pys = (ys * CELL_H).tolist()

        blits = []
        render_fn = font.render
        for ch, r, g, b, x, y in zip(chars, rs, gs, bs, pxs, pys):
            key = (ch, r, g, b)
            surf = glyph_cache.get(key)
            if surf is None:
                surf = render_fn(ch, True, (r, g, b))
                glyph_cache[key] = surf
            blits.append((surf, (x, y)))

        screen.fill((0, 0, 0))
        screen.blits(blits)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()