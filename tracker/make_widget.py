"""Glass-panel widget (transparent PNG). Usage: python3 make_widget.py status.json YYYY-MM-DD out.png"""
import sys, json, datetime as dt
from PIL import Image, ImageDraw, ImageFilter
from common import *
status = json.load(open(sys.argv[1])); today = dt.date.fromisoformat(sys.argv[2]); out = sys.argv[3]
W, H, S = 1200, 640, 3
img = Image.new("RGBA", (W*S, H*S), (0,0,0,0))
# glass panel: soft shadow + translucent fill + top sheen + hairline border
pad, rad = 16*S, 64*S
shadow = Image.new("RGBA", img.size, (0,0,0,0)); ImageDraw.Draw(shadow).rounded_rectangle((pad, pad+10*S, W*S-pad, H*S-pad+10*S), rad, fill=(0,0,0,70))
img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(18*S)))
panel = Image.new("RGBA", img.size, (0,0,0,0)); pd = ImageDraw.Draw(panel)
pd.rounded_rectangle((pad, pad, W*S-pad, H*S-pad), rad, fill=(255,255,255,40))
sheen = Image.new("RGBA", img.size, (0,0,0,0)); sd = ImageDraw.Draw(sheen)
for i in range(int(H*S*0.45)):
    a = int(34 * (1 - i/(H*S*0.45)))
    sd.line((0, pad+i, W*S, pad+i), fill=(255,255,255,a))
mask = Image.new("L", img.size, 0); ImageDraw.Draw(mask).rounded_rectangle((pad, pad, W*S-pad, H*S-pad), rad, fill=255)
panel = Image.alpha_composite(panel, Image.composite(sheen, Image.new("RGBA", img.size, (0,0,0,0)), mask))
ImageDraw.Draw(panel).rounded_rectangle((pad, pad, W*S-pad, H*S-pad), rad, outline=(255,255,255,90), width=2*S)
img = Image.alpha_composite(img, panel); d = ImageDraw.Draw(img)
TEXT, MUTED = (255,255,255,240), (255,255,255,165)
done, missed = stats(status, today)
t = status.get(today.isoformat(), 0)
q = "Today: done ✓" if t >= 3 else f"Today: done?  ({t}/3)"
d.text((70*S, 78*S), q, font=font(34*S, "SemiBold"), fill=TEXT, anchor="lm")
d.text(((W-70)*S, 78*S), f"{done}/{len(DAYS)} · {round(100*done/len(DAYS))}%", font=font(30*S, "SemiBold"), fill=MUTED, anchor="rm")
gap, r = 60, 21; x0 = (W - gap*17)/2; y0 = 160
for day in DAYS:
    x, y, rr = (x0 + week_col(day)*gap)*S, (y0 + day.weekday()*gap)*S, r*S
    st = state(day, status, today)
    fill = {"done": GREEN, "missed": RED}.get(st, (255,255,255,55))
    d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=fill)
    if st == "today":
        o = rr + 6*S; d.ellipse((x-o, y-o, x+o, y+o), outline=TEXT, width=4*S)
        d.text((x, y), "?", font=font(24*S, "SemiBold"), fill=TEXT, anchor="mm")
img.resize((W, H), Image.LANCZOS).save(out); print(out, done, missed)
