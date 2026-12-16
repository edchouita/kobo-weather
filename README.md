# Kobo 天氣資訊顯示器

把家裡閒置的 Kobo 電子書閱讀器，變成一台常駐的**天氣資訊顯示器**。

電子紙不發光、不刺眼，放在桌上或門口，一眼就能看到今天的天氣、溫度變化、降雨機率與一週預報。天氣資料由 GitHub 在雲端自動整理成圖片，**家裡不需要另外架設電腦、樹莓派或伺服器**，Kobo 只要連上 Wi-Fi 就能顯示。

## 畫面預覽

下圖是雲端最新產生的畫面（每 30 分鐘自動更新）：

![最新畫面](https://raw.githubusercontent.com/edchouita/kobo-weather/output/preview.png)

| 區塊 | 內容 |
|---|---|
| 標題列 | 地點、日期、時鐘（時鐘由 Kobo 每分鐘自己更新） |
| 今日天氣卡 | 天氣狀況、最低到最高溫、體感溫度、紫外線指數、最高降雨機率 |
| 警告標籤 | 降雨機率 ≥ 50% 顯示「攜帶雨具」；紫外線指數 ≥ 6 顯示紫外線警告 |
| 溫度曲線 | 06:00–24:00 逐小時溫度曲線，分成上午、下午、傍晚、晚上四個時段，各時段標示天氣圖示、起訖溫度與最高降雨機率 |
| 一週預測 | 右側六張小卡，顯示未來六天的天氣、溫度與降雨機率 |

每天 22:00 之後，今日天氣卡與溫度曲線會自動切換成**明天**的預報。

## 運作原理

```
Open-Meteo 天氣資料
        │  每 30 分鐘
        ▼
GitHub Actions（雲端排程）── 整理資料、畫成電子紙圖片
        │
        ▼
儲存庫的 output 分支（存放最新圖片）
        │  Kobo 每 10 分鐘透過 Wi-Fi 檢查
        ▼
Kobo 下載新圖片並顯示，右上角時鐘由 Kobo 自己更新
```

- 雲端部分完全免費（公開儲存庫的 GitHub Actions 不限時數）。
- 圖片沒有變化時，Kobo 不會重新刷新畫面，避免一直閃爍。
- Kobo 每次下載時會順便用網路時間校正自己的時鐘。

## 需要準備

| 項目 | 說明 |
|---|---|
| Kobo 閱讀器 | 本專案在 **Kobo Aura H2O（第一代，1080×1430）**、韌體 4.38 上測試。其他機型請先看「支援機型與限制」 |
| USB 傳輸線與電源 | 顯示期間 Kobo 需要一直接著電源 |
| 家用 Wi-Fi | Kobo 要能連上網路 |
| 電腦 | 用來複製檔案到 Kobo（Windows、Mac 都可以） |
| GitHub 帳號 | 免費註冊即可，用來執行雲端排程 |

整個安裝過程**不需要寫程式**，只需要下載、複製檔案和修改幾行設定。

---

## 安裝步驟

### 步驟一：建立自己的雲端排程

1. 登入 GitHub，打開本專案頁面，按右上角的 **Fork**，把專案複製到你自己的帳號。
2. 在你 Fork 出來的儲存庫中，編輯 `config.json`，改成你想顯示的地點：

   ```json
   {
     "name": "臺北市大安區",
     "latitude": 25.0263,
     "longitude": 121.5434,
     "timezone": "Asia/Taipei"
   }
   ```

   - `name`：畫面左上角顯示的地名。
   - `latitude` / `longitude`：緯度與經度。可以在 Google 地圖上對地點按右鍵，第一行就是座標。
   - **建議填行政區中心的座標，不要填自己家的精確位置**，因為儲存庫是公開的。

3. 啟用自動排程：到儲存庫的 **Actions** 分頁。Fork 出來的儲存庫預設會停用排程，請按 **I understand my workflows, go ahead and enable them**。
4. 手動執行第一次：在 Actions 分頁左側點 **render**，再按右側的 **Run workflow**。
5. 等一到兩分鐘，執行結果出現綠色勾勾後，用瀏覽器打開下面網址（把 `你的帳號` 換成你的 GitHub 帳號名稱），看得到天氣畫面就成功了：

   ```
   https://raw.githubusercontent.com/你的帳號/kobo-weather/output/preview.png
   ```

之後 GitHub 會在每小時的 07 分與 37 分自動更新。

### 步驟二：在 Kobo 安裝 NickelMenu

[NickelMenu](https://github.com/pgaskin/NickelMenu) 會在 Kobo 的主選單加上自訂項目，用來啟動資訊顯示器。

1. 到 [NickelMenu 下載頁](https://github.com/pgaskin/NickelMenu/releases) 下載最新版的 `KoboRoot.tgz`。
2. 用 USB 線把 Kobo 接上電腦，在 Kobo 畫面上按「連接」。
3. 把 `KoboRoot.tgz` 放進 Kobo 磁碟裡的 `.kobo` 資料夾。
   - `.kobo` 是隱藏資料夾。Windows 請在檔案總管開啟「顯示隱藏的項目」；Mac 請在 Finder 按 `Command + Shift + .`。
4. 安全移除 Kobo 並拔線，Kobo 會自動安裝並重新開機。

### 步驟三：安裝 FBInk

[FBInk](https://github.com/NiLuJe/FBInk) 是在電子紙上顯示圖片的工具。

1. 到 FBInk 作者在 MobileRead 論壇的 [發布文章](https://www.mobileread.com/forums/showthread.php?t=299110)，下載 **Kobo 版**的壓縮檔。
2. 解壓縮後，裡面有一個 `KoboRoot.tgz`。用 [7-Zip](https://www.7-zip.org/) 之類的解壓縮軟體打開它（**不要**把它放進 Kobo 的 `.kobo` 資料夾）。
3. 從裡面取出兩個檔案：
   - `usr/local/fbink/bin/fbink`
   - `usr/local/fbink/lib/libfbink.so.1.0.0`，**取出後改名為 `libfbink.so.1`**
4. 這兩個檔案等一下會放進 Kobo 的 `.adds/dashboard/bin/` 資料夾。

### 步驟四：把顯示程式複製到 Kobo

1. 在本專案頁面按綠色的 **Code → Download ZIP**，下載後解壓縮。
2. 把解壓後 `kobo` 資料夾裡的 **`.adds` 資料夾**，整個複製到 Kobo 磁碟的根目錄（如果 Kobo 上已經有 `.adds`，就合併進去）。
3. 把步驟三取出的 `fbink` 與 `libfbink.so.1` 放進 Kobo 的 `.adds/dashboard/bin/`。
4. 用記事本打開 Kobo 上的 `.adds/dashboard/config.sh`，把 `SERVER_URL` 那一行的 `edchouita` 換成**你自己的 GitHub 帳號名稱**後存檔。

完成後，Kobo 上的檔案結構應該是：

```
.adds/
├── nm/
│   └── dashboard              ← 主選單設定
└── dashboard/
    ├── bin/
    │   ├── fbink              ← 步驟三取得
    │   └── libfbink.so.1      ← 步驟三取得
    ├── digits_cw/             ← 時鐘數字圖片
    ├── digits_ccw/
    ├── config.sh              ← 設定檔
    ├── dashboard.sh           ← 主程式
    ├── start.sh
    ├── diag.sh                ← 環境檢測
    ├── test_cw.png            ← 測試畫面
    ├── test_ccw.png
    └── 說明.txt
```

### 步驟五：開始使用

1. 安全移除 Kobo 並拔線，然後接上 USB 電源。
2. 打開 Kobo 主選單，點 **「資訊顯示」**。
3. Kobo 會先連上 Wi-Fi，然後切換成天氣畫面。請把 Kobo **橫放**。

---

## 操作方式

| 動作 | 效果 |
|---|---|
| 主選單 →「資訊顯示」 | 啟動天氣顯示器 |
| **短按**電源鍵 | 立刻下載並更新畫面 |
| **按住電源鍵約 3 秒再放開** | 結束顯示，Kobo 重新開機回到一般閱讀模式 |
| 主選單 →「資訊顯示：環境檢測」 | 不切換畫面，只檢查網路、時鐘等環境，結果寫在 `diag.log` |

## 設定說明

### 雲端設定（`config.json`）

| 欄位 | 說明 |
|---|---|
| `name` | 畫面顯示的地名 |
| `latitude`、`longitude` | 地點座標 |
| `timezone` | 時區，台灣為 `Asia/Taipei` |

警告門檻寫在 `render.py` 開頭：`RAIN_ALERT`（降雨機率，預設 50）與 `UV_ALERT`（紫外線指數，預設 6）。

### Kobo 設定（`.adds/dashboard/config.sh`）

| 設定 | 預設值 | 說明 |
|---|---|---|
| `SERVER_URL` | — | 圖片來源，要換成你自己的 GitHub 帳號。留空則顯示測試畫面 |
| `ROTATION` | `cw` | 橫放的方向。畫面上下顛倒時改成 `ccw` |
| `FETCH_INTERVAL` | `600` | 多久檢查一次新圖片（秒） |
| `FULL_REFRESH_INTERVAL` | `3600` | 多久整張閃爍刷新一次，用來清除電子紙殘影（秒） |
| `CLOCK_ENABLED` | `1` | 是否顯示時鐘 |
| `TZ_VALUE` | `CST-8` | Kobo 時鐘的時區（台灣為 UTC+8） |
| `LONG_PRESS_MS` | `2500` | 電源鍵按多久算「長按」（毫秒） |

## 支援機型與限制

- 畫面版型是依照 **1080×1430** 解析度設計的（Kobo Aura H2O 第一代）。其他解析度的機型需要調整 `render.py` 的版面與 `dashboard.sh` 的螢幕尺寸，目前尚未測試。
- NickelMenu 需要 Kobo 韌體 4.6 以上。
- 2024 年以後的新機型（例如 Clara BW、Clara Colour、Libra Colour）硬體平台不同，請先確認 NickelMenu 與 FBInk 是否支援。
- 顯示期間 Kobo 不會休眠，請一直接著電源。
- 天氣資料來自 Open-Meteo 的網格預報，地點會對應到最近的網格點，與實際位置可能有數公里差距。
- GitHub 的排程在尖峰時段可能延遲幾分鐘到半小時。公開儲存庫若長時間沒有更新，GitHub 可能停用排程；本專案會每 25 天自動提交一次來保持啟用。

## 疑難排解

| 狀況 | 處理方式 |
|---|---|
| 主選單沒有「資訊顯示」 | 確認 NickelMenu 已安裝，且 `.adds/nm/dashboard` 檔案存在 |
| 點了「資訊顯示」沒反應 | 它會先連 Wi-Fi，請確認 Kobo 在 Wi-Fi 範圍內，並確認 `bin` 資料夾內有 `fbink` 與 `libfbink.so.1` |
| 畫面上下顛倒 | 把 `config.sh` 的 `ROTATION` 改成另一個值 |
| 畫面一直是測試畫面 | 確認 `SERVER_URL` 的帳號名稱正確，並用瀏覽器打開圖片網址確認雲端有產生圖片 |
| 其他問題 | 查看 Kobo 上的 `.adds/dashboard/dashboard.log`（執行紀錄）與 `diag.log`（環境檢測結果） |

## 專案檔案

| 檔案 | 用途 |
|---|---|
| `main.py` | 雲端主程式：抓天氣資料、產生圖片 |
| `build_data.py` | 把 Open-Meteo 資料整理成畫面需要的格式 |
| `render.py` | 畫面版型、天氣圖示與警告門檻 |
| `config.json` | 地點名稱與座標 |
| `.github/workflows/render.yml` | GitHub Actions 自動排程設定 |
| `kobo/.adds/` | 要複製到 Kobo 的檔案 |

雲端產生的檔案放在 `output` 分支：

| 檔案 | 用途 |
|---|---|
| `dashboard_cw.png`、`dashboard_ccw.png` | 給 Kobo 的圖片（兩種橫放方向） |
| `preview.png` | 橫式預覽圖 |
| `data.json` | 整理後的天氣資料 |

## 資料來源與致謝

- 天氣資料：Weather data by [Open-Meteo.com](https://open-meteo.com/)，依 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授權（非商業使用）
- [NickelMenu](https://github.com/pgaskin/NickelMenu)：Kobo 主選單擴充工具
- [FBInk](https://github.com/NiLuJe/FBInk)：電子紙顯示工具（GPL-3.0，請自行向原作者下載）
- 中文字型：[Noto Sans CJK](https://github.com/notofonts/noto-cjk)（SIL Open Font License）

## 授權

本專案的程式碼以 [MIT 授權](LICENSE) 釋出：可以自由使用、修改、散布（包括商業用途），只需保留原始的版權與授權聲明。本專案不提供任何保證。

MIT 授權只涵蓋本專案自己的程式碼。天氣資料、NickelMenu、FBInk 與字型依各自的授權條款使用，請見上方「資料來源與致謝」。
