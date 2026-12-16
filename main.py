"""Kobo 資訊顯示器：抓 Open-Meteo 天氣 → 畫圖 → 輸出給 Kobo 的 PNG

用法：python main.py 輸出資料夾 [--input 本機JSON檔]
"""
import sys, os, json, datetime as dt, urllib.request, urllib.parse
from zoneinfo import ZoneInfo
from render import render, clock_layout, clock_digits, W
from build_data import build

HERE = os.path.dirname(os.path.abspath(__file__))
# 時鐘位置必須與 Kobo 的 config.sh 一致（CLOCK_X=1177 CLOCK_Y=20 DIGIT_W=44 COLON_W=27 DIGIT_H=96）
CLOCK = dict(font_size=72, right_x=W - 50, top_y=20, cell_h=96)

def fetch(cfg):
    q = {
        "latitude": cfg["latitude"], "longitude": cfg["longitude"], "timezone": cfg["timezone"],
        "forecast_days": 8,
        "hourly": "temperature_2m,precipitation_probability,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,apparent_temperature_max,"
                 "apparent_temperature_min,precipitation_probability_max,uv_index_max",
    }
    url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(q)
    with urllib.request.urlopen(url, timeout=30) as r:
        j = json.load(r)
    h = j["hourly"]
    return {"utc_offset_seconds": j["utc_offset_seconds"],
            "hourly": {"start": h["time"][0], "temperature_2m": h["temperature_2m"],
                       "precipitation_probability": h["precipitation_probability"],
                       "weather_code": h["weather_code"]},
            "daily": j["daily"]}

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    cfg = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
    if "--input" in sys.argv:
        om = json.load(open(sys.argv[sys.argv.index("--input") + 1]))
    else:
        om = fetch(cfg)
    now = dt.datetime.now(ZoneInfo(cfg["timezone"])).replace(tzinfo=None)
    data = build(om, now, location=cfg["name"])
    clk = clock_layout(**CLOCK)
    # 固定成 Kobo 端使用的數值，避免不同版本字型的寬度差異讓位置跑掉
    clk.update(x=1177, y=20, dw=44, cw=27, h=96)
    im = render(data, clk)
    im.rotate(-90, expand=True).save(os.path.join(out, "dashboard_cw.png"))
    im.rotate(90, expand=True).save(os.path.join(out, "dashboard_ccw.png"))
    # 給人看的預覽（含產生當下的時間）
    pv = im.copy(); dg = clock_digits(clk); D, C = clk["dw"], clk["cw"]; hm = now.strftime("%H%M")
    for off, n in [(0, hm[0]), (D, hm[1]), (2*D, "colon"), (2*D+C, hm[2]), (3*D+C, hm[3])]:
        pv.paste(dg[n], (clk["x"] + off, clk["y"]))
    pv.save(os.path.join(out, "preview.png"))
    json.dump(data, open(os.path.join(out, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("rendered", now.isoformat(timespec="minutes"), "clock", {k: clk[k] for k in ("x", "y", "dw", "cw", "h")})

if __name__ == "__main__":
    main()
