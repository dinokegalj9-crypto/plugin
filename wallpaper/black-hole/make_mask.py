"""Builds the motion mask for the black-hole wallpaper.
Usage: python3 make_mask.py <image 32:9> <out mask.png>
R = accretion disk (front band)   G = lensed arc above the shadow
B = lensed ring below the shadow  A = stars (twinkle)
Geometry is given in normalised units of the 32:9 frame (x: 0..1, y: 0..1)."""
import sys, numpy as np
from PIL import Image, ImageFilter
src = Image.open(sys.argv[1]).convert('RGB')
OW, OH = 3840, 1080                       # mask resolution
img = src.resize((OW, OH), Image.LANCZOS)
a = np.asarray(img).astype(np.float32) / 255.
L = a.mean(-1)
ys = (np.arange(OH)[:, None] + 0.5) / OH
xs = (np.arange(OW)[None, :] + 0.5) / OW
CX, CY = 0.5784, 0.5161                   # shadow centre
RING = 0.2612                             # photon ring radius (in frame-height units)
SLOPE = -0.0867 * (OW / OH) / (OW / OH)   # disk centre-line slope in pixel space
ASP = OW / OH
px, py = xs * ASP, ys                     # aspect-correct coordinates
dx, dy = px - CX * ASP, py - CY
d = np.sqrt(dx * dx + dy * dy)
line = 0.5371 + (xs - CX) * ASP * -0.0867  # disk centre line (y) as a function of x
off = py - line
blur = lambda m, r: np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255.
ss = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
bright = blur(np.clip((L - 0.05) / 0.25, 0, 1), 8)            # smooth gate: no tearing between streaks
shadow = (d < RING * 0.93).astype(np.float32)
planet = (np.sqrt((px - 0.0769 * ASP) ** 2 + (py - 0.4834) ** 2) < 0.118).astype(np.float32)
half = 0.055 + 0.05 * np.exp(-((xs - 0.40) / 0.25) ** 2)      # disk band half-thickness
band = np.clip(1 - np.abs(off) / half, 0, 1) ** 0.6
ringzone = ss(RING * 0.94, RING * 1.04, d)
upper = ss(-0.012, -0.075, off) * ss(0.64, 0.50, d) * ringzone
lower = ss(0.035, 0.11, off) * ss(0.47, 0.38, d) * ringzone
disk = band * (1 - 0.6 * upper) * (1 - 0.6 * lower)
keep = 1 - np.clip(blur(np.maximum(shadow, planet), 4) * 1.5, 0, 1)
disk, upper, lower = (blur(m * bright, 6) * keep for m in (disk, upper, lower))
hp = np.clip((L - blur(L, 3) - 0.05) * 6, 0, 1) * (1 - np.clip(disk + upper + lower, 0, 1)) * keep
out = np.stack([disk, upper, lower, hp], -1)
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGBA').save(sys.argv[2])
if len(sys.argv) > 3:
    prev = Image.fromarray((np.clip(np.stack([disk, upper, lower], -1), 0, 1) * 255).astype(np.uint8))
    Image.blend(img, prev, 0.6).resize((1920, 540)).save(sys.argv[3])
