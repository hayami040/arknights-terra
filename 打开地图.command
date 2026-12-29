#!/bin/zsh
# 双击这个文件打开泰拉地图。
#
# 为什么不能直接双击 site/index.html：浏览器不让本地文件互相读取，
# 页面的脚本、数据和图都取不到。所以这里先在本机起一个小服务，
# 再让浏览器去开它。只在本机，不联网。
# 看完把这个终端窗口关掉，服务就停了。
#
# 服务会告诉浏览器“每次先问一声文件变了没有”（下面的 no-cache）。
# 不说这一句，浏览器会自己估个期限，直接用存下的旧文件：改过画面以后，
# 连强制刷新都可能还是旧的（2026-12-29 用户碰到过）。
# 网页用 localhost 打开，不用 127.0.0.1：两个是同一台电脑，但浏览器当成两个地方。
# 127.0.0.1 底下还存着以前的旧文件，没过期就不会来问；localhost 底下是干净的。
# 在旧标签页里刷新，服务会把它转到 localhost。自测脚本仍连 127.0.0.1，不转。

cd "$(dirname "$0")/site" || { echo "找不到 site 文件夹，这个文件要和 site 放在一起。"; exit 1; }

command -v python3 >/dev/null || { echo "这台电脑上没找到 python3，起不了服务。"; exit 1; }

# 这个端口上开着的是不是这张地图
is_ours() { curl -s --max-time 2 "http://127.0.0.1:$1/" | grep -q '<title>泰拉</title>'; }
# 开着的这份会不会让浏览器每次先问（2026-12-29 以前起的那种不会）
asks_first() { curl -sI --max-time 2 "http://127.0.0.1:$1/" | grep -qi '^cache-control: *no-cache'; }
# 这个端口有没有被占
in_use() { lsof -nP -iTCP:$1 -sTCP:LISTEN >/dev/null 2>&1; }

# 只在 Chrome 里测过，装了就用它，没装用默认浏览器
show() {
  if [ -d "/Applications/Google Chrome.app" ]; then
    open -a "Google Chrome" "$1"
  else
    open "$1"
  fi
}

port=8794
while in_use $port; do
  if is_ours $port; then
    if asks_first $port; then
      echo "地图已经开着，直接打开 http://localhost:$port/"
      show "http://localhost:$port/"
      exit 0
    fi
    echo "$port 上开着的是以前那种服务，刷新会看到旧画面，不用它。那个旧窗口可以关掉。"
  fi
  port=$((port + 1))
  [ $port -gt 8803 ] && { echo "8794 到 8803 这十个端口都被别的程序占着，起不了服务。"; exit 1; }
done

echo "泰拉地图开在 http://localhost:$port/"
echo "看完关掉这个窗口就行。"

# 等服务起来再开浏览器，最多等 5 秒
( for i in {1..50}; do is_ours $port && break; sleep 0.1; done; show "http://localhost:$port/" ) &

python3 -I - $port >/dev/null 2>&1 <<'SERVER'
import os, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        # 人在旧地址上打开或刷新：转到 localhost，那里没有存着旧文件
        ask = self.headers
        if ask.get("Host", "").startswith("127.0.0.1") and ask.get("Sec-Fetch-Dest") == "document" and "Headless" not in ask.get("User-Agent", ""):
            self.send_response(302)
            self.send_header("Location", f"http://localhost:{self.server.server_port}{self.path}")
            self.send_header("Content-Length", "0")
            self.end_headers()
        else:
            super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def send_head(self):
        # 日期只要不一样就重新给。原来只认“更新”的：换回旧版时文件日期变早，会一直答没变
        since = self.headers.get("If-Modified-Since")
        try:
            same = since == self.date_time_string(os.stat(self.translate_path(self.path)).st_mtime)
        except OSError:
            same = False
        if since and not same:
            del self.headers["If-Modified-Since"]
        return super().send_head()

ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
SERVER
echo "服务停了（退出码 $?）。"
