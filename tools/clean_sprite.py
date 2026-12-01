# usage: clean_sprite.py sprite.png [--edge N] [--shadow FRAC]
# keeps the largest opaque blob, strips orange-background fringe within N px of the edge,
# and (with --shadow) removes orange cast shadow in the bottom FRAC of the sprite.
import sys, numpy as np, cv2
from PIL import Image
p = sys.argv[1]; arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
edge, shadow = int(arg('--edge', 0)), arg('--shadow', 0)
a = np.array(Image.open(p).convert('RGBA'))
hsv = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(int)
orange = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 22) & (hsv[..., 1] > 110) & (hsv[..., 2] > 110)
if edge:
    solid = (a[..., 3] > 0).astype(np.uint8)
    inner = cv2.erode(solid, np.ones((2 * edge + 1,) * 2, np.uint8))
    a[..., 3][orange & (inner == 0)] = 0
if shadow:
    H = a.shape[0]; ys = np.arange(H)[:, None] > H * (1 - shadow)
    a[..., 3][(hsv[..., 0] >= 5) & (hsv[..., 0] <= 25) & (hsv[..., 1] > 120) & (hsv[..., 2] > 90) & ys] = 0
n, lab, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8), connectivity=8)
if n > 1:
    keep = 1 + np.argmax(st[1:, 4]); a[..., 3][(lab != keep) & (lab != 0)] = 0
Image.fromarray(a).save(p, optimize=True); print(p, 'cleaned')
