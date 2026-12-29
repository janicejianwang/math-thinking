# 给 AI 助手的说明

「思维大通关 · 数学闯关营」：老师给自家孩子用的数学思维练习网站（私有仓库）。
题目和解析是老师购买的练习册扫描图：《思维创新大通关·数学一年级》、《学而思秘籍·小学数学思维培养》3级/4级。只给自家孩子用，不要公开，也不要搬到别的仓库。

## 文件
- `public/index.html`：整个网站（CSS、JS 都在里面，没有构建步骤）
- `public/password.js`：进入网站的密码（简单的门槛，不是真正的加密）
- `public/data.js`：一年级那本书的讲次、方法、答案；`QR`（学而思二维码）、`VID` / `PRE`（Google Drive 讲解视频和预习课的文件 ID）
- `public/g1/`、`public/b3/`、`public/b4/`：每讲一个 `L??.json`，里面是这一讲所有题图、答案图、方法图（data URI）；`b3/data.js`、`b4/data.js` 是 3级、4级的讲次和答案
- 桌面图标：`icon-180/192/512.png`、`icon-maskable-512.png`（安卓裁圆用，内容缩小过）、`favicon-32.png`，名字在 `manifest.webmanifest`；`display` 保持 `browser`，和中文课网站一致，学习记录才不容易分家
- 右下角二维码按钮：`public/qr.js`（qrcode-generator，MIT），默认生成 Firebase 网址
- 学习记录存在浏览器 localStorage（键 `sxdtg_v1`）

## 发布
推送到 `main` 就由 `.github/workflows/firebase-hosting.yml` 自动发布到 Firebase 项目 `math-thinking-8122a`。
网址：https://math-thinking-8122a.firebaseapp.com

只有改到 `public/`、`firebase.json` 或这个流程文件时才会发布（省 GitHub Actions 的免费分钟数）。推送后用 `gh run list -R janicejianwang/math-thinking` 看结果。

## 改网站要注意
- 老师的偏好：主色蓝色；标题用常规的「思源黑体」加粗（不要花哨字体）；左边导航用单色简单图标（不要彩色 emoji），导航字约 21px；界面文字简体中文，面向小学生。
- 题目、答案、方法图一律按讲打包在 `L??.json` 里，用 `I(path)` 输出 `<img data-src>`，由 `hyd()` 从包里填图。不要再把单张图片放进 `public/`（Claude 网页版那份同样的网站每个版本最多 512 个文件）。
- 题号：一年级 `01-05`；3级 `b3-01-05`，巅峰题 `b3-01-p`。学习记录按题号存，改题号会让旧记录对不上。
- 讲解视频：Firebase 上（域名是 web.app / firebaseapp.com）直接嵌入 Google Drive 播放器；在 Claude 里打开时改成点开新窗口。`VID`/`PRE` 用 `tools/drive_videos.py` 生成。
- 自动判分答案是 OCR 从答案书读的，个别数字可能错；老师报错时直接改 `public/b3/data.js` 或 `public/b4/data.js` 里那道题的 `"k"`。
- 加新书或重做题图：看 `tools/README.md`。
- 火柴棒趣题（一年级第 3 讲）的「摆火柴」板：配置在 `public/data.js` 的 `MATCH`（`s` 是一开始摆的式子，`_` 是空位；`box` 火柴盒多给的根数；`flip` 有倒影按钮；`cup` 酒杯题）。第 14 题（电梯灯管）没有配。
- 做题页顺序：题目 → 填答案 → 讲解视频。小题数和视频数一样多的题（多在优秀篇），每个小题下面先填答案，再接这一小题的视频。
