import os
WORK=os.environ.get('WORK','/tmp/mt-work')   # 工作目录：放 PDF、渲染图、OCR 结果
OUT=os.environ.get('OUT','/tmp/mt-out')      # 输出目录：题图、答案图、data.js
import json,re,sys,os
B=sys.argv[1]
T={'b3':['数数中的枚举','趣味乘法','趣味除法','乘法计数','剪拼图形','代换综合','生活中的枚举','解应用题初步','平面图形计数进阶','一笔画游戏','巧算加减法进阶','图形规律进阶','数列规律进阶','有趣的植树问题','合理安排','巧填算符进阶','摆小棒','逆向思考初步','排队的学问','解应用题进阶'],
   'b4':['认识倍','带余除法初步','有趣的自然数串','图形分割','枚举法的妙用','鸡兔同笼初步','巧求周长初步','巧算加减法进阶','神奇的染色问题','周期问题初步','积多补少','和差问题','逻辑推理进阶','重叠问题','复杂的数阵问题','年龄问题初步','画图法综合','等式加减法','动手操作','必胜策略']}[B]
ICON=[('枚举','🔢'),('乘法','✖️'),('除法','➗'),('计数','🔢'),('剪拼','✂️'),('分割','✂️'),('代换','⚖️'),('应用题','📝'),('图形计数','🔺'),('一笔画','✏️'),('加减','➕'),('图形规律','🔷'),('数列','🔁'),('植树','🌳'),('安排','⏰'),('算符','➕'),('小棒','🪵'),('逆向','🔄'),('排队','🚶'),('倍','✖️'),('自然数','🔢'),('鸡兔','🐔'),('周长','📏'),('染色','🎨'),('周期','🔁'),('积多补少','⚖️'),('和差','➕'),('逻辑','🕵️'),('重叠','⭕'),('数阵','🔢'),('年龄','🎂'),('画图','✏️'),('等式','⚖️'),('动手','✋'),('必胜','🏆')]
SCS=['park','garden','home','farm','school','snow','night','sky','beach','sea']
meta=json.load(open(f'{WORK}/{B}/meta.json'))
ans=json.load(open(f'{WORK}/{B}/ans.json'))
UNIT='个对种只元角分千克克米厘米分钟秒小时时天周年岁人名箱本块条根张次页层辆棵颗枝支盒袋位组道题瓶杯件双包筐篮台架把朵粒头匹班队行列段份倍'
def key(a):
    a=re.split(r'[（(【《\[{]\s*解析|解析[】）)\]]|【',a)[0]
    a=a.replace(' ','').replace('，',',').replace('；',';').replace('。','').replace('.',' ').strip().rstrip(';,')
    a=a.replace(' ','.')
    a=re.sub(r'^共','',a)
    one=r'(\d+(?:\.\d+)?)['+UNIT+r']{0,3}'
    m=re.fullmatch(one,a)
    if m: return [{"t":"n","a":m[1]}]
    parts=re.split(r'[;,]',a)
    if 2<=len(parts)<=3:
        ms=[re.fullmatch(one,x) for x in parts]
        if all(ms): return [{"t":"n","a":x[1],"l":f"第{i+1}问"} for i,x in enumerate(ms)]
    return None
lessons=[];miss=[];auto=0
for i,t in enumerate(T):
    L='%02d'%(i+1)
    if L not in meta: continue
    m=meta[L];probs=[]
    for p in m['probs']:
        n=p['n']; k=f"{L}-{n if n=='巅峰' else '%02d'%n}"
        A=ans.get(k)
        if not A: miss.append(k); continue
        kk=key(A['ans']); auto+=kk is not None
        sec=p['sec'] or '举一反三'
        probs.append({"id":f"{B}-{L}-{'p' if n=='巅峰' else '%02d'%n}","q":f"{B}/{p['f']}","a":f"{B}/{A['f']}","w":p['w'],"k":kk,"sec":sec,"no":n if n!='巅峰' else 19})
    ic=[e for kw,e in ICON if kw in t][:1] or ['🔢']
    lessons.append({"id":f"{B}-{L}","n":i+1,"t":t,"sc":SCS[i%10],"ic":[ic[0],'🦖','⭐'],"secs":["举一反三","挑战自我","探索知识巅峰"],
      "meth":[{"n":x['n'],"f":[f"{B}/{f}" for f in x['f']]} for x in m['meths']],"probs":probs})
lv={'b3':'3级','b4':'4级'}[B]
book={"id":B,"t":"思维培养 "+lv,"short":lv,"src":f"《学而思秘籍 · 小学数学思维培养 {lv}》","intro":f"{len(lessons)} 讲，每讲 6 个好方法和例题，{sum(len(l['probs']) for l in lessons)} 道练习。先学好方法，再闯关；做完就能对答案、看解析。","lessons":lessons,
 "camps":[{"id":B+"all","t":f"{lv} · 思维培养营","d":f"{lv} 全部 {len(lessons)} 讲，每天 6 题","ls":[l['id'] for l in lessons],"per":6,"ic":"📘","bg":"#2F86E6" if B=='b3' else "#3DB46D"}]}
os.makedirs(f'{OUT}/{B}',exist_ok=True)
open(f'{OUT}/{B}/data.js','w').write("(window.EXTRA_BOOKS=window.EXTRA_BOOKS||[]).push("+json.dumps(book,ensure_ascii=False,separators=(',',':'))+");\n")
print(B,len(lessons),'probs',sum(len(l['probs']) for l in lessons),'auto',auto,'miss',miss)
