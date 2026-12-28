import os
WORK=os.environ.get('WORK','/tmp/mt-work')   # 工作目录：放 PDF、渲染图、OCR 结果
OUT=os.environ.get('OUT','/tmp/mt-out')      # 输出目录：题图、答案图、data.js
import json,re,os,sys,glob,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from seg_lessons import box,clean,squeeze,trim
B=sys.argv[1]; out=f'{OUT}/{B}'; os.makedirs(out+'/a',exist_ok=True)
pages=sorted(glob.glob(f'{WORK}/{B}/ocr/ans_*.json'))
cols=[]
for pj in pages:
    pn=os.path.basename(pj)[4:6]; js=json.load(open(pj))
    if not js: continue
    _im=np.asarray(Image.open(f'{WORK}/{B}/hi/ans_{pn}.png').convert('L')); H,W=_im.shape
    _ink=(_im[300:int(H*0.95)]<160).sum(0); _r=range(int(W*0.44),int(W*0.56)); mid=min(_r,key=lambda x:_ink[x-6:x+6].sum())
    ls=[(box(b),re.sub(r'^[【（(\[《]解析[】）)\]》]','【解析】',re.sub(r'^[【（(\[《]答案[】）)\]》]','【答案】',t.replace(' ','')))) for b,t,c in js]
    for ci,(x0,x1) in enumerate([(60,mid-8),(mid+4,W-50)]):
        cl=sorted([l for l in ls if x0-5<=l[0][0]<x1-60 and l[0][1]>120 and l[0][3]<H*0.965],key=lambda l:l[0][1])
        cols.append((pn,x0,x1,H,cl))
blocks=[];cur=None;lesson=None
for pn,x0,x1,H,cl in cols:
    ytop=120
    for (b,t) in cl:
        m=re.match(r'^第(\d+)讲',t); 
        if m and b[0]<x0+500: lesson=int(m[1]); 
        mk=None
        m2=re.match(r'^练习(\d+)$',t)
        if m2 and b[0]<x0+240: mk=int(m2[1])
        elif t.startswith('探索知识巅峰'): mk='巅峰'
        elif m: mk='hdr'
        if mk is not None:
            if cur is not None and ytop is not None: cur['parts'].append((pn,x0,x1,ytop,b[1]-8))
            if mk=='hdr': cur=None; ytop=None; continue
            cur={'L':lesson,'n':mk,'parts':[],'lines':[]}; blocks.append(cur); ytop=b[1]-8
            continue
        if cur is not None and t.startswith('【答案】') and cur.get('has') and isinstance(cur['n'],int) and not any(x.get('L')==lesson and x.get('n')==(cur['n']+1 if cur['n']<18 else '巅峰') for x in blocks):
            yb=b[1]-58
            cur['parts'].append((pn,x0,x1,ytop,yb))
            cur={'L':lesson,'n':cur['n']+1 if cur['n']<18 else '巅峰','parts':[],'lines':[],'guess':1}; blocks.append(cur); ytop=yb
            print('inferred',lesson,cur['n'])
        if cur is not None:
            if ytop is None: ytop=120
            if t.startswith('【答案】'): cur['has']=1
            cur['lines'].append(t)
    if cur is not None: cur['parts'].append((pn,x0,x1,ytop if ytop is not None else 120,int(H*0.965)))
    # next column continues
imgs={}
res={}
for bk in blocks:
    parts=[]
    for pn,x0,x1,y0,y1 in bk['parts']:
        if y1-y0<10: continue
        if pn not in imgs: imgs[pn]=np.asarray(Image.open(f'{WORK}/{B}/hi/ans_{pn}.png').convert('RGB'))
        a=clean(imgs[pn][y0:y1,x0:x1]); a=squeeze(a,40); a=trim(a)
        if a is not None: parts.append(a)
    if not parts: print('empty',bk['L'],bk['n']); continue
    Wm=max(p.shape[1] for p in parts)
    pad=lambda z: np.pad(z,((0,14),(0,Wm-z.shape[1]),(0,0)),constant_values=255)
    im=Image.fromarray(np.concatenate([pad(p) for p in parts]))
    if im.width>760: im=im.resize((760,int(im.height*760/im.width)))
    key=f"{bk['L']:02d}-{bk['n'] if bk['n']=='巅峰' else '%02d'%bk['n']}"
    fn=f'a/{key}.jpg'; im.save(f'{out}/{fn}',quality=78)
    txt=''.join(bk['lines']); m=re.search(r'【答案】(.*?)(【解析】|$)',txt)
    res[key]={'f':fn,'ans':m[1] if m else ''}
json.dump(res,open(f'{WORK}/{B}/ans.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
print(len(res),Counter(k[:2] for k in res))
