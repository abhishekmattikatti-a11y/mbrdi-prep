"""Wide widget image (GitHub-style). Usage: python3 make_widget.py status.json YYYY-MM-DD out.png"""
import sys, json, datetime as dt
from PIL import Image, ImageDraw, ImageFont
import os
def _font_path(w):
    p=f"/usr/share/fonts/opentype/inter/Inter-{w}.otf"
    return p if os.path.exists(p) else ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if w=="SemiBold" else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
status = json.load(open(sys.argv[1])); today = dt.date.fromisoformat(sys.argv[2]); out = sys.argv[3]
W, H, S = 1200, 590, 4
img = Image.new("RGB", (W*S, H*S), "#0b0d10"); d = ImageDraw.Draw(img)
f = lambda s, w="Medium": ImageFont.truetype(_font_path(w), s*S)
GREEN, RED, GREY, TEXT, MUTED = "#34c759", "#ff453a", "#2a2f36", "#e8eaed", "#7a828c"
start, end, mon1 = dt.date(2026,12,5), dt.date(2027,3,30), dt.date(2026,12,7)
days = [start + dt.timedelta(i) for i in range((end-start).days+1)]
gap, r = 58, 21; x0, y0 = 130, 165
done = missed = 0
for day in days:
    col = 0 if day < mon1 else 1 + (day - mon1).days // 7
    row = day.weekday(); t = status.get(day.isoformat(), 0)
    if t >= 3: c = GREEN; done += 1
    elif day < today: c = RED; missed += 1
    else: c = GREY
    x, y, rr = (x0+col*gap)*S, (y0+row*gap)*S, r*S
    d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=c)
    if day == today and t < 3:
        q = rr + 6*S; d.ellipse((x-q, y-q, x+q, y+q), outline=TEXT, width=4*S)
for row, ch in enumerate("MTWTFSS"):
    d.text(((x0-62)*S, (y0+row*gap)*S), ch, font=f(22), fill=MUTED, anchor="mm")
for col in range(1, 18):
    d.text(((x0+col*gap)*S, (y0-58)*S), f"W{col}", font=f(16), fill=MUTED, anchor="mm")
total = len(days); pct = round(100*done/total)
d.text((60*S, 50*S), "MBRDI PREP", font=f(30, "SemiBold"), fill=TEXT, anchor="lm")
d.text(((W-60)*S, 50*S), f"{done}/{total}  ·  {pct}%  ·  {missed} missed", font=f(26, "SemiBold"), fill=TEXT, anchor="rm")
img.resize((W, H), Image.LANCZOS).save(out); print(out, done, missed)
