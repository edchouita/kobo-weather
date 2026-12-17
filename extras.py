"""今日天氣卡的附加資訊：二十四節氣、國定假日、天氣警特報、空氣品質

每一項都獨立處理：任何一項取得失敗，只會少顯示那一項，不影響主畫面。
"""
import csv, io, json, math, datetime as dt, urllib.request, urllib.parse

UA = {"User-Agent": "kobo-weather"}

def _get(url, timeout=30, tries=3):
    import time
    for i in range(tries):           # 網路偶爾逾時：最多試 3 次
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(5)


# ---------------- 二十四節氣（用天文計算，不需要外部資料） ----------------
TERMS = ["春分", "清明", "穀雨", "立夏", "小滿", "芒種", "夏至", "小暑", "大暑", "立秋", "處暑", "白露",
         "秋分", "寒露", "霜降", "立冬", "小雪", "大雪", "冬至", "小寒", "大寒", "立春", "雨水", "驚蟄"]

def _sun_lon(t):
    import ephem
    s = ephem.Sun(t)
    return math.degrees(ephem.Ecliptic(s, epoch=t).lon) % 360

def solar_term(day, tz_hours=8):
    """若 day（當地日期）是節氣日，回傳節氣名稱，否則回傳 None"""
    import ephem
    start = ephem.Date(dt.datetime.combine(day, dt.time()) - dt.timedelta(hours=tz_hours))
    end = ephem.Date(start + 1)
    a, b = _sun_lon(start), _sun_lon(end)
    if b < a: b += 360                      # 跨過 0 度（春分）
    k = math.floor(b / 15) * 15
    if a < k <= b:                          # 太陽黃經在這一天跨過 15 度的倍數
        return TERMS[int(k % 360) // 15]
    return None


# ---------------- 國定假日（行政院人事行政總處 辦公日曆表） ----------------
_holiday_cache = {}

def holidays(year):
    """回傳 {date: (是否放假, 備註)}，只含有備註的日子"""
    if year in _holiday_cache:
        return _holiday_cache[year]
    meta = json.loads(_get("https://data.gov.tw/api/v2/rest/dataset/14718"))
    want = f"{year - 1911}年中華民國政府行政機關辦公日曆表"
    urls = [r["resourceDownloadUrl"] for r in meta["result"]["distribution"]
            if r.get("resourceDescription", "").startswith(want) and "Google" not in r.get("resourceDescription", "")]
    if not urls:
        raise ValueError(f"找不到 {year} 年辦公日曆表")
    raw = _get(urls[-1])                     # 同一年有更新版時，取最後一份
    text = None
    for enc in ("utf-8-sig", "cp950"):
        try: text = raw.decode(enc); break
        except UnicodeDecodeError: pass
    out = {}
    for row in csv.reader(io.StringIO(text)):
        if len(row) >= 4 and row[0].isdigit() and row[3].strip():
            out[dt.datetime.strptime(row[0], "%Y%m%d").date()] = (row[2].strip() == "2", row[3].strip())
    _holiday_cache[year] = out
    return out

def holiday_name(day):
    info = holidays(day.year).get(day)
    return info[1] if info else None


# ---------------- 天氣警特報（中央氣象署 W-C0033-001） ----------------
def cwa_hazards(county, key, wanted):
    """回傳該縣市目前生效、且現象名稱包含 wanted 任一關鍵字的警特報，例如 ["颱風警報"]"""
    q = urllib.parse.urlencode({"Authorization": key, "format": "JSON"})
    j = json.loads(_get("https://opendata.cwa.gov.tw/api/v1/rest/datastore/W-C0033-001?" + q))
    county = county.replace("台", "臺")
    labels = []
    for loc in j["records"]["location"]:
        if loc["locationName"] != county:
            continue
        for hz in loc["hazardConditions"]["hazards"]:
            ph, sig = hz["info"]["phenomena"], hz["info"]["significance"]
            if any(w in ph for w in wanted):
                lab = ph + sig
                if lab not in labels:
                    labels.append(lab)
    return labels


# ---------------- 空氣品質 ----------------
def aqi_level(aqi):
    return ("空品危害" if aqi >= 301 else "空品非常差" if aqi >= 201 else
            "空品不良" if aqi >= 151 else "空品不佳" if aqi >= 101 else None)

def aqi_moenv(lat, lon, key):
    """環境部空氣品質指標（最近的測站，目前值）"""
    q = urllib.parse.urlencode({"api_key": key, "format": "json", "limit": 1000})
    j = json.loads(_get("https://data.moenv.gov.tw/api/v2/aqx_p_432?" + q))
    recs = j["records"] if isinstance(j, dict) else j
    best = None
    for r in recs:
        try:
            d = (float(r["latitude"]) - lat) ** 2 + (float(r["longitude"]) - lon) ** 2
            v = int(r["aqi"])
        except (KeyError, ValueError, TypeError):
            continue
        if best is None or d < best[0]:
            best = (d, v, r.get("sitename", ""))
    if not best:
        raise ValueError("環境部資料中沒有可用的測站")
    return best[1], "環境部 " + best[2] + "站"

def aqi_openmeteo(lat, lon, now):
    """Open-Meteo 空氣品質預報（美國 AQI，計算方式與臺灣 AQI 相近）：取現在起 12 小時內的最大值"""
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "hourly": "us_aqi",
                                "timezone": "Asia/Taipei", "forecast_days": 2})
    j = json.loads(_get("https://air-quality-api.open-meteo.com/v1/air-quality?" + q))
    h = j["hourly"]
    vals = [v for t, v in zip(h["time"], h["us_aqi"])
            if v is not None and now - dt.timedelta(hours=1) <= dt.datetime.fromisoformat(t) <= now + dt.timedelta(hours=12)]
    if not vals:
        raise ValueError("Open-Meteo 沒有空氣品質資料")
    return max(vals), "Open-Meteo"
