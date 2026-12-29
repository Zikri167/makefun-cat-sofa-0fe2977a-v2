#!/usr/bin/env python3
"""The cat who definitely didn't -- pure stdlib, offline, own PNG encoder."""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

# ---------- palette ----------
CORAL   = (255, 122, 89)
CORAL_D = (238, 101, 70)
CREAM   = (255, 238, 205)
CARPET  = (250, 226, 178)
CARPET_D= (232, 199, 143)
FLOOR   = (196, 128, 84)
FLOOR_D = (172, 106, 66)
NAVY    = (27, 42, 94)
NAVY_L  = (43, 63, 128)
NAVY_XL = (62, 86, 158)
NAVY_D  = (16, 26, 62)
BLACK   = (26, 26, 34)
BLACK_L = (48, 48, 60)
WHITE   = (255, 253, 247)
STUFF   = (255, 250, 235)
STUFF_S = (228, 218, 196)
PINK    = (255, 138, 158)
AMBER   = (255, 176, 32)
TEALACC = (32, 178, 170)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)

def px(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i+1], buf[i+2] = c
        else:
            buf[i]   = clamp(buf[i]   * (1-a) + c[0] * a)
            buf[i+1] = clamp(buf[i+1] * (1-a) + c[1] * a)
            buf[i+2] = clamp(buf[i+2] * (1-a) + c[2] * a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0,int(y0)), min(H,int(y1)+1)):
        for x in range(max(0,int(x0)), min(W,int(x1)+1)):
            px(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy-R), int(cy+R)+1):
        for x in range(int(cx-R), int(cx+R)+1):
            dx, dy = x-cx, y-cy
            u = (dx*cr + dy*sr) / rx
            v = (-dx*sr + dy*cr) / ry
            d = u*u + v*v
            if d <= 1.0:
                aa = a if d < 0.92 else a * (1.0 - (d-0.92)/0.08*0.6)
                px(x, y, c, aa)

def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)

def ring(cx, cy, rx, ry, thick, c, a=1.0, rot=0.0, a0=0.0, a1=math.tau):
    steps = max(40, int(max(rx, ry) * 3))
    for i in range(steps+1):
        t = a0 + (a1-a0) * i / steps
        x = cx + rx*math.cos(t); y = cy + ry*math.sin(t)
        # rotate point around center
        if rot:
            dx, dy = x-cx, y-cy
            x = cx + dx*math.cos(rot) - dy*math.sin(rot)
            y = cy + dx*math.sin(rot) + dy*math.cos(rot)
        circle(x, y, thick/2, c, a)

def poly(pts, c, a=1.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys))+1)):
        for x in range(max(0,int(min(xs))), min(W,int(max(xs))+1)):
            inside = False
            j = len(pts)-1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj-xi)*(y-yi)/(yj-yi)+xi:
                    inside = not inside
                j = i
            if inside:
                px(x, y, c, a)

def line(x0, y0, x1, y1, thick, c, a=1.0):
    steps = max(2, int(math.hypot(x1-x0, y1-y0) * 2))
    for i in range(steps+1):
        t = i/steps
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, thick/2, c, a)

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0+r, y0, x1-r, y1, c, a)
    rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)):
        circle(cx, cy, r, c, a)

def puff(cx, cy, s, c=STUFF, shade=STUFF_S):
    """Cloud of stuffing: shaded base circles, bright tops."""
    blobs = [(-0.55,0.15,0.52),(-0.2,-0.3,0.62),(0.25,-0.35,0.58),
             (0.6,0.1,0.5),(0.05,0.25,0.66),(-0.35,0.4,0.45),(0.45,0.42,0.44)]
    for dx, dy, r in blobs:
        circle(cx+dx*s, cy+dy*s+4, r*s, shade)
    for dx, dy, r in blobs:
        circle(cx+dx*s, cy+dy*s, r*s*0.92, c)
    circle(cx-0.15*s, cy-0.35*s, 0.28*s, WHITE)

def paw_print(cx, cy, s, rot, c, a=0.9):
    ellipse(cx, cy, 0.55*s, 0.42*s, c, a, rot)
    for dx, dy in ((-0.62,-0.55),(-0.22,-0.78),(0.22,-0.78),(0.62,-0.55)):
        cr, sr = math.cos(rot), math.sin(rot)
        x = cx + (dx*cr - dy*sr)*s
        y = cy + (dx*sr + dy*cr)*s
        ellipse(x, y, 0.2*s, 0.27*s, c, a, rot)

def fur_tuft(cx, cy, s, c, ang=0.0):
    # bundle of parallel hairs lying flat on the fabric
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    for k in range(-3, 4):
        off = k * 4.5
        ln = s * (0.62 - abs(k) * 0.07)
        line(cx + vx*off - ux*ln*0.5, cy + vy*off - uy*ln*0.5,
             cx + vx*off + ux*ln*0.5, cy + vy*off + uy*ln*0.5, 3.2, c, 0.95)

# ---------- room ----------
rect(0, 0, W-1, 700, CORAL)
# subtle wall panels / stripes
for x in range(0, W, 128):
    rect(x, 0, x+3, 700, CORAL_D, 0.35)
rect(0, 672, W-1, 706, CREAM)            # baseboard
rect(0, 706, W-1, H-1, FLOOR)
for y in range(730, H, 52):              # floor boards
    rect(0, y, W-1, y+3, FLOOR_D, 0.6)
for x in range(60, W, 210):
    rect(x, 706, x+3, H-1, FLOOR_D, 0.35)
# cream carpet
ellipse(512, 905, 500, 128, CARPET)
ellipse(512, 905, 455, 108, CARPET_D, 0.55)
ellipse(512, 900, 440, 100, CARPET)
ring(512, 902, 462, 110, 5, CARPET_D, 0.8)

# window light patch on wall (everyday detail)
poly([(700,60),(960,60),(900,330),(660,330)], (255,170,130), 0.45)

# ---------- tilted wall clock ----------
ccx, ccy, tilt = 185, 150, -0.30
# hanging crooked from an off-centre nail
circle(ccx+34, ccy-108, 7, NAVY_D)
line(ccx+34, ccy-108, ccx-38, ccy-72, 4, NAVY_D)
line(ccx+34, ccy-108, ccx+62, ccy-58, 4, NAVY_D)
ellipse(ccx+8, ccy+12, 88, 82, CORAL_D, 0.7, tilt)
ellipse(ccx, ccy, 88, 82, NAVY, 1.0, tilt)
ellipse(ccx, ccy, 76, 70, CREAM, 1.0, tilt)
for k in range(12):
    t = k*math.tau/12 + tilt
    r1 = 60 if k % 3 else 54
    line(ccx+math.cos(t)*r1, ccy+math.sin(t)*r1,
         ccx+math.cos(t)*68, ccy+math.sin(t)*68, 6 if k % 3 == 0 else 3, NAVY)
for ang, ln, th in ((tilt-1.9, 42, 9), (tilt+0.7, 60, 6)):
    line(ccx, ccy, ccx+math.cos(ang)*ln, ccy+math.sin(ang)*ln, th, BLACK)
circle(ccx, ccy, 8, CORAL)

# picture frame knocked crooked, right top
poly([(812,96),(968,74),(982,196),(826,218)], NAVY_D)
poly([(828,110),(954,92),(965,184),(840,202)], (255,214,150))
circle(905, 140, 26, AMBER)
poly([(845,196),(900,138),(935,196)], TEALACC)
poly([(895,196),(940,152),(962,196)], NAVY_L)

# ---------- SOFA (right, big navy) ----------
# shadow
ellipse(705, 812, 300, 42, (120,70,45), 0.55)
# legs
for lx in (478, 918):
    poly([(lx,772),(lx+26,772),(lx+20,824),(lx+5,824)], (90,55,32))
# backrest
rrect(452, 288, 978, 648, 58, NAVY_D)
rrect(466, 300, 964, 640, 52, NAVY)
rrect(486, 318, 944, 470, 42, NAVY_L, 0.85)
# back cushion seams + buttons
line(715, 322, 715, 600, 6, NAVY_D, 0.8)
for bx in (590, 840):
    for by in (385, 475):
        circle(bx, by, 10, NAVY_D)
        circle(bx-3, by-3, 4, NAVY_XL)
# seat cushions
rrect(478, 572, 712, 712, 34, NAVY_D)
rrect(488, 580, 702, 700, 30, NAVY_L)
rrect(718, 572, 952, 712, 34, NAVY_D)
rrect(728, 580, 942, 700, 30, NAVY_L)
# base front
rrect(466, 688, 964, 792, 26, NAVY)
rect(466, 688, 964, 706, NAVY_D, 0.6)
# arms (over seat edges)
rrect(414, 452, 512, 786, 44, NAVY_D)
rrect(426, 462, 500, 774, 38, NAVY)
ellipse(463, 478, 40, 26, NAVY_XL, 0.9)
rrect(902, 452, 1000, 786, 44, NAVY_D)
rrect(914, 462, 988, 774, 38, NAVY)
ellipse(951, 478, 40, 26, NAVY_XL, 0.9)

# --- evidence 2: four parallel claw rips, stuffing bursting out ---
# long parallel diagonal tears, dark ragged edge + bright core
for k in range(4):
    x0, y0 = 596 + k*78, 326 + (k % 2)*14
    x1, y1 = x0 - 118, y0 + 196
    dx, dy = x1-x0, y1-y0
    L = math.hypot(dx, dy); nx, ny = -dy/L, dx/L
    # ragged dark tear (widest at top, tapering down)
    poly([(x0+nx*20, y0+ny*20), (x0-nx*20, y0-ny*20),
          (x1-nx*4, y1-ny*4), (x1+nx*4, y1+ny*4)], NAVY_D)
    # exposed stuffing core inside the rip
    mx, my = (x0+x1)/2, (y0+y1)/2
    poly([(x0+nx*12, y0+ny*12), (x0-nx*12, y0-ny*12),
          (mx-nx*15, my-ny*15), (x1, y1), (mx+nx*15, my+ny*15)], STUFF)
    poly([(x0+nx*6, y0+ny*6), (x0-nx*6, y0-ny*6),
          (mx-nx*8, my-ny*8), (x1, y1), (mx+nx*8, my+ny*8)], WHITE)
# stuffing erupting from the rips (kept off the slash lines) + flying bits
puff(560, 462, 40)
puff(742, 448, 36)
puff(652, 540, 30)
for fx, fy, fr in ((520,300,15),(872,352,17),(828,520,14),(700,285,12)):
    puff(fx, fy, fr)

# --- evidence 3: cat-shaped dent in left seat cushion ---
dcx, dcy = 612, 636
# pale compressed rim first, then dark cat silhouette pressed into cushion
ellipse(dcx, dcy+20, 92, 44, NAVY_XL, 0.85)
circle(dcx-52, dcy-20, 38, NAVY_XL, 0.85)
ellipse(dcx, dcy+16, 84, 38, NAVY_D, 0.98)          # body dent
circle(dcx-52, dcy-22, 33, NAVY_D, 0.98)            # head dent
poly([(dcx-88,dcy-34),(dcx-80,dcy-80),(dcx-50,dcy-44)], NAVY_XL, 0.9)  # ear rims
poly([(dcx-46,dcy-46),(dcx-22,dcy-82),(dcx-14,dcy-38)], NAVY_XL, 0.9)
poly([(dcx-82,dcy-38),(dcx-78,dcy-74),(dcx-54,dcy-46)], NAVY_D, 0.98)  # ears
poly([(dcx-42,dcy-48),(dcx-24,dcy-76),(dcx-20,dcy-40)], NAVY_D, 0.98)
ellipse(dcx+6, dcy+26, 58, 22, NAVY, 0.9)           # inner shading
ring(dcx, dcy+16, 84, 38, 4, (140,165,225), 0.95)   # rim highlight
ring(dcx-52, dcy-22, 33, 33, 3.5, (140,165,225), 0.9)
# curled tail groove
ring(dcx+72, dcy+30, 30, 16, 9, NAVY_D, 0.9, a0=-0.4, a1=2.6)

# --- evidence 6: cat fur stuck all over sofa ---
for fx, fy, ang in ((520,560,-0.6),(660,545,-0.2),(850,560,-0.9),(905,640,-0.4),
                    (770,655,-0.7),(470,640,-1.1),(945,545,-0.3),(600,760,-0.5),
                    (830,745,-0.8),(545,430,-0.4)):
    fur_tuft(fx, fy, 36, WHITE, ang)

# stuffing spilling onto seat + floor below sofa
puff(880, 600, 28)
puff(905, 828, 24)

# ---------- overturned cushion on carpet (evidence 4) ----------
# rotated rounded cushion: polygon body + piping
cx0, cy0, ang = 758, 878, -0.20
def rot_pt(x, y):
    return (cx0 + x*math.cos(ang) - y*math.sin(ang),
            cy0 + x*math.sin(ang) + y*math.cos(ang))
ellipse(cx0, cy0+22, 162, 66, CARPET_D, 0.8)        # shadow
# plump squarish cushion, tipped over on the carpet (superellipse = soft corners)
def cushion_pts(a, b):
    pts = []
    for i in range(48):
        t = i / 48 * math.tau
        ct, st = math.cos(t), math.sin(t)
        pts.append(rot_pt(a * math.copysign(abs(ct) ** 0.55, ct),
                          b * math.copysign(abs(st) ** 0.55, st) + 2))
    return pts
poly(cushion_pts(160, 72), NAVY_D)
poly(cushion_pts(146, 60), NAVY_L)
# soft centre dimple where it landed
pc = rot_pt(0, 2)
ellipse(pc[0], pc[1], 34, 18, NAVY, 0.55, ang)
circle(pc[0], pc[1], 8, NAVY_D)
# piping / stitching dashed around edge
for i in range(30):
    t0 = i/30*math.tau; t1 = t0+0.08
    def sp(t):
        ct, st = math.cos(t), math.sin(t)
        return rot_pt(138 * math.copysign(abs(ct) ** 0.55, ct),
                      53 * math.copysign(abs(st) ** 0.55, st) + 2)
    p0, p1 = sp(t0), sp(t1)
    line(p0[0], p0[1], p1[0], p1[1], 4, CREAM, 0.9)
# zipper along the lower edge: dark track, metal teeth, pull tab
z0, z1 = rot_pt(-124, 46), rot_pt(124, 46)
line(z0[0], z0[1], z1[0], z1[1], 12, NAVY_D)
for i in range(21):
    t = i/20
    zx = z0[0]+(z1[0]-z0[0])*t; zy = z0[1]+(z1[1]-z0[1])*t
    circle(zx, zy, 4.5, (205,212,225))
pull = rot_pt(104, 46)
rrect(pull[0]-7, pull[1]+2, pull[0]+7, pull[1]+30, 6, (205,212,225))
circle(pull[0], pull[1]+22, 4, NAVY_D)
# torn corner with stuffing pouring out
tear = rot_pt(-138, -48)
puff(tear[0]-10, tear[1]-14, 46)
puff(tear[0]+58, tear[1]+96, 32)
puff(cx0-178, cy0+44, 26)

# ---------- CAT (left-front, big tuxedo, sitting upright) ----------
ellipse(268, 918, 190, 36, (120,70,45), 0.5)        # shadow
# body
ellipse(262, 728, 138, 178, BLACK)
ellipse(262, 700, 138, 178, BLACK_L, 0.25)
# haunches
ellipse(152, 828, 62, 78, BLACK, 1.0, 0.35)
ellipse(372, 828, 62, 78, BLACK, 1.0, -0.35)
# tail wrapped neatly around the front, white tip tucked by the paws
ring(262, 838, 140, 64, 40, BLACK, 1.0, a0=0.12, a1=math.pi-0.12)
ring(262, 838, 140, 64, 12, BLACK_L, 0.55, a0=0.35, a1=math.pi-0.35)
ellipse(392, 872, 34, 22, WHITE, 1.0, -0.45)        # tail tip
# white chest (tuxedo shirt)
poly([(262,560),(196,660),(222,852),(262,884),(302,852),(328,660)], WHITE)
ellipse(262, 730, 58, 130, WHITE)
# front legs straight down, paws pressed together
rrect(218, 720, 258, 884, 20, BLACK)
rrect(266, 720, 306, 884, 20, BLACK)
line(262, 730, 262, 870, 5, BLACK_L)
ellipse(238, 892, 34, 22, WHITE)                    # front paws together
ellipse(288, 892, 34, 22, WHITE)
for tx in (226, 240, 276, 290):                     # toe lines
    line(tx, 882, tx, 900, 3.5, (190,180,170))
# hind paws splayed at sides
ellipse(138, 900, 46, 24, WHITE, 1.0, 0.25)
ellipse(392, 900, 46, 24, WHITE, 1.0, -0.25)
# ears
poly([(150,398),(168,272),(252,344)], BLACK)
poly([(374,398),(356,272),(272,344)], BLACK)
poly([(172,378),(184,306),(232,350)], PINK)
poly([(352,378),(340,306),(292,350)], PINK)
# head: big and round
ellipse(262, 452, 138, 118, BLACK)
ellipse(262, 430, 138, 118, BLACK_L, 0.22)
# white blaze + muzzle
poly([(262,352),(232,452),(292,452)], WHITE)
ellipse(262, 512, 76, 52, WHITE)
ellipse(262, 540, 44, 30, WHITE)
# HUGE innocent eyes staring at camera
for ex in (198, 326):
    ellipse(ex, 448, 42, 48, WHITE)
    ellipse(ex, 452, 30, 38, AMBER)
    ellipse(ex, 454, 17, 27, BLACK)                 # dilated pupil
    circle(ex-11, 434, 9, WHITE)                    # sparkle
    circle(ex+12, 468, 5, WHITE)
    ring(ex, 448, 42, 48, 5, BLACK)                 # outline
# raised innocent brows
ring(198, 398, 40, 22, 7, WHITE, 0.95, a0=math.pi*1.12, a1=math.pi*1.88)
ring(326, 398, 40, 22, 7, WHITE, 0.95, a0=math.pi*1.12, a1=math.pi*1.88)
# nose + tiny flat "who, me?" mouth
poly([(244,500),(280,500),(262,520)], PINK)
line(262, 520, 262, 532, 4, BLACK)
line(240, 538, 284, 538, 5, BLACK)                  # deadpan line
# whiskers
for sgn in (-1, 1):
    for k, dy in enumerate((-14, 2, 18)):
        line(262+sgn*52, 512+dy, 262+sgn*168, 496+dy*2.2, 4, WHITE, 0.95)
# --- evidence 1: stuffing stuck on head, unnoticed ---
puff(330, 322, 52)
puff(262, 300, 34)
line(300, 348, 322, 384, 7, STUFF)                  # dangling strand
circle(324, 392, 10, STUFF)
# a few stray stuffing bits on fur
puff(168, 640, 17)
puff(352, 690, 15)

# ---------- evidence 5: dusty paw-print trail sofa -> cat ----------
trail = [(572,826,0.9),(522,862,0.55),(476,900,0.85),(438,858,0.45)]
for tx, ty, tr in trail:
    paw_print(tx, ty+3, 34, tr, (190,156,116), 0.95)   # dusty outline
    paw_print(tx, ty, 30, tr, STUFF, 0.98)
# prints on sofa arm too
paw_print(463, 560, 24, 0.4, STUFF, 0.9)
paw_print(951, 600, 24, -0.3, STUFF, 0.9)
# scattered stuffing crumbs along trail
for fx, fy in ((548,900),(498,826)):
    puff(fx, fy, 12)

# ---------- grain ----------
for y in range(H):
    for x in range(W):
        n = ((x*374761393 + y*668265263) >> 13) & 15
        d = n - 8
        i = (y*W+x)*3
        buf[i] = clamp(buf[i]+d); buf[i+1] = clamp(buf[i+1]+d); buf[i+2] = clamp(buf[i+2]+d)

# ---------- PNG write ----------
def write_png(path):
    raw = bytearray()
    stride = W*3
    for y in range(H):
        raw.append(0)
        raw += buf[y*stride:(y+1)*stride]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    out_dir = os.environ.get("OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT_DIR")
    candidates = []
    if out_dir:
        candidates.append(os.path.join(out_dir, "entry.png"))
    candidates.append("/output/entry.png")
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    candidates.append("entry.png")
    last = None
    for path in candidates:
        try:
            d = os.path.dirname(path)
            if d:
                os.makedirs(d, exist_ok=True)
            size = write_png(path)
            print(f"wrote {path} {size} bytes")
            return
        except OSError as e:
            last = e
    raise last

if __name__ == "__main__":
    main()
