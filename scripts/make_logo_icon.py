#!/usr/bin/env python3
"""
يرسم شعار ∞ المضيء (نفس مسار شعار الانترو #splash) وينتج أيقونات الويب وأندرويد.

القاعدة: الشعار داخل هامش أمان كافٍ حتى لا يُشطف بأي قناع (سكويركل سامسونج، دائري، مربع مدوّر).
  - أيقونة مستقلة (legacy / web): الشعار ≈ 58–62% من اللوحة (هامش ≈ 19–21% لكل طرف)
  - Adaptive foreground (108dp): الشعار ≈ 44–48% من اللوحة (هامش ≈ 26–28% لكل طرف)
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ---- هندسة شعار الانترو كما هي في index.html (#splash .spInf) ----
SEGMENTS = [
    ((100, 60), (100, 18), (160, 18), (160, 60)),
    ((160, 60), (160, 102), (100, 102), (100, 60)),
    ((100, 60), (100, 18), (40, 18), (40, 60)),
    ((40, 60), (40, 102), (100, 102), (100, 60)),
]

STROKE_RATIO = 0.088        # سماكة القلم كنسبة من عرض الشعار الكلي
NAVY = (0x00, 0x22, 0x4B)   # #00224B
NAVY_2 = (0x0B, 0x3C, 0x7A)  # #0B3C7A
CYAN = (0x7F, 0xB2, 0xE5)   # #7FB2E5
GOLD = (0xF0, 0xE1, 0xC4)   # #F0E1C4
BLUE = (0x38, 0x75, 0xB0)   # #3875B0
ICE = (0xDE, 0xEE, 0xFF)
WHITE = (255, 255, 255)


def sample_path(n_per_seg=900):
    pts = []
    for (p0, c1, c2, p1) in SEGMENTS:
        for i in range(n_per_seg):
            t = i / n_per_seg
            mt = 1 - t
            x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * c1[0] + 3 * mt * (t ** 2) * c2[0] + (t ** 3) * p1[0]
            y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * c1[1] + 3 * mt * (t ** 2) * c2[1] + (t ** 3) * p1[1]
            pts.append((x, y))
    pts.append(pts[0])
    return np.array(pts, dtype=np.float64)


def resample(pts, step):
    """إعادة توزيع النقاط بمسافة متساوية تقريبًا (لتغطية القلم بلا فجوات)"""
    d = np.sqrt(((np.diff(pts, axis=0)) ** 2).sum(axis=1))
    s = np.concatenate([[0], np.cumsum(d)])
    total = s[-1]
    n = max(2, int(total / step) + 1)
    target = np.linspace(0, total, n)
    x = np.interp(target, s, pts[:, 0])
    y = np.interp(target, s, pts[:, 1])
    return np.stack([x, y], axis=1)


def lerp_stops(t, stops):
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), dtype=np.float32)
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        m = (t >= p0) & (t <= p1)
        if not m.any():
            continue
        k = ((t[m] - p0) / max(p1 - p0, 1e-9))[:, None]
        out[m] = np.array(c0, dtype=np.float32) * (1 - k) + np.array(c1, dtype=np.float32) * k
    out[t <= stops[0][0]] = np.array(stops[0][1], dtype=np.float32)
    out[t >= stops[-1][0]] = np.array(stops[-1][1], dtype=np.float32)
    return out


def background(size, center=(0.5, 0.45), spread=0.80):
    """تدرّج شعاعي هادئ: #0B3C7A في قلب اللوحة → #00224B عند الأطراف"""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / (size - 1)
    d = np.sqrt((x - center[0]) ** 2 + (y - center[1]) ** 2) / spread
    k = np.clip(d, 0, 1) ** 1.4
    a = np.array(NAVY_2, dtype=np.float32)
    b = np.array(NAVY, dtype=np.float32)
    img = a[None, None, :] * (1 - k[..., None]) + b[None, None, :] * k[..., None]
    return img


def stroke_mask(size, pts, width_px):
    """القلم يُرسم كسلسلة دوائر متداخلة (اتحاد) — لا خطوط مسنّنة ولا فجوات"""
    ss = 6
    big = Image.new('L', (size * ss, size * ss), 0)
    d = ImageDraw.Draw(big)
    r = width_px * ss / 2.0
    uni = resample(pts, step=max(0.7, r * 0.06))
    bb = [r, r, r, r]
    for (px, py) in uni:
        cx, cy = px * ss, py * ss
        d.ellipse([cx - bb[0], cy - bb[1], cx + bb[2], cy + bb[3]], fill=255)
    big = big.filter(ImageFilter.GaussianBlur(ss * 0.45))
    return big.resize((size, size), Image.LANCZOS)


def glow_under(rgba, mask, size, radius, color, strength):
    a = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(0.5, radius))), dtype=np.float32) / 255.0
    a = a * strength
    col = np.array(color, dtype=np.float32)
    rgba[..., :3] = rgba[..., :3] * (1 - a[..., None]) + col[None, None, :] * a[..., None]
    return rgba


def render(size, ratio, with_bg=True, glow=True, gloss=True, circle=False):
    s = size
    model = sample_path()
    x0, x1 = model[:, 0].min(), model[:, 0].max()
    y0, y1 = model[:, 1].min(), model[:, 1].max()
    cw, ch = x1 - x0, y1 - y0

    outer_w = ratio * s
    stroke_px = STROKE_RATIO * outer_w
    scale = (outer_w - stroke_px) / cw
    stroke_px = float(STROKE_RATIO * (cw * scale + stroke_px))

    cx, cy = s / 2.0, s / 2.0
    pts = np.empty_like(model)
    pts[:, 0] = cx + (model[:, 0] - (x0 + cw / 2)) * scale
    pts[:, 1] = cy + (model[:, 1] - (y0 + ch / 2)) * scale

    mask = stroke_mask(s, pts, stroke_px)
    mf = np.asarray(mask, dtype=np.float32) / 255.0

    bg = background(s) if with_bg else np.zeros((s, s, 3), dtype=np.float32)
    alpha0 = 255.0 if with_bg else 0.0
    rgba = np.dstack([bg, np.full((s, s), alpha0, dtype=np.float32)])

    if glow:
        for radius, color, strength in ((s * 0.030, CYAN, 0.55),
                                        (s * 0.075, CYAN, 0.28),
                                        (s * 0.013, GOLD, 0.40)):
            rgba = glow_under(rgba, mask, s, radius, color, strength)

    # تدرّج القلم على قطر الشعار (سماوي ← جليدي ← ذهبي ← سماوي ← أزرق) كما في #splash
    px0, px1 = pts[:, 0].min(), pts[:, 0].max()
    py0, py1 = pts[:, 1].min(), pts[:, 1].max()
    xs = (np.arange(s, dtype=np.float32)[None, :] - px0) / max(px1 - px0, 1)
    ys = (np.arange(s, dtype=np.float32)[:, None] - py0) / max(py1 - py0, 1)
    t = np.clip(0.52 * xs + 0.48 * ys, 0, 1)
    grad = lerp_stops(t, [(0.00, CYAN), (0.26, (0xC2, 0xDC, 0xF5)), (0.55, GOLD), (0.78, CYAN), (1.00, BLUE)])

    rgba[..., :3] = rgba[..., :3] * (1 - mf[..., None]) + grad * mf[..., None]
    rgba[..., 3] = np.maximum(rgba[..., 3], mf * 255.0)

    if gloss:
        # حافة داخلية أغمق قليلًا + لمعة أعلى اليسار (نفس إحساس شعار الانترو)
        inner = np.asarray(mask.filter(ImageFilter.GaussianBlur(stroke_px * 0.16)), dtype=np.float32) / 255.0
        rim = np.clip(mf - inner * 0.92, 0, 1) * 0.35
        rgba[..., :3] = rgba[..., :3] * (1 - rim[..., None]) + np.array(BLUE, dtype=np.float32) * rim[..., None]

        shifted = mask.transform(mask.size, Image.AFFINE,
                                 (1, 0, stroke_px * 0.38, 0, 1, stroke_px * 0.38), resample=Image.BILINEAR)
        sh = np.asarray(shifted, dtype=np.float32) / 255.0
        hl = np.clip(mf * (1 - sh), 0, 1) * 0.42
        hl = np.asarray(Image.fromarray((hl * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(max(0.5, stroke_px * 0.13))), dtype=np.float32) / 255.0
        yy = np.linspace(0, 1, s, dtype=np.float32)[:, None]
        hl = hl * np.clip(1.10 - yy, 0.10, 1.0)
        rgba[..., :3] = rgba[..., :3] * (1 - hl[..., None]) + np.array(ICE, dtype=np.float32) * hl[..., None]

    if circle:
        yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
        r = np.sqrt((xx - (s - 1) / 2) ** 2 + (yy - (s - 1) / 2) ** 2)
        alpha = np.clip((s / 2 - 0.5 - r) / max(1.0, s * 0.0035), 0, 1)
        rgba[..., 3] = rgba[..., 3] * alpha

    # كسر التدرّج بحبيبات خفيفة جدًا (يمنع ظهور خطوط الـ8-bit)
    rng = np.random.default_rng(7)
    rgba[..., :3] += rng.uniform(-0.9, 0.9, (s, s, 1)).astype(np.float32)

    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA')


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)
    print(f'{path}  {img.size[0]}x{img.size[1]}  {os.path.getsize(path)/1024:.1f} KB')


if __name__ == '__main__':
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ICONS = os.path.join(ROOT, 'icons')
    RES = os.path.join(ROOT, 'android', 'app', 'src', 'main', 'res')

    master = render(1024, 0.60)
    save(master, os.path.join(ICONS, 'icon-1024.png'))
    save(master.resize((512, 512), Image.LANCZOS), os.path.join(ICONS, 'icon-512.png'))
    save(master.resize((192, 192), Image.LANCZOS), os.path.join(ICONS, 'icon-192.png'))

    web = render(1024, 0.70)
    save(web.resize((256, 256), Image.LANCZOS), os.path.join(ICONS, 'mark-256.png'))
    save(web.resize((64, 64), Image.LANCZOS), os.path.join(ICONS, 'favicon-64.png'))

    DENS = {'mdpi': 1.0, 'hdpi': 1.5, 'xhdpi': 2.0, 'xxhdpi': 3.0, 'xxxhdpi': 4.0}
    legacy = render(1024, 0.60)
    round_ = render(1024, 0.60, circle=True)
    fore = render(1024, 0.46, with_bg=False)          # 108dp: شعار 46% وهامش 27% لكل طرف
    bgonly = Image.fromarray(np.clip(background(1024), 0, 255).astype(np.uint8), 'RGB').convert('RGBA')

    for name, mult in DENS.items():
        d = os.path.join(RES, f'mipmap-{name}')
        os.makedirs(d, exist_ok=True)
        px = int(round(48 * mult))
        save(legacy.resize((px, px), Image.LANCZOS), os.path.join(d, 'ic_launcher.png'))
        save(round_.resize((px, px), Image.LANCZOS), os.path.join(d, 'ic_launcher_round.png'))
        fpx = int(round(108 * mult))
        save(fore.resize((fpx, fpx), Image.LANCZOS), os.path.join(d, 'ic_launcher_foreground.png'))
        save(bgonly.resize((fpx, fpx), Image.LANCZOS), os.path.join(d, 'ic_launcher_background.png'))
