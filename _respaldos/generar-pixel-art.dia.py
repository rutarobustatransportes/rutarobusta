"""Genera las ilustraciones pixel-art originales de Ruta Robusta (img/pixel/*.png).

Uso:  python tools/generar-pixel-art.py   (desde la raíz del proyecto; requiere Pillow)

- camion.png      Tracto verde con batea roja (como la flota real), sprite aislado.
- invitacion.png  Cielo azul, cerros, camino y el camión: fondo de la invitación azul.
- horizonte.png   Avenida entre árboles hacia un centro soleado: horizonte de cierre.
Se guardan a resolución nativa (1 celda = 1 px); el CSS los escala con
image-rendering: pixelated para mantener los bordes nítidos.
"""
import math
import os
import random

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img", "pixel")

# Paleta de ilustración (solo arte; la interfaz usa design-tokens.css)
P = {
    "K": "#1d2622",  # contorno
    "G": "#a9bd5e", "g": "#7e9442", "L": "#d3df93",  # verde tracto
    "W": "#a9dcec", "w": "#6aaecb",  # vidrio
    "R": "#d9553b", "r": "#a63a28", "O": "#ee8064",  # batea roja
    "D": "#3a3d3c", "T": "#202322", "H": "#a7aba9", "S": "#dadcd8", "Y": "#f4c64f",
}


class Grid:
    def __init__(self, w, h, fill=None):
        self.w, self.h = w, h
        self.c = [[fill] * w for _ in range(h)]

    def px(self, x, y, col):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h and col:
            self.c[y][x] = col

    def rect(self, x, y, w, h, col):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)):
                self.px(xx, yy, col)

    def circle(self, cx, cy, r, col):
        for yy in range(int(cy - r - 1), int(cy + r + 2)):
            for xx in range(int(cx - r - 1), int(cx + r + 2)):
                if (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= r * r:
                    self.px(xx, yy, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            for xx in range(self.w):
                if inside(xx + 0.5, yy + 0.5, pts):
                    self.px(xx, yy, col)

    def outline(self, col):
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.c[y][x] is None:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.c[ny][nx] not in (None, col):
                            add.append((x, y))
                            break
        for x, y in add:
            self.c[y][x] = col

    def blit(self, other, ox, oy, scale=1):
        for y in range(other.h):
            for x in range(other.w):
                col = other.c[y][x]
                if col:
                    self.rect(ox + x * scale, oy + y * scale, scale, scale, col)

    def png(self, path):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y in range(self.h):
            for x in range(self.w):
                col = self.c[y][x]
                if col:
                    px[x, y] = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        im.save(path, optimize=True)

    def svg(self, scale, preserve="xMidYMid meet", title=""):
        rects = []
        for y in range(self.h):
            x = 0
            while x < self.w:
                col = self.c[y][x]
                run = 1
                while x + run < self.w and self.c[y][x + run] == col:
                    run += 1
                if col:
                    rects.append(f'<rect x="{x}" y="{y}" width="{run}" height="1" fill="{col}"/>')
                x += run
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w * scale}" height="{self.h * scale}" preserveAspectRatio="{preserve}" '
            f'shape-rendering="crispEdges">'
            + (f"<title>{title}</title>" if title else "")
            + "".join(rects) + "</svg>"
        )


def inside(x, y, pts):
    n, res, j = len(pts), False, len(pts) - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            res = not res
        j = i
    return res


def truck():
    g = Grid(68, 34)
    o = 1  # margen para el contorno
    # batea (tolva) con nervios
    g.poly([(27 + o, 7 + o), (63 + o, 4 + o), (61 + o, 21 + o), (31 + o, 21 + o)], P["R"])
    g.poly([(30 + o, 17 + o), (62 + o, 16 + o), (61 + o, 21 + o), (31 + o, 21 + o)], P["r"])
    for x in range(28, 63):
        y_top = 7 - (x - 27) * 3 / 36
        g.px(x + o, int(y_top) + o, P["O"])
    for rx in (37, 45, 53):
        g.rect(rx + o, 8 + o, 1, 12, P["r"])
    # chasis del semirremolque
    g.rect(24 + o, 22 + o, 39, 2, P["D"])
    # cabina dormitorio
    g.rect(11 + o, 5 + o, 14, 18, P["G"])
    g.rect(13 + o, 3 + o, 10, 2, P["G"])
    g.rect(13 + o, 3 + o, 10, 1, P["L"])
    g.rect(11 + o, 5 + o, 14, 1, P["L"])
    g.rect(22 + o, 6 + o, 3, 16, P["g"])
    # ventana y puerta
    g.rect(12 + o, 8 + o, 6, 5, P["W"])
    g.rect(12 + o, 12 + o, 6, 1, P["w"])
    g.rect(19 + o, 8 + o, 1, 12, P["g"])
    g.rect(16 + o, 15 + o, 2, 1, P["S"])
    # capó y parrilla
    g.poly([(2 + o, 13 + o), (11 + o, 11 + o), (11 + o, 22 + o), (2 + o, 22 + o)], P["G"])
    g.poly([(2 + o, 13 + o), (11 + o, 11 + o), (11 + o, 12 + o), (2 + o, 14 + o)], P["L"])
    g.rect(1 + o, 14 + o, 2, 8, P["S"])
    for yy in (15, 17, 19):
        g.rect(1 + o, yy + o, 2, 1, P["D"])
    g.rect(4 + o, 19 + o, 2, 1, P["Y"])
    g.rect(0 + o, 22 + o, 11, 2, P["S"])
    # chasis, estanque y escape
    g.rect(6 + o, 22 + o, 20, 2, P["D"])
    g.rect(13 + o, 20 + o, 6, 4, P["S"])
    g.rect(25 + o, 0 + o, 1, 8, P["S"])
    # ruedas
    for cx in (7, 21, 28, 46, 53, 60):
        g.circle(cx + o + 0.5, 26.5 + o, 3.7, P["T"])
        g.circle(cx + o + 0.5, 26.5 + o, 1.3, P["H"])
    g.outline(P["K"])
    return g


def lerp_col(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * t):02x}" for i in range(3))


def leaf_cluster(g, cx, cy, r, palette, rnd, density=0.75):
    for yy in range(int(cy - r), int(cy + r) + 1, 2):
        for xx in range(int(cx - r), int(cx + r) + 1, 2):
            d = math.hypot(xx - cx, (yy - cy) * 1.15)
            if d <= r and rnd.random() < density:
                shade = min(len(palette) - 1, max(0, int((yy - (cy - r)) / (2 * r) * len(palette) + rnd.uniform(-0.8, 0.8))))
                g.rect(xx, yy, 2, 2, palette[shade])


def flower(g, x, base, height, petal, center, rnd):
    g.rect(x, base - height, 1, height, "#3d7f3a")
    g.rect(x - 2, base - height // 2, 2, 1, "#58a046")
    g.rect(x + 1, base - height // 2 - 2, 2, 1, "#58a046")
    top = base - height
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
        g.rect(x + dx, top + dy, 1, 1, petal)
    g.rect(x, top, 1, 1, center)


def invitation(sprite):
    rnd = random.Random(7)
    W, H = 464, 267
    g = Grid(W, H)
    # cielo escalonado (#0081c0 arriba = color del panel)
    bands = ["#0081c0", "#0a89c5", "#1993cb", "#2a9ed1", "#3eaad6", "#57b7dc"]
    for y in range(190):
        g.rect(0, y, W, 1, bands[min(len(bands) - 1, y * len(bands) // 190)])
    # nubes en bloques, hacia la derecha (arriba a la izquierda queda libre para el texto)
    for cx, cy, w in ((360, 50, 70), (430, 100, 44), (262, 28, 36), (318, 128, 30)):
        g.rect(cx - w // 2, cy, w, 6, "#ffffff")
        for _ in range(4):
            bx = cx + rnd.randint(-w // 3, w // 3)
            g.circle(bx, cy + 1, rnd.uniform(w * 0.12, w * 0.24), "#ffffff")
        g.rect(cx - w // 2 + 2, cy + 6, w - 4, 2, "#d3ecf7")
    # cordillera lejana
    for x in range(W):
        top = 168 + 10 * math.sin(x / 37) + 6 * math.sin(x / 13 + 1)
        g.rect(x, int(top), 1, H, "#6db8cf")
        if top < 160:
            g.rect(x, int(top), 1, int(160 - top) + 1, "#e9f6fa")  # nieve en las cumbres
    # cerros verdes en capas
    layers = [("#5aa64f", 196, 9, 41), ("#438f42", 214, 7, 29), ("#2f7537", 236, 5, 19)]
    for col, base, amp, per in layers:
        for x in range(W):
            top = base + amp * math.sin(x / per + base)
            g.rect(x, int(top), 1, H, col)
    # camino que sube desde abajo hacia la derecha
    road = [(150, H), (W, H), (W, 236), (300, 244)]
    g.poly(road, "#4a4d4b")
    g.poly([(150, H), (W, H), (W, H - 2), (160, H - 2)], "#3a3d3c")
    for x in range(200, W, 14):
        t = (x - 150) / (W - 150)
        y = int(H - 6 - t * 20)
        g.rect(x, y, 7, 1, "#f2e6b0")
    # árboles en el borde derecho
    for i in range(14):
        cx = rnd.randint(438, 470)
        cy = rnd.randint(110, 230)
        leaf_cluster(g, cx, cy, rnd.randint(10, 18), ["#5fae54", "#3f8f44", "#2a6d36", "#1f5530"], rnd)
    # camión en el camino, grande, abajo a la derecha
    g.blit(sprite, 300, 186, 2)
    # flores silvestres en el borde inferior, más grandes a la derecha
    for i in range(26):
        x = rnd.randint(4, 290)
        h = rnd.randint(6, 14) + int(x / 40)
        flower(g, x, H - rnd.randint(0, 6), h, rnd.choice(["#ffd84d", "#ffffff", "#ffb03a"]), "#a5541c", rnd)
    for x, h in ((240, 34), (268, 44), (286, 28)):
        flower(g, x, H, h, "#ffd84d", "#a5541c", rnd)
        flower(g, x, H, h, "#ffd84d", "#a5541c", rnd)
    return g


def horizon():
    rnd = random.Random(21)
    W, H = 480, 167
    g = Grid(W, H)
    vx, vy = 240, 96
    sky = ["#fff4cf", "#f6eab8", "#cfe8cf", "#9fd3c9", "#6fb0a6", "#3f7d76", "#24534f"]
    for y in range(vy + 2):
        for x in range(W):
            d = math.hypot((x - vx) / 250, (y - vy) / 120)
            k = d * len(sky) * 1.05 + ((x + y) % 2) * 0.45 - 0.2
            g.px(x, y, sky[max(0, min(len(sky) - 1, int(k)))])
    # cerros lejanos
    for x in range(W):
        top = vy - 4 + 3 * math.sin(x / 19)
        g.rect(x, int(top), 1, 8, "#7fae9c")
    # pasto
    for y in range(vy + 2, H):
        for x in range(W):
            d = abs(x - vx) / 240
            g.px(x, y, ["#7fbf74", "#5fa565", "#43865a", "#2e6a50", "#1f4f44"][min(4, int(d * 5.2))])
    # avenida hacia el punto de fuga
    g.poly([(vx - 2, vy + 2), (vx + 2, vy + 2), (vx + 120, H), (vx - 120, H)], "#56605a")
    g.poly([(vx - 1, vy + 2), (vx + 1, vy + 2), (vx + 30, H), (vx - 30, H)], "#6c746c")
    for y in range(vy + 4, H, 6):
        t = (y - vy) / (H - vy)
        g.rect(vx, y, 1, max(1, int(3 * t + 1)), "#f4e9b8")
    # bermas iluminadas
    for y in range(vy + 2, H):
        t = (y - vy) / (H - vy)
        g.px(vx - 2 - int(118 * t), y, "#d9cf9e")
        g.px(vx + 2 + int(118 * t), y, "#d9cf9e")
    # camión pequeño alejándose
    g.rect(vx - 3, vy + 8, 6, 4, "#d9553b")
    g.rect(vx - 2, vy + 7, 4, 1, "#ee8064")
    g.rect(vx - 3, vy + 12, 6, 1, "#202322")
    # masas de árboles en ambos bordes, más altas hacia afuera
    pal = ["#4f9a6c", "#3a8060", "#2a6552", "#1d4b42", "#143832"]
    trees = []
    for side in (-1, 1):
        for i in range(70):
            t = rnd.random() ** 1.6  # más densidad en el borde
            x = vx + side * (240 - t * 150)
            cy = rnd.uniform(10, 120) + t * 30
            r = rnd.uniform(8, 20) * (1.2 - t * 0.6)
            if side * (x - vx) < 70:
                continue
            trees.append((x, cy, r))
    for x, cy, r in trees:
        if rnd.random() < 0.3:
            g.rect(int(x), int(cy + r * 0.6), 2, int(r * 1.4), "#2a2420")
    for x, cy, r in trees:
        leaf_cluster(g, x, cy, r, pal, rnd, 0.8)
    return g


def main():
    os.makedirs(OUT, exist_ok=True)
    t = truck()
    for name, grid in (("camion.png", t), ("invitacion.png", invitation(t)), ("horizonte.png", horizon())):
        path = os.path.join(OUT, name)
        grid.png(path)
        print(name, grid.w, "x", grid.h, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    main()
