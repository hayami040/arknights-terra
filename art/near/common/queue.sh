# 排队：用 mkdir 占位（同一个名字只有一个程序建得成）。位子是 out/near/_queue/<类>_<号>/，里面再建一个 pid_<程序号> 的空文件夹说明谁占着。
# 用法：. queue.sh; take <类> <最多几个>    占到就返回，程序退出时自动让出来；等过 QUEUE_WAIT 秒（默认 3600）还没有就报错返回 1
QDIR="$ROOT/out/near/_queue"; SLOT=
give() { [ -n "$SLOT" ] && rmdir "$SLOT/pid_$$" "$SLOT" 2>/dev/null; SLOT=; }
sweep() {                                           # 收回死掉的位子：先抢着删里面的 pid 文件夹，抢到的那一个才删外面的，两个人同时收也不会误删新主人的
  for s in "$QDIR/$1"_*; do
    [ -d "$s" ] || continue; p=; for q in "$s"/pid_*; do [ -d "$q" ] && p="${q##*/pid_}"; done
    if [ -n "$p" ]; then kill -0 "$p" 2>/dev/null || { rmdir "$s/pid_$p" 2>/dev/null && rmdir "$s" 2>/dev/null && echo "排队：${s##*/} 的程序 $p 已经不在了，收回位子" >&2; }
    elif [ -n "$(find "$s" -maxdepth 0 -mmin +1 2>/dev/null)" ]; then rmdir "$s" 2>/dev/null; fi
  done
}
take() {
  mkdir -p "$QDIR"; t0=$(date +%s); told=
  while :; do
    i=1; while [ "$i" -le "$2" ]; do
      if mkdir "$QDIR/$1_$i" 2>/dev/null; then SLOT="$QDIR/$1_$i"; mkdir "$SLOT/pid_$$"; trap give EXIT; trap 'exit 130' INT TERM HUP; echo "排队：占到 $1_$i，等了 $(($(date +%s) - t0)) 秒" >&2; return 0; fi
      i=$((i + 1)); done
    sweep "$1"; [ $(($(date +%s) - t0)) -gt "${QUEUE_WAIT:-3600}" ] && { echo "排队：等了太久，$1 的 $2 个位子一直满着。看看 $QDIR 里是谁占着" >&2; return 1; }
    [ -z "$told" ] && { echo "排队：$1 的 $2 个位子满了，等着" >&2; told=1; }; sleep $((2 + $$ % 3))
  done
}
