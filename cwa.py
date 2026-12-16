"""中央氣象署（CWA）鄉鎮天氣預報：負責「今日天氣卡」與「溫度曲線」的資料

需要授權碼：在 GitHub Secrets 設定 CWA_API_KEY（申請方式見 README）。
沒有授權碼或連線失敗時，main.py 會自動改用 Open-Meteo。
"""
import json, datetime as dt, urllib.request, urllib.parse

# 各縣市的資料集代碼：（未來 3 天逐 3 小時, 未來 1 週逐 12 小時）
COUNTY_IDS = {
    "宜蘭縣": ("F-D0047-001", "F-D0047-003"), "桃園市": ("F-D0047-005", "F-D0047-007"),
    "新竹縣": ("F-D0047-009", "F-D0047-011"), "苗栗縣": ("F-D0047-013", "F-D0047-015"),
    "彰化縣": ("F-D0047-017", "F-D0047-019"), "南投縣": ("F-D0047-021", "F-D0047-023"),
    "雲林縣": ("F-D0047-025", "F-D0047-027"), "嘉義縣": ("F-D0047-029", "F-D0047-031"),
    "屏東縣": ("F-D0047-033", "F-D0047-035"), "臺東縣": ("F-D0047-037", "F-D0047-039"),
    "花蓮縣": ("F-D0047-041", "F-D0047-043"), "澎湖縣": ("F-D0047-045", "F-D0047-047"),
    "基隆市": ("F-D0047-049", "F-D0047-051"), "新竹市": ("F-D0047-053", "F-D0047-055"),
    "嘉義市": ("F-D0047-057", "F-D0047-059"), "臺北市": ("F-D0047-061", "F-D0047-063"),
    "高雄市": ("F-D0047-065", "F-D0047-067"), "新北市": ("F-D0047-069", "F-D0047-071"),
    "臺中市": ("F-D0047-073", "F-D0047-075"), "臺南市": ("F-D0047-077", "F-D0047-079"),
    "連江縣": ("F-D0047-081", "F-D0047-083"), "金門縣": ("F-D0047-085", "F-D0047-087"),
}
API = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/"


def fetch(county, town, key):
    county = county.replace("台", "臺")
    if county not in COUNTY_IDS:
        raise ValueError(f"不支援的縣市：{county}")
    out = {}
    for tag, ds in zip(("3day", "week"), COUNTY_IDS[county]):
        q = urllib.parse.urlencode({"Authorization": key, "format": "JSON", "LocationName": town})
        with urllib.request.urlopen(API + ds + "?" + q, timeout=30) as r:
            j = json.load(r)
        L = j["records"]["Locations"][0]
        if L.get("LocationsName") != county or not L.get("Location"):
            raise ValueError(f"找不到 {county}{town} 的預報資料")
        out[tag] = {we["ElementName"]: we["Time"] for we in L["Location"][0]["WeatherElement"]}
    return out


# ---------------- 小工具 ----------------
def _t(s):
    return dt.datetime.fromisoformat(s).replace(tzinfo=None)

def _val(item, key):
    return item["ElementValue"][0][key]

def icon_of(code, pop):
    """氣象署天氣現象代碼 → 畫面圖示"""
    c = int(code)
    if c == 1: ic = "sun"
    elif c in (2, 3): ic = "partly"
    elif c in (4, 5, 6, 7) or 24 <= c <= 28: ic = "cloud"      # 多雲／陰／霧
    else: ic = "rain"                                           # 其餘多為各種降雨
    return "cloud" if ic == "rain" and pop < 30 else ic


def apply(data, raw, now, target, cache, om_by_hour):
    """用氣象署資料覆蓋 data 裡的今日天氣卡與溫度曲線

    cache：前幾次執行留下的逐時資料（補上已經過去、預報裡沒有的時段）
    om_by_hour：Open-Meteo 的逐時資料 {datetime: (temp, pop)}，作為最後的備援
    回傳更新後的 cache
    """
    e3, ew = raw["3day"], raw["week"]
    base = dt.datetime.combine(target, dt.time())
    end = base + dt.timedelta(hours=24)

    # ---- 逐時溫度、逐 3 小時降雨機率與天氣：先合併快取，再以最新預報覆蓋 ----
    temps = {_t(k): v for k, v in cache.get("temp", {}).items()}
    for it in e3["溫度"]:
        temps[_t(it["DataTime"])] = float(_val(it, "Temperature"))
    ivs = {_t(k): tuple(v) for k, v in cache.get("iv", {}).items()}      # 起始時間 → (降雨機率, 天氣代碼)
    pop_items = {it["StartTime"]: it for it in e3["3小時降雨機率"]}
    for it in e3["天氣現象"]:
        p = pop_items.get(it["StartTime"])
        pop = int(_val(p, "ProbabilityOfPrecipitation")) if p and _val(p, "ProbabilityOfPrecipitation").isdigit() else 0
        ivs[_t(it["StartTime"])] = (pop, int(_val(it, "WeatherCode")))

    def iv_at(t):  # t 時刻所在的 3 小時區間
        for s, v in ivs.items():
            if s <= t < s + dt.timedelta(hours=3):
                return v
        return None

    known = sorted(temps)
    hourly = []
    for h in range(6, 25):
        t = base + dt.timedelta(hours=h)
        if t in temps:
            tp = temps[t]
        else:  # 逐 3 小時的時段用前後兩點內插；都沒有才用 Open-Meteo
            prev = max((k for k in known if k < t), default=None)
            nxt = min((k for k in known if k > t), default=None)
            if prev and nxt and (nxt - prev) <= dt.timedelta(hours=6):
                r = (t - prev) / (nxt - prev)
                tp = temps[prev] + (temps[nxt] - temps[prev]) * r
            else:
                tp = om_by_hour.get(t, (None, 0))[0]
        iv = iv_at(t)
        pop = iv[0] if iv else om_by_hour.get(t, (0, 0))[1]
        hourly.append((h, round(tp, 1) if tp is not None else None, pop))
    # 若仍有缺值（極少見），用相鄰值補上
    for i, (h, tp, p) in enumerate(hourly):
        if tp is None:
            near = [x[1] for x in hourly if x[1] is not None]
            hourly[i] = (h, near[0] if near else 0, p)

    # ---- 四個時段：天氣圖示取區間內最差的天氣 ----
    segs = []
    for name, a, b, om_icon in data["segments"]:
        sa, sb = base + dt.timedelta(hours=a), base + dt.timedelta(hours=b)
        over = [v for s, v in ivs.items() if s < sb and s + dt.timedelta(hours=3) > sa]
        if over:
            pmax = max(v[0] for v in over)
            ic = icon_of(max(v[1] for v in over), pmax)
            if name == "晚上" and ic in ("sun", "partly"): ic = "moon"
        else:
            ic = om_icon
        segs.append((name, a, b, ic))

    # ---- 今日天氣卡：一週資料（逐 12 小時）----
    def periods(el):
        return [it for it in ew.get(el, []) if _t(it["StartTime"]) < end and _t(it["EndTime"]) > base + dt.timedelta(hours=6)]
    his = [float(_val(it, "MaxTemperature")) for it in periods("最高溫度")]
    los = [float(_val(it, "MinTemperature")) for it in periods("最低溫度")]
    curve = [x[1] for x in hourly]
    hi = max(his + [max(curve)]); lo = min(los + [min(curve)])
    fhi = [float(_val(it, "MaxApparentTemperature")) for it in periods("最高體感溫度")]
    flo = [float(_val(it, "MinApparentTemperature")) for it in periods("最低體感溫度")]
    uvs = [int(_val(it, "UVIndex")) for it in periods("紫外線指數")]
    day_pop = max([v[0] for s, v in ivs.items() if base + dt.timedelta(hours=6) <= s < end] or [0])
    wx = periods("天氣現象")
    cur = [it for it in wx if _t(it["StartTime"]) <= now < _t(it["EndTime"])] if target == now.date() else []
    pick = (cur or wx or [None])[0]
    t = data["today"]
    if pick:
        t["desc"] = _val(pick, "Weather")
        t["icon"] = icon_of(_val(pick, "WeatherCode"), day_pop)
    t.update(lo=round(lo), hi=round(hi), pop=day_pop)
    if fhi and flo:
        t.update(feel_lo=round(min(flo)), feel_hi=round(max(fhi)))
    if uvs:
        t["uv"] = max(uvs)
    data["hourly"] = hourly
    data["segments"] = segs

    # ---- 更新快取（只保留最近兩天）----
    keep = now - dt.timedelta(days=2)
    return {"temp": {k.isoformat(timespec="hours"): v for k, v in temps.items() if k >= keep},
            "iv": {k.isoformat(timespec="hours"): list(v) for k, v in ivs.items() if k >= keep}}
