"""Genera las ilustraciones pixel-art originales de Ruta Robusta (img/pixel/*.png).

Uso:  python tools/generar-pixel-art.py   (desde la raíz del proyecto; requiere Pillow)

- camion.png      Tracto verde con batea roja (como la flota real), sprite aislado.
- invitacion.png  Cielo azul, cerros, camino y el camión: fondo de la invitación azul.
- horizonte.png   Avenida nocturna entre árboles, cielo verde bosque con brillo musgo: horizonte de cierre.
- camion-ripio.png, camion-contenedor.png, camion-asfalto.png, camion-cama-baja.png,
  camion-escombros.png, camion-rampla.png
                  El mismo tracto con distintas cargas (mismo lienzo): los trabajos que
                  el camión va haciendo en la ruta de Cobertura.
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


def batea(g, o):
    """Tolva roja con nervios sobre su chasis."""
    g.poly([(27 + o, 7 + o), (63 + o, 4 + o), (61 + o, 21 + o), (31 + o, 21 + o)], P["R"])
    g.poly([(30 + o, 17 + o), (62 + o, 16 + o), (61 + o, 21 + o), (31 + o, 21 + o)], P["r"])
    for x in range(28, 63):
        y_top = 7 - (x - 27) * 3 / 36
        g.px(x + o, int(y_top) + o, P["O"])
    for rx in (37, 45, 53):
        g.rect(rx + o, 8 + o, 1, 12, P["r"])
    # chasis del semirremolque
    g.rect(24 + o, 22 + o, 39, 2, P["D"])


def truck():
    g = Grid(68, 34)
    o = 1  # margen para el contorno
    batea(g, o)
    tractor(g, o, (28, 46, 53, 60))
    return g


def tractor(g, o, trailer_wheels):
    """Tracto verde (cabina, capó, chasis) + ruedas; cierra el sprite con el contorno."""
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
    for cx in (7, 21) + tuple(trailer_wheels):
        g.circle(cx + o + 0.5, 26.5 + o, 3.7, P["T"])
        g.circle(cx + o + 0.5, 26.5 + o, 1.3, P["H"])
    g.outline(P["K"])


# ---------- Variantes de carga (mismo lienzo 68 × 34 que camion.png) ----------
C = {
    "rip": "#b9ae98", "ripD": "#8d8473", "ripL": "#ddd3bd",          # ripio
    "cnt": "#2f7f9b", "cntD": "#1f5c73", "cntL": "#62aec7",          # contenedor
    "exc": "#f4c64f", "excD": "#c39327", "excL": "#fbe08f",          # excavadora
    "stl": "#9aa3a8", "stlD": "#6c7479", "stlL": "#c9d0d3",          # vigas de acero
    "asf": "#2c2e2d", "asfD": "#1a1b1b", "asfL": "#5b5f5d",          # asfalto
    "esc": "#9b9891", "escD": "#6f6c66", "escL": "#c8c4bb",          # escombros
    "lad": "#b5603f", "fe": "#7a4a32",                               # ladrillo y fierro
}


HEAP = [(30, 7), (36, 2), (46, 0), (56, 1), (62, 5)]  # cerro que asoma sobre el borde de la batea


def heap(g, o, base, speckles, seed, n=40):
    pts = [(x + o, y + o) for x, y in HEAP]
    g.poly(pts, base)
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.randint(33, 60), rnd.randint(1, 6)
        if inside(x + o + 0.5, y + o + 0.5, pts):
            g.px(x + o, y + o, rnd.choice(speckles))


def truck_ripio():
    """Batea con un cerro de ripio asomando sobre el borde."""
    g = Grid(68, 34)
    o = 1
    heap(g, o, C["rip"], (C["ripD"], C["ripL"]), 7)
    batea(g, o)
    tractor(g, o, (28, 46, 53, 60))
    return g


def truck_asfalto():
    """Batea con mezcla asfáltica caliente (negra, con brillo)."""
    g = Grid(68, 34)
    o = 1
    heap(g, o, C["asf"], (C["asfD"], C["asfL"]), 11, 55)
    batea(g, o)
    tractor(g, o, (28, 46, 53, 60))
    return g


def truck_escombros():
    """Batea con escombros: trozos de hormigón, ladrillo y fierros asomando."""
    g = Grid(68, 34)
    o = 1
    heap(g, o, C["esc"], (C["escD"], C["escL"]), 23, 20)
    rnd = random.Random(5)
    for _ in range(9):                               # bloques de hormigón y ladrillo
        x, y = rnd.randint(33, 57), rnd.randint(2, 5)
        g.rect(x + o, y + o, rnd.choice((2, 3)), 2, rnd.choice((C["escL"], C["escL"], C["lad"])))
    for x, y0 in ((40, -1), (52, 0)):                # fierros
        for k in range(4):
            g.px(x + k + o, y0 + 3 - k + o, C["fe"])
    batea(g, o)
    tractor(g, o, (28, 46, 53, 60))
    return g


def truck_contenedor():
    """Rampla con un contenedor de 40 pies."""
    g = Grid(68, 34)
    o = 1
    g.rect(24 + o, 20 + o, 40, 2, P["H"])           # piso de la rampla
    g.rect(24 + o, 22 + o, 39, 2, P["D"])           # chasis
    g.rect(27 + o, 3 + o, 36, 17, C["cnt"])          # caja
    g.rect(27 + o, 3 + o, 36, 1, C["cntL"])
    g.rect(27 + o, 18 + o, 36, 2, C["cntD"])
    for x in range(29, 61, 2):                       # corrugado
        g.rect(x + o, 5 + o, 1, 13, C["cntD"])
    for x in (59, 61):                               # barras de la puerta
        g.rect(x + o, 4 + o, 1, 15, C["cntL"])
    g.rect(31 + o, 7 + o, 5, 2, P["S"])              # placa
    tractor(g, o, (28, 46, 53, 60))
    return g


def truck_cama_baja():
    """Cama baja con una excavadora (pluma recogida hacia la cabina)."""
    g = Grid(68, 34)
    o = 1
    # cuello de ganso alto y plataforma baja
    g.rect(24 + o, 18 + o, 8, 3, P["D"])
    g.poly([(31 + o, 18 + o), (34 + o, 21 + o), (34 + o, 23 + o), (31 + o, 21 + o)], P["D"])
    g.rect(32 + o, 21 + o, 21, 2, P["H"])
    g.rect(32 + o, 23 + o, 31, 1, P["D"])
    g.rect(52 + o, 20 + o, 11, 3, P["D"])
    # orugas
    g.rect(34 + o, 17 + o, 17, 4, P["T"])
    for x in range(35, 50, 3):
        g.rect(x + o, 18 + o, 1, 2, P["D"])
    # tornamesa, casa y contrapeso
    g.rect(37 + o, 15 + o, 11, 2, P["D"])
    g.rect(36 + o, 9 + o, 14, 6, C["exc"])
    g.rect(36 + o, 9 + o, 14, 1, C["excL"])
    g.rect(47 + o, 10 + o, 4, 5, C["excD"])
    # cabina
    g.rect(37 + o, 3 + o, 6, 6, C["exc"])
    g.rect(38 + o, 4 + o, 4, 4, P["W"])
    g.rect(38 + o, 7 + o, 4, 1, P["w"])
    # pluma hacia adelante y brazo hacia abajo, balde sobre el cuello
    g.poly([(36 + o, 11 + o), (36 + o, 9 + o), (30 + o, 2 + o), (28 + o, 3 + o), (34 + o, 11 + o)], C["exc"])
    g.poly([(28 + o, 2 + o), (30 + o, 3 + o), (29 + o, 13 + o), (27 + o, 13 + o)], C["excD"])
    g.poly([(25 + o, 13 + o), (31 + o, 13 + o), (30 + o, 17 + o), (26 + o, 17 + o)], P["D"])
    tractor(g, o, (28, 55, 61))
    return g


def truck_rampla():
    """Rampla plana con un paquete de vigas amarrado."""
    g = Grid(68, 34)
    o = 1
    g.rect(24 + o, 20 + o, 40, 2, P["H"])
    g.rect(24 + o, 22 + o, 39, 2, P["D"])
    for x in (27, 62):                               # estacas
        g.rect(x + o, 10 + o, 1, 10, P["D"])
    g.rect(28 + o, 11 + o, 34, 9, C["stl"])
    for y in (13, 16):                               # capas de vigas
        g.rect(28 + o, y + o, 34, 1, C["stlD"])
    g.rect(28 + o, 11 + o, 34, 1, C["stlL"])
    for x in (28, 33, 38, 43, 48, 53, 58):          # perfiles a la vista
        g.rect(x + o, 17 + o, 1, 3, C["stlD"])
    for x in (33, 45, 56):                           # eslingas
        g.rect(x + o, 10 + o, 2, 10, P["O"])
    tractor(g, o, (28, 46, 53, 60))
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
    """Avenida nocturna: cielo verde bosque con brillo musgo en el punto de fuga,
    estrellas y luna; calza con el degradé verde bosque del sitio."""
    rnd = random.Random(21)
    W, H = 480, 167
    g = Grid(W, H)
    vx, vy = 240, 96
    # del punto de fuga hacia afuera: brillo musgo → verde bosque (#0b1f17 arriba = fondo del sitio)
    sky = ["#c5e0a5", "#8fbf72", "#4d7c3f", "#2c5a35", "#12372a", "#0f2a20", "#0b1f17"]
    for y in range(vy + 2):
        for x in range(W):
            d = math.hypot((x - vx) / 250, (y - vy) / 120)
            k = d * len(sky) * 1.05 + ((x + y) % 2) * 0.45 - 0.2
            g.px(x, y, sky[max(0, min(len(sky) - 1, int(k)))])
    # estrellas solo en el cielo oscuro
    for _ in range(120):
        x, y = rnd.randrange(W), rnd.randrange(0, vy - 20)
        if math.hypot((x - vx) / 250, (y - vy) / 120) > 0.62:
            g.px(x, y, rnd.choice(["#e9f5db", "#e9f5db", "#d6eabf", "#c5e0a5"]))
    # luna creciente
    mx, my = 292, 52  # baja: visible aunque el pie recorte el cielo
    for y in range(my - 7, my + 8):
        for x in range(mx - 7, mx + 8):
            if math.hypot(x - mx, y - my) <= 6.5 and math.hypot(x - mx - 4, y - my + 3) > 5.5:
                g.px(x, y, "#e9f5db")
    # cerros lejanos en silueta
    for x in range(W):
        top = vy - 4 + 3 * math.sin(x / 19)
        g.rect(x, int(top), 1, 8, "#1a3f2c")
    # pasto nocturno, más claro cerca de la luz central
    for y in range(vy + 2, H):
        for x in range(W):
            d = abs(x - vx) / 240
            g.px(x, y, ["#3d6a34", "#30572c", "#244524", "#19351d", "#102718"][min(4, int(d * 5.2))])
    # avenida hacia el punto de fuga
    g.poly([(vx - 2, vy + 2), (vx + 2, vy + 2), (vx + 120, H), (vx - 120, H)], "#2a2a22")
    g.poly([(vx - 1, vy + 2), (vx + 1, vy + 2), (vx + 30, H), (vx - 30, H)], "#35342a")
    for y in range(vy + 4, H, 6):
        t = (y - vy) / (H - vy)
        g.rect(vx, y, 1, max(1, int(3 * t + 1)), "#f4e9b8")
    # bermas con reflejo turquesa
    for y in range(vy + 2, H):
        t = (y - vy) / (H - vy)
        g.px(vx - 2 - int(118 * t), y, "#8fbf72")
        g.px(vx + 2 + int(118 * t), y, "#8fbf72")
    # camión pequeño alejándose, con luces traseras
    g.rect(vx - 3, vy + 8, 6, 4, "#a63a28")
    g.rect(vx - 2, vy + 7, 4, 1, "#d9553b")
    g.rect(vx - 3, vy + 12, 6, 1, "#0a1712")
    g.px(vx - 3, vy + 11, "#ff6b5a")
    g.px(vx + 2, vy + 11, "#ff6b5a")
    # masas de árboles en ambos bordes, más altas hacia afuera
    pal = ["#2c5a35", "#21492b", "#183a23", "#112d1b", "#0b2115"]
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
            g.rect(int(x), int(cy + r * 0.6), 2, int(r * 1.4), "#0a1712")
    for x, cy, r in trees:
        leaf_cluster(g, x, cy, r, pal, rnd, 0.8)
    return g


def main():
    os.makedirs(OUT, exist_ok=True)
    t = truck()
    sprites = (
        ("camion.png", t), ("invitacion.png", invitation(t)), ("horizonte.png", horizon()),
        ("camion-ripio.png", truck_ripio()), ("camion-contenedor.png", truck_contenedor()),
        ("camion-asfalto.png", truck_asfalto()), ("camion-escombros.png", truck_escombros()),
        ("camion-cama-baja.png", truck_cama_baja()), ("camion-rampla.png", truck_rampla()),
    )
    for name, grid in sprites:
        path = os.path.join(OUT, name)
        grid.png(path)
        print(name, grid.w, "x", grid.h, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    main()
