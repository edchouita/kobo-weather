# kobo-weather

把閒置的 Kobo 電子書閱讀器變成天氣資訊顯示器。

- GitHub Actions 每 30 分鐘向 [Open-Meteo](https://open-meteo.com/) 取得天氣預報，畫成電子紙用的灰階圖片。
- 圖片發布在 `output` 分支，Kobo 透過 HTTPS 下載後顯示；右上角的時鐘由 Kobo 自己每分鐘更新。
- 地點設定在 `config.json`（使用行政區中心座標）。

## 檔案

| 檔案 | 用途 |
|---|---|
| `main.py` | 抓資料、產生圖片 |
| `build_data.py` | 把 Open-Meteo 資料整理成畫面需要的格式 |
| `render.py` | 畫面版型 |
| `config.json` | 地點名稱與座標 |
| `.github/workflows/render.yml` | 自動排程 |

## 輸出（`output` 分支）

- `dashboard_cw.png`、`dashboard_ccw.png`：給 Kobo 的直式圖（橫放閱讀，兩種轉向）
- `preview.png`：橫式預覽
- `data.json`：整理後的天氣資料

天氣資料：Weather data by [Open-Meteo.com](https://open-meteo.com/)（CC BY 4.0）
