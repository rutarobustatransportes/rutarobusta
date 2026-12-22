"""Genera las fotos del carrusel de portada (img/web/slide-*.jpg, 16:9) y de las
tarjetas de servicios (img/web/servicio-*.jpg, 4:3) y de la galería
(img/web/galeria-*.jpg, proporción original, máx. 1400 px de ancho).

Parte de los originales en img/, recorta a 16:9 sin la marca de agua del
teléfono y aplica un retoque de marketing: más contraste y color, sombras
hacia los verdes de la marca (Forest Night / Pine Shadow) y una viñeta suave.

Uso: python tools/generar-slides.py   (necesita Pillow)
"""
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "img"
OUT = ROOT / "img" / "web"
SIZE = (1600, 900)

# nombre de salida, original, caja de recorte (x0, y0, x1, y1)
SLIDES = [
    ("slide-asfalto", "photo_2026-12-21_18-00-27 (3).jpg", (0, 150, 1600, 1050)),
    ("slide-en-ruta", "photo_2026-12-21_18-00-25.jpg", (0, 110, 1600, 1010)),
    ("slide-cama-baja", "photo_2026-12-21_18-00-27.jpg", (60, 0, 1536, 830)),
    ("slide-flota", "photo_2026-12-21_18-00-29.jpg", (180, 130, 1500, 873)),
]

# Tarjetas de servicios (4:3)
CARD_SIZE = (1000, 750)
CARDS = [
    ("servicio-aridos", "photo_2026-12-21_18-00-28.jpg", (60, 0, 1560, 1125)),
    ("servicio-bateas", "photo_2026-12-21_18-00-26 (4).jpg", (110, 0, 1309, 899)),
    ("servicio-rampla", "photo_2026-12-21_18-00-25 (2).jpg", (200, 0, 1160, 720)),
    ("servicio-camabaja", "photo_2026-12-21_18-00-26.jpg", (404, 0, 1600, 897)),
]

# Galería: solo se recorta la marca de agua del pie; se mantiene la proporción
GALLERY_MAX_W = 1400
GALLERY = [
    ("galeria-flota", "photo_2026-12-21_18-00-29.jpg", (0, 0, 1600, 1110)),
    ("galeria-carretera", "photo_2026-12-21_18-00-27 (2).jpg", (0, 0, 1600, 1110)),
    ("galeria-batea-planta", "photo_2026-12-21_18-00-28 (4).jpg", (0, 0, 1600, 1110)),
    ("galeria-cargador", "photo_2026-12-21_18-00-26 (5).jpg", (0, 605, 722, 995)),
    ("galeria-rampla-equipos", "photo_2026-12-21_18-00-26 (2).jpg", (0, 0, 1600, 830)),
    ("galeria-escombros", "photo_2026-12-21_18-00-28 (2).jpg", (0, 0, 1600, 1110)),
    ("galeria-en-ruta", "photo_2026-12-21_18-00-25.jpg", (0, 0, 1600, 1110)),
    ("galeria-cama-baja-camino", "photo_2026-12-21_18-00-28 (3).jpg", (0, 0, 1600, 1110)),
    ("galeria-batea-taller", "photo_2026-12-21_18-00-26 (3).jpg", (0, 0, 1280, 665)),
    ("galeria-cama-baja-noche", "photo_2026-12-21_18-00-27.jpg", (60, 0, 1536, 830)),
]

NAVY = (11, 31, 23)   # Forest Night
TEAL = (18, 55, 42)   # Pine Shadow


def grade(img: Image.Image) -> Image.Image:
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Color(img).enhance(1.18)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=3))

    # Sombras teñidas hacia verde bosque (split-tone suave)
    lum = img.convert("L")
    shadows = lum.point(lambda v: int(max(0, 150 - v) * 0.55))
    tint = Image.new("RGB", img.size, TEAL)
    img = Image.composite(tint, img, shadows.point(lambda v: v // 3))
    navy = Image.new("RGB", img.size, NAVY)
    img = Image.composite(navy, img, shadows.point(lambda v: v // 2))

    # Viñeta
    w, h = img.size
    mask = Image.new("L", (w // 8, h // 8), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((-w // 40, -h // 30, w // 8 + w // 40, h // 8 + h // 30), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(w // 60)).resize((w, h))
    dark = ImageEnhance.Brightness(img).enhance(0.55)
    return Image.composite(img, dark, mask)


def main() -> None:
    jobs = [(n, s, b, SIZE) for n, s, b in SLIDES] + [(n, s, b, CARD_SIZE) for n, s, b in CARDS]
    for n, s, b in GALLERY:
        w, h = b[2] - b[0], b[3] - b[1]
        k = min(1, GALLERY_MAX_W / w)
        jobs.append((n, s, b, (round(w * k), round(h * k))))
    for name, src, box, size in jobs:
        img = Image.open(SRC / src).convert("RGB").crop(box)
        if img.size != size:
            img = img.resize(size, Image.LANCZOS)
        img = grade(img)
        out = OUT / f"{name}.jpg"
        img.save(out, "JPEG", quality=78, optimize=True, progressive=True)
        print("ok", out.relative_to(ROOT), img.size)


if __name__ == "__main__":
    main()
