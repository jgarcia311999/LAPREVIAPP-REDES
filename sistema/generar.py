"""Generador de carruseles de LaPreviapp (TikTok / Reels).

Uso:  python3 generar.py posts/socialdeck_01.json [más.json ...]
Salida: out/<id>/01.png, 02.png ...  (1080x1920)

Si existe la carpeta assets/ con los PNG oficiales (logo.png, LIMON.png,
HIELO.png, CHAPA.png, CARTASGRIS.png, cartas/...), se usan automáticamente.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
F_TITLE = f"{GF}/archivoblack/ArchivoBlack-Regular.ttf"   # sustituto de Panchang
F_BODY = f"{GF}/dmsans/DMSans[opsz,wght].ttf"              # sustituto de Satoshi
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
BLACK = (17, 17, 17)
WHITE = (255, 255, 255)

GAMES = {
    "socialdeck":    {"name": "SOCIALDECK",        "bg": (110, 136, 249), "soft": (149, 169, 251), "char": "LIMON.png"},
    "ultimoacierto": {"name": "EL ÚLTIMO ACIERTO", "bg": (255, 239, 150), "soft": (255, 247, 200), "char": "HIELO.png"},
    "actionwheel":   {"name": "ACTIONWHEEL",       "bg": (244, 183, 209), "soft": (250, 214, 229), "char": "CHAPA.png"},
    "minigames":     {"name": "LAPREVIAPP MINIGAMES", "bg": (126, 220, 154), "soft": (178, 236, 194), "char": "CARTASGRIS.png"},
}

# ---------------------------------------------------------------- tipografía
_cache = {}
def font(path, size, weight=None):
    key = (path, size, weight)
    if key not in _cache:
        f = ImageFont.truetype(path, size)
        if weight is not None:
            try:
                f.set_variation_by_axes([14, weight] if "opsz" in path else [weight])
            except Exception:
                pass
        _cache[key] = f
    return _cache[key]

def title_font(size): return font(F_TITLE, size)
def body_font(size, w=700): return font(F_BODY, size, w)

XSCALE = 1.16  # ensanchado para imitar la Panchang de la app

def text_w(txt, f, xs=1.0):
    w = 0
    for seg, e in _segments(txt):
        w += (len(seg.replace("\ufe0f", "")) * (f.size + 8)) if e else f.getlength(seg) * xs
    return w

def wrap(txt, f, maxw, xs=1.0):
    lines = []
    for para in txt.split("\n"):
        cur = ""
        for word in para.split(" "):
            t = (cur + " " + word).strip()
            if text_w(t, f, xs) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur); cur = word
        lines.append(cur)
    return lines

def _is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF or o in (0xFE0F, 0x200D, 0x2B50, 0x2B06, 0x2194)

def _segments(txt):
    segs, cur, cur_e = [], "", None
    for ch in txt:
        e = _is_emoji(ch)
        if cur and e != cur_e:
            segs.append((cur, cur_e)); cur = ""
        cur += ch; cur_e = e
    if cur:
        segs.append((cur, cur_e))
    return segs

_EMO = None
def _emoji_img(seq, size):
    global _EMO
    if _EMO is None:
        _EMO = ImageFont.truetype(F_EMOJI, 109)
    tmp = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((4, 10), seq, font=_EMO, embedded_color=True)
    bb = tmp.getbbox()
    if not bb:
        return None
    tmp = tmp.crop(bb)
    k = size / tmp.height
    return tmp.resize((max(1, int(tmp.width * k)), size), Image.LANCZOS)

def render_line(txt, f, fill, xs=1.0):
    h = int(f.size * 1.35)
    parts = []
    for seg, is_e in _segments(txt):
        if is_e:
            seq = seg.replace("\ufe0f", "")
            for ch in seq:
                if ch == "\u200d":
                    continue
                im = _emoji_img(ch, int(f.size * 0.95))
                if im:
                    parts.append(("e", im))
        else:
            b = f.getbbox(seg)
            w = f.getlength(seg)
            im = Image.new("RGBA", (int(w + 6), h), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((2, int(f.size * 0.12)), seg, font=f, fill=fill)
            if xs != 1.0:
                im = im.resize((int(im.width * xs), im.height), Image.LANCZOS)
            parts.append(("t", im))
    W_ = sum(p.width for _, p in parts) + 8 * sum(1 for k, _ in parts if k == "e")
    out = Image.new("RGBA", (max(1, int(W_)), h), (0, 0, 0, 0))
    x = 0
    for k, p in parts:
        if k == "e":
            out.alpha_composite(p, (int(x) + 4, int((h - p.height) / 2 + f.size * 0.05)))
            x += p.width + 8
        else:
            out.alpha_composite(p, (int(x), 0))
            x += p.width
    return out

def draw_text(img, txt, f, box, fill=BLACK, align="center", xs=1.0, lh=1.18, valign="top"):
    """Escribe texto con salto de línea dentro de box=(x0,y0,x1,y1). Devuelve y final."""
    x0, y0, x1, y1 = box
    lines = wrap(txt, f, x1 - x0, xs)
    step = int(f.size * lh)
    total = step * len(lines)
    y = y0 if valign == "top" else y0 + ((y1 - y0) - total) // 2
    for ln in lines:
        im = render_line(ln, f, fill, xs)
        if align == "center":
            x = x0 + ((x1 - x0) - im.width) // 2
        elif align == "right":
            x = x1 - im.width
        else:
            x = x0
        img.alpha_composite(im, (int(x), int(y)))
        y += step
    return y

def fit_font(txt, maker, maxw, maxh, start, xs=1.0, lh=1.18, minsize=30):
    s = start
    while s > minsize:
        f = maker(s)
        if len(wrap(txt, f, maxw, xs)) * s * lh <= maxh:
            return f
        s -= 4
    return maker(minsize)

def emoji(img, ch, center, size):
    try:
        f = ImageFont.truetype(F_EMOJI, 109)
        tmp = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        tmp = tmp.crop(tmp.getbbox()).resize((size, size), Image.LANCZOS)
        img.alpha_composite(tmp, (int(center[0] - size / 2), int(center[1] - size / 2)))
    except Exception:
        pass

# ---------------------------------------------------------------- piezas
def box(d, xy, fill, r=36, border=6, shadow=14):
    x0, y0, x1, y1 = xy
    if shadow:
        d.rounded_rectangle((x0 + shadow, y0 + shadow, x1 + shadow, y1 + shadow), r, fill=BLACK)
    d.rounded_rectangle(xy, r, fill=fill, outline=BLACK, width=border)

def pill(img, txt, cx, y, fill=WHITE, size=40, emo=None):
    d = ImageDraw.Draw(img)
    f = title_font(size)
    tw = text_w(txt, f, XSCALE)
    emo = None  # sin emojis: identidad = mascotas
    extra = 0
    w = tw + 70 + extra
    h = size + 44
    x0 = cx - w / 2
    box(d, (x0, y, x0 + w, y + h), fill, r=h / 2, border=5, shadow=8)
    if emo:
        emoji(img, emo, (x0 + 35 + size / 2, y + h / 2), size + 4)
    im = render_line(txt, f, BLACK, XSCALE)
    img.alpha_composite(im, (int(x0 + 35 + extra), int(y + (h - im.height) / 2 + 2)))
    return y + h

def character(img, game, center, max_w, max_h):
    p = os.path.join(ASSETS, GAMES[game]["char"])
    if not os.path.exists(p):
        return False
    ch = Image.open(p).convert("RGBA")
    ch = ch.crop(ch.getbbox())
    k = min(max_w / ch.width, max_h / ch.height)
    ch = ch.resize((int(ch.width * k), int(ch.height * k)), Image.LANCZOS)
    img.alpha_composite(ch, (int(center[0] - ch.width / 2), int(center[1] - ch.height / 2)))
    return True

def wordmark(img, y, size=46):
    """Logo si está en assets/, si no la marca en texto."""
    p = os.path.join(ASSETS, "logo.png")
    if os.path.exists(p):
        lg = Image.open(p).convert("RGBA")
        lg = lg.crop(lg.getbbox())
        k = (size * 3.2) / lg.height
        lg = lg.resize((int(lg.width * k), int(lg.height * k)), Image.LANCZOS)
        img.alpha_composite(lg, (int((W - lg.width) / 2), int(y)))
        return
    im = render_line("LAPREVIAPP", title_font(size), BLACK, XSCALE)
    img.alpha_composite(im, (int((W - im.width) / 2), int(y)))

def footer(img, small=True):
    f = body_font(30, 600)
    draw_text(img, "+18 · Juega con responsabilidad", f, (0, H - 300, W, H - 250), fill=(0, 0, 0, 150))

def base(game):
    img = Image.new("RGBA", (W, H), GAMES[game]["bg"] + (255,))
    d = ImageDraw.Draw(img)
    # textura sutil: puntos
    for yy in range(40, H, 60):
        for xx in range(40 if (yy // 60) % 2 else 70, W, 60):
            d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=(0, 0, 0, 12))
    return img

# ---------------------------------------------------------------- cartas (Último Acierto)
RED = (165, 32, 25)
SUITS = {"botella": ("", BLACK), "copa": ("", BLACK), "chapa": ("", RED), "pajita": ("", RED)}

def draw_suit(img, palo, c, size):
    """Iconos planos de los palos de la baraja de LaPreviapp."""
    import math
    d = ImageDraw.Draw(img)
    col = SUITS[palo][1]
    x, y, k = c[0], c[1], size / 100.0
    if palo == "botella":
        d.rounded_rectangle((x - 7*k, y - 50*k, x + 7*k, y - 22*k), 3*k, fill=col)
        d.polygon([(x - 7*k, y - 24*k), (x + 7*k, y - 24*k), (x + 20*k, y - 6*k), (x - 20*k, y - 6*k)], fill=col)
        d.rounded_rectangle((x - 20*k, y - 10*k, x + 20*k, y + 50*k), 6*k, fill=col)
        d.rectangle((x - 20*k, y + 8*k, x + 20*k, y + 26*k), fill=(250, 246, 236))
        d.rectangle((x - 14*k, y + 12*k, x + 14*k, y + 22*k), fill=col)
    elif palo == "copa":
        d.pieslice((x - 30*k, y - 70*k, x + 30*k, y - 4*k), 0, 180, fill=col)
        d.rectangle((x - 30*k, y - 40*k, x + 30*k, y - 37*k), fill=col)
        d.rectangle((x - 4*k, y - 8*k, x + 4*k, y + 36*k), fill=col)
        d.ellipse((x - 24*k, y + 32*k, x + 24*k, y + 46*k), fill=col)
    elif palo == "chapa":
        pts = []
        for i in range(36):
            a = i * math.pi * 2 / 36
            r = 44*k if i % 2 == 0 else 37*k
            pts.append((x + r * math.cos(a), y + r * math.sin(a)))
        d.polygon(pts, fill=col)
        d.ellipse((x - 26*k, y - 26*k, x + 26*k, y + 26*k), outline=(250, 246, 236), width=max(2, int(5*k)))
    elif palo == "pajita":
        w_ = max(3, int(12*k))
        d.line([(x - 4*k, y + 48*k), (x - 4*k, y - 24*k), (x + 22*k, y - 48*k)], fill=col, width=w_, joint="curve")
        for t in range(4):
            yy = y + 36*k - t * 18*k
            d.line([(x - 10*k, yy), (x + 2*k, yy - 6*k)], fill=(250, 246, 236), width=max(2, int(4*k)))

def playing_card(img, xy, card=None):
    """card=None -> boca abajo. card={'n':5,'palo':'chapa'}"""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = xy
    w = x1 - x0
    if card is None:
        p = os.path.join(ASSETS, "cartas", "back.png")
        if os.path.exists(p):
            b = Image.open(p).convert("RGBA").resize((int(w), int(y1 - y0)), Image.LANCZOS)
            box(d, xy, WHITE, r=w * 0.09, border=5, shadow=10)
            img.alpha_composite(b, (int(x0), int(y0)))
            return
        box(d, xy, (70, 110, 200), r=w * 0.09, border=5, shadow=10)
        cw_, ch_ = int(w), int(y1 - y0)
        pat = Image.new("RGBA", (cw_, ch_), (70, 110, 200, 255))
        pd = ImageDraw.Draw(pat)
        m = int(w * 0.1)
        for yy in range(m, ch_ - m, 22):
            for xx in range(m + (11 if (yy // 22) % 2 else 0), cw_ - m, 22):
                pd.regular_polygon((xx, yy, 6), 4, fill=(120, 160, 240, 255))
        pd.rounded_rectangle((m, m, cw_ - m, ch_ - m), int(w * 0.05), outline=WHITE, width=4)
        mask = Image.new("L", (cw_, ch_), 0)
        ImageDraw.Draw(mask).rounded_rectangle((3, 3, cw_ - 3, ch_ - 3), int(w * 0.08), fill=255)
        img.paste(pat, (int(x0), int(y0)), mask)
        d.rounded_rectangle((x0, y0, x1, y1), w * 0.09, outline=BLACK, width=5)
        return
    p = os.path.join(ASSETS, "cartas", f"{card['palo']}_{card['n']}.png")
    if os.path.exists(p):
        c = Image.open(p).convert("RGBA").resize((int(w), int(y1 - y0)), Image.LANCZOS)
        box(d, xy, WHITE, r=w * 0.09, border=5, shadow=10)
        img.alpha_composite(c, (int(x0), int(y0)))
        return
    emo, col = SUITS[card["palo"]]
    box(d, xy, (250, 246, 236), r=w * 0.09, border=5, shadow=10)
    fn = title_font(int(w * 0.2))
    d.text((x0 + w * 0.1, y0 + w * 0.06), str(card["n"]), font=fn, fill=col)
    d.text((x1 - w * 0.1, y1 - w * 0.06), str(card["n"]), font=fn, fill=col, anchor="rd")
    draw_suit(img, card["palo"], ((x0 + x1) / 2, (y0 + y1) / 2), int(w * 0.62))

def card_label(card):
    palo = {"botella": "botellas", "copa": "copas", "chapa": "chapas", "pajita": "pajitas"}[card["palo"]]
    color = "roja" if SUITS[card["palo"]][1] != BLACK else "negra"
    return f"{card['n']} de {palo}", color

# ---------------------------------------------------------------- plantillas
def slide_cover(game, s):
    img = base(game)
    d = ImageDraw.Draw(img)
    pill(img, GAMES[game]["name"], W / 2, 190, fill=WHITE, size=38)
    y = 330
    f = fit_font(s["titulo"], title_font, 900, 520, 112, XSCALE, 1.08)
    y = draw_text(img, s["titulo"].upper(), f, (90, y, 990, y + 520), xs=XSCALE, lh=1.08)
    if s.get("subtitulo"):
        y = draw_text(img, s["subtitulo"], body_font(50, 600), (110, y + 30, 970, y + 220), lh=1.25)
    # personaje o emoji grande
    top, bottom = y + 50, 1420
    cy = (top + bottom) / 2
    if not character(img, game, (W / 2, cy), 720, min(560, bottom - top)):
        box(d, (W / 2 - 230, cy - 230, W / 2 + 230, cy + 230), GAMES[game]["soft"], r=230, border=6, shadow=16)
        emoji(img, s.get("emoji", "🍋"), (W / 2, cy), 260)
    if s.get("cta_swipe", True):
        pill(img, s.get("swipe", "Desliza") + "  →", W / 2, 1470, fill=WHITE, size=34)
    footer(img)
    return img

def slide_card(game, s):
    """Carta de SocialDeck / ActionWheel."""
    img = base(game)
    d = ImageDraw.Draw(img)
    pill(img, s["tipo"], W / 2, 190, fill=WHITE, size=40, emo=s.get("emoji"))
    x0, y0, x1, y1 = 110, 340, 970, 1380
    # dos cartas detrás, como en la app
    d.rounded_rectangle((x0 + 26, y0 - 18, x1 + 26, y1 - 18), 30, fill=GAMES[game]["soft"], outline=BLACK, width=5)
    box(d, (x0, y0, x1, y1), GAMES[game]["soft"], r=30, border=6, shadow=16)
    f = fit_font(s["texto"], lambda z: body_font(z, 800), 700, 760, 84, 1.0, 1.2)
    draw_text(img, s["texto"], f, (x0 + 80, y0 + 60, x1 - 80, y1 - 120), lh=1.2, valign="middle")
    if s.get("pie"):
        draw_text(img, s["pie"], body_font(34, 600), (x0 + 60, y1 - 110, x1 - 60, y1 - 40), fill=(0, 0, 0, 170))
    if s.get("pregunta"):
        draw_text(img, s["pregunta"], body_font(42, 700), (100, 1440, 980, 1560))
    footer(img)
    return img

def slide_cta(game, s):
    img = base(game)
    d = ImageDraw.Draw(img)
    y = 300
    f = fit_font(s["titulo"], title_font, 900, 420, 104, XSCALE, 1.08)
    y = draw_text(img, s["titulo"].upper(), f, (90, y, 990, y + 420), xs=XSCALE, lh=1.08)
    y = draw_text(img, s.get("subtitulo", ""), body_font(50, 600), (110, y + 30, 970, y + 240), lh=1.25)
    cy = y + 230
    if not character(img, game, (W / 2, cy), 560, 380):
        emoji(img, s.get("emoji", "🍋"), (W / 2, cy), 190)
    yb = min(max(cy + 240, 1120), 1270)
    box(d, (150, yb, 930, yb + 190), WHITE, r=95, border=6, shadow=14)
    wordmark(img, yb + 58, 58)
    draw_text(img, s.get("donde", "App Store · Google Play · lapreviapp.com"), body_font(38, 700),
              (90, yb + 230, 990, yb + 300))
    footer(img)
    return img

def slide_acierto(game, s):
    """Fase de El Último Acierto: fila de 4 cartas + pregunta + opciones."""
    img = base(game)
    d = ImageDraw.Draw(img)
    pill(img, s["fase"], W / 2, 170, fill=WHITE, size=38)
    cards = s["cartas"]  # lista de 4: None o {n,palo}
    cw, ch, gap = 200, 300, 26
    x = (W - (4 * cw + 3 * gap)) / 2
    for i, c in enumerate(cards):
        yy = 320 if c is None else 300
        playing_card(img, (x, yy, x + cw, yy + ch), c)
        x += cw + gap
    y = 680
    if s.get("resultado"):
        y = draw_text(img, s["resultado"], body_font(44, 700), (100, y, 980, y + 130), lh=1.2) + 20
    else:
        y += 40
    f = fit_font(s["pregunta"], title_font, 880, 260, 96, XSCALE, 1.08)
    y = draw_text(img, s["pregunta"].upper(), f, (100, y, 980, y + 260), xs=XSCALE, lh=1.08) + 40
    opts = s.get("opciones", [])
    colors = s.get("colores_opciones", [WHITE] * len(opts))
    if len(opts) == 2:
        bw, bh = 400, 240
        xs_ = [(W - 2 * bw - 40) / 2, (W - 2 * bw - 40) / 2 + bw + 40]
        for o, c, xx in zip(opts, colors, xs_):
            c = tuple(c)
            box(d, (xx, y, xx + bw, y + bh), c, r=30, border=6, shadow=12)
            fill = WHITE if sum(c) < 400 else BLACK
            draw_text(img, o.upper(), title_font(50), (xx, y, xx + bw, y + bh), fill=fill, xs=XSCALE, valign="middle")
        y += bh
    elif len(opts) == 4:
        bw, bh = 400, 170
        for i, o in enumerate(opts):
            xx = (W - 2 * bw - 40) / 2 + (i % 2) * (bw + 40)
            yy = y + (i // 2) * (bh + 34)
            box(d, (xx, yy, xx + bw, yy + bh), WHITE, r=30, border=6, shadow=12)
            if o.lower() in SUITS:
                draw_suit(img, o.lower(), (xx + 75, yy + bh / 2), 110)
            draw_text(img, o.upper(), title_font(40), (xx + 120, yy, xx + bw - 10, yy + bh), xs=XSCALE, valign="middle", align="left")
        y += 2 * bh + 34
    if s.get("nota"):
        draw_text(img, s["nota"], body_font(40, 600), (100, y + 50, 980, y + 200), lh=1.25)
    footer(img)
    return img

def slide_rules(game, s):
    """Minijuego: nombre + objetivo + pasos."""
    img = base(game)
    d = ImageDraw.Draw(img)
    pill(img, s.get("etiqueta", "MINIJUEGO"), W / 2, 170, fill=WHITE, size=36)
    y = draw_text(img, s["nombre"].upper(), fit_font(s["nombre"].upper(), title_font, 900, 230, 92, XSCALE, 1.05),
                  (90, 300, 990, 530), xs=XSCALE, lh=1.05)
    y = draw_text(img, s["objetivo"], body_font(42, 600), (110, y + 10, 970, y + 160), lh=1.25) + 30
    x0, x1 = 90, 990
    pasos = s["pasos"]
    fb = body_font(40, 600)
    # calcular alto del panel
    inner = []
    for i, p in enumerate(pasos):
        inner.append(wrap(p, fb, x1 - x0 - 190))
    hpanel = sum(len(l) * 52 + 40 for l in inner) + 60
    box(d, (x0, y, x1, y + hpanel), WHITE, r=36, border=6, shadow=14)
    yy = y + 40
    for i, lines in enumerate(inner):
        d.ellipse((x0 + 40, yy, x0 + 120, yy + 80), fill=GAMES[game]["bg"], outline=BLACK, width=5)
        draw_text(img, str(i + 1), title_font(44), (x0 + 40, yy, x0 + 120, yy + 80), valign="middle")
        ty = yy + 6
        for ln in lines:
            img.alpha_composite(render_line(ln, fb, BLACK), (x0 + 150, int(ty)))
            ty += 52
        yy += max(len(lines) * 52, 80) + 40
    y = y + hpanel + 50
    if s.get("ejemplo"):
        draw_text(img, s["ejemplo"], body_font(40, 700), (110, y, 970, y + 200), lh=1.25)
    footer(img)
    return img

ROULETTE = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
CAT_COLORS = {"RETOS": (255, 179, 125), "GUERRA": (255, 239, 150), "PICANTE": (200, 125, 205), "BEBER": (110, 136, 249)}

def slide_ruleta(game, s):
    """ActionWheel: ruleta numerada con el color de la categoría + resultado como en la app."""
    import math
    img = base(game)
    cat = s["categoria"].upper()
    ccol = CAT_COLORS[cat]
    n = s["numero"]
    pill(img, s.get("tirada", "TIRADA"), W / 2, 150, fill=WHITE, size=34)
    # ruleta
    R, cx, cy = 380, W / 2, 660
    SS = 2
    wh = Image.new("RGBA", ((R * 2 + 40) * SS, (R * 2 + 40) * SS), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wh)
    c0 = (R + 20) * SS
    k = ROULETTE.index(n)
    seg = 360 / len(ROULETTE)
    wd.ellipse((c0 - R * SS - 12 * SS, c0 - R * SS - 12 * SS, c0 + R * SS + 12 * SS, c0 + R * SS + 12 * SS), fill=BLACK)
    fnum = title_font(30 * SS)
    for i, num in enumerate(ROULETTE):
        # el número ganador queda arriba (-90º)
        a0 = -90 - seg / 2 + (i - k) * seg
        fill = ccol if i % 2 == 0 else BLACK
        if num == 0:
            fill = WHITE
        wd.pieslice((c0 - R * SS, c0 - R * SS, c0 + R * SS, c0 + R * SS), a0, a0 + seg, fill=fill, outline=BLACK, width=2 * SS)
    for i, num in enumerate(ROULETTE):
        a = math.radians(-90 + (i - k) * seg)
        tx, ty = c0 + math.cos(a) * R * 0.86 * SS, c0 + math.sin(a) * R * 0.86 * SS
        t = Image.new("RGBA", (90 * SS, 50 * SS), (0, 0, 0, 0))
        fill = BLACK if (i % 2 == 0 or num == 0) else WHITE
        ImageDraw.Draw(t).text((45 * SS, 25 * SS), str(num), font=fnum, fill=fill, anchor="mm")
        t = t.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC, expand=True)
        wh.alpha_composite(t, (int(tx - t.width / 2), int(ty - t.height / 2)))
    # centro con la mascota
    wd.ellipse((c0 - 190 * SS, c0 - 190 * SS, c0 + 190 * SS, c0 + 190 * SS), fill=GAMES[game]["soft"], outline=BLACK, width=8 * SS)
    wh = wh.resize((wh.width // SS, wh.height // SS), Image.LANCZOS)
    img.alpha_composite(wh, (int(cx - wh.width / 2), int(cy - wh.height / 2)))
    character(img, game, (cx, cy + 10), 300, 300)
    # puntero
    d = ImageDraw.Draw(img)
    py = cy - R - 30
    d.polygon([(cx - 42, py - 30), (cx + 42, py - 30), (cx, py + 50)], fill=BLACK)
    d.polygon([(cx - 28, py - 22), (cx + 28, py - 22), (cx, py + 30)], fill=WHITE)
    # panel resultado (como el pop-up de la app)
    y0 = cy + R + 60
    x0, x1 = 90, 990
    ft = body_font(50, 700)
    lines = wrap(s["texto"], ft, x1 - x0 - 100)
    hp = 230 + len(lines) * 62
    box(d, (x0, y0, x1, y0 + hp), GAMES[game]["soft"], r=36, border=6, shadow=14)
    draw_text(img, f"HA CAÍDO EN {cat}", title_font(30), (x0, y0 + 34, x1, y0 + 80), xs=XSCALE)
    d.rounded_rectangle((W / 2 - 170, y0 + 88, W / 2 + 170, y0 + 168), 40, fill=ccol, outline=BLACK, width=5)
    draw_text(img, f"NÚMERO {n}", title_font(40), (x0, y0 + 88, x1, y0 + 168), xs=XSCALE, valign="middle")
    draw_text(img, s["texto"], ft, (x0 + 50, y0 + 195, x1 - 50, y0 + hp), lh=1.24)
    footer(img)
    return img

TEMPLATES = {"ruleta": slide_ruleta, "portada": slide_cover, "carta": slide_card, "cta": slide_cta,
             "acierto": slide_acierto, "reglas": slide_rules}

def build(path):
    post = json.load(open(path, encoding="utf-8"))
    out = os.path.join(BASE, "out", post["id"])
    os.makedirs(out, exist_ok=True)
    files = []
    for i, s in enumerate(post["slides"], 1):
        img = TEMPLATES[s["plantilla"]](post["juego"], s)
        fn = os.path.join(out, f"{i:02d}.png")
        img.convert("RGB").save(fn, optimize=True)
        files.append(fn)
    # texto del post
    with open(os.path.join(out, "descripcion.txt"), "w", encoding="utf-8") as fh:
        fh.write(post.get("descripcion", ""))
    return files

if __name__ == "__main__":
    for p in sys.argv[1:]:
        for f in build(p):
            print(f)
