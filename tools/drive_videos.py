"""把 Google Drive 视频文件夹的文件列表（search_files 的 JSON 结果）对到题目上，写进 public/data.js 的 VID / PRE。
命名规则：  1.2.mp4 → 第1讲第2题；1.2-3.mp4 → 第2题第3小问；预习3.4.mp4 → 第3讲预习第4节。
下载中的文件（.baiduyun.p.downloading 等，非 .mp4）会被跳过。
用法：python3 drive_videos.py drive.json public/data.js"""
import json,re,sys
files=json.load(open(sys.argv[1]))['files']
V={};P={}
for f in files:
    t=f['title']
    if not f['mimeType'].startswith('video') or not t.endswith('.mp4'): continue
    m=re.fullmatch(r'(\d+)\.(\d+)(?:-(\d+))?\.mp4',t)
    if m: V.setdefault('%02d-%02d'%(int(m[1]),int(m[2])),[]).append((int(m[3] or 0),f['id']));continue
    m=re.fullmatch(r'预习(\d+)\.(\d+)\.mp4',t)
    if m: P.setdefault('%02d'%int(m[1]),[]).append((int(m[2]),f['id']))
V={p:[i for _,i in sorted(v)] for p,v in sorted(V.items())}
P={l:[i for _,i in sorted(v)] for l,v in sorted(P.items())}
d=open(sys.argv[2]).read()
d=re.sub(r'\nconst VID=.*\n','\n',d); d=re.sub(r'\nconst PRE=.*\n','\n',d)
d+="const VID="+json.dumps(V,separators=(',',':'))+";\nconst PRE="+json.dumps(P,separators=(',',':'))+";\n"
open(sys.argv[2],'w').write(d)
print(len(V),'道题有视频；预习课',{k:len(v) for k,v in P.items()})
