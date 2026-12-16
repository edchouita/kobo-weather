"""暫時用：抓中央氣象署鄉鎮預報原始資料，確認欄位格式"""
import os, sys, json, urllib.request, urllib.parse
key = os.environ.get("CWA_API_KEY", "")
out = sys.argv[1]
if not key:
    print("no CWA_API_KEY"); sys.exit(0)
for tag, ds in (("3day", "F-D0047-061"), ("week", "F-D0047-063")):
    for loc_param in ("LocationName", "locationName"):
        q = urllib.parse.urlencode({"Authorization": key, "format": "JSON", loc_param: "大安區"})
        url = f"https://opendata.cwa.gov.tw/api/v1/rest/datastore/{ds}?{q}"
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                body = r.read()
            j = json.loads(body)
            open(os.path.join(out, f"cwa_{tag}_{loc_param}.json"), "w", encoding="utf-8").write(json.dumps(j, ensure_ascii=False, indent=1))
            print(tag, loc_param, "OK", len(body))
        except Exception as e:
            print(tag, loc_param, "ERR", type(e).__name__, str(e)[:200])
