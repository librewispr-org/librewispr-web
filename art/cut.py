"""gnu.webp for the front page: python cut.py mascot.png. The gnu alone: without the drawn shadow (a polygon around the tail says what stays) and without the sound waves."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
a = np.array(Image.open(sys.argv[1]).convert("RGBA")); H, W = a.shape[:2]; k = W / 900; s = 600 / 1400
yy, xx = np.mgrid[0:H, 0:W] / k; gold = (np.abs(a[..., :3].astype(int) - [242, 185, 59]).max(2) < 40) & (a[..., 3] > 0) & (xx < 438) & (yy > 184) & (yy < 330)  # the sound waves and their outline
a[np.array(Image.fromarray((gold * 255).astype("uint8")).filter(ImageFilter.MaxFilter(2 * round(3 * k) + 1))) > 0, 3] = 0
P = [(700, 330), (738, 330), (752, 372), (772, 395), (800, 402), (836, 391), (880, 372), (940, 350), (1008, 335), (1030, 353), (1050, 381), (1072, 399), (1105, 407), (1160, 409), (1212, 406), (1245, 397), (1274, 381), (1270, 360), (1300, 330), (1300, 0), (0, 0), (0, 330)]
m = Image.new("L", (W * 2, H * 2), 0); ImageDraw.Draw(m).polygon([((300 + x * s) * k * 2, (560 + y * s) * k * 2) for x, y in P], fill=255)
m = np.array(m.resize((W, H), Image.LANCZOS)); y = np.arange(H)[:, None] / k
keep = np.where(y < 561, 255, m); a[..., 3] = np.minimum(a[..., 3], keep)
im = Image.fromarray(a); box = Image.fromarray(((a[..., 3] > 60) & (np.mgrid[0:H, 0:W][1] > 300 * k)).astype("uint8") * 255).getbbox(); im = im.crop(box); print([round(v / k) for v in box], im.size)
im.save("gnu.png"); im.resize((1000, round(1000 * im.height / im.width)), Image.LANCZOS).save("gnu.webp", quality=88, method=6)
