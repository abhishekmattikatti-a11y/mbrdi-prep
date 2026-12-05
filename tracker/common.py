import os, datetime as dt
from PIL import ImageFont
START, END, MON1 = dt.date(2026,12,5), dt.date(2027,3,30), dt.date(2026,12,7)
DAYS = [START + dt.timedelta(i) for i in range((END-START).days+1)]
GREEN, RED = (52,199,89,255), (255,69,58,255)
def font(size, w="Medium"):
    p = f"/usr/share/fonts/opentype/inter/Inter-{w}.otf"
    if not os.path.exists(p):
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if w in ("SemiBold","Bold") else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, int(size))
def week_col(day):  # 0 = opening weekend, then Mon-Sun weeks
    return 0 if day < MON1 else 1 + (day - MON1).days // 7
def state(day, status, today):
    t = status.get(day.isoformat(), 0)
    if t >= 3: return "done"
    if day < today: return "missed"
    if day == today: return "today"
    return "future"
def stats(status, today):
    done = sum(1 for d in DAYS if status.get(d.isoformat(), 0) >= 3)
    missed = sum(1 for d in DAYS if d < today and status.get(d.isoformat(), 0) < 3)
    return done, missed
