#!/bin/sh
# Kobo 資訊顯示器主程式
# 流程：確認 Wi-Fi → 關閉 Kobo 閱讀介面 (Nickel) → 循環：定時抓圖、每分鐘更新時鐘
# 電源鍵：短按 = 立刻更新畫面；按住約 3 秒再放開 = 結束並重新開機，回到一般閱讀模式。

DIR=/mnt/onboard/.adds/dashboard
. "$DIR/config.sh"
export TZ="$TZ_VALUE"
: "${LONG_PRESS_MS:=2500}"

FBINK="$DIR/bin/fbink"
# fbink 需要同資料夾裡的 libfbink.so.1
export LD_LIBRARY_PATH="$DIR/bin${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
LOG="$DIR/dashboard.log"
CUR="$DIR/current.png"
TMP="$DIR/download.tmp"
HDR=/tmp/kobo-dashboard.hdr
PIDFILE=/tmp/kobo-dashboard.pid
CHARGER=/sys/class/power_supply/mc13892_charger/online

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') $*" >> "$LOG"
    if [ "$(wc -c < "$LOG")" -gt 200000 ]; then
        tail -n 500 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
    fi
}

# ---------- 啟動檢查 ----------
if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
    exit 0   # 已經在執行
fi
echo $$ > "$PIDFILE"
log "===== start ====="

chmod +x "$FBINK" 2>/dev/null
if [ ! -f "$FBINK" ]; then
    log "ERROR: 找不到 $FBINK"
    exit 1
fi

# 從 Nickel 取得 Wi-Fi 介面名稱等資訊
NPID=$(pidof nickel)
INTERFACE=eth0
if [ -n "$NPID" ]; then
    eval "$(tr '\0' '\n' < /proc/$NPID/environ | grep -e '^INTERFACE=' -e '^WIFI_MODULE=' -e '^PLATFORM=')"
fi
log "INTERFACE=$INTERFACE WIFI_MODULE=$WIFI_MODULE PLATFORM=$PLATFORM"

have_ip() { ifconfig "$INTERFACE" 2>/dev/null | grep -q 'inet addr'; }

if [ -n "$SERVER_URL" ]; then
    i=0
    while ! have_ip && [ $i -lt 60 ]; do sleep 1; i=$((i+1)); done
    have_ip && log "Wi-Fi OK" || log "WARN: Wi-Fi 未連線，先用現有畫面"
fi

# ---------- 關閉 Kobo 閱讀介面，避免它覆蓋畫面或進入休眠 ----------
# 注意：不關 wpa_supplicant / dhcpcd，讓 Wi-Fi 保持連線
for p in nickel hindenburg sickel fickel adobehost foxitpdf iink fmon; do
    killall -TERM "$p" 2>/dev/null
done
sleep 2
log "Nickel stopped"

# ---------- 電源鍵 ----------
MAIN=$$
REFRESH=0
trap 'REFRESH=1' USR1

button_watch() {
    exec 3< /dev/input/event0          # 一直開著，按下與放開的事件才不會漏掉
    PS=0; PU=0
    while true; do
        EV=$(dd bs=16 count=1 <&3 2>/dev/null | od -An -v -tu2)
        set -- $EV
        if [ $# -lt 7 ]; then
            # 讀不懂按鍵資料時退回舊做法：任何按鍵都結束，確保一定能離開
            log "button parse failed ($EV) -> reboot"
            "$FBINK" -q -c -f -m -M "Rebooting..."
            rm -f "$PIDFILE"; sync; reboot; exit 0
        fi
        # input_event：秒(2) 微秒(2) type code value
        SEC=$(( $1 + $2 * 65536 )); USEC=$(( $3 + $4 * 65536 ))
        [ "$5" = 1 ] && [ "$6" = 116 ] || continue   # 只處理電源鍵 (KEY_POWER)
        if [ "$7" = 1 ]; then
            PS=$SEC; PU=$USEC
        elif [ "$7" = 0 ] && [ "$PS" != 0 ]; then
            MS=$(( (SEC - PS) * 1000 + (USEC - PU) / 1000 )); PS=0
            if [ $MS -ge "$LONG_PRESS_MS" ]; then
                log "power button long press (${MS}ms) -> reboot"
                "$FBINK" -q -c -f -m -M "Rebooting..."
                rm -f "$PIDFILE"
                sync
                reboot
                exit 0
            else
                log "power button short press (${MS}ms) -> refresh"
                kill -USR1 $MAIN
            fi
        fi
    done
}
button_watch &

# ---------- 功能 ----------
is_png() { [ -s "$1" ] && [ "$(dd if="$1" bs=1 skip=1 count=3 2>/dev/null)" = "PNG" ]; }

FAILS=0
reconnect() {
    log "try reconnect wifi"
    if command -v dhcpcd >/dev/null 2>&1; then
        dhcpcd -n "$INTERFACE" >/dev/null 2>&1
    elif command -v udhcpc >/dev/null 2>&1; then
        udhcpc -i "$INTERFACE" -q -n -t 5 >/dev/null 2>&1
    fi
}

sync_time() {   # 用 HTTP 回應標頭的 Date 校正時鐘
    [ "$TIME_SYNC" = "1" ] || return
    D=$(grep -i '^ *date:' "$HDR" | head -n 1 | sed 's/^ *[Dd]ate: *//; s/ GMT.*//; s/\r//')
    [ -n "$D" ] || return
    if date -u -D '%a, %d %b %Y %H:%M:%S' -s "$D" >/dev/null 2>&1; then
        hwclock -w -u 2>/dev/null
    fi
}

CHANGED=0
fetch() {
    CHANGED=0
    if [ -z "$SERVER_URL" ]; then
        [ -f "$CUR" ] || { cp "$DIR/test_$ROTATION.png" "$CUR"; CHANGED=1; }
        return 0
    fi
    rm -f "$TMP"
    if wget -S -T 30 -O "$TMP" "$SERVER_URL/$IMAGE_NAME" > /dev/null 2> "$HDR" && is_png "$TMP"; then
        FAILS=0
        sync_time
        if [ -f "$CUR" ] && cmp -s "$TMP" "$CUR"; then
            rm -f "$TMP"
        else
            mv "$TMP" "$CUR"; CHANGED=1
            log "new image (charger=$(cat $CHARGER 2>/dev/null))"
        fi
        return 0
    fi
    FAILS=$((FAILS+1))
    log "fetch failed ($FAILS): $(tail -n 1 "$HDR" 2>/dev/null)"
    [ $FAILS -ge 3 ] && { reconnect; FAILS=0; }
    [ -f "$CUR" ] || { cp "$DIR/test_$ROTATION.png" "$CUR"; CHANGED=1; }
    return 1
}

P0=x; P1=x; P2=x; P3=x
SCREEN_W=1080
SCREEN_H=1430
put_digit() {  # put_digit 檔名 橫式x位移 寬度
    lx=$((CLOCK_X + $2))
    if [ "$ROTATION" = "ccw" ]; then
        px=$CLOCK_Y
        py=$((SCREEN_H - lx - $3))
    else
        px=$((SCREEN_W - CLOCK_Y - DIGIT_H))
        py=$lx
    fi
    "$FBINK" -q -g file="$DIR/digits_$ROTATION/$1.png",x=$px,y=$py
}

show_full() {
    "$FBINK" -q -c -f -g file="$CUR"
    P0=x; P1=x; P2=x; P3=x
    [ "$CLOCK_ENABLED" = "1" ] && put_digit colon $((DIGIT_W*2)) $COLON_W
}

draw_clock() {  # 每位數字是一張小圖，只重畫有變的那一位
    [ "$CLOCK_ENABLED" = "1" ] || return
    HM=$(date +%H%M)
    for i in 0 1 2 3; do
        d=$(echo "$HM" | cut -c$((i+1)))
        eval "prev=\$P$i"
        if [ "$d" != "$prev" ]; then
            case $i in
                0) off=0 ;;
                1) off=$DIGIT_W ;;
                2) off=$((DIGIT_W*2 + COLON_W)) ;;
                3) off=$((DIGIT_W*3 + COLON_W)) ;;
            esac
            put_digit "$d" $off $DIGIT_W
            eval "P$i=$d"
        fi
    done
}

# ---------- 主循環 ----------
LAST_FETCH=0
LAST_FULL=0
while true; do
    NOW=$(date +%s)
    if [ "$REFRESH" = 1 ] || [ $LAST_FETCH -eq 0 ] || [ $((NOW - LAST_FETCH)) -ge "$FETCH_INTERVAL" ] || [ $((NOW - LAST_FETCH)) -lt 0 ]; then
        FORCE=$REFRESH; REFRESH=0
        fetch
        LAST_FETCH=$(date +%s)
        if [ "$CHANGED" = 1 ] || [ "$FORCE" = 1 ] || [ $LAST_FULL -eq 0 ]; then
            show_full
            LAST_FULL=$LAST_FETCH
        fi
    fi
    NOW=$(date +%s)
    if [ $((NOW - LAST_FULL)) -ge "$FULL_REFRESH_INTERVAL" ] || [ $((NOW - LAST_FULL)) -lt 0 ]; then
        show_full
        LAST_FULL=$NOW
    fi
    draw_clock
    S=$(date +%S | sed 's/^0//')
    sleep $((60 - ${S:-0})) &
    SLP=$!
    wait $SLP          # 電源鍵短按會中斷等待，立刻更新
    kill $SLP 2>/dev/null
done
