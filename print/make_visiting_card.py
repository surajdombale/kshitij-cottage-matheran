# Makes the two-sided visiting card for Kshitij Cottage (3.5 x 2 in, 300 dpi).
# Needs: pip install segno pillow   (Windows fonts Georgia, Segoe UI, Nirmala UI)
# Usage: python print/make_visiting_card.py <folder-with-segno-or-.> print <site-url>
# Outputs: visiting-card-front.png / -back.png (trimmed, for WhatsApp/preview),
#          visiting-card-print.pdf (2 pages with 3 mm bleed, for the printer), site-qr.png
# For the real launch, use the owners' domain as <site-url> and reprint.
import sys, os, math, subprocess
sys.path.insert(0, sys.argv[1])
import segno
from PIL import Image, ImageDraw, ImageFont

out, url = sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)

# Site palette
PARCH, SAND, GREEN, DEEP, LAT, TEAK, INK = '#F8F1E7', '#EFE3D1', '#2C4426', '#1F311B', '#B5482A', '#5B3A29', '#2B241E'
LAT_LIGHT = '#F0B89F'

# Business details (from the brief: confirm phone and address before a real print run)
PHONE = '+91 94224 04754'
ADDRESS = ['Behind Ganesh Mandir, Aman Lodge,', 'Indira Gandhi Nagar, Matheran,', 'Maharashtra 410102']

DPI = 300
BLEED = 36                       # 3 mm at 300 dpi
TW, TH = 1050, 600               # trimmed 3.5 x 2 in
W, H = TW + 2 * BLEED, TH + 2 * BLEED
F = 'C:/Windows/Fonts/'
def font(name, size, index=0): return ImageFont.truetype(F + name, size, index=index)

def text_w(d, s, f, spacing=0):
    return sum(d.textlength(c, font=f) for c in s) + spacing * (len(s) - 1) if spacing else d.textlength(s, font=f)

def draw_text(d, xy, s, f, fill, spacing=0, anchor_center=False):
    x, y = xy
    if anchor_center: x -= text_w(d, s, f, spacing) / 2
    if not spacing:
        d.text((x, y), s, font=f, fill=fill); return
    for c in s:
        d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + spacing

def tile_edge(d, y, colour, r=13, step=30):
    # Mangalore-tile eave: a row of half-circle scallops hanging from y
    for x in range(-step, W + step, step):
        d.pieslice([x, y - r, x + 2 * r, y + r], 0, 180, fill=colour)

def house_icon(d, cx, cy, s, box, line):
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], radius=s * 0.28, fill=box)
    k = s / 12
    w = max(3, round(1.9 * k))
    d.line([(cx - 9 * k, cy - .5 * k), (cx, cy - 8 * k), (cx + 9 * k, cy - .5 * k)], fill=line, width=w, joint='curve')
    d.line([(cx - 6.5 * k, cy - 2 * k), (cx - 6.5 * k, cy + 7.5 * k), (cx + 6.5 * k, cy + 7.5 * k), (cx + 6.5 * k, cy - 2 * k)], fill=line, width=w, joint='curve')
    d.line([(cx - 2 * k, cy + 7.5 * k), (cx - 2 * k, cy + 2.5 * k), (cx + 2 * k, cy + 2.5 * k), (cx + 2 * k, cy + 7.5 * k)], fill=line, width=w, joint='curve')

def ridge(img, base, amp, freq, phase, colour):
    # Sahyadri ridge silhouette
    d = ImageDraw.Draw(img)
    pts = [(x, base - amp * (0.55 * math.sin(x / freq + phase) + 0.45 * math.sin(x / (freq * .43) + phase * 2))) for x in range(0, W + 1, 6)]
    d.polygon(pts + [(W, H), (0, H)], fill=colour)

# ---------------- Front ----------------
front = Image.new('RGB', (W, H), GREEN)
d = ImageDraw.Draw(front)
ridge(front, H - 118, 22, 90, 0.4, '#355330')
ridge(front, H - 70, 18, 70, 2.1, DEEP)
# terracotta eave along the top: solid in the bleed, scallops hanging just inside the trim
d.rectangle([0, 0, W, BLEED + 4], fill=LAT)
tile_edge(d, BLEED + 4, LAT)

cx = W / 2
house_icon(d, cx, BLEED + 118, 40, PARCH, GREEN)
draw_text(d, (cx, BLEED + 176), 'Kshitij Cottage', font('georgiab.ttf', 86), PARCH, anchor_center=True)
# Marathi line: Pillow here cannot shape Devanagari (no raqm), so Windows draws it (src/devanagari.ps1, text in src/devanagari.txt)
here = os.path.dirname(os.path.abspath(__file__))
dev_png = os.path.join(here, 'src', 'devanagari.png')
subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(here, 'src', 'devanagari.ps1'),
                '-Out', dev_png, '-Size', '64', '-Hex', LAT_LIGHT[1:]], check=True)
dev = Image.open(dev_png); dev = dev.crop(dev.getbbox())
dev = dev.resize((round(dev.width * 46 / dev.height), 46), Image.LANCZOS)
front.paste(dev, (round(cx - dev.width / 2), BLEED + 284), dev)
draw_text(d, (cx, BLEED + 340), 'HOMESTAY & FAMILY ROOMS', font('seguisb.ttf', 27), '#DDE6D3', spacing=6, anchor_center=True)
draw_text(d, (cx, BLEED + 388), '“Feel love with nature”', font('georgiai.ttf', 34), PARCH, anchor_center=True)

# ---------------- Back ----------------
segno.make(url, error='q', micro=False).save(os.path.join(out, 'site-qr.png'), scale=20, border=2, dark=INK, light='#ffffff')
back = Image.new('RGB', (W, H), PARCH)
d = ImageDraw.Draw(back)
d.rectangle([0, 0, W, BLEED + 4], fill=GREEN)
tile_edge(d, BLEED + 4, GREEN)

L = BLEED + 62
y = BLEED + 58
draw_text(d, (L, y), 'Kshitij Cottage', font('georgiab.ttf', 46), GREEN)
draw_text(d, (L, y + 62), 'MATHERAN · HOMESTAY', font('seguisb.ttf', 20), TEAK, spacing=4)
d.line([(L, y + 104), (L + 120, y + 104)], fill=LAT, width=4)

lab, val = font('seguisb.ttf', 22), font('segoeui.ttf', 30)
def row(y, label, value, vfont=val):
    draw_text(d, (L, y), label, lab, LAT, spacing=2)
    draw_text(d, (L, y + 28), value, vfont, INK)
row(y + 130, 'CALL / WHATSAPP', PHONE, font('seguisb.ttf', 34))
draw_text(d, (L, y + 222), 'ADDRESS', lab, LAT, spacing=2)
af = font('segoeui.ttf', 24)
for i, line in enumerate(ADDRESS):
    draw_text(d, (L, y + 252 + i * 31), line, af, INK)

# QR panel on the right
q = 300
qimg = Image.open(os.path.join(out, 'site-qr.png')).convert('RGB').resize((q, q), Image.NEAREST)
qx = W - BLEED - 62 - q; qy = BLEED + 72
d.rounded_rectangle([qx - 18, qy - 18, qx + q + 18, qy + q + 18], radius=22, fill='#ffffff', outline=TEAK, width=3)
back.paste(qimg, (qx, qy))
draw_text(d, (qx + q / 2, qy + q + 30), 'Scan for rooms & photos', font('seguisb.ttf', 23), GREEN, anchor_center=True)

# bottom strip
d.rectangle([0, H - BLEED - 62, W, H], fill=GREEN)
draw_text(d, (W / 2, H - BLEED - 49), 'Book direct with the owners  ·  no booking-app fees', font('seguisb.ttf', 24), PARCH, anchor_center=True)

# ---------------- Save ----------------
trim = (BLEED, BLEED, W - BLEED, H - BLEED)
front.crop(trim).save(os.path.join(out, 'visiting-card-front.png'), dpi=(DPI, DPI))
back.crop(trim).save(os.path.join(out, 'visiting-card-back.png'), dpi=(DPI, DPI))
front.save(os.path.join(out, 'visiting-card-print.pdf'), resolution=DPI, save_all=True, append_images=[back])
print('saved', sorted(os.listdir(out)))
