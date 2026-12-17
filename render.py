"""Kobo 橫式資訊顯示器：畫面產生器（之後直接搬到 Pi 使用）"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1430, 1080
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc"  # Debian/Ubuntu: fonts-noto-cjk
_fc = {}
def font(weight, size):
    k = (weight, size)
    if k not in _fc:
        try:
            _fc[k] = ImageFont.truetype(FONT % weight, size, index=3)
        except OSError:   # 部分系統沒有 Medium 字重，改用粗體
            _fc[k] = ImageFont.truetype(FONT % "Bold", size, index=3)
    return _fc[k]

# ---------------- 天氣圖示 ----------------
def ic_sun(d, cx, cy, s, w):
    r = 22*s
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=0, width=w)
    for k in range(8):
        a = k*math.pi/4
        d.line([cx+math.cos(a)*r*1.4, cy+math.sin(a)*r*1.4, cx+math.cos(a)*r*1.9, cy+math.sin(a)*r*1.9], fill=0, width=w)
def ic_cloud(d, cx, cy, s, w, fill=255):
    for (x, y, r) in [(-22, 6, 20), (0, -8, 26), (22, 6, 20)]:
        x, y, r = x*s, y*s, r*s
        d.ellipse([cx+x-r, cy+y-r, cx+x+r, cy+y+r], fill=fill, outline=0, width=w)
    d.rectangle([cx-22*s, cy+4*s, cx+22*s, cy+26*s-w/2], fill=fill)
    d.line([cx-22*s, cy+26*s, cx+22*s, cy+26*s], fill=0, width=w)
def ic_rain(d, cx, cy, s, w):
    ic_cloud(d, cx, cy-10*s, s, w)
    for x in (-16, 0, 16):
        d.line([cx+x*s, cy+26*s, cx+(x-7)*s, cy+44*s], fill=0, width=w)
def ic_partly(d, cx, cy, s, w):
    ic_sun(d, cx+14*s, cy-12*s, 0.75*s, w); ic_cloud(d, cx-4*s, cy+8*s, s, w)
def ic_moon(d, cx, cy, s, w):
    r = 22*s
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=0)
    d.ellipse([cx-r+12*s, cy-r-8*s, cx+r+12*s, cy+r-8*s], fill=255)
ICONS = {"sun": ic_sun, "cloud": ic_cloud, "rain": ic_rain, "partly": ic_partly, "moon": ic_moon}

# ---------------- 小工具 ----------------
def text(d, xy, s, f, fill=0, anchor="la"): d.text(xy, s, font=f, fill=fill, anchor=anchor)
def dashed_v(d, x, y0, y1, dash=10, gap=8, fill=0, width=2):
    y = y0
    while y < y1:
        d.line([x, y, x, min(y+dash, y1)], fill=fill, width=width); y += dash+gap
def catmull(pts, steps=12):
    out = []
    for i in range(len(pts)-1):
        p0 = pts[max(i-1, 0)]; p1 = pts[i]; p2 = pts[i+1]; p3 = pts[min(i+2, len(pts)-1)]
        for k in range(steps):
            t = k/steps; t2 = t*t; t3 = t2*t
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2 + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0, 1)))
    out.append(pts[-1]); return out

# ---------------- 空氣品質等級（簡稱） ----------------
def aqi_text(v):
    return ("良好" if v <= 50 else "普通" if v <= 100 else "不佳" if v <= 150 else
            "不良" if v <= 200 else "非常差" if v <= 300 else "危害")

# ---------------- 紫外線等級 ----------------
def uv_level(uv):
    return "低量" if uv < 3 else "中量" if uv < 6 else "高量" if uv < 8 else "過量" if uv < 11 else "危險"

# ---------------- 主畫面 ----------------
def render(data, clock):
    """data: 天氣資料；clock: 時鐘數字格資訊（由 Kobo 畫時鐘，這裡只留位置）"""
    im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
    M = 40

    # ===== 標題列：地點（左）、日期＋時鐘（右）=====
    text(d, (M+10, 22), data["location"], font("Bold", 64))
    fdate = font("Bold", clock["font"])
    text(d, (clock["x"] - 36, clock["y"] + clock["base_y"]), data["date"], fdate, anchor="ra")
    d.line([M, 128, W-M, 128], fill=0, width=3)

    # ===== 今日天氣卡 =====
    cx0, cy0, cx1, cy1 = M, 150, 960, 478
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=22, outline=0, width=3)
    t = data["today"]
    ICONS[t["icon"]](d, cx0+130, cy0+135, 2.1, 7)
    # 右上角：節氣、國定假日（外框標籤）
    ft = font("Bold", 28)
    tx = cx1 - 24
    for tag in reversed(t.get("tags", [])):
        tw = ft.getlength(tag) + 36
        d.rounded_rectangle([tx - tw, cy0+22, tx, cy0+68], radius=23, outline=0, width=3, fill=255)
        text(d, (tx - tw/2, cy0+45), tag, ft, anchor="mm")
        tx -= tw + 10
    # 天氣描述（顯示明天的預報時才加「明天・」）：太長時縮小字級，避免壓到右上角標籤
    title = ("明天・" if t["label"] == "明天" else "") + t["desc"]
    room = tx - 16 - (cx0+262)
    fsz = 40
    while fsz > 28 and font("Medium", fsz).getlength(title) > room:
        fsz -= 2
    while len(title) > 4 and font("Medium", fsz).getlength(title) > room:
        title = title[:-2] + "…"
    text(d, (cx0+262, cy0+22 + (40 - fsz)//2), title, font("Medium", fsz))
    temp_txt = f'{t["lo"]}°–{t["hi"]}°C'
    text(d, (cx0+255, cy0+62), temp_txt, font("Bold", 108))
    # 溫度右側：颱風警報等特殊警特報（黑底大框，一行一則）
    hz = t.get("hazards", [])
    if hz:
        bx0 = cx0 + 255 + font("Bold", 108).getlength(temp_txt) + 24
        bx1, by0, by1 = cx1 - 30, cy0 + 84, cy0 + 184
        if bx1 - bx0 >= 110:
            lines = hz[:2]
            if len(lines) == 1 and font("Bold", 40).getlength(lines[0]) > (bx1 - bx0) - 24 and len(lines[0]) >= 4:
                h = lines[0]; lines = [h[:len(h)//2], h[len(h)//2:]]     # 「颱風警報」→「颱風」「警報」兩行
            n = len(lines)
            fs = 40
            while fs > 22 and max(font("Bold", fs).getlength(h) for h in lines) > (bx1 - bx0) - 24:
                fs -= 2
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=0)
            for i, h in enumerate(lines):
                cy = (by0 + by1) / 2 + (i - (n - 1) / 2) * (fs + 10)
                text(d, ((bx0 + bx1) / 2, cy), h, font("Bold", fs), fill=255, anchor="mm")
        else:   # 溫度太寬放不下時，改放到下方警告標籤的最前面
            t["alerts"] = hz + list(t.get("alerts", []))
    text(d, (cx0+264, cy0+195), f'體感 {t["feel_lo"]}°–{t["feel_hi"]}°C　紫外線 {t["uv"]}（{uv_level(t["uv"])}）', font("Regular", 32), fill=70)
    d.line([cx0+30, cy0+248, cx1-30, cy0+248], fill=190, width=2)
    # 降雨機率
    drop_x, drop_y = cx0+60, cy0+282
    d.ellipse([drop_x-14, drop_y-2, drop_x+14, drop_y+26], fill=0)
    d.polygon([(drop_x-12, drop_y+6), (drop_x, drop_y-18), (drop_x+12, drop_y+6)], fill=0)
    text(d, (cx0+92, cy0+270), "降雨", font("Regular", 28), fill=70)
    text(d, (cx0+156, cy0+256), f'{t["pop"]}%', font("Bold", 46))
    row_end = cx0 + 156 + font("Bold", 46).getlength(f'{t["pop"]}%')
    # 空氣品質數值
    aq = data.get("aqi")
    if aq:
        ax = row_end + 34
        text(d, (ax, cy0+270), "空品", font("Regular", 28), fill=70)
        text(d, (ax + 64, cy0+256), str(aq["value"]), font("Bold", 46))
        lx = ax + 64 + font("Bold", 46).getlength(str(aq["value"])) + 8
        text(d, (lx, cy0+272), aqi_text(aq["value"]), font("Regular", 26), fill=70)
        row_end = lx + font("Regular", 26).getlength(aqi_text(aq["value"]))
    # 警告標籤（黑底）：依優先順序排列，放不下時先縮小字級，再捨棄優先順序最低的
    alerts = list(t.get("alerts", []))
    room = (cx1 - 30) - (row_end + 24)
    def widths(fs, labels):
        return [font("Bold", fs).getlength(lb) + (fs + 16) for lb in labels]
    pick_fs = 32
    while alerts:
        for fs in (32, 30, 28, 26):
            ws = widths(fs, alerts)
            if sum(ws) + 12 * (len(ws) - 1) <= room:
                pick_fs = fs; break
        else:
            alerts.pop(); continue
        break
    px1 = cx1 - 30
    for label, pw in zip(reversed(alerts), reversed(widths(pick_fs, alerts))):
        px0 = px1 - pw
        d.rounded_rectangle([px0, cy0+262, px1, cy0+316], radius=27, fill=0)
        text(d, ((px0+px1)/2, cy0+289), label, font("Bold", pick_fs), fill=255, anchor="mm")
        px1 = px0 - 12

    # ===== 溫度曲線 =====
    gx0, gx1 = M+20, 960-20
    hours = data["hourly"]                   # [(hour, temp, pop)]，06~24
    h0, h1 = hours[0][0], hours[-1][0]
    temps = [x[1] for x in hours]
    tmin, tmax = min(temps), max(temps)
    span = max(tmax - tmin, 6)             # 溫差小時不要把小波動放大
    top_y, bot_y = 640, 785                  # 曲線上下界
    # 橫軸：四個時段等寬，前後（06–08、22–24）各留一小段
    seg_b = [h0] + [x[1] for x in data["segments"]] + [data["segments"][-1][2], h1]
    edge = 70
    seg_w = (gx1 - gx0 - 2*edge) / len(data["segments"])
    xs = [gx0] + [gx0 + edge + i*seg_w for i in range(len(data["segments"]) + 1)] + [gx1]
    def X(h):
        for i in range(len(seg_b) - 1):
            if seg_b[i] <= h <= seg_b[i+1]:
                return xs[i] + (h - seg_b[i]) / (seg_b[i+1] - seg_b[i]) * (xs[i+1] - xs[i])
        return gx1
    def Y(tp): return bot_y - (tp - (tmin - (span - (tmax-tmin))/2))/span*(bot_y-top_y)
    seg = data["segments"]                   # [(名稱, 起, 迄, icon)]
    # 分段虛線＋標題
    bounds = sorted({s[1] for s in seg} | {s[2] for s in seg})
    for b in bounds: dashed_v(d, X(b), 505, 1022, fill=120)
    for name, a, b, icn in seg:
        mx = (X(a)+X(b))/2
        text(d, (mx, 505), name, font("Bold", 42), anchor="ma")
        text(d, (mx, 560), f"{a:02d}–{b:02d}", font("Medium", 30), fill=60, anchor="ma")
    # 曲線
    # 先在「時間」上做平滑插值，再換算到畫面座標，時段寬度不同也不會出現折角
    sm = catmull([(h, tp) for h, tp, _ in hours], steps=12)
    d.line([(X(h), Y(tp)) for h, tp in sm], fill=0, width=6, joint="curve")
    # 分段數值
    tmap = {h: tp for h, tp, _ in hours}
    # 溫度字級：讓最窄的時段也放得下，所有時段用同一個字級
    fs = 42
    labels = [f"{round(tmap[a])}°/{round(tmap[b])}°" for _, a, b, _ in seg]
    while fs > 30 and any(font("Bold", fs).getlength(lb) > X(b)-X(a)-30 for lb, (_, a, b, _) in zip(labels, seg)):
        fs -= 1
    for name, a, b, icn in seg:
        mx = (X(a)+X(b))/2
        for hh in (a, b):
            x, y = X(hh), Y(tmap[hh]); d.ellipse([x-8, y-8, x+8, y+8], fill=0)
        pop = max(p for h, _, p in hours if a <= h < b)
        ICONS[icn](d, int(mx), 848, 1.1, 5)
        text(d, (mx, 928), f"{round(tmap[a])}°/{round(tmap[b])}°", font("Bold", fs), anchor="ma")
        text(d, (mx, 982), f"☂{pop}%", font("Medium", 36), fill=40, anchor="ma")
    # 時間刻度

    # ===== 一週預測（右側小卡）=====
    rx0, rx1 = 990, W-M
    week = data["week"]
    y0, gap = 150, 14
    ch = (1035 - y0 - gap*(len(week)-1)) / len(week)
    for i, (dn, md, icn, lo, hi, pop) in enumerate(week):
        y = y0 + i*(ch+gap)
        d.rounded_rectangle([rx0, y, rx1, y+ch], radius=16, outline=0, width=2)
        mid = y + ch/2
        text(d, (rx0+22, mid-6), dn, font("Bold", 34), anchor="ls")
        text(d, (rx0+22, mid+36), md, font("Bold", 30), fill=0, anchor="ls")
        ICONS[icn](d, rx0+160, int(mid), 0.85, 4)
        text(d, (rx1-20, mid-4), f"{lo}°–{hi}°", font("Bold", 36), anchor="rs")
        text(d, (rx1-20, mid+32), f"☂ {pop}%", font("Regular", 26), fill=70, anchor="rs")

    # ===== 頁尾 =====
    text(d, (M+10, 1048), data["footer_left"], font("Regular", 22), fill=100)
    text(d, (W-M-10, 1048), data["footer_right"], font("Regular", 22), fill=100, anchor="ra")
    return im

# ---------------- 時鐘數字（給 Kobo）----------------
def clock_layout(font_size, right_x, top_y, cell_h):
    f = font("Bold", font_size)
    dw = int(max(f.getlength(str(i)) for i in range(10))) + 2
    cw = int(f.getlength(":")) + 4
    tmp = ImageDraw.Draw(Image.new("L", (4, 4)))
    bb = tmp.textbbox((0, 0), "0", font=f)
    base_y = (cell_h - (bb[3]-bb[1]))/2 - bb[1]
    total = dw*4 + cw
    return {"font": font_size, "x": right_x - total, "y": top_y, "dw": dw, "cw": cw, "h": cell_h, "base_y": base_y}

def clock_digits(c):
    f = font("Bold", c["font"]); out = {}
    for ch, name, w in [(str(i), str(i), c["dw"]) for i in range(10)] + [(":", "colon", c["cw"])]:
        im = Image.new("L", (w, c["h"]), 255)
        ImageDraw.Draw(im).text(((w - f.getlength(ch))/2, c["base_y"]), ch, font=f, fill=0)
        out[name] = im
    return out


# ---------------- 地點選單（Kobo 輕按電源鍵時顯示） ----------------
def render_menu(locs, default_id):
    """回傳（橫式選單圖, 按鈕清單）；按鈕清單每行：代號 x0 y0 x1 y1（橫式畫面座標）"""
    im = Image.new("L", (W, H), 255); d = ImageDraw.Draw(im)
    text(d, (W/2, 40), "選擇地點", font("Bold", 64), anchor="ma")
    text(d, (W/2, 118), "點一下要看的地點；30 秒沒有點選會自動關閉", font("Regular", 30), fill=90, anchor="ma")
    buttons = []
    n = len(locs)
    cols = 2 if n <= 4 else min(5, (n + 1) // 2)
    rows = (n + cols - 1) // cols
    gx0, gx1, gy0, gy1, gap = 60, W - 60, 180, 800, 30
    bw = (gx1 - gx0 - gap * (cols - 1)) / cols
    bh = min(280, (gy1 - gy0 - gap * (rows - 1)) / rows)

    def fit(s, weight, size, maxw):
        while size > 18 and d.textlength(s, font=font(weight, size)) > maxw:
            size -= 2
        return font(weight, size)

    for i, loc in enumerate(locs):
        r_, c_ = divmod(i, cols)
        x0 = gx0 + c_ * (bw + gap); y0 = gy0 + r_ * (bh + gap)
        x1, y1 = x0 + bw, y0 + bh
        is_def = loc["id"] == default_id
        d.rounded_rectangle([x0, y0, x1, y1], radius=28, outline=0, width=6)
        label = loc.get("label") or loc["name"]
        cx = (x0 + x1) / 2
        text(d, (cx, (y0 + y1) / 2 - (34 if is_def and bw < 500 else 22)), label,
             fit(label, "Bold", 96, bw - 30), anchor="mm")
        if bw >= 500:
            sub = loc["name"] + ("（預設）" if is_def else "")
            text(d, (cx, y1 - 42), sub, fit(sub, "Regular", 30, bw - 30), fill=70, anchor="mm")
        else:
            sf = fit(loc["name"], "Regular", 30, bw - 30)
            if is_def:
                text(d, (cx, y1 - 78), loc["name"], sf, fill=70, anchor="mm")
                text(d, (cx, y1 - 38), "（預設）", font("Regular", 28), fill=70, anchor="mm")
            else:
                text(d, (cx, y1 - 42), loc["name"], sf, fill=70, anchor="mm")
        buttons.append((loc["id"], round(x0), round(y0), round(x1), round(y1)))
    by0, by1 = 860, 1020
    for (bid, label, x0, x1, filled) in (("_kobo", "回到 Kobo 閱讀", gx0, (W - gap) / 2, True),
                                         ("_cancel", "取消", (W + gap) / 2, gx1, False)):
        if filled:
            d.rounded_rectangle([x0, by0, x1, by1], radius=28, fill=0)
        else:
            d.rounded_rectangle([x0, by0, x1, by1], radius=28, outline=0, width=6)
        text(d, ((x0 + x1) / 2, (by0 + by1) / 2), label, font("Bold", 56), fill=255 if filled else 0, anchor="mm")
        buttons.append((bid, round(x0), by0, round(x1), by1))
    return im, buttons
