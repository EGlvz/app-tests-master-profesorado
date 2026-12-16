import json,glob,os
B=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(B)
banks=[]
for f in sorted(glob.glob(os.path.join(R,'bancos','*.json'))):
    d=json.load(open(f,encoding='utf-8')); banks.append(d); print(os.path.basename(f),len(d.get('preguntas',[])))
html=open(os.path.join(B,'template.html'),encoding='utf-8').read().replace('/*DATA*/',json.dumps(banks,ensure_ascii=False).replace('</','<\\/'))
open(os.path.join(R,'app','index.html'),'w',encoding='utf-8').write(html); print('app/index.html',len(html))
