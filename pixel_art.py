#!/usr/bin/env python3
"""Generates a random 14x14 pixel art geometric design each run."""

import random
import math

GRID = 14


# ── Grid helpers ───────────────────────────────────────────────────────

def make_grid():
    return [[0] * GRID for _ in range(GRID)]


def pdist(px, py):
    return math.sqrt((px - 6.5) ** 2 + (py - 6.5) ** 2)


def get_outline(filled, thickness=1):
    """Reduce a filled shape to only its border pixels."""
    result = make_grid()
    for y in range(GRID):
        for x in range(GRID):
            if not filled[y][x]:
                continue
            for dy in range(-thickness, thickness + 1):
                for dx in range(-thickness, thickness + 1):
                    ny, nx = y + dy, x + dx
                    if not (0 <= ny < GRID and 0 <= nx < GRID) or not filled[ny][nx]:
                        result[y][x] = 1
                        break
                else:
                    continue
                break
    return result


# ── Shape generators (return filled grids) ────────────────────────────

def gen_circle():
    grid = make_grid()
    r = random.uniform(3.5, 6.0)
    for y in range(GRID):
        for x in range(GRID):
            if pdist(x + 0.5, y + 0.5) <= r:
                grid[y][x] = 1
    return grid


def gen_donut():
    """Filled ring between two concentric circles."""
    grid = make_grid()
    r_out = random.uniform(4.5, 6.3)
    r_in  = max(0.4, r_out - random.uniform(1.5, 3.5))
    for y in range(GRID):
        for x in range(GRID):
            d = pdist(x + 0.5, y + 0.5)
            if r_in <= d <= r_out:
                grid[y][x] = 1
    return grid


def gen_square():
    grid = make_grid()
    m = random.randint(0, 4)
    for y in range(m, GRID - m):
        for x in range(m, GRID - m):
            grid[y][x] = 1
    return grid


def gen_diamond():
    grid = make_grid()
    size = random.uniform(4.5, 6.5)
    for y in range(GRID):
        for x in range(GRID):
            if abs(x + 0.5 - 6.5) + abs(y + 0.5 - 6.5) <= size:
                grid[y][x] = 1
    return grid


def gen_triangle():
    grid = make_grid()
    direction = random.choice(['up', 'down', 'left', 'right'])
    for y in range(GRID):
        for x in range(GRID):
            px, py = x + 0.5, y + 0.5
            if direction == 'up':
                t = py / GRID
                on = abs(px - 7) <= t * 7 + 0.4
            elif direction == 'down':
                t = (GRID - py) / GRID
                on = abs(px - 7) <= t * 7 + 0.4
            elif direction == 'left':
                t = (GRID - px) / GRID
                on = abs(py - 7) <= t * 7 + 0.4
            else:
                t = px / GRID
                on = abs(py - 7) <= t * 7 + 0.4
            grid[y][x] = 1 if on else 0
    return grid


def gen_cross():
    grid = make_grid()
    arm = random.randint(2, 5)
    c, h = GRID // 2, arm // 2
    for y in range(GRID):
        for x in range(GRID):
            if (c - h <= y < c - h + arm) or (c - h <= x < c - h + arm):
                grid[y][x] = 1
    return grid


def gen_hexagon():
    """Pointy-top regular hexagon using three half-plane constraints."""
    grid = make_grid()
    R   = random.uniform(4.5, 6.2)
    sq3 = math.sqrt(3)
    for y in range(GRID):
        for x in range(GRID):
            dx, dy = abs(x + 0.5 - 6.5), abs(y + 0.5 - 6.5)
            if dx <= R * sq3 / 2 and dy <= R and dx + dy * sq3 <= R * sq3:
                grid[y][x] = 1
    return grid


def gen_star():
    grid = make_grid()
    n     = random.choice([4, 5, 6, 8])
    r_out = random.uniform(5.0, 6.5)
    r_in  = r_out * random.uniform(0.35, 0.55)
    offset = random.uniform(0, 2 * math.pi / n)
    seg   = 2 * math.pi / n
    for y in range(GRID):
        for x in range(GRID):
            dx, dy = x + 0.5 - 6.5, y + 0.5 - 6.5
            d = math.sqrt(dx ** 2 + dy ** 2)
            a = (math.atan2(dy, dx) - offset) % seg
            if a > seg / 2:
                a = seg - a
            r = r_out + (r_in - r_out) * (a / (seg / 2))
            if d <= r:
                grid[y][x] = 1
    return grid


def gen_concentric_squares():
    grid  = make_grid()
    phase = random.randint(0, 1)
    for y in range(GRID):
        for x in range(GRID):
            ring = min(x, y, GRID - 1 - x, GRID - 1 - y)
            grid[y][x] = 1 if ring % 2 == phase else 0
    return grid


def gen_concentric_circles():
    grid = make_grid()
    gap  = random.uniform(1.5, 2.5)
    for y in range(GRID):
        for x in range(GRID):
            d = pdist(x + 0.5, y + 0.5)
            grid[y][x] = 1 if int(d / gap) % 2 == 0 else 0
    return grid


def gen_spiral():
    grid  = make_grid()
    turns = random.uniform(1.8, 3.0)
    width = random.uniform(0.35, 0.55)
    for y in range(GRID):
        for x in range(GRID):
            dx, dy = x + 0.5 - 6.5, y + 0.5 - 6.5
            d = math.sqrt(dx ** 2 + dy ** 2)
            if d < 0.1 or d > 6.5:
                continue
            angle    = (math.atan2(dy, dx) + math.pi) % (2 * math.pi)
            expected = (d / 6.5) * turns * 2 * math.pi
            diff     = (angle - expected) % (2 * math.pi)
            if diff > math.pi:
                diff = 2 * math.pi - diff
            if diff < width * math.pi:
                grid[y][x] = 1
    return grid


# ── Shape registry ─────────────────────────────────────────────────────
# (name, generator, can_be_converted_to_outline)

SHAPES = [
    ('Circle',             gen_circle,            True),
    ('Donut',              gen_donut,             False),
    ('Square',             gen_square,            True),
    ('Diamond',            gen_diamond,           True),
    ('Triangle',           gen_triangle,          True),
    ('Cross',              gen_cross,             True),
    ('Hexagon',            gen_hexagon,           True),
    ('Star',               gen_star,              False),
    ('Concentric Squares', gen_concentric_squares,False),
    ('Concentric Circles', gen_concentric_circles,False),
    ('Spiral',             gen_spiral,            False),
]


def generate():
    """Pick a random shape; hollow half the time when supported."""
    for _ in range(30):
        name, fn, can_hollow = random.choice(SHAPES)
        grid = fn()
        if can_hollow and random.random() < 0.5:
            grid = get_outline(grid, thickness=random.randint(1, 2))
            name += ' (Outline)'
        if sum(grid[y][x] for y in range(GRID) for x in range(GRID)) > 4:
            return name, grid
    return 'Circle', gen_circle()


# ── Terminal output ────────────────────────────────────────────────────

ANSI = ['\033[91m','\033[92m','\033[93m','\033[94m',
        '\033[95m','\033[96m','\033[31m','\033[32m',
        '\033[33m','\033[35m','\033[36m']


def print_ascii(name, grid):
    color = random.choice(ANSI)
    rst   = '\033[0m'
    print(f'\n  Shape: {name}\n')
    for row in grid:
        print('  ' + ''.join(f'{color}██{rst}' if c else '  ' for c in row))
    print()


# ── PNG output ─────────────────────────────────────────────────────────

PALETTES = [
    ((10,  10, 30),  (70, 150, 255)),   # dark navy / sky blue
    ((20,  10, 10),  (255,  80,  70)),  # dark / red
    ((235,230,210),  (55,  25, 115)),   # cream / purple
    ((255,245,215),  (175,  55,  15)),  # warm / orange
    ((10,  35, 10),  (55,  215,  75)),  # forest / lime
    ((40,  10, 55),  (200,  90, 255)),  # dark / violet
    ((5,   40, 50),  (15,  210, 195)),  # dark teal / cyan
    ((50,  28,  5),  (225, 155,  25)),  # dark brown / gold
]


def save_png(grid, filename='pixel_art.png'):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print('  (install Pillow for PNG: pip install pillow)\n')
        return

    CELL = 40
    size = GRID * CELL
    bg, fg = random.choice(PALETTES)

    img  = Image.new('RGB', (size, size), bg)
    draw = ImageDraw.Draw(img)
    for y in range(GRID):
        for x in range(GRID):
            if grid[y][x]:
                draw.rectangle(
                    [x * CELL + 1, y * CELL + 1,
                     (x + 1) * CELL - 2, (y + 1) * CELL - 2],
                    fill=fg,
                )
    img.save(filename)
    print(f'  PNG saved → {filename}\n')


# ── Entry point ────────────────────────────────────────────────────────

if __name__ == '__main__':
    name, grid = generate()
    print_ascii(name, grid)
    save_png(grid)
