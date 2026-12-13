import re, json, sys, os
D='/tmp/claude-0/dl/'; OUT='/tmp/claude-0/build/books/'
def lines(f):
    t=open(D+f,encoding='utf-8',errors='replace').read().replace('\r','')
    return t.split('\n')
def endcut(L):
    for i,l in enumerate(L):
        if re.search(r'END OF TH(E|IS) PROJECT GUTENBERG',l): return L[:i]
    return L
def paras(block, verse=False):
    out=[];cur=[]
    for l in block+['']:
        if l.strip()=='' :
            if cur:
                out.append('\n'.join(x.rstrip() for x in cur) if verse else re.sub(r'\s+',' ',' '.join(cur)).strip())
                cur=[]
        else: cur.append(l)
    out=[p.replace('_','') for p in out if p.strip() and not re.fullmatch(r'[\*\s\.]+',p)]
    return out
def build(id,title,author,year,blurb,f,start,head,verse=False,titlefn=None,stop=None):
    L=endcut(lines(f))[start-1:]
    if stop:
        for i,l in enumerate(L):
            if re.search(stop,l): L=L[:i];break
    ch=[];cur=None
    for l in L:
        if re.match(head,l):
            t=l.strip()
            if titlefn: t=titlefn(t,ch)
            cur={'title':t,'lines':[]};ch.append(cur)
        elif cur is not None: cur['lines'].append(l)
    chapters=[]
    for c in ch:
        p=paras(c['lines'],verse)
        if sum(len(x) for x in p)<200: continue
        chapters.append({'title':c['title'],'paras':p})
    for c in chapters: c['title']=re.sub(r'\b[IiVvXxLl]{2,}\b',lambda m:m.group(0).upper(),c['title'])
    book={'id':id,'title':title,'author':author,'year':year,'blurb':blurb,'verse':verse,'chapters':chapters}
    s=json.dumps(book,ensure_ascii=False,separators=(',',':'))
    open(OUT+id+'.json','w').write(s)
    print(id,len(chapters),len(s),[c['title'] for c in chapters[:3]])
    return {k:book[k] for k in ['id','title','author','year','blurb']}|{'chapters':len(chapters),'chars':sum(len(x) for c in chapters for x in c['paras'])}
cat=[]
cat.append(build('republic','The Republic','Plato','c. 375 BC','Socrates and friends ask what justice is, and build an ideal city to find out.','The-Republic_1497-1497.txt',8526,r'^BOOK [IVX]+\.\s*$',titlefn=lambda t,c:t.rstrip('.').title().replace('Book','Book')))
cat.append(build('meditations','Meditations','Marcus Aurelius','c. 180','Private notes of a Roman emperor on patience, duty and the shortness of life.','Meditations_2680-2680.txt',578,r'^THE [A-Z]+ BOOK\s*$',titlefn=lambda t,c:t.title(),stop=r'^APPENDIX|^GLOSSARY|^NOTES\s*$'))
cat.append(build('art-of-war','The Art of War','Sun Tzu','c. 500 BC','Thirteen short chapters on strategy, planning and winning without fighting.','The-Art-of-War_132-132.txt',1564,r'^\s*[IVX]+\.\s+[A-Z][A-Z ]+$',titlefn=lambda t,c:re.sub(r'\s+',' ',t).title()))
cat.append(build('prince','The Prince','Niccolò Machiavelli','1532','A blunt handbook on how rulers gain power and keep it.','The-Prince_1232-1232.txt',497,r'^CHAPTER [IVXL]+',titlefn=lambda t,c:t.split('--')[0].strip().title()+(' · '+t.split('--')[1].strip().capitalize() if '--' in t else '')))
cat.append(build('frankenstein','Frankenstein','Mary Shelley','1818','A young scientist builds a living creature and runs from what he has made.','Frankenstein_84-84.txt',49,r'^(Letter|Chapter) \d+\s*$'))
cat.append(build('pride-and-prejudice','Pride and Prejudice','Jane Austen','1813','Elizabeth Bennet, Mr. Darcy, and a great deal of misjudgment on both sides.','Pride-and-Prejudice_1342-1342.txt',38,r'^Chapter \d+\s*$'))
cat.append(build('walden','Walden','Henry David Thoreau','1854','Two years in a cabin by a pond, and what living simply taught him.','Walden-and-On-The-Duty-Of-Civil-Disobedience_205-205.txt',99,r'^(Economy|Where I Lived, and What I Lived For|Reading|Sounds|Solitude|Visitors|The Bean-Field|The Village|The Ponds|Baker Farm|Higher Laws|Brute Neighbors|House-Warming|Former Inhabitants and Winter Visitors|Winter Animals|The Pond in Winter|Spring|Conclusion|ON THE DUTY OF CIVIL DISOBEDIENCE)\s*$',titlefn=lambda t,c:'On the Duty of Civil Disobedience' if t.isupper() else t))
act=['']
def ham(t,c):
    m=re.match(r'(Actus \w+)\.?\s*(.*)',t)
    if m: act[0]=m.group(1); t=m.group(2) or 'Scena Prima.'
    return (act[0]+' · '+t.rstrip('.')).replace('Scoena','Scena')
hs=[0]
def ham(t,c):
    m=re.match(r'Scene ([IVX]+)\.\s*(.*)',t)
    if m.group(1)=='I': hs[0]+=1
    return 'Act %s, Scene %s · %s'%(['I','II','III','IV','V'][hs[0]-1],m.group(1),m.group(2).rstrip('.'))
cat.append(build('hamlet','Hamlet','William Shakespeare','1603','A Danish prince, a ghost, and a revenge he cannot bring himself to take.','Hamlet-Prince-of-Denmark_1524-1524.txt',329,r'^Scene [IVX]+\.',verse=True,titlefn=ham))
cat.append(build('alice','Alice\'s Adventures in Wonderland','Lewis Carroll','1865','A girl follows a rabbit underground into a world of riddles and nonsense logic.','gutenberg/carroll-alice.txt',3,r'^CHAPTER [IVX]+\.',titlefn=lambda t,c:t.replace('CHAPTER','Chapter')))
cat.append(build('paradise-lost','Paradise Lost','John Milton','1667','An epic poem of the fall of Satan and of Adam and Eve.','gutenberg/milton-paradise.txt',4,r'^\s*Book [IVX]+\s*$',verse=True))
open('/tmp/claude-0/build/books/catalog.json','w').write(json.dumps(cat,ensure_ascii=False,indent=0))
