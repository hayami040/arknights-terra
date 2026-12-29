#!/bin/sh
# 网页要的几遍全部渲出来，到 out/orgs/kawalerielki/arena/pass/。可以只写要的：render.sh wide:on tall:white …。同时最多跑两张
cd "$(dirname "$0")/../../../.." || exit 1; A=art/orgs/kawalerielki/arena; O=out/orgs/kawalerielki/arena/pass; mkdir -p $O
B="$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender"
one() { v=${1%%:*}; p=${1##*:}; case $p in on) z=2; s=170;; on2) z=1.5; s=90;; off) z=1.5; s=150;; white) z=1.5; s=110;; mask) z=1.5; s=64;; flag|place) z=.75; s=32;; seed) z=1.5; s=1;; jumbo) z=8; s=200;; esac
  crop=; [ $p = jumbo ] && { [ $v = wide ] && crop=560,20,880,330 || crop=240,70,580,370; }; e=hdr; [ $p = jumbo ] && e=png
  "$B" -b --factory-startup -P $A/arena.py -- $v $p $PWD/$O/$v-$p.$e $z $s $crop 2>&1 | grep -E "Error|line [0-9]|Saved" ; }
if [ "$1" = -1 ]; then one "$2"; exit; fi
[ $# = 0 ] && set -- wide:on tall:on wide:off tall:off wide:white tall:white wide:on2 tall:on2 wide:mask wide:seed wide:flag wide:place tall:mask tall:seed tall:flag tall:place wide:jumbo tall:jumbo
printf '%s\n' "$@" | xargs -P 2 -I{} "$0" -1 {}
