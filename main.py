"""Kobo 資訊顯示器：抓天氣資料 → 畫圖 → 輸出給 Kobo 的 PNG

config.json 的 locations 裡每個地點各產生一組圖片：
  dashboard_<代號>_cw.png、dashboard_<代號>_ccw.png、preview_<代號>.png、data_<代號>.json
預設地點另外輸出 dashboard_cw.png、dashboard_ccw.png、preview.png、data.json（相容舊版 Kobo 設定與 README 預覽）

用法：python main.py 輸出資料夾 [--input 本機JSON檔]
"""
import sys, os, json, datetime as dt, urllib.request, urllib.parse
from zoneinfo import ZoneInfo
from render import render, clock_layout, clock_digits, W
from build_data import build, target_date
import cwa, extras
from render import uv_level

HERE = os.path.dirname(os.path.abspath(__file__))
# 時鐘位置必須與 Kobo 的 config.sh 一致（CLOCK_X=1177 CLOCK_Y=20 DIGIT_W=44 COLON_W=27 DIGIT_H=96）
CLOCK = dict(font_size=72, right_x=W - 50, top_y=20, cell_h=96)

def retry(fn, tries=3, wait=5):
    """網路偶爾逾時：最多試 3 次，每次間隔 5 秒"""
    import time
    for i in range(tries):
        try:
            return fn()
        except Exception as e:
            if i == tries - 1:
                raise
            print(f"連線失敗，{wait} 秒後重試（{type(e).__name__}）")
            time.sleep(wait)

def fetch(cfg):
    q = {
        "latitude": cfg["latitude"], "longitude": cfg["longitude"], "timezone": cfg["timezone"],
        "forecast_days": 8,
        "hourly": "temperature_2m,precipitation_probability,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,apparent_temperature_max,"
                 "apparent_temperature_min,precipitation_probability_max,uv_index_max",
    }
    url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(q)
    j = retry(lambda: json.load(urllib.request.urlopen(url, timeout=30)))
    h = j["hourly"]
    return {"utc_offset_seconds": j["utc_offset_seconds"],
            "hourly": {"start": h["time"][0], "temperature_2m": h["temperature_2m"],
                       "precipitation_probability": h["precipitation_probability"],
                       "weather_code": h["weather_code"]},
            "daily": j["daily"]}

def load_cache(loc_id):
    """讀取上一次執行留下的氣象署逐時資料（放在 output 分支，每個地點一份）"""
    if "--cache" in sys.argv:
        p = sys.argv[sys.argv.index("--cache") + 1]
        return json.load(open(p)) if os.path.exists(p) else {}
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not repo:
        return {}
    try:
        url = f"https://raw.githubusercontent.com/{repo}/output/cwa_cache_{loc_id}.json"
        with urllib.request.urlopen(url, timeout=20) as r:
            return json.load(r)
    except Exception:
        return {}

def locations(cfg):
    """回傳（預設地點代號, 地點清單）；每個地點都帶上共用的時區與警告門檻"""
    if "locations" not in cfg:                     # 舊格式：只有一個地點
        cfg = dict(cfg, id=cfg.get("id", "default"))
        return cfg["id"], [cfg]
    locs = [dict(loc, timezone=cfg["timezone"], alerts=cfg.get("alerts", {})) for loc in cfg["locations"]]
    return cfg.get("default", locs[0]["id"]), locs

def load_cwa(cfg):
    if "--cwa" in sys.argv:   # 本機測試：--cwa 3day.json week.json
        i = sys.argv.index("--cwa")
        conv = lambda p: {we["ElementName"]: we["Time"] for we in json.load(open(p))["records"]["Locations"][0]["Location"][0]["WeatherElement"]}
        return {"3day": conv(sys.argv[i + 1]), "week": conv(sys.argv[i + 2])}
    key = os.environ.get("CWA_API_KEY", "").strip()
    c = cfg.get("cwa") or {}
    if not key or not c.get("county") or not c.get("town"):
        return None
    return retry(lambda: cwa.fetch(c["county"], c["town"], key))

def add_extras(cfg, data, now):
    """今日天氣卡：節氣、國定假日標籤，以及依優先順序排列的警告標籤"""
    t = data["today"]
    target = target_date(now)
    a = {"rain_pop": 50, "uv": 6, "aqi": 151, "cwa_hazards": ["颱風", "豪雨"]}
    a.update(cfg.get("alerts", {}))
    tags, alerts, hazards = [], [], []
    # 節氣
    try:
        term = extras.solar_term(target)
        if term: tags.append(term)
    except Exception as e:
        print("節氣計算失敗：", e)
    # 國定假日（行政院人事行政總處辦公日曆表）
    try:
        name = extras.holiday_name(target)
        if name:
            tags.append(name.split("/")[-1])
    except Exception as e:
        print("辦公日曆表取得失敗：", type(e).__name__, str(e)[:150])
    # 天氣警特報（中央氣象署）：颱風警報、豪雨特報等，顯示在溫度右側
    key = os.environ.get("CWA_API_KEY", "").strip()
    county = (cfg.get("cwa") or {}).get("county")
    if key and county and a["cwa_hazards"]:
        try:
            hazards = extras.cwa_hazards(county, key, a["cwa_hazards"])
        except Exception as e:
            print("天氣警特報取得失敗：", type(e).__name__, str(e)[:150])
    # 警告標籤優先順序：1. 帶口罩　2. 帶雨傘　3. 紫外線
    # 空氣品質：有環境部授權碼用環境部測站，否則用 Open-Meteo 預報
    try:
        mk = os.environ.get("MOENV_API_KEY", "").strip()
        if mk:
            aqi, src = extras.aqi_moenv(cfg["latitude"], cfg["longitude"], mk)
        else:
            aqi, src = extras.aqi_openmeteo(cfg["latitude"], cfg["longitude"], now)
        print(f"空氣品質 AQI {aqi}（{src}）")
        data["aqi"] = {"value": aqi, "source": src}
        if aqi >= a["aqi"]:
            alerts.append("帶口罩")
    except Exception as e:
        print("空氣品質取得失敗：", type(e).__name__, str(e)[:150])

    if t["pop"] >= a["rain_pop"]:
        alerts.append("☂ 帶雨傘")
    if t.get("uv", 0) >= a["uv"]:
        alerts.append("☀ 紫外線" + uv_level(t["uv"]))
    t["tags"], t["alerts"], t["hazards"] = tags, alerts, hazards

def render_location(loc, now, out, is_default):
    if "--input" in sys.argv:
        om = json.load(open(sys.argv[sys.argv.index("--input") + 1]))
    else:
        om = fetch(loc)
    data = build(om, now, location=loc["name"])   # 先全部用 Open-Meteo 建好

    # 今日天氣卡與溫度曲線改用中央氣象署；失敗時保留 Open-Meteo
    cache = load_cache(loc["id"])
    new_cache = cache
    try:
        raw = load_cwa(loc)
        if raw is None:
            print("未設定 CWA_API_KEY 或 cwa 欄位，今日天氣使用 Open-Meteo")
            data["footer_left"] = "資料來源：Open-Meteo"
        else:
            target = target_date(now)
            H = om["hourly"]; t0 = dt.datetime.fromisoformat(H["start"])
            om_by = {t0 + dt.timedelta(hours=i): (H["temperature_2m"][i], H["precipitation_probability"][i])
                     for i in range(len(H["temperature_2m"]))}
            new_cache = cwa.apply(data, raw, now, target, cache, om_by)
            data["footer_left"] = "今日：交通部中央氣象署　・　一週：Open-Meteo"
    except Exception as e:
        print("中央氣象署資料取得失敗，改用 Open-Meteo：", type(e).__name__, str(e)[:200])
        data["footer_left"] = "資料來源：Open-Meteo（氣象署資料暫時無法取得）"
    add_extras(loc, data, now)

    clk = clock_layout(**CLOCK)
    # 固定成 Kobo 端使用的數值，避免不同版本字型的寬度差異讓位置跑掉
    clk.update(x=1177, y=20, dw=44, cw=27, h=96)
    im = render(data, clk)
    # 給人看的預覽（含產生當下的時間）
    pv = im.copy(); dg = clock_digits(clk); D, C = clk["dw"], clk["cw"]; hm = now.strftime("%H%M")
    for off, n in [(0, hm[0]), (D, hm[1]), (2*D, "colon"), (2*D+C, hm[2]), (3*D+C, hm[3])]:
        pv.paste(dg[n], (clk["x"] + off, clk["y"]))

    suffixes = ["_" + loc["id"]] + ([""] if is_default else [])
    for sfx in suffixes:
        im.rotate(-90, expand=True).save(os.path.join(out, f"dashboard{sfx}_cw.png"))
        im.rotate(90, expand=True).save(os.path.join(out, f"dashboard{sfx}_ccw.png"))
        pv.save(os.path.join(out, f"preview{sfx}.png"))
        json.dump(data, open(os.path.join(out, f"data{sfx}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(new_cache, open(os.path.join(out, f"cwa_cache_{loc['id']}.json"), "w"), ensure_ascii=False)
    print("rendered", loc["id"], loc["name"], now.isoformat(timespec="minutes"))

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    cfg = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
    default, locs = locations(cfg)
    now = dt.datetime.now(ZoneInfo(cfg["timezone"])).replace(tzinfo=None)
    failed = []
    for loc in locs:
        try:
            render_location(loc, now, out, loc["id"] == default)
        except Exception as e:                       # 一個地點失敗，不影響其他地點
            print(f"地點 {loc['id']} 產生失敗：", type(e).__name__, str(e)[:200])
            failed.append(loc["id"])
    # 地點選單（給 Kobo 輕按電源鍵時顯示）
    from render import render_menu
    menu, buttons = render_menu(locs, default)
    menu.rotate(-90, expand=True).save(os.path.join(out, "menu_cw.png"))
    menu.rotate(90, expand=True).save(os.path.join(out, "menu_ccw.png"))
    menu.save(os.path.join(out, "menu_preview.png"))
    with open(os.path.join(out, "menu.txt"), "w") as f:
        for b in buttons:
            f.write("%s %d %d %d %d\n" % (b[0], b[1], b[2], b[3], b[4]))
    if default in failed:
        sys.exit(1)                                  # 預設地點失敗時讓排程標示為失敗，方便發現

if __name__ == "__main__":
    main()
