# 给 AI 助手的说明

「思维大通关 · 数学闯关营」：老师给自家孩子用的数学思维练习网站（私有仓库）。
题目和解析是老师购买的练习册扫描图：《思维创新大通关·数学一年级》、《学而思秘籍·小学数学思维培养》3级/4级。只给自家孩子用，不要公开，也不要搬到别的仓库。

## 文件
- `public/index.html`：整个网站（CSS、JS 都在里面，没有构建步骤）
- `public/password.js`：进入网站的密码（简单的门槛，不是真正的加密）
- `public/data.js`：一年级那本书的讲次、方法、答案；`QR`（学而思二维码）、`VID` / `PRE`（Google Drive 讲解视频和预习课的文件 ID）
- `public/g1/`、`public/b3/`、`public/b4/`：每讲一个 `L??.json`，里面是这一讲所有题图、答案图、方法图（data URI）；`b3/data.js`、`b4/data.js` 是 3级、4级的讲次和答案
- 学习记录存在浏览器 localStorage（键 `sxdtg_v1`）

## 发布
推送到 `main` 就由 `.github/workflows/firebase-hosting.yml` 自动发布到 Firebase 项目 `math-thinking-8122a`。
网址：https://math-thinking-8122a.firebaseapp.com
