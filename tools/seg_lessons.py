import os
WORK=os.environ.get('WORK','/tmp/mt-work')   # 工作目录：放 PDF、渲染图、OCR 结果
OUT=os.environ.get('OUT','/tmp/mt-out')      # 输出目录：题图、答案图、data.js
import json,re,os,sys,glob,numpy as np,cv2
from PIL import Image
wd=cv2.wechat_qrcode_WeChatQRCode()
def box(b): xs=[p[0] for p in b]; ys=[p[1] for p in b]; return int(min(xs)),int(min(ys)),int(max(xs)),int(max(ys))
def lines(js): return [(box(b),t) for b,t,c in js]
def mask_qr(a):
    r,pts=wd.detectAndDecode(cv2.cvtColor(a,cv2.COLOR_RGB2BGR))
    for pp in pts:
        x0,y0=pp.min(0).astype(int);x1,y1=pp.max(0).astype(int)
        a[max(0,y0-14):y1+14,max(0,x0-14):x1+14]=255
    return a
def clean(a):
    a=a.copy().astype(int)
    # whiten pale backgrounds (light blue / light tints)
    g=a.mean(2); sat=a.max(2)-a.min(2)
    a[(g>215)&(sat<60)]=255
    return a.astype('uint8')
def squeeze(a,maxgap=50):
    ink=(a.mean(2)<200).sum(1)>2
    keep=[];run=0
    for i,v in enumerate(ink):
        if v: run=0; keep.append(i)
        else:
            run+=1
            if run<=maxgap: keep.append(i)
    return a[keep]
def trim(a):
    ink=a.mean(2)<200
    rows=np.where(ink.sum(1)>2)[0]; cols=np.where(ink.sum(0)>2)[0]
    if len(rows)==0 or len(cols)==0: return None
    return a[max(0,rows[0]-16):rows[-1]+16, max(0,cols[0]-16):cols[-1]+16]
def crop(img,y0,y1,x0,x1,drop=()):
    a=np.array(img)[y0:y1,x0:x1].copy()
    for (bx0,by0,bx1,by1) in drop:
        a[max(0,by0-y0-6):max(0,by1-y0+6), max(0,bx0-x0-6):max(0,bx1-x0+6)]=255
    a=mask_qr(a)
    a=clean(a)
    a=trim(squeeze(a))
    return a
HDR=('举一反三','挑战自我','探索知识巅峰')
def run(B,L,out):
    pages=sorted(glob.glob(f'{WORK}/{B}/ocr/{L}_*.json'))
    probs=[];meths=[];sec=None;cur=None
    for pj in pages:
        pn=os.path.basename(pj)[3:5]
        js=json.load(open(pj))
        if not js: continue
        ls=lines(js)
        img=Image.open(f'{WORK}/{B}/hi/{L}_{pn}.png').convert('RGB'); W,H=img.size
        X0,X1=int(W*0.06),int(W*0.94); YB=int(H*0.955)
        # skip pages w/ 知识点梳理 or comic
        txt=''.join(t for _,t in ls)
        if '知识点梳理' in txt or '知识导引' in txt: continue
        drop=[b for b,t in ls if re.search(r'APP扫码|拍照批改|学而思秘籍小学|^第\s*\d+\s*讲',t) or (b[3]>H*0.95)]
        marks=[]
        for b,t in ls:
            s=t.replace(' ','')
            m=re.match(r'^好方法(\d+)$',s)
            if m: marks.append((b[1],'method',int(m[1]),b));continue
            if s.startswith('【解析】') and b[0]<W*0.3: marks.append((b[1],'expl',0,b));continue
            if s in HDR or any(s.startswith(h) and len(s)<=len(h)+1 for h in HDR): marks.append((b[1],'hdr',s[:4] if not s.startswith('探索') else '探索知识巅峰',b));continue
            m=re.match(r'^练习(\d+)$',s)
            if m and b[0]<W*0.3: marks.append((b[1],'ex',int(m[1]),b));continue
            if s.startswith('学习笔记') and b[0]<W*0.35: marks.append((b[1],'note',0,b));continue
        marks.sort()
        for j,(y,kind,v,b) in enumerate(marks):
            ynext=marks[j+1][0]-12 if j+1<len(marks) else YB
            if kind=='method':
                a=crop(img,y-14,ynext,X0,X1,drop); meths.append({'n':v,'parts':[a]})
            elif kind=='expl':
                if meths: a=crop(img,y-14,ynext,X0,X1,drop); meths[-1]['parts'].append(a)
            elif kind=='hdr':
                sec=v
                if v=='探索知识巅峰':
                    a=crop(img,b[3]+10,ynext,X0,X1,drop); probs.append({'n':'巅峰','sec':v,'img':a,'pg':pn})
            elif kind=='ex':
                a=crop(img,y-12,ynext,X0,X1,drop); probs.append({'n':v,'sec':sec,'img':a,'pg':pn})
    os.makedirs(f'{out}/q',exist_ok=True);os.makedirs(f'{out}/m',exist_ok=True)
    meta={'probs':[],'meths':[]}
    for i,p in enumerate(probs):
        fn=f'q/{L}-{i+1:02d}.jpg'
        if p['img'] is None: print('EMPTY',L,p['n']);continue
        im=Image.fromarray(p['img'])
        if im.width>1000: im=im.resize((1000,int(im.height*1000/im.width)))
        im.save(f'{out}/{fn}',quality=82); meta['probs'].append({'n':p['n'],'sec':p['sec'],'f':fn,'w':im.width,'pg':p['pg']})
    for m in meths:
        fs=[]
        for k,a in enumerate(m['parts']):
            if a is None: continue
            im=Image.fromarray(a)
            if im.width>1000: im=im.resize((1000,int(im.height*1000/im.width)))
            fn=f'm/{L}-{m["n"]}-{k+1}.jpg'; im.save(f'{out}/{fn}',quality=82); fs.append(fn)
        meta['meths'].append({'n':m['n'],'f':fs})
    return meta
if __name__=='__main__':
    B=sys.argv[1]; out=f'{OUT}/{B}'
    Ls=sys.argv[2:] or ['%02d'%i for i in range(1,21)]
    allm=json.load(open(f'{WORK}/{B}/meta.json')) if os.path.exists(f'{WORK}/{B}/meta.json') else {}
    for L in Ls:
        allm[L]=run(B,L,out); print(L,len(allm[L]['probs']),[p['n'] for p in allm[L]['probs']],len(allm[L]['meths']),flush=True)
    json.dump(allm,open(f'{WORK}/{B}/meta.json','w'),ensure_ascii=False)
