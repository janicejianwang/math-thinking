import os
WORK=os.environ.get('WORK','/tmp/mt-work')   # 工作目录：放 PDF、渲染图、OCR 结果
OUT=os.environ.get('OUT','/tmp/mt-out')      # 输出目录：题图、答案图、data.js
import pypdfium2 as p, json, os, sys
from rapidocr_onnxruntime import RapidOCR
B=sys.argv[1]; eng=RapidOCR()
base=f'{WORK}/{B}'; os.makedirs(base+'/hi',exist_ok=True); os.makedirs(base+'/ocr',exist_ok=True)
for k in ['ans']+['%02d'%i for i in range(1,21)]:
    d=p.PdfDocument(f'{base}/{k}.pdf')
    for i in range(len(d)):
        out=f'{base}/hi/{k}_{i+1:02d}.png'; oj=f'{base}/ocr/{k}_{i+1:02d}.json'
        if os.path.exists(oj): continue
        pg=d[i]; w,h=pg.get_size(); s=(2600 if k=='ans' else 1800)/h
        if not os.path.exists(out): pg.render(scale=s).to_pil().convert('RGB').save(out)
        if k!='ans' and i<4: json.dump([],open(oj,'w')); continue
        from PIL import Image
        im=Image.open(out); f=1100/im.height
        sm=im.resize((int(im.width*f),1100)); tmp=f'{WORK}/{B}_ocr_tmp.png'; sm.save(tmp)
        r,_=eng(tmp)
        json.dump([[[[x/f,y/f] for x,y in b],t,float(c)] for b,t,c in (r or [])],open(oj,'w'),ensure_ascii=False)
    print(k,len(d),flush=True)
