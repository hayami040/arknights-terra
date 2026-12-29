# 泰拉势力关系地图

An interactive map of Terra, the world of *Arknights*: twenty factions on one continent, the people who stand for each of them, and the ties that run between them. In Chinese. Unofficial, non-commercial fan work.

网页：<https://hayami040.github.io/arknights-terra/>

![远景](docs/images/far.webp)

打开是整片泰拉大陆，二十个势力各占一块版图。走近一个势力，看到它的城和代表人物；人物之间的线把势力和势力连起来。

- 远景上有 32 个人、20 条跨国的线。鼠标停在一国上，国界亮起来；点进去，镜头推到这一国的近景。
- 二十国的近景一共 164 个人、181 条线。指到一个人，只亮他的线；指到一条线，旁边出一句话讲两个人的关系。朝画外的线能把人带到别的国家。
- 近景里名字底下带徽记的建筑可以再点进去，一共 28 家：莱茵生命、罗德岛本舰、龙门、岁家、整合运动……每家一个界面，照它自己的气质做。
- 其余 62 处建筑点开是一段介绍。
- 按 Esc、浏览器的后退、角上的“回到泰拉”都能退一层。

![炎国近景](docs/images/near.webp)

![莱茵生命](docs/images/org-rhine.webp)

![罗德岛本舰](docs/images/org-landship.webp)

## 打开

[直接打开网页](https://hayami040.github.io/arknights-terra/)。图是走到哪取到哪，全部加起来约 380 MB。

想离线看：点上面绿色的 Code 按钮，选 Download ZIP，解压。

- Mac：双击 `打开地图.command`。第一次系统可能拦一下，在文件上点右键选“打开”。
- 别的系统：装了 Python 的话，在解压出来的文件夹里跑下面这一句，再用浏览器开 <http://localhost:8794/>。

```sh
python3 -m http.server 8794 --bind 127.0.0.1 --directory site
```

直接双击 `site/index.html` 打不开：浏览器不让本地文件互相读取，要先起一个本机的小服务，上面两种办法做的就是这件事。

只在 Mac 的 Chrome 里测过，Safari、Firefox、手机都没测。字用的是 Mac 自带的宋体、苹方和手札体，别的系统上会换成那台电脑自己的字。

## 内容从哪来

- 人物和关系只认游戏原文：干员档案、语音、剧情，经 [PRTS](https://prts.wiki/) 查看。每条线留了一句原文和出处，没有原文依据的关系不画。
- 地理照官方设定集《大地巡旅》核对：国界、水陆、城的位置和样子。
- 人物一律用官方的干员头像；没有头像的重要人物只放了霜星和爱国者，用的是官方的敌人头像。
- 资料截到 2026 年 12 月 27 日。

自己发挥、不能当设定引用的地方：

- 人物在地图上站的具体位置是为了线短、少交叉排的，不代表他们真在那里。
- 罗德岛本舰和阿戈尔在远景上的位置是自己定的，官方地图没有标。
- 城和各家界面里的场景是照官方图重新搭的，不是原图；细处有补画。
- 干员归哪个势力，按“他为谁做事”分，和游戏里的标签有出入。

发现哪里错了，在 Issues 里写明哪个人或哪条关系、正确的是什么、在哪份档案或哪一关剧情里。

## 改代码

网页是手写的 HTML、CSS 和 JavaScript，没有打包这一步，也不用装依赖：改了 `site/` 里的文件，刷新就看得到。

自测要装 [Node](https://nodejs.org/) 和 Chrome（路径写的是 Mac 上的），先把上面的本机服务起在 8794，再跑：

```sh
node tools/site/check.mjs          # 全部自测，用真的鼠标、键盘、触摸把网页操作一遍
node tools/site/check.mjs --map    # 只查地图自己的，不进各家建筑
node tools/site/check.mjs rhine    # 只查一家，写它的代号
```

| 文件夹 | 里面是什么 |
|---|---|
| `site/` | 成品。`js/` 是地图的框架，`img/` 是远景和二十国近景，`data/` 是人、线、建筑的数据 |
| `site/orgs/<代号>/` | 28 家可以点进去的建筑，一家一个文件夹，各有自己的脚本、样式和图 |
| `site/places/` | 其余建筑的介绍页 |
| `tools/site/` | 把原始数据和渲染结果转成网页用的图和数据的脚本，还有自测 |
| `art/` | 画面是怎么做出来的：造地形、搭城、打光、上色的脚本。`near/` 是二十国近景，`orgs/` 是 28 家界面里的场景和材质 |
| `research/` | 整理过的调研：每个势力有谁、谁和谁是什么关系，每条都带一句原文和出处 |

**`art/` 和 `tools/site/` 里出图的脚本，在这个仓库里跑不出结果。** 它们要读官方图、游戏原文和渲染出来的中间数据（一共一百多 GB），官方的东西归鹰角网络，都没有放进仓库。这些脚本只供参考。出图用的是 [Blender](https://www.blender.org/) 和 [uv](https://docs.astral.sh/uv/) 带起来的 Python，Blender 的路径写的是作者电脑上的。

`main` 分支一更新，GitHub 会自动把 `site/` 发布到网页上。

## 授权

代码是 [MIT](LICENSE)；自己画的东西和写的文字是 CC BY-NC-SA 4.0，不能商用；《明日方舟》的角色、头像、徽记、原文和设定归鹰角网络。细目见 [LICENSE-CONTENT.md](LICENSE-CONTENT.md)。

这不是官方网站，和鹰角网络没有关系。权利人认为哪里不合适，请在 Issues 里留言，会尽快处理。
