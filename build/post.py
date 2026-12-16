import json,re,difflib,unicodedata,os
d=json.load(open('/tmp/work/raw.json'))
def norm(s): s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c)); return re.sub(r'[^a-z0-9]','',s)
ocr=lambda q:q['src'].startswith('PCE test evaluación')
vocab=set()
for q in d:
    if not ocr(q):
        for t in [q['q']]+q['o']: vocab.update(w.lower() for w in re.findall(r'\w+',t))
for q in d:
    if ocr(q):
        for t in [q.get('ans','')]: vocab.update(w.lower() for w in re.findall(r'\w+',t) if len(w)>2)
PRE=['los','las','del','que','una','uno','sin','con','por','para','solo','todos','todas','la','el','se','no','es','de','al','si','ni','en','lo','un','a','y','o','e']
def fixword(w):
    lw=w.lower()
    if lw in vocab or not w.isalpha(): return w
    for p in PRE:
        if lw.startswith(p) and len(lw)-len(p)>=2 and lw[len(p):] in vocab: return w[:len(p)]+' '+fixword(w[len(p):])
    return w
def fix(t):
    t=re.split(r'\s(?:\S{0,3}\s)*\d?\s*(?:TEST )?AUTOEVALUACI|Siguiente actividad|https?://',t)[0]
    t=re.sub(r'(\d)([a-zA-Z])',r'\1 \2',t)
    return re.sub(r'\w+',lambda m:fixword(m.group(0)),t)
for q in d:
    if ocr(q):
        q['q']=fix(q['q']); q['o']=[fix(o) for o in q['o']]; q['ans']=fix(q.get('ans',''))
        if q['c'] is not None and q.get('ans') and len(q['ans'])>=len(q['o'][q['c']])*0.9: q['o'][q['c']]=q['ans'].strip()
# cross-fill unkeyed
keyed=[q for q in d if q['c'] is not None]
for q in d:
    if q['c'] is None:
        best=None
        for k in keyed:
            if k['s']!=q['s']: continue
            r=difflib.SequenceMatcher(None,norm(q['q']),norm(k['q'])).ratio()
            if r>0.85:
                ct=norm(k['o'][k['c']]); sc=[difflib.SequenceMatcher(None,norm(o),ct).ratio() for o in q['o']]
                if max(sc)>0.85 and (best is None or r>best[0]): best=(r,sc.index(max(sc)))
        if best: q['c']=best[1]; q['filled']=1
print('rellenadas por coincidencia:',sum(1 for q in d if q.get('filled')))
# dedupe
out=[];seen={}
for q in d:
    if q['c'] is None: continue
    q['o']=[o for o in q['o'] if o.strip()]
    if len(q['o'])<2 or not q['q'].strip(): continue
    k=(q['s'],norm(q['q'])[:120],norm(q['o'][q['c']])[:60])
    if k in seen: continue
    seen[k]=1; out.append(q)
FIX=re.compile(r'(todas|ninguna|ambas|anteriores|las otras|las tres|son correctas|son ciertas|respuestas? (es|son) (válida|correcta))',re.I)
names={'EESF':'Educación y entorno social y familiar','PCE':'Procesos y contextos educativos','CCE':'Currículos y complementos disciplinares en Economía','ADP':'Aprendizaje y desarrollo de la personalidad'}
os.makedirs('/mnt/project-files/bancos/',exist_ok=True)
for s in names:
    qs=[q for q in out if q['s']==s]
    P=[]
    for i,q in enumerate(qs):
        p={"id":f"{s}-X{i+1:03d}","tema":q['t'],"enunciado":q['q'],"opciones":q['o'],"correcta":q['c'],"origen":q['src']}
        if any(FIX.search(o) for o in q['o']): p['fijas']=True
        P.append(p)
    print(s,len(P))
    if P: json.dump({"asignatura":s,"nombre":names[s],"version":1,"preguntas":P},open(f'/mnt/project-files/bancos/Extraidas_{s}.json','w'),ensure_ascii=False,indent=1)

# ---- estimación de tema por similitud con el banco generado ----
import math,collections
def toks(t):
    t=unicodedata.normalize('NFD',t.lower()); t=''.join(c for c in t if not unicodedata.combining(c))
    return [w for w in re.findall(r'[a-z0-9]{4,}',t) if w not in ('cual','siguientes','segun','entre','sobre','todas','ninguna','correcta','respuesta','son','para','como','esta','este','estos','tiene','principal','principalmente')]
for s in ['EESF','PCE','CCE']:
    gen=json.load(open(f'/mnt/project-files/bancos/Banco_preguntas_{s}.json'))['preguntas']
    titles={p['tema']:p.get('tema_titulo','') for p in gen}
    docs=collections.defaultdict(list)
    for p in gen: docs[p['tema']]+=toks(p['enunciado']+' '+' '.join(p['opciones'])+' '+p.get('explicacion','')+' '+titles[p['tema']]*3)
    ex=json.load(open(f'/mnt/project-files/bancos/Extraidas_{s}.json'))
    allq=ex['preguntas']
    for p in allq:
        if p['tema']: docs[p['tema']]+=toks(p['enunciado']+' '+' '.join(p['opciones']))
    df=collections.Counter(w for d in docs.values() for w in set(d)); T=len(docs)
    vec={t:{w:c*math.log(1+T/df[w]) for w,c in collections.Counter(d).items()} for t,d in docs.items()}
    for t,v in vec.items():
        n=math.sqrt(sum(x*x for x in v.values())); vec[t]={w:x/n for w,x in v.items()}
    est=0
    for p in allq:
        if not p['tema']:
            q=collections.Counter(toks(p['enunciado']+' '+' '.join(p['opciones'])))
            sc={t:sum(c*v.get(w,0) for w,c in q.items()) for t,v in vec.items()}
            p['tema']=max(sc,key=sc.get); p['tema_estimado']=True; est+=1
        p['tema_titulo']=titles.get(p['tema'],'')
        p['origen_tipo']='real'
    json.dump(ex,open(f'/mnt/project-files/bancos/Extraidas_{s}.json','w'),ensure_ascii=False,indent=1)
    print(s,'temas estimados',est,collections.Counter(p['tema'] for p in allq))
