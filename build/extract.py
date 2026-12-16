import re,json,glob,os,sys,unicodedata,difflib,subprocess
import docx,pdfplumber
from docx.oxml.ns import qn
R='/tmp/src'
def N(s): return unicodedata.normalize('NFC',s)
def clean(s): return re.sub(r'\s+',' ',s.replace(' ',' ')).strip()

def docx_lines(path):
    d=docx.Document(path); out=[]
    for p in d.paragraphs:
        pPr=p._p.pPr; il=None
        if pPr is not None and pPr.numPr is not None and pPr.numPr.ilvl is not None: il=pPr.numPr.ilvl.val
        segs=[[]]
        for r in p.runs:
            parts=r.text.split('\n')
            for k,part in enumerate(parts):
                if k>0: segs.append([])
                segs[-1].append((part,r))
            if r._r.find(qn('w:br')) is not None and not r.text.endswith('\n'): pass
        for seg in segs:
            t=clean(''.join(x for x,_ in seg))
            if not t: continue
            rs=[r for x,r in seg if x.strip()]
            out.append(dict(t=t,il=il,
              hl=any(r.font.highlight_color for r in rs),
              red=any(r.font.color is not None and r.font.color.rgb is not None and str(r.font.color.rgb) in('FF0000','C00000','00B050','0070C0') for r in rs),
              b=bool(rs) and all(r.bold for r in rs),ul=False))
    return out

OPT=re.compile(r'^(?:☐\s*)?([xX]\s+)?(?:☐\s*)?([a-eA-E])\s*[\)\.]\s*(.*)$')
QNUM=re.compile(r'^\s*(\d{1,3})\s*(?:\.-|\.|\)|-|(?=¿))\s*(.*)$')
def opt_parse(t):
    mark=False
    t2=t
    if re.match(r'^[xX]\s+',t2): mark=True; t2=t2[2:].strip()
    t2=re.sub(r'^☐\s*','',t2)
    m=re.match(r'^([a-eA-E])\s*[\)\.]\s*(.*)$',t2)
    if m: t2=m.group(2)
    if re.search(r'\s[xX]$',t2): mark=True; t2=t2[:-2].strip()
    return clean(t2),mark,bool(m)

JUNK=re.compile(r'^(Test de la Unidad|[IVX]+\.\s|Unidad \d+$)')
def finalize(q):
    if q: q['o']=[o for o in q['o'] if not JUNK.match(o['t'])]
    if not q or len(q['o'])<2: return None
    opts=[o['t'] for o in q['o']]
    for key in ('x','hl','red','ul','b'):
        flags=[o[key] for o in q['o']]
        if sum(flags)==1: return dict(q=clean(q['q']),o=opts,c=flags.index(True))
    return dict(q=clean(q['q']),o=opts,c=None)

def parse_numbered(lines):
    qs=[];cur=None
    for L in lines:
        t=L['t']
        if re.match(r'^Pregunta \d+\s*Respuesta',t): continue
        m=QNUM.match(t)
        if m and m.group(2) and (cur is None or cur['o'] or True):
            # a numbered line is a new question unless it looks like an option inside current question
            qs.append(finalize(cur)); cur={'q':m.group(2),'o':[],'pend':None}; continue
        if cur is None: continue
        if re.fullmatch(r'[a-eA-E]\s*[\.\)]',t): cur['pend']=t; continue
        txt,mark,haslet=opt_parse(t)
        isopt = haslet or mark or t.startswith('☐') or cur['o'] or cur['pend'] or re.search(r'[\?\:…\.]$|\?\s*$',cur['q'].strip())
        if not isopt:
            cur['q']+=' '+t; continue
        cur['pend']=None
        cur['o'].append(dict(t=txt,x=mark,hl=L['hl'],red=L['red'],ul=L['ul'],b=L['b'] and not haslet and False or L['b']))
    qs.append(finalize(cur))
    return [q for q in qs if q]

def parse_unnumbered(lines):
    qs=[];cur=None
    for L in lines:
        t=L['t']; txt,mark,haslet=opt_parse(t)
        if haslet and cur is not None:
            cur['o'].append(dict(t=txt,x=mark,hl=L['hl'],red=L['red'],ul=L['ul'],b=L['b']))
        else:
            if cur is None or cur['o']: qs.append(finalize(cur)); cur={'q':t,'o':[]}
            else: cur['q']+=' '+t
    qs.append(finalize(cur)); return [q for q in qs if q]

def parse_ilvl(lines):
    qs=[];cur=None
    for L in lines:
        if L['il'] is None: continue
        txt,mark,_=opt_parse(L['t'])
        if L['il']==0: qs.append(finalize(cur)); cur={'q':L['t'],'o':[]}
        elif cur: cur['o'].append(dict(t=txt,x=mark,hl=L['hl'],red=L['red'],ul=False,b=L['b']))
    qs.append(finalize(cur)); return [q for q in qs if q]

def pdf_lines(path,underline=False):
    out=[]
    with pdfplumber.open(path) as pdf:
        for pg in pdf.pages:
            words=pg.extract_words(keep_blank_chars=False,use_text_flow=True,extra_attrs=['fontname'])
            rows={}
            for w in words:
                k=round(w['top']/3)
                rows.setdefault(k,[]).append(w)
            ann=[]
            if underline:
                from pdfminer.pdftypes import resolve1
                for a in resolve1(pg.page_obj.annots) or []:
                    a=resolve1(a); r=[float(v) for v in resolve1(a.get('Rect'))]
                    ann.append((pg.height-r[3],pg.height-r[1],r[0],r[2]))
            segs=[(min(l['x0'],l['x1']),max(l['x0'],l['x1']),l['top']) for l in pg.lines]+[(r['x0'],r['x1'],r['top']) for r in pg.rects if r['height']<2.5]
            for k in sorted(rows):
                ws=sorted(rows[k],key=lambda w:w['x0']); t=clean(' '.join(w['text'] for w in ws))
                bot=max(w['bottom'] for w in ws); x0=ws[0]['x0']; x1=ws[-1]['x1']
                top=min(w['top'] for w in ws)
                ul=underline and (any(a[0]-3<=top and bot<=a[1]+3 and a[2]<x1 and a[3]>x0 for a in ann) or any(0<=s[2]-bot<=4 and s[1]-s[0]>15 and s[0]<x1 and s[1]>x0 for s in segs))
                out.append(dict(t=t,il=None,hl=False,red=False,b=False,ul=ul))
    return out

def solucionario(path):
    txt=subprocess.run(['pdftotext','-layout',path,'-'],capture_output=True,text=True).stdout
    body,_,key=txt.partition('Solucionario')
    lines=[dict(t=clean(l),il=None,hl=False,red=False,b=False,ul=False) for l in body.splitlines() if clean(l)]
    lines=[l for l in lines if not re.search(r'Máster de Profesorado|Unidad didáctica \d|^\d+$|preguntas · ',l['t'])]
    qs=parse_numbered(lines)
    kd={int(a):'ABCD'.index(b) for a,b in re.findall(r'(\d{1,2})\.\s*([ABCD])\b',key)}
    for i,q in enumerate(qs):
        q['c']=kd.get(i+1)
    return qs

def moodle_cce(path,key):
    qs=[]
    with pdfplumber.open(path) as pdf:
        for pg in pdf.pages:
            mid=pg.width/2
            for col in (pg.crop((0,0,mid,pg.height)),pg.crop((mid,0,pg.width,pg.height))):
                txt=col.extract_text() or ''
                for l in txt.splitlines(): qs.append(clean(l))
    # parse stream
    out=[];cur=None;n=None;skip=True
    for l in qs:
        m=re.match(r'^Pregunta\s*(\d+)$',l)
        if m:
            if cur: out.append(cur)
            cur={'n':int(m.group(1)),'q':'','o':[]};continue
        if cur is None or re.match(r'^(Finalizado|Se puntúa)',l) or not l: continue
        mo=re.match(r'^([a-d])\.\s*(.*)$',l)
        if mo: cur['o'].append(mo.group(2))
        elif cur['o']: cur['o'][-1]+=' '+l
        else: cur['q']+=' '+l
    if cur: out.append(cur)
    res=[]
    for q in out:
        res.append(dict(q=clean(q['q']),o=[clean(o) for o in q['o']],c=key.get(q['n'])))
    return res

def ocr_json(path):
    res=[]
    for q in json.load(open(path)):
        if len(q['o'])<2: continue
        sc=[difflib.SequenceMatcher(None,o.lower().replace(' ',''),q['ans'].lower().replace(' ','')).ratio() for o in q['o']]
        c=max(range(len(sc)),key=lambda i:sc[i]) if q['ans'] and max(sc)>0.6 else None
        res.append(dict(q=clean(q['q']),o=[clean(o) for o in q['o']],c=c,ans=q['ans']))
    return res

CCE=R+'/Currículos y complementos disciplinares en Economía/Tests y exámenes CCE/'
EESF=R+'/Educación y entorno social y familiar/Exámenes y Tests EESF/'
PCE=R+'/Procesos y Contextos Educativos/Exámenes y Tests PCE/'
def F(d,pat): return [f for f in glob.glob(d+'*') if pat in N(f)][0]
moodle_key={1:0,2:3,3:3,4:1,5:3,6:2,7:1,8:0,9:2,10:1,11:0,12:2,13:0,14:0,15:3,16:1,17:2,18:0,19:2}
jobs=[
 ('CCE',1,F(CCE,'Unidad1_Economia'),lambda p:parse_ilvl(docx_lines(p))),
 ('CCE',2,F(CCE,'Unidad 2'),lambda p:parse_numbered(docx_lines(p))),
 ('CCE',3,F(CCE,'UD3'),lambda p:parse_numbered(pdf_lines(p,True))),
 ('CCE',4,F(CCE,'UD 4'),lambda p:parse_numbered([dict(t=clean(l),il=None,hl=False,red=False,b=False,ul=False) for l in subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout.splitlines() if clean(l)])),
 ('CCE',5,F(CCE,'UD5'),lambda p:parse_numbered(docx_lines(p))),
 ('CCE',6,F(CCE,'UD6'),lambda p:parse_numbered(docx_lines(p))),
 ('CCE',None,F(CCE,'REPASO'),lambda p:parse_numbered(docx_lines(p))),
 ('CCE',None,F(CCE,'difícil (50'),lambda p:parse_numbered(docx_lines(p))),
 ('CCE',None,F(CCE,'Revisión del intento'),lambda p:moodle_cce(p,moodle_key)),
 ('EESF',1,F(EESF,'Alumnos'),lambda p:parse_numbered(docx_lines(p))),
 ('EESF',None,F(EESF,'Examen Auto'),lambda p:parse_numbered(docx_lines(p))),
 ('EESF',1,F(EESF,'Solucionario'),solucionario),
 ('PCE',None,F(PCE,'Examen Auto'),lambda p:parse_numbered(docx_lines(p))),
 ('PCE',None,F(PCE,'Test Autoevaluacion'),lambda p:parse_unnumbered(docx_lines(p))),
 ('PCE',None,'/tmp/work/pce1.json',ocr_json),
 ('PCE',None,'/tmp/work/pce2.json',ocr_json),
]
allq=[]
for s,t,f,fn in jobs:
    qs=fn(f); src=os.path.basename(N(f)) if not f.endswith('.json') else ('PCE test evaluación intento %s.pdf'%f[-6])
    nk=sum(q['c'] is not None for q in qs)
    print(f"{s:5} {len(qs):3} preg {nk:3} con clave | {src}")
    for q in qs: q.update(s=s,t=t,src=src); allq.append(q)
json.dump(allq,open('/tmp/work/raw.json','w'),ensure_ascii=False,indent=0)
