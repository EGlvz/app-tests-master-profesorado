import json,glob,re,sys,unicodedata
src=sys.argv[1]; out=sys.argv[2]
meta={}; rows=[]; seen=set(); dup=0
def norm(s): return re.sub(r'\W+',' ',unicodedata.normalize('NFC',s).lower()).strip()
for f in sorted(glob.glob(src+'/Banco_preguntas_*.json')):
    d=json.load(open(f)); a=d['asignatura']
    meta[a]={'n':d['nombre'],'t':{}}
    for q in d['preguntas']: meta[a]['t'][str(q['tema'])]=q['tema_titulo']
for kind,pat in (('test','Extraidas_*.json'),('inv','Banco_preguntas_*.json')):
    for f in sorted(glob.glob(src+'/'+pat)):
        d=json.load(open(f)); a=d['asignatura']
        for q in d['preguntas']:
            if q.get('tema') is not None and q.get('tema_titulo'): meta[a]['t'].setdefault(str(q['tema']),q['tema_titulo'])
            k=norm(q['enunciado'])+'|'+'|'.join(norm(o) for o in q['opciones'])
            if k in seen: dup+=1; continue
            seen.add(k)
            r={'id':q['id'],'a':a,'t':q.get('tema'),'o':kind,'q':q['enunciado'].strip(),'op':[o.strip() for o in q['opciones']],'c':q['correcta']}
            if kind=='test': r['f']=re.sub(r'\.(docx|pdf)$','',q['origen'],flags=re.I).replace(' ok','').strip()
            if q.get('explicacion'): r['x']=q['explicacion']
            if q.get('fijas'): r['k']=1
            if q.get('tema_estimado'): r['e']=1
            rows.append(r)
json.dump({'meta':meta,'q':rows},open(out,'w'),ensure_ascii=False,separators=(',',':'))
print(len(rows),'dup',dup)
