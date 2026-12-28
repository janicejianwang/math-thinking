import json,numpy as np
from PIL import Image
R=json.load(open('marks.json'))
pages=['ans_%02d.png'%i for i in range(3,31)]
cols=[]  # (page, cx, markers ys)
for p in pages:
    W,H,o=R[p]; n=int(p[4:6])
    dl,dr=(137,1140) if n%2 else (200,1203)
    L=[x for x in o if x[1]<700]; Rr=[x for x in o if x[1]>=700]
    cl=int(np.median([x[1] for x in L])) if L else dl
    cr=int(np.median([x[1] for x in Rr])) if Rr else dr
    cols.append((p,cl,sorted(x[0] for x in L)))
    cols.append((p,cr,sorted(x[0] for x in Rr)))
# build sequence of segments
segs=[];cur=None
TOP,BOT=110,2860
for p,cx,ys in cols:
    y=TOP
    for my in ys:
        if cur is not None and my-12>y: cur.append((p,cx,y,my-12))
        cur=[]; segs.append(cur); y=my-12
    if cur is not None: cur.append((p,cx,y,BOT))
print(len(segs))
imgs={}
def band_filter(arr):
    arr=arr.copy(); arr[:, -45:]=255
    g=arr.mean(2); ink=g<200
    orange=(arr[...,0]>200)&(arr[...,0]-arr[...,2]>90)
    rows=ink.any(1)
    out=[];i=0;H=len(rows)
    bands=[]
    while i<H:
        if rows[i]:
            j=i
            while j<H and rows[j:j+6].any(): j+=1
            bands.append((i,j)); i=j
        else: i+=1
    keep=[]
    for a,b in bands:
        ik=ink[a:b].sum(); oc=orange[a:b].sum()
        if 45<b-a<110 and oc>0.5*ik and not ink[a:b,:90].any(): continue   # lesson heading
        keep.append(arr[max(0,a-8):b+8])
    return keep
for k,s in enumerate(segs):
    parts=[]
    for p,cx,y0,y1 in s:
        if p not in imgs: imgs[p]=np.asarray(Image.open('hi/'+p).convert('RGB'))
        a=imgs[p][y0:y1, cx-25:cx+930]
        parts+=band_filter(a)
    if not parts: print('empty',k); continue
    W=max(x.shape[1] for x in parts)
    sp=np.full((14,W,3),255,np.uint8)
    out=np.concatenate(sum([[x,sp] for x in parts],[]),0)
    im=Image.fromarray(out)
    im=im.resize((760,int(im.height*760/im.width)))
    im.save(f'site/a/{k:03d}.jpg',quality=80)
