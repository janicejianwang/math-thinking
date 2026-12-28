from PIL import Image; import numpy as np
from scipy import ndimage
def markers(fn,minh,maxh):
    a=np.asarray(Image.open(fn)).astype(int); H,W,_=a.shape
    r,g,b=a[...,0],a[...,1],a[...,2]
    m=(r>200)&(r-b>110)&(g<185)&(g>50)
    m=ndimage.binary_closing(m,iterations=3)
    m=ndimage.binary_fill_holes(m)
    lab,n=ndimage.label(m)
    out=[]
    for i,s in enumerate(ndimage.find_objects(lab)):
        h=s[0].stop-s[0].start; w=s[1].stop-s[1].start
        fill=(lab[s]==i+1).mean()
        if minh<h<maxh and minh<w<maxh*1.3 and fill>0.6: out.append((s[0].start,s[1].start,h,w))
    return W,H,out
