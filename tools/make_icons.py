"""Draw the app icons (site/icons/*.png): a stylised Skew-T on navy."""
import math
import cairocffi as cairo

NAVY = (0x18 / 255, 0x21 / 255, 0x2e / 255)


def draw(size, maskable, path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    c = cairo.Context(s)
    u = size / 100.0
    if maskable:                               # full bleed; content inside the 80% safe zone
        c.rectangle(0, 0, size, size)
    else:
        r = 22 * u
        c.new_sub_path()
        for cx, cy, a0 in ((100 - 22, 22, -90), (100 - 22, 100 - 22, 0), (22, 100 - 22, 90), (22, 22, 180)):
            c.arc(cx * u, cy * u, r, math.radians(a0), math.radians(a0 + 90))
        c.close_path()
    c.set_source_rgb(*NAVY)
    c.fill_preserve()
    c.clip()
    k = 0.72 if maskable else 0.86             # shrink artwork for the maskable safe zone
    c.translate(size / 2, size / 2)
    c.scale(k * u, k * u)
    c.translate(-50, -50)
    # skewed isotherms
    c.set_source_rgba(0.55, 0.64, 0.76, 0.35)
    c.set_line_width(2.2)
    for x0 in (-6, 14, 34, 54):
        c.move_to(x0, 88); c.line_to(x0 + 40, 12); c.stroke()
    # isobar baseline
    c.set_source_rgba(0.55, 0.64, 0.76, 0.5)
    c.move_to(10, 88); c.line_to(90, 88); c.stroke()
    # dewpoint (green) and temperature (red) profiles
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_width(7)
    c.set_source_rgb(0.13, 0.77, 0.37)
    c.move_to(40, 86); c.curve_to(36, 66, 44, 56, 34, 40); c.line_to(30, 14); c.stroke()
    c.set_source_rgb(0.94, 0.27, 0.27)
    c.move_to(66, 86); c.line_to(58, 70); c.line_to(64, 62); c.curve_to(58, 44, 54, 30, 52, 14); c.stroke()
    s.write_to_png(path)


for size in (192, 512):
    draw(size, False, f"site/icons/icon-{size}.png")
draw(512, True, "site/icons/icon-maskable-512.png")
print("icons written")
