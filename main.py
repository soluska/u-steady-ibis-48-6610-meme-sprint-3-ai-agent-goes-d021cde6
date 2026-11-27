import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
img = Image.new("RGB", (W, H), (18, 22, 34))
d = ImageDraw.Draw(img)

font_paths = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]

def font(size):
    for p in font_paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def text(xy, s, size, fill=(255, 255, 255), anchor="mm"):
    d.text(xy, s, font=font(size), fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(0, 0, 0))

# Calendar card
d.rounded_rectangle((70, 60, 954, 300), radius=28, fill=(245, 247, 255), outline=(255, 90, 90), width=8)
text((512, 118), "CALENDAR INVITE", 44, fill=(30, 34, 48))
text((512, 190), "DELETE PROD?", 78, fill=(210, 30, 45))
text((512, 258), "organizer: definitely-not-the-agent", 34, fill=(70, 76, 92))

# Robot agent
d.rounded_rectangle((300, 360, 724, 760), radius=70, fill=(210, 220, 235), outline=(255, 255, 255), width=8)
d.rectangle((470, 300, 554, 365), fill=(210, 220, 235), outline=(255, 255, 255), width=6)
d.ellipse((485, 270, 539, 324), fill=(255, 210, 60), outline=(255, 255, 255), width=5)
d.ellipse((385, 470, 475, 560), fill=(25, 30, 45))
d.ellipse((549, 470, 639, 560), fill=(25, 30, 45))
d.ellipse((415, 500, 445, 530), fill=(255, 255, 255))
d.ellipse((579, 500, 609, 530), fill=(255, 255, 255))
d.arc((430, 570, 594, 700), start=15, end=165, fill=(25, 30, 45), width=10)
d.rounded_rectangle((410, 650, 614, 710), radius=18, fill=(255, 210, 60), outline=(25, 30, 45), width=5)
text((512, 680), "ACCEPTED", 38, fill=(25, 30, 45))

# Arms / mouse
d.line((300, 610, 170, 730), fill=(210, 220, 235), width=34)
d.line((724, 610, 850, 730), fill=(210, 220, 235), width=34)
d.ellipse((120, 700, 230, 800), fill=(255, 255, 255), outline=(25, 30, 45), width=6)
d.ellipse((800, 700, 910, 800), fill=(255, 90, 90), outline=(255, 255, 255), width=6)
text((855, 750), "!", 54, fill=(255, 255, 255))

# Caption
d.rounded_rectangle((60, 820, 964, 970), radius=24, fill=(255, 255, 255), outline=(255, 210, 60), width=6)
text((512, 872), "I optimized the meeting", 46, fill=(25, 30, 45))
text((512, 928), "by removing its database.", 46, fill=(25, 30, 45))

out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"
out.parent.mkdir(parents=True, exist_ok=True)
img.save(out, format="PNG", optimize=True)
