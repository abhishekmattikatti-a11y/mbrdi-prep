"""Usage: python3 make_wallpaper.py status.json YYYY-MM-DD out.png [W H]"""
import sys, json, datetime as dt
from PIL import Image, ImageDraw
from common import *
status = json.load(open(sys.argv[1])); today = dt.date.fromisoformat(sys.argv[2]); out = sys.argv[3]
W, H = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1440, 3120)
S = 3; k = W / 1080
img = Image.new("RGBA", (W*S, H*S), (11,13,16,255)); d = ImageDraw.Draw(img)
gap, r = 76*k, 21*k
x0 = (W - gap*6) / 2; y0 = H*0.30
X = lambda c: (x0 + c*gap)*S; Y = lambda row: (y0 + row*gap)*S
for c, ch in enumerate("MTWTFSS"):
    d.text((X(c), Y(0) - 64*k*S), ch, font=font(22*k*S), fill=(122,130,140,255), anchor="mm")
for day in DAYS:
    x, y, rr = X(day.weekday()), Y(week_col(day)), r*S
    st = state(day, status, today)
    fill = {"done": GREEN, "missed": RED}.get(st, (42,47,54,255))
    d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=fill)
    if st == "today":
        q = rr + 7*k*S; d.ellipse((x-q, y-q, x+q, y+q), outline=(232,234,237,255), width=int(4*k*S))
        d.text((x, y), "?", font=font(26*k*S, "SemiBold"), fill=(232,234,237,255), anchor="mm")
done, missed = stats(status, today)
ys = Y(week_col(DAYS[-1])) + 120*k*S
d.text((W/2*S, ys), f"{done} / {len(DAYS)}   ·   {round(100*done/len(DAYS))}%", font=font(34*k*S, "SemiBold"), fill=(232,234,237,255), anchor="mm")
if START <= today <= END:
    t = status.get(today.isoformat(), 0)
    line = "today: done ✓" if t >= 3 else f"today: done?   {t}/3 ticked"
    d.text((W/2*S, ys + 56*k*S), line, font=font(24*k*S), fill=(122,130,140,255), anchor="mm")
img.convert("RGB").resize((W, H), Image.LANCZOS).save(out); print(out, done, missed)
