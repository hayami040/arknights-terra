#!/bin/sh
# 拍小样：样子/拍.sh 输出.png "?bg=a&p=寒檀&h=提丰"
D="$(cd "$(dirname "$0")" && pwd)"; "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir="$D/../_tmp/chrome" --disable-component-update --disable-background-networking --allow-file-access-from-files --hide-scrollbars --force-device-scale-factor=1 --window-size=1440,900 --virtual-time-budget=3000 --screenshot="$1" "file://$D/小样.html$2" >/dev/null 2>&1; echo "$1"
