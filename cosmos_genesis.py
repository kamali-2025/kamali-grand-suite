import math
import random
import numpy as np
import pygame
from cosmic_disk import ProtoplanetaryBackdrop

pygame.init()
WIDTH, HEIGHT = 1080, 780
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cosmic History: From the Big Bang to Genesis")
pygame.display.set_icon(pygame.image.load("planet_icon.png"))
clock = pygame.time.Clock()

pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)


def build_cosmic_audio():
    sr = 44100
    t_boom = np.linspace(0, 3.5, int(sr * 3.5), endpoint=False)
    freq_sweep = 95 * np.exp(-t_boom * 1.6) + 28
    sub_boom = np.sin(2 * np.pi * freq_sweep * t_boom) * np.exp(-t_boom * 1.1)
    noise = np.random.uniform(-1, 1, len(t_boom)) * np.exp(-t_boom * 2.4) * 0.35
    boom_wave = np.clip((sub_boom * 0.85 + noise) * 28000, -32767, 32767).astype(np.int16)

    t_pad = np.linspace(0, 8.0, int(sr * 8.0), endpoint=False)
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.125 * t_pad)
    pad = (
        np.sin(2 * np.pi * 65.41 * t_pad) * 0.35
        + np.sin(2 * np.pi * 98.00 * t_pad) * 0.25
        + np.sin(2 * np.pi * 146.83 * t_pad) * 0.20 * lfo
        + np.sin(2 * np.pi * 196.00 * t_pad + np.sin(2 * np.pi * 0.25 * t_pad)) * 0.15
    )
    pad_wave = np.clip(pad * 9500, -32767, 32767).astype(np.int16)

    t_chime = np.linspace(0, 1.4, int(sr * 1.4), endpoint=False)
    env = np.exp(-t_chime * 3.2) * (1 - np.exp(-t_chime * 60))
    chime = (
        np.sin(2 * np.pi * 523.25 * t_chime) * 0.5
        + np.sin(2 * np.pi * 783.99 * t_chime) * 0.35
        + np.sin(2 * np.pi * 1046.50 * t_chime) * 0.2
    ) * env
    chime_wave = np.clip(chime * 11000, -32767, 32767).astype(np.int16)

    return (
        pygame.sndarray.make_sound(np.ascontiguousarray(np.column_stack((boom_wave, boom_wave)))),
        pygame.sndarray.make_sound(np.ascontiguousarray(np.column_stack((pad_wave, pad_wave)))),
        pygame.sndarray.make_sound(np.ascontiguousarray(np.column_stack((chime_wave, chime_wave)))),
    )


SND_BOOM, SND_PAD, SND_CHIME = build_cosmic_audio()
SND_PAD.play(loops=-1)
SND_BOOM.play()
muted = False
last_era_title = ""

font_title = pygame.font.SysFont("segoeui", 24, bold=True)
font_sub = pygame.font.SysFont("segoeui", 16)
font_hud = pygame.font.SysFont("consolas", 14)


def create_glow(radius, color, intensity=0.55):
    radius = max(2, int(radius))
    size = radius * 2
    y, x = np.mgrid[:size, :size]
    dist = np.sqrt((x - radius) ** 2 + (y - radius) ** 2) / radius
    fade = (np.clip(1.0 - dist, 0.0, 1.0) ** 3.8) * intensity
    rgb = np.zeros((size, size, 3), dtype=np.uint8)
    rgb[..., 0] = np.clip(color[0] * fade, 0, 255).astype(np.uint8)
    rgb[..., 1] = np.clip(color[1] * fade, 0, 255).astype(np.uint8)
    rgb[..., 2] = np.clip(color[2] * fade, 0, 255).astype(np.uint8)
    return pygame.image.frombuffer(rgb.tobytes(), (size, size), "RGB").convert()


GLOW_STAR = create_glow(10, (255, 248, 225), 0.75)
GLOW_BLUE = create_glow(22, (80, 165, 255), 0.55)
GLOW_GOLD = create_glow(26, (255, 195, 95), 0.60)
GLOW_NEBULA = create_glow(48, (165, 65, 215), 0.28)

bg_stars = [
    (random.randint(0, WIDTH), random.randint(90, HEIGHT), random.choice([1, 1, 1, 2]), random.randint(130, 255))
    for _ in range(220)
]


def create_particles():
    pts = []
    for _ in range(480):
        angle = random.uniform(0, 2 * math.pi)
        dist = random.expovariate(1 / 145)
        speed = random.uniform(1.8, 7.2)
        arm = random.choice([0, math.pi])
        pts.append({
            "x": WIDTH / 2,
            "y": HEIGHT / 2 + 25,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "target_r": min(dist, 330),
            "theta": angle + (dist * 0.024) + arm,
            "omega": 0.011 / (1 + dist * 0.009),
            "kind": random.choices(["star", "blue", "gold", "nebula"], weights=[62, 18, 12, 8])[0],
        })
    return pts


def build_planet_frames_fast(radius=145, num_angles=36):
    size = radius * 2
    y, x = np.mgrid[:size, :size]
    nx = (x - radius) / radius
    ny = (y - radius) / radius
    r2 = nx ** 2 + ny ** 2
    mask = r2 <= 1.0
    nz = np.zeros_like(nx, dtype=np.float64)
    nz[mask] = np.sqrt(1.0 - r2[mask])
    lat = np.arcsin(np.clip(ny, -1.0, 1.0))
    base_lon = np.arctan2(nx, nz)
    light = np.clip(nx * -0.65 + ny * -0.35 + nz * 0.67, 0.06, 1.0)
    rim = (1.0 - nz) ** 3.5

    frames = []
    for step in range(num_angles):
        lon = base_lon + (step / num_angles) * 2 * math.pi
        h = (
            np.sin(lon * 2.1 + 0.4) * np.cos(lat * 2.0) * 0.45
            + np.sin(lon * 4.3 - lat * 3.1) * 0.28
            + np.cos(lon * 8.5 + lat * 7.2) * 0.16
            + np.sin(lon * 16.0 - lat * 14.0) * 0.08
        )
        polar = np.abs(ny) + h * 0.12
        r = np.full((size, size), 14.0)
        g = np.full((size, size), 62.0)
        b = np.full((size, size), 142.0)
        shallow = (h <= 0.04) & (h > -0.04)
        r[shallow], g[shallow], b[shallow] = 26, 118, 178
        lowland = (h > 0.04) & (h <= 0.18)
        r[lowland], g[lowland], b[lowland] = 76, 152, 82
        forest = (h > 0.18) & (h <= 0.36)
        r[forest], g[forest], b[forest] = 44, 128, 66
        mountain = h > 0.36
        r[mountain], g[mountain], b[mountain] = 135, 122, 105
        ice = polar > 0.84
        r[ice], g[ice], b[ice] = 235, 244, 252

        swirl = np.sin(lat * 5.0) * 0.6
        clouds = (
            np.sin((lon * 1.15 + swirl) * 3.2) * np.cos(lat * 4.5) * 0.5
            + np.cos((lon * 1.15 - swirl) * 7.5 + lat * 6.0) * 0.35
        )
        c_mask = clouds > 0.36
        c_alpha = np.clip((clouds - 0.36) * 2.1, 0.0, 0.85)
        r = np.where(c_mask, r * (1 - c_alpha) + 245 * c_alpha, r)
        g = np.where(c_mask, g * (1 - c_alpha) + 250 * c_alpha, g)
        b = np.where(c_mask, b * (1 - c_alpha) + 255 * c_alpha, b)

        r = np.clip(r * light + 45 * rim * light, 0, 255)
        g = np.clip(g * light + 130 * rim * light, 0, 255)
        b = np.clip(b * light + 245 * rim * (light + 0.25), 0, 255)

        city_hash = np.sin(lon * 42.0) * np.cos(lat * 42.0)
        cities = (h > 0.05) & (h < 0.28) & (polar < 0.72) & (light < 0.28) & (city_hash > 0.86)
        r[cities], g[cities], b[cities] = 255, 215, 85

        rgba = np.zeros((size, size, 4), dtype=np.uint8)
        rgba[..., 0] = r.astype(np.uint8)
        rgba[..., 1] = g.astype(np.uint8)
        rgba[..., 2] = b.astype(np.uint8)
        rgba[..., 3] = np.where(mask, 255, 0)
        frames.append(pygame.image.frombuffer(rgba.tobytes(), (size, size), "RGBA").convert_alpha())
    return frames


def build_moon_surface(radius=38):
    size = radius * 2
    y, x = np.mgrid[:size, :size]
    nx = (x - radius) / radius
    ny = (y - radius) / radius
    r2 = nx ** 2 + ny ** 2
    mask = r2 <= 1.0
    nz = np.zeros_like(nx, dtype=np.float64)
    nz[mask] = np.sqrt(1.0 - r2[mask])
    lat = np.arcsin(np.clip(ny, -1.0, 1.0))
    lon = np.arctan2(nx, nz)
    light = np.clip(nx * -0.65 + ny * -0.35 + nz * 0.67, 0.05, 1.0)
    maria = np.sin(lon * 2.5 + 0.8) * np.cos(lat * 2.2 - 0.3)
    craters = np.sin(lon * 14.0) * np.cos(lat * 14.0) + np.cos(lon * 27.0 - lat * 23.0) * 0.5
    shaded = np.clip((np.where(maria > 0.15, 132.0, 182.0) + craters * 18.0) * light, 0, 255).astype(np.uint8)
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[..., 0] = shaded
    rgba[..., 1] = np.clip(shaded * 0.99, 0, 255).astype(np.uint8)
    rgba[..., 2] = np.clip(shaded * 0.96, 0, 255).astype(np.uint8)
    rgba[..., 3] = np.where(mask, 255, 0)
    return pygame.image.frombuffer(rgba.tobytes(), (size, size), "RGBA").convert_alpha()


particles = create_particles()
planet_frames = build_planet_frames_fast(radius=145, num_angles=36)
moon_base = build_moon_surface(radius=38)
disk_bg = ProtoplanetaryBackdrop(WIDTH, HEIGHT)
pygame.event.pump()

ERAS = [
    (0, 240, "13.8 BILLION YEARS AGO: THE BIG BANG",
     "A single point of infinite density expands into superheated plasma and primordial light."),
    (240, 520, "13.2 BILLION YEARS AGO: GALACTIC & STELLAR GENESIS",
     "Gravity pulls hydrogen gas into swirling spiral galaxies where the first stars ignite."),
    (520, 740, "4.5 BILLION YEARS AGO: PLANETARY ACCRETION",
     "Rocky debris and water coalesce around a young yellow star to form a living world."),
    (740, 960, "4.4 BILLION YEARS AGO: FORMATION OF THE MOON",
     "Debris from a giant planetary collision coalesces into Earth's 3D orbiting Moon."),
    (960, 1500, "3.8 BILLION YEARS AGO TO PRESENT: BIOLOGICAL & HUMAN GENESIS",
     "Oceans cool, green continents flourish, and human civilization lights up the night."),
]

frame = 0
paused = False
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                frame = 0
                particles = create_particles()
                if not muted:
                    SND_BOOM.play()
            elif event.key == pygame.K_SPACE:
                paused = not paused
            elif event.key == pygame.K_m:
                muted = not muted
                pygame.mixer.pause() if muted else pygame.mixer.unpause()
            elif event.key == pygame.K_RIGHT:
                frame = min(1400, frame + 220)
            elif event.key == pygame.K_LEFT:
                frame = max(0, frame - 220)
                if frame < 240:
                    particles = create_particles()

    screen.fill((4, 6, 15))
    for sx, sy, sr, brightness in bg_stars:
        twinkle = max(90, min(255, brightness + int(math.sin(frame * 0.08 + sx) * 25)))
        pygame.draw.circle(screen, (twinkle, twinkle, min(255, twinkle + 15)), (sx, sy), sr)

    title_text, sub_text = ERAS[-1][2], ERAS[-1][3]
    for start_f, end_f, t_str, s_str in ERAS:
        if start_f <= frame < end_f:
            title_text, sub_text = t_str, s_str
            break

    if title_text != last_era_title:
        if last_era_title != "" and not muted:
            SND_CHIME.play()
        last_era_title = title_text

    if frame < 620:
        if frame < 45:
            flash_r = int((45 - frame) * 14)
            flash = create_glow(flash_r, (255, 240, 200), intensity=0.85)
            screen.blit(flash, flash.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)), special_flags=pygame.BLEND_ADD)
        for p in particles:
            if frame < 180:
                p["x"] += p["vx"] * (1 - frame / 220)
                p["y"] += p["vy"] * (1 - frame / 220)
            else:
                p["theta"] += p["omega"]
                tx = WIDTH / 2 + math.cos(p["theta"]) * p["target_r"]
                ty = (HEIGHT / 2 + 25) + math.sin(p["theta"]) * (p["target_r"] * 0.58)
                p["x"] += (tx - p["x"]) * 0.035
                p["y"] += (ty - p["y"]) * 0.035
            sprite = {"star": GLOW_STAR, "blue": GLOW_BLUE, "gold": GLOW_GOLD, "nebula": GLOW_NEBULA}[p["kind"]]
            screen.blit(sprite, sprite.get_rect(center=(int(p["x"]), int(p["y"]))), special_flags=pygame.BLEND_ADD)
        if frame > 150:
            core = create_glow(75, (255, 215, 140), intensity=min(0.65, (frame - 150) / 250))
            screen.blit(core, core.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)), special_flags=pygame.BLEND_ADD)

    if frame >= 520:
        center_x, center_y = WIDTH // 2, HEIGHT // 2 + 26
        disk_bg.draw(screen, frame, front=False)
        zoom = min(1.0, (frame - 520) / 180.0)
        cur_r = max(14, int(145 * zoom))
        spin_idx = (frame // 3) % len(planet_frames)
        planet_surf = pygame.transform.smoothscale(planet_frames[spin_idx], (cur_r * 2, cur_r * 2))
        atmo = create_glow(int(cur_r * 1.24), (65, 155, 255), intensity=0.45)

        show_moon = frame >= 680
        if show_moon:
            moon_fade = min(1.0, (frame - 680) / 80.0)
            orbit_angle = (frame - 680) * 0.018
            moon_x = center_x + math.cos(orbit_angle) * (265 * zoom)
            moon_y = center_y + math.sin(orbit_angle) * (68 * zoom)
            depth_z = math.sin(orbit_angle)
            moon_r = max(6, int(34 * zoom * (1.0 + 0.22 * depth_z)))
            moon_surf = pygame.transform.smoothscale(moon_base, (moon_r * 2, moon_r * 2))
            moon_surf.set_alpha(int(255 * moon_fade))
            moon_rect = moon_surf.get_rect(center=(int(moon_x), int(moon_y)))

        if show_moon and depth_z < 0:
            screen.blit(moon_surf, moon_rect)
        screen.blit(atmo, atmo.get_rect(center=(center_x, center_y)), special_flags=pygame.BLEND_ADD)
        screen.blit(planet_surf, planet_surf.get_rect(center=(center_x, center_y)))
        if show_moon and depth_z >= 0:
            screen.blit(moon_surf, moon_rect)
        disk_bg.draw(screen, frame, front=True)

    pygame.draw.rect(screen, (8, 12, 24), (0, 0, WIDTH, 86))
    pygame.draw.line(screen, (45, 95, 175), (0, 86), (WIDTH, 86), 2)
    screen.blit(font_title.render(title_text, True, (255, 255, 255)), (26, 14))
    screen.blit(font_sub.render(sub_text, True, (180, 205, 235)), (26, 48))
    credit_surf = font_hud.render("Created by Dr. Alireza Kamali Dehkordi", True, (165, 195, 235))
    screen.blit(credit_surf, credit_surf.get_rect(midright=(WIDTH - 26, 56)))
    controls_txt = "[SPACE] Pause   [LEFT/RIGHT] Jump Era   [M] Mute   [R] Replay"
    screen.blit(font_hud.render(controls_txt, True, (130, 160, 200)), (26, HEIGHT - 28))

    pygame.display.flip()
    clock.tick(60)
    if not paused:
        frame += 1

pygame.quit()

