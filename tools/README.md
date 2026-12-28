# 做题图和答案的工具（不会被发布）

只有加新书、重做题图时才用。网站本身只看 `public/`。

## 新加一本「思维培养」那种书（每讲：好方法+例题+解析，练习1–18，探索知识巅峰；答案书两栏）
```bash
pip install --break-system-packages rapidocr-onnxruntime opencv-contrib-python pypdfium2 pillow scipy
export WORK=/tmp/mt-work OUT=/tmp/mt-out
# 1. 把 PDF 放成 $WORK/<书id>/01.pdf … 20.pdf 和 $WORK/<书id>/ans.pdf
python3 ocr_pages.py b5          # 渲染每页并 OCR（两核约 40 分钟/本，可后台跑）
python3 seg_lessons.py b5        # 按「好方法N / 【解析】 / 练习N / 探索知识巅峰」切题图、方法图（用微信二维码检测把二维码涂白）
python3 seg_answers.py b5        # 切答案书：自动找两栏分界、「第N讲」「练习N」；OCR 把【答案】读成（答案）也能认
python3 gen_book_data.py b5      # 生成 $OUT/b5/data.js（讲名、图标、自动判分答案）—— 先在 T 里加上新书的讲名
python3 make_bundles.py $OUT b5 ../public
cp $OUT/b5/data.js ../public/b5/ && 在 index.html 里加 <script src="b5/data.js">
```
- `gen_book_data.py` 只把「一个数（可带单位）」或 2–3 个数的答案设成自动判分，其余（列举、填表、画图）让孩子看答案自己判断。
- 切完要抽查：拼一张每个答案图开头 70 像素的总览图，看「练习N」编号是否对齐。

## 第一本（思维创新大通关·一年级）的旧脚本
`firstbook/`：按橙色圆形题号切题（`det.py`、`crop_q.py`、`crop_a.py`），`qr3.py` 识别学而思二维码。这本书的版式和别的书不同，只作参考。
