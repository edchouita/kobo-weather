# Kobo 天氣資訊顯示器

把家裡閒置的 Kobo 電子書閱讀器，變成一台常駐的**天氣資訊顯示器**。

電子紙不發光、不刺眼，放在桌上或門口，一眼就能看到今天的天氣、溫度變化、降雨機率與一週預報。天氣資料由 GitHub 在雲端自動整理成圖片，**家裡不需要另外架設電腦、樹莓派或伺服器**，Kobo 只要連上 Wi-Fi 就能顯示。

今日天氣採用**交通部中央氣象署**的鄉鎮預報，一週預報採用 **Open-Meteo**，兼顧在地準確度與完整的七日資訊。

## 畫面預覽

下圖是雲端最新產生的畫面（每天 6 次自動更新）：

![最新畫面](https://raw.githubusercontent.com/edchouita/kobo-weather/output/preview.png)

| 區塊 | 內容 |
|---|---|
| 標題列 | 地點、日期、時鐘（時鐘由 Kobo 每分鐘自己更新） |
| 今日天氣卡 | 天氣狀況、最低到最高溫、體感溫度、紫外線指數、最高降雨機率、空氣品質指標（AQI） |
| 節氣與假日標籤 | 當天是二十四節氣或國定假日（含補假）時，卡片右上角會出現外框標籤，例如「冬至」「行憲紀念日」 |
| 特殊警報 | 颱風警報、豪雨特報等，以黑底大框顯示在溫度右側，平常不出現 |
| 警告標籤 | 只有在達到警示條件時才出現的黑底標籤，詳見下方「警告與提醒」 |
| 溫度曲線 | 06:00–24:00 逐小時溫度曲線，分成上午、下午、傍晚、晚上四個時段，各時段標示天氣圖示、起訖溫度與最高降雨機率 |
| 一週預測 | 右側六張小卡，顯示未來六天的天氣、溫度與降雨機率 |

晚上 23:05 那次更新起，今日天氣卡與溫度曲線會改為顯示**明天**的預報，天氣描述前會加上「明天・」。

## 警告與提醒

平常都不顯示，只有達到條件時才會出現在今日天氣卡上。

**特殊警報（溫度右側，黑底大框）**

| 標籤 | 出現條件 | 資料來源 |
|---|---|---|
| 颱風警報、豪雨特報 | 所在縣市目前有中央氣象署發布的警特報 | 中央氣象署 天氣特報 |

**提醒標籤（卡片右下角）**：依下列順序排列，空間不夠時優先保留前面的項目。

| 優先順序 | 標籤 | 出現條件 |
|---|---|---|
| 1 | 帶口罩 | 空氣品質指標 AQI ≥ 151（對所有族群不健康） |
| 2 | ☂ 帶雨傘 | 今日最高降雨機率 ≥ 50% |
| 3 | ☀ 紫外線高量／過量／危險 | 紫外線指數 ≥ 6 |

空氣品質的數值與等級（良好、普通、不佳、不良、非常差、危害）平常就會顯示在降雨機率旁邊。

各項門檻都可以在 `config.json` 的 `alerts` 調整，例如想在 AQI 超過 100（對敏感族群不健康）時就提醒帶口罩，把 `aqi` 改成 `101`；想多監看大雨或低溫特報，可以在 `cwa_hazards` 加上 `"大雨"`、`"低溫"`。

## 天氣資料來源

畫面分成兩個區塊，各自使用不同的資料來源：

| 畫面區塊 | 資料來源 | 原因 |
|---|---|---|
| 今日天氣卡、溫度曲線、四個時段、紫外線指數 | **交通部中央氣象署**（鄉鎮天氣預報） | 以鄉鎮市區公所為預報點，使用官方天氣用語，最貼近在地 |
| 右側一週預測 | **Open-Meteo** | 氣象署的一週預報在第 4 天之後沒有降雨機率，Open-Meteo 六天都有 |
| 國定假日標籤 | **行政院人事行政總處** 政府行政機關辦公日曆表 | 官方公告的放假日與補假，每年自動抓取最新版本，不需要授權碼 |
| 二十四節氣標籤 | 程式依太陽位置自行計算 | 不需要網路資料；已與臺北市政府公告的 2026 年曆象表逐一核對 |
| 颱風警報、豪雨特報 | **中央氣象署** 天氣特報 | 使用同一組氣象署授權碼 |
| 空氣品質 | **環境部**（選用）或 **Open-Meteo** | 有設定環境部授權碼時，使用離你最近的空品測站即時 AQI；沒有時，使用 Open-Meteo 未來 12 小時的空氣品質預報 |

- 使用中央氣象署資料需要**免費申請授權碼**（見安裝步驟一）。沒有設定授權碼、或氣象署暫時無法連線時，今日天氣會**自動改用 Open-Meteo**，畫面不會中斷。頁尾會顯示當次實際使用的資料來源。
- 氣象署的鄉鎮預報一天發布 4 次（約 05:30、11:30、17:30、23:30），預報內容大約每 6 小時更新一次。
- 氣象署預報只包含尚未過去的時段。為了讓溫度曲線從早上 6 點起保持完整，程式會保留先前執行時取得的逐時資料（存在 `output` 分支的 `cwa_cache.json`），已經過去的時段沿用當時的預報值。

## 更新時間

為了省電、也避免半夜打擾，雲端與 Kobo 只在固定時間更新。雲端比 Kobo 早 10 分鐘製圖，預留 GitHub 排程延遲的緩衝：

| 雲端製圖 | Kobo 下載新圖 | 顯示內容 |
|---|---|---|
| 05:55 | 06:05 | 今天 |
| 09:55 | 10:05 | 今天 |
| 13:55 | 14:05 | 今天 |
| 17:55 | 18:05 | 今天 |
| 21:55 | 22:05 | 今天 |
| 22:55 | 23:05 | **明天**（一直顯示到隔天 06:05） |

- 23:05 之後到隔天 06:05 之前，Kobo 不會再連線；右上角時鐘照常每分鐘更新（時鐘由 Kobo 自己畫，不需要網路）。
- 萬一 GitHub 排程延遲超過 10 分鐘，Kobo 發現圖片還沒更新時，會每 10 分鐘再試一次，最多 1 小時。
- 想立刻更新雲端畫面，可以到儲存庫的 Actions 分頁，點 **render → Run workflow** 手動執行。

## 運作原理

```
中央氣象署（今日天氣）＋ Open-Meteo（一週預報）
        │  每天 05:55、09:55、13:55、17:55、21:55、22:55
        ▼
GitHub Actions（雲端排程）── 整理資料、畫成電子紙圖片
        │
        ▼
儲存庫的 output 分支（存放最新圖片）
        │  Kobo 在 06:05、10:05、14:05、18:05、22:05、23:05 透過 Wi-Fi 下載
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
| 中央氣象署開放資料會員 | 免費註冊，用來取得授權碼（建議申請；沒有時今日天氣改用 Open-Meteo） |

整個安裝過程**不需要寫程式**，只需要下載、複製檔案和修改幾行設定。

---

## 安裝步驟

### 步驟一：建立自己的雲端排程

1. 登入 GitHub，打開本專案頁面，按右上角的 **Fork**，把專案複製到你自己的帳號。
2. 在你 Fork 出來的儲存庫中，編輯 `config.json`，設定要顯示的地點（可以一個或多個）：

   ```json
   {
     "timezone": "Asia/Taipei",
     "default": "daan",
     "locations": [
       {
         "id": "daan",
         "name": "臺北市大安區",
         "latitude": 25.0263,
         "longitude": 121.5434,
         "cwa": { "county": "臺北市", "town": "大安區" }
       },
       {
         "id": "miaoli",
         "name": "苗栗縣苗栗市",
         "latitude": 24.5602,
         "longitude": 120.8214,
         "cwa": { "county": "苗栗縣", "town": "苗栗市" }
       }
     ]
   }
   ```

   - `default`：預設地點的代號。Kobo 平常顯示這個地點。
   - `id`：地點代號，只能用英文小寫與數字，Kobo 的選單會用到。
   - `name`：畫面左上角顯示的地名。
   - `latitude` / `longitude`：緯度與經度，供 Open-Meteo 一週預報與空氣品質使用。可以在 Google 地圖上對地點按右鍵，第一行就是座標。
   - **建議填行政區中心的座標，不要填自己家的精確位置**，因為儲存庫是公開的。
   - `cwa.county`：縣市名稱，請用正式全名，例如 `臺北市`、`苗栗縣`（「台」或「臺」都可以）。
   - `cwa.town`：鄉鎮市區名稱，例如 `大安區`、`苗栗市`、`礁溪鄉`。

   雲端每次會替每個地點各產生一組圖片：`dashboard_<代號>_cw.png`、`dashboard_<代號>_ccw.png`、`preview_<代號>.png`。

3. 申請中央氣象署授權碼，並加入 GitHub Secrets（**每個使用者都要自己申請**）：
   1. 到 [中央氣象署氣象資料開放平臺](https://opendata.cwa.gov.tw/) 免費註冊會員並登入。
   2. 在會員頁面點「取得授權碼」，複製那一串文字。
   3. 回到你的 GitHub 儲存庫，依序點 **Settings → Secrets and variables → Actions → New repository secret**。
   4. **Name** 填 `CWA_API_KEY`（大小寫要完全一樣），**Secret** 貼上授權碼，按 **Add secret**。

   > **授權碼請只放在 GitHub Secrets 裡**，不要寫進任何檔案或貼到公開的地方。儲存庫是公開的，寫進檔案任何人都看得到；放在 Secrets 裡只有自動排程讀得到，執行紀錄中也會自動遮蔽。
   >
   > 如果暫時不想申請，可以略過這一步，今日天氣會改用 Open-Meteo，也不會顯示颱風警報與豪雨特報。

   **選用：環境部空氣品質授權碼。**想使用官方空品測站的即時數值時，到 [環境部環境資料開放平臺](https://data.moenv.gov.tw/) 免費註冊會員並申請 API 金鑰，再用同樣方式新增一個名為 `MOENV_API_KEY` 的 Secret。沒有設定也沒關係，空氣品質會改用 Open-Meteo 的預報。

4. 啟用自動排程：到儲存庫的 **Actions** 分頁。Fork 出來的儲存庫預設會停用排程，請按 **I understand my workflows, go ahead and enable them**。
5. 手動執行第一次：在 Actions 分頁左側點 **render**，再按右側的 **Run workflow**。
6. 等一到兩分鐘，執行結果出現綠色勾勾後，用瀏覽器打開下面網址（把 `你的帳號` 換成你的 GitHub 帳號名稱），看得到天氣畫面就成功了：

   ```
   https://raw.githubusercontent.com/你的帳號/kobo-weather/output/preview.png
   ```

之後 GitHub 會在每天 05:55、09:55、13:55、17:55、21:55、22:55（臺灣時間）自動更新。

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

## 多個地點

可以在 `config.json` 設定多個地點，再到 Kobo 的 `.adds/nm/dashboard` 為每個地點加一個選單項目：

```
menu_item:main:台北:nickel_wifi:autoconnect
  chain_success:cmd_spawn:quiet:/bin/sh /mnt/onboard/.adds/dashboard/start.sh daan
menu_item:main:苗栗:nickel_wifi:autoconnect
  chain_success:cmd_spawn:quiet:/bin/sh /mnt/onboard/.adds/dashboard/start.sh miaoli
```

- 第一行的 `台北`、`苗栗` 是選單上顯示的名稱，最後的 `daan`、`miaoli` 是 `config.json` 裡的地點代號。
- 從選單選了非預設的地點後，會先顯示該地點的天氣；到了下一次整張刷新（預設約 10 分鐘後），會自動換回預設地點（Kobo `config.sh` 的 `DEFAULT_LOCATION`）。
- 每個地點的圖片會分別存在 Kobo 上，換回預設地點時直接顯示，不需要重新下載，深夜也能正常切換。

## 設定說明

### 雲端設定（`config.json`）

| 欄位 | 說明 |
|---|---|
| `timezone` | 時區，台灣為 `Asia/Taipei` |
| `default` | 預設地點的代號 |
| `locations[].id` | 地點代號（英文小寫與數字） |
| `locations[].name` | 畫面顯示的地名 |
| `locations[].latitude`、`longitude` | 地點座標（Open-Meteo 一週預報與空氣品質使用） |
| `locations[].cwa.county` | 中央氣象署的縣市名稱 |
| `locations[].cwa.town` | 中央氣象署的鄉鎮市區名稱 |
| `alerts.rain_pop` | 降雨機率達到多少（%）顯示「帶雨傘」，預設 50 |
| `alerts.uv` | 紫外線指數達到多少顯示警告，預設 6 |
| `alerts.aqi` | 空氣品質指標達到多少顯示「帶口罩」，預設 151 |
| `alerts.cwa_hazards` | 要顯示在溫度右側的氣象署警特報種類，預設 `["颱風", "豪雨"]`，可加上 `"大雨"`、`"低溫"`、`"陸上強風"` 等 |

支援全台 22 個縣市（含澎湖、金門、連江）的所有鄉鎮市區。程式會依縣市自動選用氣象署對應的資料集，不需要自己查資料集代碼。

### GitHub Secrets

| 名稱 | 說明 |
|---|---|
| `CWA_API_KEY` | 中央氣象署授權碼。沒有設定時，今日天氣改用 Open-Meteo，也不會顯示颱風警報與豪雨特報 |
| `MOENV_API_KEY` | 環境部授權碼（選用）。沒有設定時，空氣品質改用 Open-Meteo 預報 |

警告門檻寫在 `render.py` 開頭：`RAIN_ALERT`（降雨機率，預設 50）與 `UV_ALERT`（紫外線指數，預設 6）。

### Kobo 設定（`.adds/dashboard/config.sh`）

| 設定 | 預設值 | 說明 |
|---|---|---|
| `SERVER_URL` | — | 圖片來源，要換成你自己的 GitHub 帳號。留空則顯示測試畫面 |
| `DEFAULT_LOCATION` | `daan` | 預設地點代號，要與 `config.json` 的 `default` 一致 |
| `ROTATION` | `cw` | 橫放的方向。畫面上下顛倒時改成 `ccw` |
| `FETCH_TIMES` | `06:05 10:05 14:05 18:05 22:05 23:05` | 每天幾點下載新圖片（要與雲端排程配合） |
| `RETRY_MINUTES` | `60` | 整點時若圖片還沒更新，之後每 10 分鐘重試，最多重試多久（分鐘） |
| `FULL_REFRESH_INTERVAL` | `600` | 多久整張閃爍刷新一次，用來清除電子紙殘影（秒）；選了其他地點時，這時也會換回預設地點 |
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
| 頁尾顯示「氣象署資料暫時無法取得」 | 確認 `CWA_API_KEY` 已加入 Secrets，且 `config.json` 的縣市與鄉鎮名稱正確。可以到 Actions 頁面點開最新一次執行，在「產生畫面」步驟看錯誤訊息 |
| 畫面一直是測試畫面 | 確認 `SERVER_URL` 的帳號名稱正確，並用瀏覽器打開圖片網址確認雲端有產生圖片 |
| 其他問題 | 查看 Kobo 上的 `.adds/dashboard/dashboard.log`（執行紀錄）與 `diag.log`（環境檢測結果） |

## 專案檔案

| 檔案 | 用途 |
|---|---|
| `main.py` | 雲端主程式：抓天氣資料、產生圖片 |
| `cwa.py` | 中央氣象署鄉鎮預報：今日天氣卡與溫度曲線 |
| `extras.py` | 二十四節氣、國定假日、天氣警特報、空氣品質 |
| `build_data.py` | 把 Open-Meteo 資料整理成畫面需要的格式（一週預報，以及氣象署無法使用時的備援） |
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
| `cwa_cache.json` | 氣象署逐時資料的暫存，讓溫度曲線在預報更新後仍保持完整 |

## 資料來源與致謝

- 今日天氣資料：資料來源為[交通部中央氣象署](https://www.cwa.gov.tw/)，依「[政府資料開放授權條款－第 1 版](https://data.gov.tw/license)」使用
- 國定假日：[行政院人事行政總處](https://www.dgpa.gov.tw/)「政府行政機關辦公日曆表」，依政府資料開放授權條款使用
- 空氣品質：[環境部](https://data.moenv.gov.tw/)，依政府資料開放授權條款使用；或 Open-Meteo Air Quality API
- 節氣計算：[PyEphem](https://rhodesmill.org/pyephem/)
- 一週預報資料：Weather data by [Open-Meteo.com](https://open-meteo.com/)，依 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授權（免費服務限非商業使用）
- [NickelMenu](https://github.com/pgaskin/NickelMenu)：Kobo 主選單擴充工具
- [FBInk](https://github.com/NiLuJe/FBInk)：電子紙顯示工具（GPL-3.0，請自行向原作者下載）
- 中文字型：[Noto Sans CJK](https://github.com/notofonts/noto-cjk)（SIL Open Font License）

## 授權

本專案的程式碼以 [MIT 授權](LICENSE) 釋出：可以自由使用、修改、散布（包括商業用途），只需保留原始的版權與授權聲明。本專案不提供任何保證。

MIT 授權只涵蓋本專案自己的程式碼。天氣資料、NickelMenu、FBInk 與字型依各自的授權條款使用，請見上方「資料來源與致謝」。若要用於商業用途，請留意 Open-Meteo 的免費服務僅限非商業使用，需另行申請其付費方案；中央氣象署的開放資料則可在標示出處的前提下商業使用。
