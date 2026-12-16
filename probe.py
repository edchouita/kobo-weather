"""暫時用：檢查節日、空氣品質、颱風警報資料來源"""
import os, sys, json, urllib.request, urllib.parse
out = os.path.join(sys.argv[1], "probe"); os.makedirs(out, exist_ok=True)
key = os.environ.get("CWA_API_KEY", "")
def get(name, url, hide=None):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "kobo-weather"})
        with urllib.request.urlopen(req, timeout=30) as r:
            b = r.read()
        open(os.path.join(out, name), "wb").write(b)
        print(name, "OK", len(b))
    except Exception as e:
        print(name, "ERR", type(e).__name__, str(e)[:200])
get("dgpa_dataset.json", "https://data.gov.tw/api/v2/rest/dataset/14718")
get("cwa_W-C0033-001.json", "https://opendata.cwa.gov.tw/api/v1/rest/datastore/W-C0033-001?" + urllib.parse.urlencode({"Authorization": key, "format": "JSON"}))
get("cwa_W-C0034-005.json", "https://opendata.cwa.gov.tw/api/v1/rest/datastore/W-C0034-005?" + urllib.parse.urlencode({"Authorization": key, "format": "JSON"}))
get("moenv_aqi_nokey.json", "https://data.moenv.gov.tw/api/v2/aqx_p_432?format=json&limit=3")
get("om_air.json", "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=25.0263&longitude=121.5434&current=us_aqi,pm2_5&hourly=us_aqi&timezone=Asia%2FTaipei&forecast_days=2")
d = json.load(open(os.path.join(out, "dgpa_dataset.json")))
for res in d["result"]["distribution"]:
    desc = res.get("resourceDescription", "")
    if desc.startswith(("115年", "116年")) and "Google" not in desc:
        get(desc[:4] + ".csv", res["resourceDownloadUrl"])
