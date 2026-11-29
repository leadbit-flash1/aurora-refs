"""widen_bg.py <original 768x1344.png> <outpaint output 864x1152.png> <out.png>

Builds a panorama background from one Outpaint run of the Qwen Space
(Edit Image (1 Ref) + LoRA "Outpaint", aspect "Portrait 3:4 (864x1152)").
The Space shrinks the picture to fit 72% of the canvas and centres it on gray;
the model fills the gray. Here: crop the rows the picture occupied, scale them
back up to 1344 high (result ~1424x1344), and paste the full-res original
over the centre with a soft edge so only the new side areas are upscaled."""
import sys
import numpy as np
from PIL import Image

KEEP = 0.72        # same as _gray_outpaint_canvas() in the Space
FEATHER = 24       # px of soft blend at the original's left/right edges

def placed_box(src_w, src_h, out_w, out_h):
    im = Image.new("RGB", (src_w, src_h))
    im.thumbnail((max(32, int(out_w * KEEP)), max(32, int(out_h * KEEP))), Image.Resampling.LANCZOS)
    w, h = im.size
    return (out_w - w) // 2, (out_h - h) // 2, w, h

def widen(orig, out):
    ox, oy, w, h = placed_box(orig.width, orig.height, out.width, out.height)
    k = orig.height / h
    band = out.crop((0, oy, out.width, oy + h))
    wide = band.resize((round(out.width * k), orig.height), Image.Resampling.LANCZOS)
    x0 = round(ox * k)
    a = np.ones(orig.size[::-1], np.float32)
    ramp = np.clip(np.arange(orig.width) / FEATHER, 0, 1)
    a *= np.minimum(ramp, ramp[::-1])[None, :]
    mask = Image.fromarray((a * 255).astype(np.uint8), "L")
    wide.paste(orig, (x0, 0), mask)
    return wide

if __name__ == "__main__":
    orig = Image.open(sys.argv[1]).convert("RGB")
    out = Image.open(sys.argv[2]).convert("RGB")
    res = widen(orig, out)
    res.save(sys.argv[3])
    print(sys.argv[3], res.size)
