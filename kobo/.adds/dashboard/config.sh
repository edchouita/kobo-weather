# ===== Kobo 資訊顯示器 設定檔 =====
# 修改後存檔即可，下次從選單啟動時生效。

# 圖片來源（GitHub 自動排程產生的圖片）。留空 = 顯示 test_cw.png / test_ccw.png 測試畫面。
# 請把 edchouita 換成你自己的 GitHub 帳號名稱
SERVER_URL="https://raw.githubusercontent.com/edchouita/kobo-weather/output"

# 橫式畫面的轉向：cw 或 ccw
# 畫面上下顛倒時，把 cw 改成 ccw（或反過來）
ROTATION="cw"

# 圖片檔名（$SERVER_URL/$IMAGE_NAME），雲端兩種轉向都會產生
IMAGE_NAME="dashboard_${ROTATION}.png"

# 多久檢查一次新圖（秒）。600 = 10 分鐘；圖片沒變就不會刷新畫面
FETCH_INTERVAL=600

# 多久做一次整張閃爍刷新，清除殘影（秒）。3600 = 1 小時
FULL_REFRESH_INTERVAL=3600

# 是否顯示時鐘（1 = 顯示，0 = 不顯示）
CLOCK_ENABLED=1

# 時鐘左上角位置（橫式畫面座標，像素），需與畫面預留的空白處對齊
CLOCK_X=1177
CLOCK_Y=20
# 時鐘數字圖的尺寸（與 digits_cw / digits_ccw 裡的圖片一致，改版面時才需要動）
DIGIT_W=44
COLON_W=27
DIGIT_H=96

# 時區（台灣 UTC+8 的寫法是 CST-8）
TZ_VALUE="CST-8"

# 下載圖片時，順便用伺服器回應的時間校正 Kobo 時鐘（1 = 是）
TIME_SYNC=1

# 電源鍵：按住超過這個毫秒數再放開 = 結束顯示並重新開機；較短的按壓 = 立刻更新畫面
LONG_PRESS_MS=2500
