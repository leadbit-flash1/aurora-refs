# usage: key_flood.py src.png out.png [--vmin 175] [--tol N]  (--tol: bg = within N of the border colour per channel) [--noholes]  (--noholes: enclosed holes only if flat background colour, for skin close to the bg colour)
# Cut-out for textured / shadowed orange backgrounds: orange-ish regions connected to the border are
# background, plus big enclosed orange holes (gaps between chair slats, arms); small ones (gold buttons) stay.
import sys, numpy as np, cv2
from PIL import Image
vmin = int(sys.argv[sys.argv.index('--vmin') + 1]) if '--vmin' in sys.argv else 175
rgb = np.array(Image.open(sys.argv[1]).convert('RGB'))
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(int)
bgish = ((hsv[..., 0] >= 4) & (hsv[..., 0] <= 26) & (hsv[..., 1] > 165) & (hsv[..., 2] > vmin)).astype(np.uint8)
if '--tol' in sys.argv:  # tight RGB distance to the border colour: for skin/props close to the bg colour
    tol = int(sys.argv[sys.argv.index('--tol') + 1])
    edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    bgish = (np.abs(rgb.astype(int) - np.median(edge, 0)).max(-1) < tol).astype(np.uint8)
bgish = cv2.morphologyEx(bgish, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(bgish, connectivity=4)
H, W = bgish.shape; bg = np.zeros_like(bgish)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
ref = np.median(rgb[np.isin(lab, list(border - {0}))], axis=0)  # background colour
for i in range(1, n):
    if i in border: bg[lab == i] = 1
    elif st[i, 4] > 900:
        px = rgb[lab == i].astype(float)  # --noholes: keep holes unless they are flat background (skin has shading)
        if np.abs(px.mean(0) - ref).max() < 35 and ('--noholes' not in sys.argv or (np.abs(px - ref).max(1) < 20).mean() > 0.8): bg[lab == i] = 1
fg = (1 - bg).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
fg = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
fg = cv2.erode(fg, np.ones((3, 3), np.uint8))
alpha = cv2.GaussianBlur(fg.astype(np.float32) * 255, (3, 3), 0)
# despill: pull orange out of the 3 px rim
rim = (cv2.dilate(bg, np.ones((7, 7), np.uint8)) > 0) & (fg > 0)
out = rgb.astype(float); r, g, b = out[..., 0], out[..., 1], out[..., 2]
m = rim & (r > g) & (g > b)
gray = (r + g + b) / 3; out[m] = (out[m] * 0.3 + gray[m, None] * 0.7) * 0.6
Image.fromarray(np.dstack([out.clip(0, 255), alpha]).astype(np.uint8)).save(sys.argv[2]); print(sys.argv[2])
