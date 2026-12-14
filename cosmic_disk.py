import math
import numpy as np
import pygame


def _fbm(h, w, seed, scales=((6, 10, 0.50), (14, 24, 0.28), (32, 56, 0.14), (72, 128, 0.08))):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), dtype=np.float32)
    yy = np.linspace(0.0, 1.0, h, endpoint=False, dtype=np.float32)
    xx = np.linspace(0.0, 1.0, w, endpoint=False, dtype=np.float32)
    for gh, gw, amp in scales:
        grid = rng.random((gh + 1, gw + 1), dtype=np.float32)
        gy = yy * gh
        gx = xx * gw
        y0 = gy.astype(np.int32)
        x0 = gx.astype(np.int32)
        fy = (gy - y0)[:, None]
        fx = (gx - x0)[None, :]
        sy = fy * fy * fy * (fy * (fy * 6.0 - 15.0) + 10.0)
        sx = fx * fx * fx * (fx * (fx * 6.0 - 15.0) + 10.0)
        v00 = grid[y0[:, None], x0[None, :]]
        v10 = grid[y0[:, None], x0[None, :] + 1]
        v01 = grid[y0[:, None] + 1, x0[None, :]]
        v11 = grid[y0[:, None] + 1, x0[None, :] + 1]
        top = v00 + (v10 - v00) * sx
        bot = v01 + (v11 - v01) * sx
        out += (top + (bot - top) * sy) * amp
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


class ProtoplanetaryBackdrop:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.cx = width * 0.5
        self.cy = height * 0.5 + 26.0
        self.rx_scale = width * 0.54
        self.ry_scale = height * 0.215
        self.surface = self._build_surface()
        self.worlds = [
            (0.42, 0.4, 0.0022, 5, (238, 198, 148)),
            (0.53, 2.2, 0.0018, 6, (212, 146, 98)),
            (0.65, 4.1, 0.0014, 8, (186, 198, 220)),
            (0.75, 1.3, 0.0011, 10, (224, 178, 132)),
            (0.85, 3.3, 0.0009, 7, (148, 188, 228)),
            (0.94, 5.4, 0.0007, 6, (204, 168, 138)),
        ]

    def _build_surface(self):
        h, w = self.height, self.width
        y, x = np.mgrid[:h, :w].astype(np.float32)
        dx = (x - self.cx) / self.rx_scale
        dy = (y - self.cy) / self.ry_scale
        r = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)

        n_soft = _fbm(h, w, 17)
        n_wisp = _fbm(h, w, 43, scales=((16, 32, 0.46), (40, 80, 0.32), (96, 180, 0.22)))

        rw = r + (n_soft - 0.5) * 0.085 + (n_wisp - 0.5) * 0.024
        clouds = np.clip(0.38 + 0.85 * (n_soft * 0.65 + n_wisp * 0.35), 0.0, 1.15)
        dust_rift = 1.0 - 0.48 * np.exp(-(((n_wisp - 0.48) / 0.14) ** 2)) * np.clip((r - 0.36) / 0.45, 0.0, 1.0)
        depth_shade = 0.82 + 0.28 * np.clip(np.sin(ang), -1.0, 1.0)

        inner_gold = np.exp(-((rw - 0.47) / 0.15) ** 2) * clouds
        mid_haze = np.exp(-((rw - 0.68) / 0.125) ** 2) * (0.55 + 0.45 * n_soft)
        outer_ice = np.exp(-((rw - 0.88) / 0.125) ** 2) * clouds
        embers = np.exp(-((rw - 0.84) / 0.08) ** 2) * np.clip((n_wisp - 0.60) / 0.35, 0.0, 1.0) ** 2
        orbit_lines = (
            np.exp(-((r - 0.42) / 0.0042) ** 2) * 0.48
            + np.exp(-((r - 0.54) / 0.0038) ** 2) * 0.42
            + np.exp(-((r - 0.66) / 0.0038) ** 2) * 0.38
            + np.exp(-((r - 0.78) / 0.0036) ** 2) * 0.34
            + np.exp(-((r - 0.95) / 0.0042) ** 2) * 0.24
        )

        mw_center = h * 0.22 - (x - self.cx) * 0.036 + (n_soft - 0.5) * 20.0
        mw_y = (y - mw_center) / 34.0
        mw_cloud = np.exp(-(mw_y ** 2)) * (n_soft * 0.68 + n_wisp * 0.32) ** 1.25 * 1.35
        mw_rift = 1.0 - 0.62 * np.exp(-((mw_y + (n_wisp - 0.5) * 0.42) / 0.28) ** 2)
        mw = mw_cloud * mw_rift
        mw_knots = np.exp(-(mw_y ** 2) * 2.4) * np.clip((n_wisp - 0.72) / 0.25, 0.0, 1.0) ** 2

        rr = (
            inner_gold * 235.0
            + mid_haze * 102.0
            + outer_ice * 76.0
            + embers * 255.0
            + orbit_lines * 185.0
        ) * dust_rift * depth_shade + mw * 88.0 + mw_knots * 205.0
        gg = (
            inner_gold * 148.0
            + mid_haze * 124.0
            + outer_ice * 158.0
            + embers * 102.0
            + orbit_lines * 172.0
        ) * dust_rift * depth_shade + mw * 136.0 + mw_knots * 125.0
        bb = (
            inner_gold * 68.0
            + mid_haze * 168.0
            + outer_ice * 238.0
            + embers * 40.0
            + orbit_lines * 162.0
        ) * dust_rift * depth_shade + mw * 222.0 + mw_knots * 92.0

        rng = np.random.default_rng(77)
        star_roll = rng.random((h, w))
        mw_stars = (star_roll > 0.9968 - 0.0055 * np.exp(-(mw_y ** 2))).astype(np.float32) * (0.45 + 0.55 * n_wisp)
        rr += mw_stars * 215.0
        gg += mw_stars * 225.0
        bb += mw_stars * 250.0

        hud_fade = np.clip((y - 86.0) / 38.0, 0.0, 1.0)
        rgb = np.zeros((h, w, 3), dtype=np.uint8)
        rgb[..., 0] = np.clip(rr * hud_fade, 0, 255).astype(np.uint8)
        rgb[..., 1] = np.clip(gg * hud_fade, 0, 255).astype(np.uint8)
        rgb[..., 2] = np.clip(bb * hud_fade, 0, 255).astype(np.uint8)
        return pygame.image.frombuffer(rgb.tobytes(), (w, h), "RGB").convert()

    def draw(self, screen, frame, front=False):
        if not front:
            screen.blit(self.surface, (0, 0), special_flags=pygame.BLEND_ADD)
        for orbit_r, phase, speed, size, color in self.worlds:
            ang = phase + frame * speed
            if (math.sin(ang) >= 0) != front:
                continue
            wx = int(self.cx + math.cos(ang) * orbit_r * self.rx_scale)
            wy = int(self.cy + math.sin(ang) * orbit_r * self.ry_scale)
            pygame.draw.circle(screen, (14, 16, 22), (wx, wy), size)
            offset = -max(1, size // 3)
            pygame.draw.circle(screen, color, (wx, wy), size, 1)
            pygame.draw.circle(screen, color, (wx + offset, wy + offset), max(1, size // 2))
