import sys,glob,json,re,subprocess,io
from PIL import Image
import numpy as np
def circles(a):
    # gray ring pixels in band x 600-650
    band=a[:,600:650]; g=((band<215)&(band>120)).sum(1)
    rows=np.where(g>3)[0]; out=[]
    if len(rows)==0: return out
    s=rows[0];p=rows[0]
    for r in list(rows[1:])+[10**9]:
        if r-p>3:
            if 18<=p-s<=45: out.append((s+p)/2)
            s=r
        p=r
    return out
def lines(img):
    crop=img.crop((570,0,1450,img.height))
    tsv=subprocess.run(['tesseract','-','-','-l','spa','--psm','4','tsv'],input=(lambda b:(crop.save(b,'PNG'),b.getvalue())[1])(io.BytesIO()),capture_output=True).stdout.decode()
    L={}
    for row in tsv.splitlines()[1:]:
        f=row.split('\t')
        if len(f)<12 or f[0]!='5' or not f[11].strip(): continue
        k=(f[2],f[3],f[4]); l,t,w,h=map(int,f[6:10])
        d=L.setdefault(k,{'l':l+570,'t':t,'b':t+h,'w':[]}); d['w'].append(f[11]); d['l']=min(d['l'],l+570); d['t']=min(d['t'],t); d['b']=max(d['b'],t+h)
    return sorted(({'l':v['l'],'t':v['t'],'b':v['b'],'x':' '.join(v['w'])} for v in L.values()),key=lambda z:z['t'])
items=[]
for pi,f in enumerate(sorted(glob.glob(sys.argv[1]))):
    im=Image.open(f).convert('L'); a=np.array(im); cs=circles(a); off=pi*100000
    for ln in lines(im):
        if ln['t']<90 or ln['t']>a.shape[0]-120: continue
        mid=(ln['t']+ln['b'])/2
        circ=any(abs(mid-c)<22 for c in cs)
        items.append(dict(ln,t=ln['t']+off,circ=circ))
qs=[];cur=None;mode='q';last=0
started=False
for it in items:
    x=it['x']
    if not started:
        if 'Calific' in x or ('%' in x and '10,00' in x): started=True
        continue
    if re.match(r'^(Pregunta|Finalizado|Se punt|sobre )',x): continue
    if x.startswith('La respuesta correcta') or x.startswith('Las respuestas correctas'):
        cur['ans']=re.sub(r'^Las? respuestas? correctas? (es|son):?\s*','',x); mode='a'; last=it['t']; continue
    if mode=='a' and it['l']<640:
        if cur and it['t']-last<75: cur['ans']+=' '+x; last=it['t']; continue
    if it['l']<640:
        if mode!='q' or cur is None: cur={'q':'','o':[],'ans':''}; qs.append(cur); mode='q'
        cur['q']+=(' ' if cur['q'] else '')+x
    else:
        newopt=it['circ'] or not cur['o'] or re.match(r'^([a-dA-D]|Cc|cC)[\.\,]\s',x)
        if newopt: cur['o'].append(x); mode='o'
        else: cur['o'][-1]+=' '+x
    last=it['t']
for q in qs:
    q['o']=[re.sub(r'^([a-dA-D]|Cc|cC)\s?[\.\,]\s*','',o).strip() for o in q['o']]
json.dump(qs,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
print(len(qs))
