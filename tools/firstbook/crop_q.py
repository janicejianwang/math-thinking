import json,numpy as np
from PIL import Image
R=json.load(open('marks.json'))
def squeeze(a,maxgap=60):
    ink=(a.mean(2)<205).sum(1)>1
    keep=[];run=0
    for i,v in enumerate(ink):
        if v: run=0; keep.append(i)
        else:
            run+=1
            if run<=maxgap: keep.append(i)
    return a[keep]
def trim(a):
    ink=(a.mean(2)<205)
    rows=np.where(ink.sum(1)>1)[0]; cols=np.where(ink.sum(0)>1)[0]
    y0,y1=rows[0],rows[-1]; x0,x1=cols[0],cols[-1]
    return a[max(0,y0-14):y1+14, max(0,x0-14):x1+14]
for L in ['%02d'%i for i in range(1,11)]:
    qs=[]
    for f in sorted(x for x in R if x.startswith(L)):
        W,H,o=R[f]
        o=sorted(x for x in o if 46<=x[2]<=56 and 46<=x[3]<=56 and x[1]<200)
        if not o: continue
        img=np.asarray(Image.open('hi/'+f).convert('RGB')).astype(int)
        for j,(y,x,h,w) in enumerate(o):
            yend=o[j+1][0]-12 if j+1<len(o) else int(H*0.93)
            x1=min(W-40,x+1085)
            ca=img[y-12:yend, x-12:x1].copy()
            bg=(ca[...,0]>225)&(ca[...,1]>195)&(ca[...,2]<215)&(ca[...,2]>110)
            ca[bg]=255
            # QR block
            from scipy import ndimage
            gm=(ca[...,1]>110)&(ca[...,0]<120)&(ca[...,2]<130)
            gm[:, :820]=False
            gm=ndimage.binary_dilation(gm,iterations=6)
            lab,n=ndimage.label(gm)
            for s_ in ndimage.find_objects(lab):
                if s_[0].stop-s_[0].start>120:
                    ca[max(0,s_[0].start-10):s_[0].stop+10, max(0,s_[1].start-10):s_[1].stop+10]=255
            # orange border on right
            rx=ca[:, 900:]; m=(rx[...,0]>200)&(rx[...,0]-rx[...,2]>80); rx[m]=255
            ca=trim(squeeze(ca.astype('uint8')))
            qs.append(Image.fromarray(ca))
    for i,c in enumerate(qs):
        if c.width>1000: c=c.resize((1000,int(c.height*1000/c.width)))
        c.save(f'site/q/{L}-{i+1:02d}.jpg',quality=82)
    print(L,len(qs))
