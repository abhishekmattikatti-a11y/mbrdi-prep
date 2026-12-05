"""MBRDI Prep dot wallpaper. Usage: python3 make_wallpaper.py status.json YYYY-MM-DD out.png [W H]
status.json: {"2026-12-05": 0..3, ...}  (number of ticked blocks per day)"""
import sys, json, datetime as dt
from PIL import Image, ImageDraw, ImageFont
import os
def _font_path(w):
    p=f"/usr/share/fonts/opentype/inter/Inter-{w}.otf"
    return p if os.path.exists(p) else ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if w=="SemiBold" else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")

status = json.load(open(sys.argv[1]))
today = dt.date.fromisoformat(sys.argv[2])
out = sys.argv[3]
W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1080, 2400)
S = 4  # supersample for smooth circles
img = Image.new("RGB", (W*S, H*S), "#0b0d10")
d = ImageDraw.Draw(img)

def font(size, weight="Medium"):
    return ImageFont.truetype(_font_path(weight), size*S)

GREEN, RED, GREY, TEXT, MUTED = "#34c759", "#ff453a", "#2a2f36", "#e8eaed", "#7a828c"
start, end = dt.date(2026, 12, 5), dt.date(2027, 3, 30)
days = [start + dt.timedelta(i) for i in range((end - start).days + 1)]

# grid geometry (scaled to width; designed for 1080x2400)
k = W / 1080
tall = H / W > 2
nrows = 18
gap = (76 if tall else 66) * k; r = (20 if tall else 18) * k
cols = 7; grid_w = gap * (cols - 1)
x0 = (W - grid_w) / 2 + 20 * k
y_title = H * (0.25 if tall else 0.215)
y0 = y_title + 170 * k

def cx(c): return (x0 + c * gap) * S
def cy(row): return (y0 + row * gap) * S

# title + weekday header
d.text((W/2*S, y_title*S), "MBRDI PREP", font=font(int(40*k), "SemiBold"), fill=TEXT, anchor="mm")
d.text((W/2*S, (y_title+52*k)*S), "5 DEC  →  30 MAR", font=font(int(24*k)), fill=MUTED, anchor="mm")
for c, ch in enumerate("MTWTFSS"):
    d.text((cx(c), (y0 - 62*k)*S), ch, font=font(int(22*k)), fill=MUTED, anchor="mm")

done = missed = 0
for day in days:
    # row 0 = opening weekend (Sat/Sun), then Mon–Sun weeks
    row = 0 if day < dt.date(2026, 12, 7) else 1 + (day - dt.date(2026, 12, 7)).days // 7
    col = day.weekday()
    ticks = status.get(day.isoformat(), 0)
    x, y, rr = cx(col), cy(row), r * S
    if ticks >= 3:
        fill = GREEN; done += 1
    elif day < today:
        fill = RED; missed += 1
    else:
        fill = GREY
    d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=fill)
    if day == today and ticks < 3:
        ring = rr + 7*k*S
        d.ellipse((x-ring, y-ring, x+ring, y+ring), outline=TEXT, width=int(4*k*S))
    if col == 0:
        d.text(((x0 - 74*k)*S, y), f"W{row}", font=font(int(20*k)), fill=MUTED, anchor="mm")
d.text(((x0 - 78*k)*S, cy(0)), "W1", font=font(int(20*k)), fill=MUTED, anchor="mm") if False else None

total = len(days)
left = max(0, (end - max(today, start)).days + (1 if today <= end else 0))
y_stats = cy(nrows) / S + 30 * k
pct = round(100 * done / total)
d.text((W/2*S, y_stats*S), f"{done} / {total} days   ·   {pct}%", font=font(int(34*k), "SemiBold"), fill=TEXT, anchor="mm")
n = (start - today).days
sub = "starts tomorrow" if n == 1 else f"starts in {n} days" if today < start else f"{missed} missed   ·   {left} to go"
d.text((W/2*S, (y_stats+52*k)*S), sub, font=font(int(24*k)), fill=MUTED, anchor="mm")

img = img.resize((W, H), Image.LANCZOS)
img.save(out)
print(out, done, missed)
