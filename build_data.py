"""把 Open-Meteo 的回應整理成畫面要用的資料（之後 Pi 直接沿用）"""
import json, datetime as dt
WMO = {0:("晴天","sun"),1:("晴時多雲","partly"),2:("多雲","partly"),3:("陰天","cloud"),
       45:("有霧","cloud"),48:("有霧","cloud"),51:("短暫毛毛雨","rain"),53:("毛毛雨","rain"),55:("毛毛雨","rain"),
       61:("小雨","rain"),63:("中雨","rain"),65:("大雨","rain"),80:("短暫陣雨","rain"),81:("陣雨","rain"),
       82:("大雷陣雨","rain"),95:("雷雨","rain"),96:("雷雨","rain"),99:("雷雨","rain")}
WEEK = "一二三四五六日"
def wmo(c): return WMO.get(c, ("—", "cloud"))
def worst(codes): return max(codes)   # WMO 代碼越大通常天氣越差
def icon_for(code, pop):
    ic = wmo(code)[1]
    return "cloud" if ic == "rain" and pop < 30 else ic   # 降雨機率低時不畫雨滴

# Kobo 下載新圖的時間（要與 Kobo 的 config.sh FETCH_TIMES 一致）
KOBO_TIMES = [dt.time(6, 5), dt.time(10, 5), dt.time(14, 5), dt.time(18, 5), dt.time(22, 5), dt.time(23, 5)]
# 這個時間之後產生的圖改顯示「明天」：22:55 那次製圖給 Kobo 從 23:05 顯示到隔天早上
TOMORROW_AFTER = dt.time(22, 30)

def target_date(now):
    return now.date() + dt.timedelta(days=1 if now.time() >= TOMORROW_AFTER else 0)

def next_kobo_time(now):
    """下一次 Kobo 會來下載新圖的時間（給頁尾顯示）"""
    for d in (0, 1):
        for k in KOBO_TIMES:
            t = dt.datetime.combine(now.date() + dt.timedelta(days=d), k)
            if t > now + dt.timedelta(minutes=10):
                return t
    return now

def build(om, now, location="臺北市大安區"):
    H = om["hourly"]; t0 = dt.datetime.fromisoformat(H["start"])
    hrs = [(t0 + dt.timedelta(hours=i), H["temperature_2m"][i], H["precipitation_probability"][i], H["weather_code"][i]) for i in range(len(H["temperature_2m"]))]
    Dd = om["daily"]; days = [dt.date.fromisoformat(x) for x in Dd["time"]]
    target = target_date(now)
    di = days.index(target)
    label = "今天" if target == now.date() else "明天"
    code = Dd["weather_code"][di]
    desc, icon = wmo(code)
    icon = icon_for(code, Dd["precipitation_probability_max"][di])
    today = {"label": label, "desc": desc, "icon": icon,
             "lo": round(Dd["temperature_2m_min"][di]), "hi": round(Dd["temperature_2m_max"][di]),
             "feel_lo": round(Dd["apparent_temperature_min"][di]), "feel_hi": round(Dd["apparent_temperature_max"][di]),
             "pop": Dd["precipitation_probability_max"][di], "uv": round(Dd["uv_index_max"][di])}
    base = dt.datetime.combine(target, dt.time())
    by = {h[0]: h for h in hrs}
    hourly = [(h, by[base + dt.timedelta(hours=h)][1], by[base + dt.timedelta(hours=h)][2]) for h in range(6, 25)]
    segs = []
    for name, a, b in (("上午", 8, 12), ("下午", 12, 16), ("傍晚", 16, 19), ("晚上", 19, 22)):
        codes = [by[base + dt.timedelta(hours=h)][3] for h in range(a, b)]
        pmax = max(by[base + dt.timedelta(hours=h)][2] for h in range(a, b + 1))
        ic = icon_for(worst(codes), pmax)
        if name == "晚上" and ic in ("sun", "partly"): ic = "moon"
        segs.append((name, a, b, ic))
    week = []
    for i in range(di + 1, min(di + 7, len(days))):
        d = days[i]
        week.append((f"週{WEEK[d.weekday()]}", f"{d.month}/{d.day}", icon_for(Dd["weather_code"][i], Dd["precipitation_probability_max"][i]),
                     round(Dd["temperature_2m_min"][i]), round(Dd["temperature_2m_max"][i]), Dd["precipitation_probability_max"][i]))
    nxt = next_kobo_time(now).strftime("%H:%M")
    return {"location": location, "date": f"{now.month}/{now.day} 週{WEEK[now.weekday()]}",
            "today": today, "hourly": hourly, "segments": segs, "week": week,
            "footer_left": "資料來源：Open-Meteo", "footer_right": f"更新 {now:%H:%M}　・　下次 {nxt}"}
