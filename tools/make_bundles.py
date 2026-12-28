"""把每一讲的题图/答案图/方法图打包成一个 L??.json（data URI），放进 public/<书>/。
网站按讲加载这些包，这样整个网站只有几十个文件（Claude 网页版每个版本最多 512 个文件）。
用法：python3 make_bundles.py <OUT 目录> <书 id，如 b3> <public 目录>"""
import json,glob,base64,sys,os
OUT,B,PUB=sys.argv[1:4]
os.makedirs(f'{PUB}/{B}',exist_ok=True)
for L in sorted({os.path.basename(f)[:2] for f in glob.glob(f'{OUT}/{B}/[qam]/*.jpg')}):
    d={}
    for f in sorted(glob.glob(f'{OUT}/{B}/[qam]/{L}-*.jpg')):
        key=os.path.relpath(f,OUT)
        d[key]='data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode()
    json.dump(d,open(f'{PUB}/{B}/L{L}.json','w'),separators=(',',':'))
    print(B,L,len(d))
