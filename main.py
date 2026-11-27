import binascii
import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024

BG_TOP = (18, 22, 34)
BG_BOTTOM = (35, 24, 58)
INK = (25, 30, 45)
PAPER = (245, 247, 255)
RED = (210, 30, 45)
RED_LIGHT = (255, 90, 90)
GREY = (70, 76, 92)
ROBOT = (210, 220, 235)
WHITE = (255, 255, 255)
YELLOW = (255, 210, 60)
GREEN = (64, 214, 140)

pixels = bytearray(W * H * 3)

FONT = {
    " ": ["     ", "     ", "     ", "     ", "     ", "     ", "     "],
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "G": [" ####", "#    ", "#    ", "#  ##", "#   #", "#   #", " ####"],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "J": ["#####", "    #", "    #", "    #", "    #", "#   #", " ### "],
    "K": ["#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"],
    "X": ["#   #", " # # ", "  #  ", "  #  ", "  #  ", " # # ", "#   #"],
    "Y": ["#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"],
    "0": [" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "# #  ", "  #  ", "  #  ", "  #  ", "#####"],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "3": ["#### ", "    #", "    #", " ### ", "    #", "    #", "#### "],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    "5": ["#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "],
    "6": [" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "],
    "7": ["#####", "    #", "   # ", "  #  ", " #   ", " #   ", " #   "],
    "8": [" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "],
    "9": [" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "],
    "?": [" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "],
    ".": ["     ", "     ", "     ", "     ", "     ", "     ", "  #  "],
    ":": ["     ", "  #  ", "     ", "     ", "     ", "  #  ", "     "],
    "!": ["  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "],
    "-": ["     ", "     ", "     ", "#####", "     ", "     ", "     "],
    "'": ["  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "],
    "/": ["    #", "   # ", "   # ", "  #  ", " #   ", " #   ", "#    "],
}


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pixels[i:i + 3] = bytes(color)


def fill_rect(x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W - 1, x1)
    y1 = min(H - 1, y1)
    row = bytes(color) * max(0, x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        pixels[i:i + len(row)] = row


def fill_circle(cx, cy, r, color):
    r2 = r * r
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        for x in range(cx - r, cx + r + 1):
            dx = x - cx
            if dx * dx + dy * dy <= r2:
                set_pixel(x, y, color)


def fill_ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / ry
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1.0:
                set_pixel(x, y, color)


def rounded_rect(x0, y0, x1, y1, radius, color):
    fill_rect(x0 + radius, y0, x1 - radius, y1, color)
    fill_rect(x0, y0 + radius, x1, y1 - radius, color)
    fill_circle(x0 + radius, y0 + radius, radius, color)
    fill_circle(x1 - radius, y0 + radius, radius, color)
    fill_circle(x0 + radius, y1 - radius, radius, color)
    fill_circle(x1 - radius, y1 - radius, radius, color)


def outline_rect(x0, y0, x1, y1, color, width=4):
    fill_rect(x0, y0, x1, y0 + width - 1, color)
    fill_rect(x0, y1 - width + 1, x1, y1, color)
    fill_rect(x0, y0, x0 + width - 1, y1, color)
    fill_rect(x1 - width + 1, y0, x1, y1, color)


def draw_line(x0, y0, x1, y1, color, width=6):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, width // 2)
    for n in range(steps + 1):
        x = int(x0 + (x1 - x0) * n / steps)
        y = int(y0 + (y1 - y0) * n / steps)
        fill_circle(x, y, r, color)


def text_width(text, scale):
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text_center(cx, cy, text, scale, color, shadow=None):
    text = text.upper()
    width = text_width(text, scale)
    height = 7 * scale
    x_start = cx - width // 2
    y_start = cy - height // 2
    passes = []
    if shadow is not None:
        passes.append((shadow, scale, scale))
    passes.append((color, 0, 0))
    for fill, ox, oy in passes:
        x = x_start + ox
        for ch in text:
            glyph = FONT.get(ch, FONT["?"])
            for gy, row in enumerate(glyph):
                for gx, mark in enumerate(row):
                    if mark == "#":
                        px = x + gx * scale
                        py = y_start + oy + gy * scale
                        fill_rect(px, py, px + scale - 1, py + scale - 1, fill)
            x += 6 * scale


def draw_background():
    for y in range(H):
        color = mix(BG_TOP, BG_BOTTOM, y / (H - 1))
        fill_rect(0, y, W - 1, y, color)
    for x in range(0, W, 128):
        draw_line(x, 0, x - 260, H - 1, (28, 34, 54), 3)


def draw_calendar():
    rounded_rect(70, 60, 954, 300, 28, PAPER)
    outline_rect(70, 60, 954, 300, RED_LIGHT, 8)
    draw_text_center(512, 118, "CALENDAR INVITE", 6, INK)
    draw_text_center(512, 190, "DELETE PROD?", 11, RED)
    draw_text_center(512, 258, "ORGANIZER: NOT-THE-AGENT", 4, GREY)


def draw_robot():
    fill_rect(470, 300, 554, 365, ROBOT)
    outline_rect(470, 300, 554, 365, WHITE, 6)
    fill_circle(512, 297, 27, YELLOW)
    rounded_rect(300, 360, 724, 760, 70, ROBOT)
    outline_rect(300, 360, 724, 760, WHITE, 8)
    fill_ellipse(430, 515, 45, 45, INK)
    fill_ellipse(594, 515, 45, 45, INK)
    fill_circle(430, 515, 15, WHITE)
    fill_circle(594, 515, 15, WHITE)
    draw_line(438, 612, 512, 642, INK, 10)
    draw_line(512, 642, 586, 612, INK, 10)
    rounded_rect(402, 662, 622, 722, 18, YELLOW)
    outline_rect(402, 662, 622, 722, INK, 5)
    draw_text_center(512, 692, "ACCEPTED", 4, INK)
    draw_line(300, 610, 170, 730, ROBOT, 34)
    draw_line(724, 610, 850, 730, ROBOT, 34)
    fill_ellipse(175, 750, 55, 50, WHITE)
    outline_rect(120, 700, 230, 800, INK, 6)
    fill_ellipse(855, 750, 55, 50, RED_LIGHT)
    outline_rect(800, 700, 910, 800, WHITE, 6)
    draw_text_center(855, 750, "!", 8, WHITE)
    fill_circle(350, 405, 16, GREEN)
    fill_circle(674, 405, 16, RED_LIGHT)


def draw_caption():
    rounded_rect(60, 820, 964, 970, 24, WHITE)
    outline_rect(60, 820, 964, 970, YELLOW, 6)
    draw_text_center(512, 872, "I OPTIMIZED THE MEETING", 5, INK)
    draw_text_center(512, 928, "BY REMOVING ITS DATABASE.", 5, INK)


def chunk(kind, data):
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    )


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        start = y * stride
        raw.extend(pixels[start:start + stride])
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=9)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", idat)
        + chunk(b"IEND", b"")
    )


def main():
    draw_background()
    draw_calendar()
    draw_robot()
    draw_caption()
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(encode_png())


if __name__ == "__main__":
    main()
