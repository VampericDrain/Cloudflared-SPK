#!/usr/bin/env python3
"""Generate original package icons; Pillow required only to regenerate."""
from pathlib import Path
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parents[1] / "packaging/icons"
out.mkdir(exist_ok=True)
im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
d.rounded_rectangle((40, 40, 984, 984), radius=208, fill="#20252e", outline="#383f49", width=18)
d.ellipse((150, 250, 874, 774), outline="#59616e", width=16)
d.ellipse((220, 165, 804, 859), outline="#3c4654", width=12)
for x,y in [(183,384),(841,640),(512,165)]:
    d.ellipse((x-24,y-24,x+24,y+24),fill="#ffb15a")
# Original geometric cloud, intentionally not Cloudflare's trademark.
d.ellipse((226, 378, 514, 666), fill="#ff9c45")
d.ellipse((373, 269, 694, 590), fill="#ff9c45")
d.ellipse((578, 414, 803, 639), fill="#ff9c45")
d.rounded_rectangle((226, 482, 803, 670), radius=90, fill="#ff9c45")
shield=[(512,470),(667,526),(646,678),(600,750),(512,808),(424,750),(378,678),(357,526)]
d.polygon(shield,fill="#f5f7fa",outline="#20252e",width=14)
d.rounded_rectangle((454,584,570,692),radius=20,fill="#20252e")
d.arc((470,531,554,624),180,360,fill="#20252e",width=24)
for size,name in [(64,"PACKAGE_ICON.PNG"),(256,"PACKAGE_ICON_256.PNG")]:
    im.resize((size,size),Image.Resampling.LANCZOS).save(out/name)
