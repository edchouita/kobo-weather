#!/bin/sh
# 由 NickelMenu 呼叫：在背景啟動 dashboard.sh，讓它不受 Nickel 結束影響
DIR=/mnt/onboard/.adds/dashboard
if command -v setsid >/dev/null 2>&1; then
    setsid /bin/sh "$DIR/dashboard.sh" >/dev/null 2>&1 &
else
    nohup /bin/sh "$DIR/dashboard.sh" >/dev/null 2>&1 &
fi
exit 0
