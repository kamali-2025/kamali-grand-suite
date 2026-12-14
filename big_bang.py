import pygame
import math
import random

# --- INITIALIZATION ---
pygame.init()
WIDTH, HEIGHT = 1000, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cosmic History: Big Bang to Genesis")
clock = pygame.time.Clock()

font_title = pygame.font.SysFont("segoeui", 26, bold=True)
font_sub = pygame.font.SysFont("segoeui", 17)
font_era = pygame.font.SysFont("consolas", 15)

# --- GLOW SPRITE GENERATOR ---
def create_glow(radius, color):
    surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -1):
        alpha = int(255 * (1 - (r / radius)) ** 2.4)
        pygame.draw.circle(surf, (*color, alpha), (radius, radius), r)
    return surf

GLOW_GOLD = create_glow(28, (255, 210, 110))
GLOW_BLUE = create_glow(24, (90, 170, 255))
GLOW_NEBULA = create_glow(45, (180, 70, 220))
GLOW_STAR = create_glow(10, (255, 250, 230))

# --- PARTICLE & GALAXY SETUP ---
particles = []
for _ in range(420):
    angle = random.uniform(0, 2 * math.pi)
    dist = random.expovariate(1 / 140)
    speed = random.uniform(1.5, 6.5)
    arm_offset = (dist * 0.025) + (random.choice([0, math.pi]))
    particles.append({
        "x": WIDTH / 2,
        "y": HEIGHT / 2,
        "vx": math.cos(angle) * speed,
        "vy": math.sin(angle) * speed,
        "target_r": min(dist, 310),
        "theta": angle + arm_offset,
        "omega": 0.012 / (1 + dist * 0.01),
        "type": random.choices(["star", "blue", "nebula"], weights=[70, 20, 10])[0]
    })

# --- PROCEDURAL 3D PLANET GENERATOR ---
def build_planet_surface(radius):
    """Generates a shaded 3D planet with oceans, continents, clouds, and city lights."""
    size = radius * 2
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    
    # Pre-seed continent & city coordinates on sphere
    continents = [(random.uniform(-1, 1), random.uniform(-0.8, 0.8), random.uniform(0.25, 0.55)) for _ in range(18)]
    cities = [(random.uniform(-0.7, 0.7), random.uniform(-0.6, 0.6)) for _ in range(45)]

    for py in range(size):
        for px in range(size):
            nx = (px - radius) / radius
            ny = (py - radius) / radius
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                nz = math.sqrt(1.0 - r2)
                # Sunlight coming from top-left (-0.6, -0.4, 0.7)
                light = max(0.08, nx * -0.6 + ny * -0.35 + nz * 0.72)

                # Check if pixel is land or deep ocean
                is_land = False
                for cx, cy, cr in continents:
                    if (nx - cx)**2 + (ny - cy)**2 < cr**2:
                        is_land = True
                        break

                if is_land:
                    # Lush green continents & mountain browns
                    base_r, base_g, base_b = (46, 145, 78) if (nx + ny) % 0.3 < 0.22 else (115, 100, 75)
                else:
                    # Deep sapphire ocean
                    base_r, base_g, base_b = (18, 75, 165)

                # Apply 3D spherical shading + blue atmospheric rim glow
                rim = (1.0 - nz) ** 3
                r = min(255, int(base_r * light + 60 * rim))
                g = min(255, int(base_g * light + 140 * rim))
                b = min(255, int(base_b * light + 255 * rim))

                # Glowing golden cities on the dark/twilight side of land
                if is_land and light < 0.38:
                    for city_x, city_y in cities:
                        if abs(nx - city_x) < 0.035 and abs(ny - city_y) < 0.035:
                            r, g, b = 255, 220, 90
                            break

                surf.set_at((px, py), (r, g, b, 255))
    return surf

planet_highres = build_planet_surface(160)

# --- COSMIC TIMELINE ERAS ---
ERAS = [
    (0, 240, "13.8 BILLION YEARS AGO: THE BIG BANG", "Singularity expands into superheated quantum plasma & primordial light"),
    (240, 520, "13.2 BILLION YEARS AGO: GALACTIC GENESIS", "Gravity pulls hydrogen clouds into spinning spiral galaxies and first stars"),
    (520, 780, "4.5 BILLION YEARS AGO: PLANETARY ACCRETION", "Heavy elements coalesce around a young yellow star to form Earth"),
    (780, 1200, "3.8 BILLION YEARS AGO TO PRESENT: BIOLOGICAL & HUMAN GENESIS", "Oceans cool, life blankets the continents, and civilization illuminates the night")
]

# --- MAIN REAL-TIME LOOP ---
frame = 0
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            frame = 0  # Press R to replay from the Big Bang

    screen.fill((4, 6, 14))  # Deep space background

    # Determine current historical era
    title_text, sub_text = ERAS[-1][2], ERAS[-1][3]
    for start_f, end_f, t_str, s_str in ERAS:
        if start_f <= frame < end_f:
            title_text, sub_text = t_str, s_str
            break

    # STAGE 1 & 2: BIG BANG -> SPIRAL GALAXY (Frames 0 - 650)
    if frame < 650:
        # Flash of the Big Bang at frame 0-40
        if frame < 45:
            flash_r = int((45 - frame) * 14)
            flash_surf = create_glow(max(1, flash_r), (255, 245, 210))
            screen.blit(flash_surf, (WIDTH // 2 - flash_r, HEIGHT // 2 - flash_r), special_flags=pygame.BLEND_ADD)

        for p in particles:
            if frame < 180:
                # Rapid outward cosmic inflation with gradual deceleration
                p["x"] += p["vx"] * (1 - frame / 220)
                p["y"] += p["vy"] * (1 - frame / 220)
            else:
                # Smooth transition into spiral galaxy orbital motion
                p["theta"] += p["omega"]
                target_x = WIDTH / 2 + math.cos(p["theta"]) * p["target_r"]
                target_y = HEIGHT / 2 + math.sin(p["theta"]) * (p["target_r"] * 0.62)  # Tilted 3D perspective
                p["x"] += (target_x - p["x"]) * 0.03
                p["y"] += (target_y - p["y"]) * 0.03

            # Additive light blending for true glowing space visuals
            sprite = GLOW_STAR if p["type"] == "star" else (GLOW_BLUE if p["type"] == "blue" else GLOW_NEBULA)
            rect = sprite.get_rect(center=(int(p["x"]), int(p["y"])))
            screen.blit(sprite, rect, special_flags=pygame.BLEND_ADD)

        # Glowing galactic core
        if frame > 160:
            core_alpha = min(255, (frame - 160) * 2)
            core = create_glow(65, (255, 220, 150))
            core.set_alpha(core_alpha)
            screen.blit(core, (WIDTH // 2 - 65, HEIGHT // 2 - 65), special_flags=pygame.BLEND_ADD)

    # STAGE 3 & 4: ZOOM INTO 3D LIVING PLANET & CIVILIZATION (Frames 520+)
    if frame >= 520:
        # Background starfield
        random.seed(42)
        for _ in range(120):
            sx, sy = random.randint(0, WIDTH), random.randint(0, HEIGHT)
            pygame.draw.circle(screen, (200, 215, 255), (sx, sy), random.choice([1, 1, 2]))

        # Smooth zoom-in scale from 0.15x to 1.0x
        zoom = min(1.0, (frame - 520) / 180.0)
        current_radius = max(12, int(160 * zoom))
        scaled_planet = pygame.transform.smoothscale(planet_highres, (current_radius * 2, current_radius * 2))

        # Outer atmospheric halo glow
        halo = create_glow(int(current_radius * 1.28), (70, 160, 255))
        screen.blit(halo, halo.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)), special_flags=pygame.BLEND_ADD)
        screen.blit(scaled_planet, scaled_planet.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))

    # --- CINEMATIC HUD OVERLAY ---
    pygame.draw.rect(screen, (8, 12, 24), (0, 0, WIDTH, 88))
    pygame.draw.line(screen, (50, 110, 190), (0, 88), (WIDTH, 88), 2)

    screen.blit(font_title.render(title_text, True, (255, 255, 255)), (28, 14))
    screen.blit(font_sub.render(sub_text, True, (185, 210, 240)), (28, 50))
    screen.blit(font_era.render("Press [R] to Replay", True, (120, 150, 190)), (WIDTH - 190, 18))

    pygame.display.flip()
    clock.tick(60)
    frame += 1

pygame.quit()
