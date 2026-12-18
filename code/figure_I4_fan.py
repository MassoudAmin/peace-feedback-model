#!/usr/bin/env python3
"""Figure I.4 for The Coupled World: the fan with a clock, August 14, 2003.

The handle is the time from the first failure (2:14 p.m. EDT) to the moment the
trouble left Ohio (4:05:57 p.m.), drawn to a linear scale. Past the hinge, each
ray is a system that was reached, and distance along the ray is the logarithm
of time after 4:05:57 p.m.

An earlier draft had a panel (a), a redrawing of Figure 2 of Starr and Amin (2003).
It is no longer drawn; its lines are kept below as comments. The book prints the
2003 artwork itself as Figure I.3.

Every number drawn here is listed in DATA below with its source.
Run:  python3 book_checks/code/figure_I4_fan.py   (writes figure_I4_fan.png in the current folder)
The page is drawn at 6.5 by 7.75 inches and 300 dots per inch; the file written is the
figure as printed: that page cut to 30 pixels above and below the drawing, with 30 pixels
of white added at its left and right edges (2,010 by 1,576 pixels).
"""
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Arc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "figure_I4_fan.png"

# ---------------------------------------------------------------- style
for f in font_manager.findSystemFonts():
    if "LiberationSerif" in f:
        font_manager.fontManager.addfont(f)
_have = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = next((n for n in ("Liberation Serif", "Times New Roman", "DejaVu Serif") if n in _have), "serif")   # Liberation Serif is the metric twin of Times New Roman; if it is missing the next one found is used
plt.rcParams["mathtext.fontset"] = "stix"
BLACK = "#000000"
MAROON = "#7A0019"
GRAY = "#8C8C8C"
LIGHT = "#A6A6A6"
FS = 10.6          # body labels, points
FS_TAG = 9.6      # time tags on the rays
FS_NAME = 11.4    # system names
FS_TITLE = 12.0   # panel titles
LW_HEAVY = 2.6
LW_LINE = 1.8
LW_THIN = 0.9

W, H = 6.5, 7.75  # inches
fig = plt.figure(figsize=(W, H), dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.axis("off")
fig.patch.set_facecolor("white")

TEXTS = []        # (label, Text) for the overlap check


def text(x, y, s, name=None, **kw):
    kw.setdefault("fontsize", FS)
    kw.setdefault("color", BLACK)
    kw.setdefault("ha", "left")
    kw.setdefault("va", "center")
    kw.setdefault("linespacing", 1.12)
    t = ax.text(x, y, s, **kw)
    TEXTS.append((name or s.replace("\n", " ")[:40], t))
    return t


def pol(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def arc(cx, cy, r, a0, a1, **kw):
    kw.setdefault("zorder", 1)
    ax.add_patch(Arc((cx, cy), 2 * r, 2 * r, angle=0, theta1=a0, theta2=a1,
                     fill=False, **kw))


# # ================================================================ panel (a)
# ax.text(0.12, H - 0.20, "(a) The fan of 2003: five blades on one hinge",
#         fontsize=FS_TITLE, fontweight="bold", ha="left", va="center")
# ACX, ACY = 3.25, 5.48          # hinge point of the 2003 fan
# R1, R2, R3 = 0.60, 1.08, 1.72  # inner hinge arc, outer hinge arc, rim
# A0, A1 = 14.0, 166.0
# BLADES = ["Economics", "Environment", "Health", "Society", "Politics"]  # right to left
# step = (A1 - A0) / 5.0
# 
# # blades: rim and the six edges
# arc(ACX, ACY, R3, A0, A1, lw=LW_HEAVY, color=BLACK)
# for k in range(6):
#     a = A0 + k * step
#     x0, y0 = pol(ACX, ACY, R2, a)
#     x1, y1 = pol(ACX, ACY, R3, a)
#     ax.plot([x0, x1], [y0, y1], color=BLACK, lw=LW_HEAVY, solid_capstyle="round")
# # hinge: two nested arcs, closed to the hinge point
# arc(ACX, ACY, R2, A0, A1, lw=LW_HEAVY, color=MAROON)
# arc(ACX, ACY, R1, A0, A1, lw=LW_HEAVY, color=MAROON)
# for a in (A0, A1):
#     x1, y1 = pol(ACX, ACY, R2, a)
#     ax.plot([ACX, x1], [ACY, y1], color=MAROON, lw=LW_HEAVY, solid_capstyle="round")
# # blade labels, horizontal, outside the rim
# for k, name in enumerate(BLADES):
#     a = A0 + (k + 0.5) * step
#     x, y = pol(ACX, ACY, R3 + 0.09, a)
#     ha = "left" if a < 80 else ("right" if a > 100 else "center")
#     va = "bottom" if 60 < a < 120 else "center"
#     text(x, y, name, fontsize=FS_NAME, fontweight="bold", ha=ha, va=va)
# # hinge labels, horizontal, inside the arcs
# text(ACX, ACY + 0.84, "Social development", color=MAROON, ha="center", fontsize=FS)
# text(ACX, ACY + 0.33, "Science and\ntechnology", color=MAROON, ha="center", fontsize=FS)
# 
# ================================================================ panel (b)
BTOP = 5.08
ax.text(0.12, BTOP, "The fan with a clock: August 14, 2003",
        fontsize=FS_TITLE, fontweight="bold", ha="left", va="center")

HX, HY = 2.05, 2.80            # hinge: 4:05:57 p.m.
X0 = 0.22                      # 2:14 p.m.
T_HANDLE = 111.95              # minutes, 2:14:00 to 4:05:57 p.m.


def hx(minutes_after_214):
    return X0 + (HX - X0) * minutes_after_214 / T_HANDLE


# ---- DATA: the handle (all from the book; U.S.-Canada Task Force 2004)
T_LINE = 51.7     # 3:05:41 p.m., first 345-kV line lost            (Chapter 1)
T_SEEN = 91.0     # about 3:45 p.m., first reliable observation      (Chapter 7)

# ---- DATA: the fan. Minutes after 4:05:57 p.m. EDT, August 14, 2003.
#   kind: "lost" filled dot, "back" open dot, "reserve" tick
#   Marks known only by calendar day are placed at noon of that day.
MIN = 1.0
D = 1440.0
T_MAX = 10 * D


def after_hinge(day, hh, mm):
    """minutes after Aug 14, 4:05:57 p.m. for a clock time on August <day>"""
    return (day - 14) * D + (hh * 60 + mm) - (16 * 60 + 5.95)


RAYS = [
    dict(name="Grid beyond Ohio", angle=46, shift=0.10,
         lines=["an estimated 50 million people",
                "without power by 4:13 p.m.; New York",
                "City restored 9:03 p.m., Aug. 15"],
         heavy=(after_hinge(14, 16, 13), after_hinge(15, 21, 3)),
         marks=[
             # book, Chapter 1: "By 4:13, it was over ... fifty million people"
             dict(t=after_hinge(14, 16, 13), kind="lost", tag="7 min", side=+1),
             # DeBlasio et al. 2004b (New York City), p. 16: all of New York City, 9:03 p.m. Friday
             dict(t=after_hinge(15, 21, 3), kind="back", tag="29 h", side=+1),
         ]),
    dict(name="Transit, New York", angle=23,
         lines=["413 subway trains stop at 4:11 p.m.,", "about 400,000 aboard;",
                "full service 6:00 a.m., Aug. 16"],
         heavy=(after_hinge(14, 16, 11), after_hinge(16, 6, 0)),
         marks=[
             # DeBlasio et al. 2004b (New York City), pp. 8-9
             dict(t=after_hinge(14, 16, 11), kind="lost", tag="5 min", side=-1),
             # DeBlasio et al. 2004b (New York City), p. 16
             dict(t=after_hinge(16, 6, 0), kind="back", tag="38 h", side=-1),
         ]),
    dict(name="Water, Cleveland and Detroit", angle=0,
         lines=["four Cleveland pumping stations", "fail at 5:00 p.m.; boil orders",
                "lifted Aug. 16 and, in Detroit,", "Aug. 18"],
         heavy=(after_hinge(14, 17, 0), after_hinge(18, 12, 0)),
         marks=[
             # DeBlasio et al. 2004a (Great Lakes Region), p. 16
             dict(t=after_hinge(14, 17, 0), kind="lost", tag="54 min", side=-1),
             # Water & Wastes Digest 2003 (day only): Cleveland by Saturday
             dict(t=after_hinge(16, 12, 0), kind="back", tag="Aug. 16", side=+1),
             # Water & Wastes Digest 2003 (day only): Detroit as of Monday
             dict(t=after_hinge(18, 12, 0), kind="back", tag="Aug. 18", side=-1),
         ]),
    dict(name="Wireless", angle=-23,
         lines=["cell-site batteries last up to", "4 hours; nearly a third of sites",
                "out at 12 hours, 23 percent at 24"],
         heavy=(240.0, 1440.0),
         marks=[
             # Associated Press 2003 (CTIA figures)
             dict(t=240.0, kind="reserve", tag="4 h", side=+1),
             dict(t=720.0, kind="lost", tag="12 h", side=-1),
             dict(t=1440.0, kind="lost", tag="24 h", side=+1),
         ]),
    dict(name="Fuel, Detroit", angle=-46, shift=-0.17, dx=0.06,
         lines=["refinery reported out of service 12:44 a.m.,",
                "Aug. 15; production resumed Aug. 23"],
         heavy=(after_hinge(15, 0, 44), after_hinge(23, 12, 0)),
         marks=[
             # Michigan Public Service Commission 2003, pp. 12, 14
             dict(t=after_hinge(15, 0, 44), kind="lost", tag="8 h 38 min", side=-1),
             dict(t=after_hinge(23, 12, 0), kind="back", tag="Aug. 23", side=+1),
         ]),
]

R0, RMAX = 0.28, 2.30


def rr(t_min):
    """radius for a time after the hinge, logarithmic from 1 minute to 10 days"""
    f = math.log10(max(t_min, MIN)) / math.log10(T_MAX)
    return R0 + (RMAX - R0) * f


SPAN = 51.0
# ---- time arcs, labeled at their lower ends
for label, t in [("10 min", 10), ("1 hour", 60), ("1 day", D), ("1 week", 7 * D)]:
    r = rr(t)
    arc(HX, HY, r, -SPAN, SPAN, lw=LW_THIN, color=LIGHT)
    x, y = pol(HX, HY, r, -SPAN)
    text(x - 0.04, y - 0.05, label, fontsize=FS_TAG, color="#4D4D4D",
         ha="right", va="top", name="arc " + label)

# ---- rays
for ray in RAYS:
    a = ray["angle"]
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    # thin full ray, then the heavy part (service lost)
    xa, ya = pol(HX, HY, 0.0, a)
    xb, yb = pol(HX, HY, RMAX, a)
    ax.plot([xa, xb], [ya, yb], color=GRAY, lw=LW_THIN, zorder=2)
    h0, h1 = ray["heavy"]
    xa, ya = pol(HX, HY, rr(h0), a)
    xb, yb = pol(HX, HY, rr(h1), a)
    ax.plot([xa, xb], [ya, yb], color=BLACK, lw=LW_HEAVY, zorder=3,
            solid_capstyle="butt")
    for m in ray["marks"]:
        r = rr(m["t"])
        x, y = pol(HX, HY, r, a)
        if m["kind"] == "lost":
            ax.plot([x], [y], "o", ms=6.2, mfc=BLACK, mec=BLACK, mew=1.2, zorder=5)
        elif m["kind"] == "back":
            ax.plot([x], [y], "o", ms=6.2, mfc="white", mec=BLACK, mew=1.6, zorder=5)
        else:  # reserve tick, across the ray
            d = 0.085
            ax.plot([x - d * (-sa), x + d * (-sa)], [y - d * ca, y + d * ca],
                    color=BLACK, lw=LW_HEAVY, zorder=5, solid_capstyle="butt")
        # tag: beside the mark, anchored so that it stays clear of the ray
        nx, ny = m["side"] * (-sa), m["side"] * ca
        d = 0.085
        ha = "left" if nx > 0.3 else ("right" if nx < -0.3 else "center")
        va = "bottom" if ny > 0.3 else ("top" if ny < -0.3 else "center")
        text(x + d * nx, y + d * ny, m["tag"], fontsize=FS_TAG, ha=ha, va=va,
             name="tag %s %s" % (ray["name"], m["tag"]), zorder=1.5,
             bbox=dict(boxstyle="square,pad=0.04", fc="white", ec="none"))
    # label block at the end of the ray (the two outer blocks sit beyond the ray end)
    xe, ye = pol(HX, HY, RMAX + 0.10, a)
    n = len(ray["lines"]) + 1
    lh = 0.150
    ytop = ye + (n - 1) * lh / 2.0 + ray.get("shift", 0.0)
    text(xe + ray.get("dx", 0.0), ytop, ray["name"], fontsize=FS_NAME, fontweight="bold",
         name="name " + ray["name"])
    for i, line in enumerate(ray["lines"]):
        text(xe + ray.get("dx", 0.0), ytop - (i + 1) * lh, line,
             name="block %s %d" % (ray["name"], i))

# ---- the dashed arc at the hinge: the last time a correction could close the fan
arc(HX, HY, R0, -SPAN - 14, SPAN + 14, lw=LW_HEAVY, color=MAROON,
    linestyle=(0, (2.2, 1.6)), zorder=6)

# ---- the handle
ax.plot([X0, hx(T_SEEN)], [HY, HY], color=BLACK, lw=LW_HEAVY + 0.6, zorder=4,
        solid_capstyle="butt")
ax.plot([hx(T_SEEN), HX], [HY, HY], color=MAROON, lw=LW_HEAVY + 0.6, zorder=4,
        solid_capstyle="butt")
ax.plot([X0], [HY], "o", ms=8.5, mfc=MAROON, mec=MAROON, zorder=6)          # first failure
ax.plot([hx(T_LINE)], [HY], "o", ms=6.2, mfc=BLACK, mec=BLACK, zorder=6)    # first line lost
ax.plot([hx(T_SEEN)], [HY], "o", ms=6.8, mfc="white", mec=BLACK, mew=1.6, zorder=6)
ax.plot([HX], [HY], "o", ms=7.5, mfc=MAROON, mec=MAROON, zorder=7)          # the hinge


def leader(x, y0, y1, color=BLACK):
    ax.plot([x, x], [y0, y1], color=color, lw=LW_THIN, zorder=3)


# labels above the handle, three tiers
leader(X0, HY + 0.09, HY + 0.24)
text(0.10, HY + 0.47, "2:14 p.m.\nalarm system\nfails", name="h 2:14")
leader(hx(T_SEEN), HY + 0.09, HY + 0.24)
text(hx(T_SEEN) + 0.27, HY + 0.56, "about\n3:45 p.m.\nfirst reliable\nobservation",
     ha="right", name="h 3:45")
leader(hx(T_LINE), HY + 0.09, HY + 0.91)
text(hx(T_LINE), HY + 1.14, "3:05 p.m.\nfirst 345-kV\nline lost", ha="center",
     name="h 3:05")
leader(HX, HY + 0.33, HY + 1.50, color=MAROON)
text(HX + 0.03, HY + 1.74, "4:05:57 p.m.\nthe Sammis-Star line trips\nand the trouble leaves Ohio",
     ha="right", color=MAROON, name="h hinge")


# dimension lines below the handle
def dim(x0, x1, y, color=BLACK):
    ax.annotate("", xy=(x0, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="<->", color=color, lw=1.1,
                                shrinkA=0, shrinkB=0, mutation_scale=7))
    for x in (x0, x1):
        ax.plot([x, x], [y - 0.05, y + 0.05], color=color, lw=LW_THIN)


yd = HY - 0.24
dim(X0, hx(T_SEEN), yd)
text((X0 + hx(T_SEEN)) / 2, yd - 0.15, r"delay to see, $\tau_d$: about 90 min",
     ha="center", name="dim tau_d")
dim(hx(T_SEEN), HX, yd, color=MAROON)
leader(hx(T_SEEN) + (HX - hx(T_SEEN)) / 2, yd - 0.05, yd - 0.40, color=MAROON)
text(HX - 0.02, yd - 0.72, "margin $M$: about 20 min\nat most; no load was shed",
     ha="right", color=MAROON, name="dim M")
yb = HY - 1.36
dim(X0, HX, yb)
text((X0 + HX) / 2, yb - 0.15, r"time to the boundary, $T_B$: 112 min",
     ha="center", name="dim T_B")

# key (one row) and scale note (one row), at the foot
ky = 0.48
ax.plot([0.20], [ky], "o", ms=6.2, mfc=BLACK, mec=BLACK)
text(0.31, ky, "service lost", fontsize=FS_TAG, va="center_baseline", name="key lost")
ax.plot([1.10], [ky], "o", ms=6.2, mfc="white", mec=BLACK, mew=1.6)
text(1.21, ky, "restored", fontsize=FS_TAG, va="center_baseline", name="key back")
ax.plot([1.84, 1.84], [ky - 0.085, ky + 0.085], color=BLACK, lw=LW_HEAVY,
        solid_capstyle="butt")
text(1.93, ky, "battery reserve ends", fontsize=FS_TAG, va="center_baseline", name="key reserve")
ax.plot([3.22, 3.56], [ky, ky], color=MAROON, lw=LW_HEAVY, linestyle=(0, (2.2, 1.6)))
text(3.65, ky, "a correction must take effect before this arc", fontsize=FS_TAG,
     color=MAROON, fontweight="bold", va="center_baseline", name="key arc")
text(0.14, 0.17, "Handle: minutes after 2:14 p.m., linear scale. "
     "Arcs: time after 4:05:57 p.m., logarithmic scale.",
     fontsize=FS_TAG, color="#4D4D4D", name="scale note")

fig.canvas.draw()
# ---------------------------------------------------------------- overlap check
rend = fig.canvas.get_renderer()
boxes = [(n, t.get_window_extent(rend)) for n, t in TEXTS]
bad = 0
figbox = fig.bbox
for n, b in boxes:
    if b.x0 < figbox.x0 + 6 or b.x1 > figbox.x1 - 6 or b.y0 < figbox.y0 + 6 or b.y1 > figbox.y1 - 6:
        print("CLIPPED or at the edge:", n, [round(v / 300.0, 2) for v in (b.x0, b.y0, b.x1, b.y1)])
        bad += 1
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, b = boxes[i][1], boxes[j][1]
        if a.x0 < b.x1 - 2 and b.x0 < a.x1 - 2 and a.y0 < b.y1 - 2 and b.y0 < a.y1 - 2:
            print("OVERLAP:", boxes[i][0], "<->", boxes[j][0])
            bad += 1
print("text overlap/clipping problems:", bad)
fig.savefig(OUT, dpi=300, facecolor="white")
# the figure as printed: the page cut to 30 pixels above and below the drawing, 30 pixels of white added at the left and right edges
from PIL import Image, ImageChops
_page = Image.open(OUT).convert("RGB")
_box = ImageChops.difference(_page, Image.new("RGB", _page.size, "white")).getbbox()
_top, _bottom = max(0, _box[1] - 30), min(_page.size[1], _box[3] + 30)
_printed = Image.new("RGB", (_page.size[0] + 60, _bottom - _top), "white")
_printed.paste(_page.crop((0, _top, _page.size[0], _bottom)), (30, 0))
_printed.save(OUT)
print("wrote", OUT)
if "--positions" in sys.argv:
    for ray in RAYS:
        for m in ray["marks"]:
            print("%-30s %-12s t=%9.1f min  r=%.3f in" % (ray["name"], m["tag"], m["t"], rr(m["t"])))
