#!/bin/sh
# 環境檢測：不關閉 Kobo 原本介面，只收集資訊寫進 diag.log
DIR=/mnt/onboard/.adds/dashboard
OUT="$DIR/diag.log"
exec > "$OUT" 2>&1
echo "===== diag $(date) ====="
echo "--- version"; cat /mnt/onboard/.kobo/version; echo
echo "--- uname"; uname -a
NPID=$(pidof nickel)
[ -n "$NPID" ] && tr '\0' '\n' < /proc/$NPID/environ | grep -e '^INTERFACE=' -e '^WIFI_MODULE=' -e '^PLATFORM=' -e '^PRODUCT=' -e '^MODEL_NUMBER='
echo "--- network"; ifconfig 2>&1 | grep -A2 -e '^eth' -e '^wlan'
echo "--- tools"
for t in wget curl openssl busybox wpa_supplicant wpa_cli dhcpcd udhcpc rtcwake hwclock; do
    printf "%s: " "$t"; command -v $t || echo "(none)"
done
busybox 2>&1 | head -n 2
wget --help 2>&1 | head -n 5

echo "--- HTTP test (plain)"
rm -f /tmp/t1; wget -q -O /tmp/t1 "http://example.com/" ; echo "exit=$? size=$(wc -c < /tmp/t1 2>/dev/null)"
https_tests() {
for u in "https://pages.github.com/" "https://api.open-meteo.com/v1/forecast?latitude=25&longitude=121.5&current=temperature_2m" "https://example.com/"; do
    echo "--- HTTPS wget: $u"
    rm -f /tmp/t2; wget -q -O /tmp/t2 "$u"; echo "exit=$? size=$(wc -c < /tmp/t2 2>/dev/null)"
    head -c 200 /tmp/t2 2>/dev/null; echo
    if command -v curl >/dev/null 2>&1; then
        echo "--- HTTPS curl: $u"
        rm -f /tmp/t3; curl -s -m 20 -o /tmp/t3 "$u"; echo "exit=$? size=$(wc -c < /tmp/t3 2>/dev/null)"
    fi
done
}
echo "=== HTTPS 測試（校時前） date=$(date -u)"
https_tests
echo "--- 從 HTTP 回應標頭取得目前時間"
HDR=$(wget -S -O /dev/null "http://example.com/" 2>&1 | grep -i '^ *Date:' | head -n 1 | sed 's/^ *[Dd]ate: *//; s/ GMT.*//; s/\r//')
echo "header date: $HDR"
if [ -n "$HDR" ]; then
    date -u -D '%a, %d %b %Y %H:%M:%S' -s "$HDR" && echo "clock set OK" || echo "clock set FAILED"
fi
echo "=== HTTPS 測試（校時後） date=$(date -u)"
https_tests

echo "--- power supply"
for d in /sys/class/power_supply/*; do
    echo "[$d]"; for f in type status online present capacity; do [ -f "$d/$f" ] && echo "$f=$(cat $d/$f)"; done
done
echo "--- rtc"
ls -l /dev/rtc* 2>&1
ls /sys/class/rtc/rtc0/ 2>&1
cat /sys/class/rtc/rtc0/wakealarm 2>&1
cat /sys/class/rtc/rtc0/since_epoch 2>&1; date +%s
echo "--- suspend"
cat /sys/power/state 2>&1
ls /sys/power/ 2>&1
echo "--- wifi modules"
lsmod 2>&1 | head -n 20
P=$(tr '\0' '\n' < /proc/$NPID/environ 2>/dev/null | grep '^PLATFORM=' | cut -d= -f2)
ls -l /drivers/$P/wifi/ 2>&1
ls /etc/wpa_supplicant/ 2>&1
echo "--- input devices"
cat /proc/bus/input/devices 2>&1 | grep -e '^N:' -e '^H:'
echo "===== done ====="
sync
