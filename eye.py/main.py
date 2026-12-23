import ctypes, math, random, sys
import pygame

COLS = 150          # dots per row
GAP = 6             # space between dots

if sys.platform == "win32":
    ctypes.windll.user32.SetProcessDPIAware()

pygame.init()
img = pygame.image.load("eyes.jpg")
rows = int(COLS * img.get_height() / img.get_width())
small = pygame.transform.smoothscale(img, (COLS, rows))
W, H = COLS * GAP, rows * GAP
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("SPACE = replay | move mouse over photo")

def boost(v):
    v = max(0, min(255, int((v - 128) * 1.25 + 145)))
    return v // 8 * 8

cache = {}
def dot_image(color):
    if color not in cache:
        s = pygame.Surface((GAP, GAP), pygame.SRCALPHA)
        pygame.draw.circle(s, color, (GAP // 2, GAP // 2), GAP // 2)
        cache[color] = s
    return cache[color]

# each dot: [home x, home y, start x, start y, delay, picture]
dots = []
for y in range(rows):
    for x in range(COLS):
        r, g, b, *_ = small.get_at((x, y))
        hx, hy = x * GAP, y * GAP
        angle = random.uniform(0, math.tau)
        dist = random.uniform(W * 0.6, W)
        dots.append([hx, hy,
                     W / 2 + math.cos(angle) * dist,
                     H / 2 + math.sin(angle) * dist,
                     y / rows * 1.8 + random.uniform(0, 0.6),   # top appears first
                     dot_image((boost(r), boost(g), boost(b)))])

clock = pygame.time.Clock()
start = pygame.time.get_ticks()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            start = pygame.time.get_ticks()

    t = (pygame.time.get_ticks() - start) / 1000
    mx, my = pygame.mouse.get_pos()
    mouse_on = pygame.mouse.get_focused()
    shine = ((t - 4) % 3) * W                    # light sweep position
    frame = []

    for hx, hy, sx, sy, delay, pic in dots:
        p = min(1, max(0, (t - delay) / 1.8))    # 0 = start, 1 = arrived
        if p == 0:
            continue
        e = 1 - (1 - p) ** 3                     # slow down near the end
        swirl = (1 - e) * 250
        x = sx + (hx - sx) * e + math.sin(p * 6 + delay * 3) * swirl
        y = sy + (hy - sy) * e + math.cos(p * 6 + delay * 3) * swirl

        if p == 1:
            # mouse pushes dots away
            if mouse_on:
                dx, dy = x - mx, y - my
                d2 = dx * dx + dy * dy
                if 0 < d2 < 4900:
                    d = math.sqrt(d2)
                    push = (70 - d) * 0.6
                    x += dx / d * push
                    y += dy / d * push
            # moving wave of light
            if t > 4:
                k = abs(x + y * 0.3 - shine)
                if k < 60:
                    y -= (60 - k) * 0.12

        frame.append((pic, (x, y)))

    screen.fill((0, 0, 0))
    screen.blits(frame, False)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()