"""Glass-panel widget (transparent PNG). Usage: python3 make_widget.py status.json YYYY-MM-DD out.png"""
import sys, json, datetime as dt
from PIL import Image, ImageDraw, ImageFilter
from common import *
status = json.load(open(sys.argv[1])); today = dt.date.fromisoformat(sys.argv[2]); out = sys.argv[3]
W, H, S = 1200, 520, 3
WS, HS = W*S, H*S
def layer(): return Image.new("RGBA", (WS, HS), (0,0,0,0))
img = layer()
pad, rad = 18*S, 72*S
box = (pad, pad, WS-pad, HS-pad)
# shadow
sh = layer(); ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1]+14*S, box[2], box[3]+14*S), rad, fill=(0,0,0,90))
img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(22*S)))
# tinted glass body
mask = Image.new("L", (WS, HS), 0); ImageDraw.Draw(mask).rounded_rectangle(box, rad, fill=255)
body = layer(); bd = ImageDraw.Draw(body)
for y in range(HS):  # top-to-bottom tint gradient
    a = int(168 + 32 * y / HS)
    bd.line((0, y, WS, y), fill=(16, 18, 24, a))
sheen = layer(); sd = ImageDraw.Draw(sheen)
for y in range(int(HS*0.5)):
    sd.line((0, pad+y, WS, pad+y), fill=(255,255,255,int(26*(1-y/(HS*0.5)))))
body = Image.alpha_composite(body, sheen)
img = Image.alpha_composite(img, Image.composite(body, layer(), mask))
bd2 = ImageDraw.Draw(img)
bd2.rounded_rectangle(box, rad, outline=(255,255,255,70), width=2*S)
bd2.rounded_rectangle((box[0]+2*S, box[1]+2*S, box[2]-2*S, box[3]-2*S), rad-2*S, outline=(255,255,255,18), width=1*S)
fg = layer(); d = ImageDraw.Draw(fg)
gl = layer(); gd = ImageDraw.Draw(gl)

WHITE, SOFT, DIM = (255,255,255,245), (255,255,255,160), (255,255,255,95)
done, missed = stats(status, today)
pct = round(100*done/len(DAYS))
t = status.get(today.isoformat(), 0) if START <= today <= END else 0
# streak: consecutive fully-done days ending today (or yesterday if today not done yet)
streak, day = 0, today if t >= 3 else today - dt.timedelta(1)
while day >= START and status.get(day.isoformat(), 0) >= 3:
    streak += 1; day -= dt.timedelta(1)

# ---- left info column
lx = 74*S
d.text((lx, 150*S), f"{pct}%", font=font(92*S, "SemiBold"), fill=WHITE, anchor="ls")
d.text((lx, 192*S), f"{done} of {len(DAYS)} days", font=font(26*S), fill=SOFT, anchor="ls")
# today pill
py0, py1 = 226*S, 284*S
done_today = t >= 3
pill_fill = (52,199,89,70) if done_today else (255,255,255,30)
pill_line = (52,199,89,200) if done_today else (255,255,255,70)
label = "Done today ✓" if done_today else "Done today?"
tw = d.textlength(label, font=font(26*S, "SemiBold"))
d.rounded_rectangle((lx, py0, lx + tw + 56*S, py1), (py1-py0)//2, fill=pill_fill, outline=pill_line, width=2*S)
d.text((lx + 28*S, (py0+py1)//2), label, font=font(26*S, "SemiBold"), fill=WHITE, anchor="lm")
# three segment bars: Learn / Build / Code
by = 320*S
for i, name in enumerate(["Learn", "Build", "Code"]):
    x = lx + i*92*S
    on = i < t
    d.rounded_rectangle((x, by, x+80*S, by+10*S), 5*S, fill=(52,199,89,255) if on else (255,255,255,40))
    d.text((x, by+38*S), name, font=font(19*S), fill=SOFT if on else DIM, anchor="ls")
# streak + missed
foot = f"{streak}-day streak" + (f"   ·   {missed} missed" if missed else "")
d.text((lx, 448*S), foot, font=font(22*S, "SemiBold"), fill=SOFT, anchor="ls")

# ---- dots grid (weeks → columns, Mon–Sun → rows)
gap, r = 41, 13.5
cols = week_col(DAYS[-1]) + 1
gx1 = W - 70; gx0 = gx1 - gap*(cols-1)
gy0 = (H - gap*6) / 2
for day in DAYS:
    x, y = (gx0 + week_col(day)*gap)*S, (gy0 + day.weekday()*gap)*S
    st = state(day, status, today); rr = r*S
    if st == "done":
        gd.ellipse((x-rr*1.8, y-rr*1.8, x+rr*1.8, y+rr*1.8), fill=(52,199,89,80))
        d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=(52,199,89,255))
    elif st == "missed":
        d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=(255,82,74,235))
    elif st == "today":
        o = rr + 5*S
        d.ellipse((x-o, y-o, x+o, y+o), fill=(255,255,255,40), outline=WHITE, width=3*S)
        d.text((x, y+1*S), "?", font=font(20*S, "SemiBold"), fill=WHITE, anchor="mm")
    else:
        d.ellipse((x-rr, y-rr, x+rr, y+rr), fill=(255,255,255,20), outline=(255,255,255,55), width=int(1.5*S))
# weekday initials
for i, ch in enumerate("MTWTFSS"):
    d.text(((gx0 - 34)*S, (gy0 + i*gap)*S), ch, font=font(16*S), fill=DIM, anchor="mm")
img = Image.alpha_composite(img, gl.filter(ImageFilter.GaussianBlur(6*S)))
img = Image.alpha_composite(img, fg)
img.resize((W, H), Image.LANCZOS).save(out); print(out, done, missed, streak)
