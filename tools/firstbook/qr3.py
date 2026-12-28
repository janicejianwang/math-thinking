import json,numpy as np,cv2,os
from PIL import Image
from scipy import ndimage
R=json.load(open('marks.json'))
wd=cv2.wechat_qrcode_WeChatQRCode()
os.makedirs('site/qr',exist_ok=True)
def dec(c):
    c=cv2.copyMakeBorder(c,40,40,40,40,cv2.BORDER_CONSTANT,value=(255,255,255))
    for sc in [1,2]:
        g=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC) if sc>1 else c
        r,pts=wd.detectAndDecode(g)
        out=[(t,(pp/sc-40)) for t,pp in zip(r,pts) if t]
        if out: return out
    return []
out={};miss=[]
for L in ['%02d'%i for i in range(1,11)]:
    qi=0
    for f in sorted(x for x in R if x.startswith(L)):
        W,H,o=R[f]
        o=sorted(x for x in o if 46<=x[2]<=56 and 46<=x[3]<=56 and x[1]<200)
        if not o: continue
        rgb=np.asarray(Image.open('hi/'+f).convert('RGB'));img=cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR);a=rgb.astype(int)
        gm=(a[...,1]>110)&(a[...,0]<120)&(a[...,2]<130); gm[:, :int(W*0.6)]=False
        gm=ndimage.binary_dilation(gm,iterations=6); lab,n=ndimage.label(gm)
        boxes=[s for s in ndimage.find_objects(lab) if s[0].stop-s[0].start>120 and s[1].stop-s[1].start>100]
        for j,(y,x,h,w) in enumerate(o):
            qi+=1;p=f'{L}-{qi:02d}'
            yend=o[j+1][0]-12 if j+1<len(o) else H
            found={}
            for s in boxes:
                if not (y-60<=s[0].start<yend): continue
                y0,y1=max(0,s[0].start-30),s[0].stop+30;x0,x1=max(0,s[1].start-40),min(W,s[1].stop+30)
                r=dec(img[y0:y1,x0:x1])
                if not r: miss.append((p,s[0].start))
                for t,pp in r:
                    if t not in found: found[t]=(y0+pp[:,1].min(),x0+pp[:,0].min(),y0+pp[:,1].max(),x0+pp[:,0].max())
            for t,pp in dec(img[max(0,y-60):yend,x+700:]):
                if t not in found: found[t]=(max(0,y-60)+pp[:,1].min(),x+700+pp[:,0].min(),max(0,y-60)+pp[:,1].max(),x+700+pp[:,0].max())
            links=[]
            for k,(t,bb) in enumerate(sorted(found.items(),key=lambda z:z[1][0])):
                ya,xa,yb,xb=[int(v) for v in bb]
                c=rgb[max(0,ya-8):yb+8,max(0,xa-8):xb+8]
                fn=f'qr/{p}-{k+1}.png'
                Image.fromarray(c).resize((160,160),Image.NEAREST).save('site/'+fn,optimize=True)
                links.append([fn,t])
            out[p]=links
json.dump(out,open('qrs.json','w'),ensure_ascii=False)
print(sum(len(v) for v in out.values()),'miss',miss)
import collections;print(collections.Counter(len(v) for v in out.values()))
print({p:len(v) for p,v in out.items() if p<'02'})
