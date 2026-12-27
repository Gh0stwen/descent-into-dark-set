import json,re,uuid,collections as C,sys
from xml.sax.saxutils import escape
import xml.etree.ElementTree as E
R='/home/claude/descent-into-dark-set/'; O='/mnt/user-data/outputs/'
B=json.load(open(R+'build.json')); M=json.load(open(R+'source/ids.json'))
V=json.load(open(R+'source/versions.json')) if __import__('os').path.exists(R+'source/versions.json') else {}
BACK={'lawful-blade':'perfected-moonlight','young-mercenary-tribute':'young-mercenary-survivor'}
FRONT={v:k for k,v in BACK.items()}
by={d['k']:d for d in B}
TOK={'dark-archer':[('Dark Succubus',3)],'nega-lulufon':[('Heart of the Tower',0)],'high-skeleton':[('Ancient King',0),('Old Battlefield',0)],'nega-nemesis':[('Nemesis',0)],'baruvi':[('Quidol Baruva',0),('Baruvis',0)],'lardis':[('Wi Lardo',0),('Lardo Nest',0)],'varm':[('Quidol Varm',2)],'infernal-spawn':[('Fire Genie',0)],'living-dead':[('Phagos',0),('The Expedition Vanishes',3)],'fadin':[('Master Fadin',2)],'nega-falt':[('Quidol Falt',0)],'genean-token':[('Serrak, Maker of Geneans',2)],'widda-egg':[('Ocean Fort',0),('Widdacona',0)],'snake':[('Strange Egg',0)],'treasure':[('Nameless Soldier, Prisoner',0)]}
names={d['n'] for d in B if d['layout']!='token'}
for v in TOK.values():
    for n,_ in v: assert n in names,n
RAR={'C':'common','U':'uncommon','R':'rare','M':'mythic','T':'common'}
W=lambda s:''.join(x for x in 'WUBRG' if x in s)
def info(d):
    sup=d['sup'].replace('\u200b',''); tok=d['layout']=='token'
    t=' '.join(x for x in((('Token' if tok else ''),sup,d['type']))if x)
    full=t+(' — '+d['sub'] if d['sub'] else '')
    col=W(d.get('ci') or '') if (tok or d['k'] in FRONT) else W(d['cost'])
    cmc=sum(int(x) if x.isdigit() else (0 if x=='X' else 1) for x in re.findall(r'\d+|[WUBRGX]',d['cost']))
    if d['k'] in FRONT:
        cmc=info(by[FRONT[d['k']]])[4] if False else 0
    txt=re.sub(r'\([^)]*\)','',d['text']); idn=W(col+''.join(re.findall(r'\{([WUBRG])\}',txt)))
    o=BACK.get(d['k']) or FRONT.get(d['k'])
    if o: q=by[o]; idn=W(idn+W(q['cost'])+W(q.get('ci') or '')+''.join(re.findall(r'\{([WUBRG])\}',q['text'])))
    return t,full,col,idn,cmc
def name(d):
    return d['n']+' (DID)' if d['layout']=='token' and d['k'] in('snake','treasure','genean-token') else d['n']
def text(d):
    if 'pw' in d: return '\n'.join(f'[{p}]: {x}' for p,x in zip([p.replace('-','−') for p in d['pw']],d['text'].split('\n')))
    return d['text']
url=lambda d:f"https://mtg.design/i/{M[d['k']]}.jpg"+(f"?v={V[d['k']]}" if d['k'] in V else '')
def order(d):
    c=info(d)[2]; return (6 if d['type']=='Land' else 5 if not c else 4.5 if len(c)>1 else 'WUBRG'.index(c),d['n'])
main=sorted([d for d in B if d['layout']!='token' and d['k'] not in FRONT],key=order); assert len(main)==224
toks=[d for d in B if d['layout']=='token']; assert len(toks)==15
num={d['k']:str(i) for i,d in enumerate(main,1)}; num.update({b:num[f]+'b' for f,b in BACK.items()}); num.update({d['k']:f'T{i}' for i,d in enumerate(toks,1)})
def mt(t): return next(q for q in('Creature','Land','Planeswalker','Artifact','Enchantment','Instant','Sorcery') if q in t)
row={'Land':0,'Creature':2,'Instant':3,'Sorcery':3,'Artifact':1,'Enchantment':1,'Planeswalker':1}
x=['<?xml version="1.0" encoding="UTF-8"?>','<cockatrice_carddatabase version="4">','<sets><set><name>DID</name><longname>Descent Into Dark</longname><settype>Custom</settype><releasedate>2015-12-27</releasedate></set></sets>','<cards>']
def add(d):
    t,full,col,idn,cmc=info(d); dfc=d['k'] in BACK or d['k'] in FRONT; o=BACK.get(d['k']) or FRONT.get(d['k'])
    p=f"<layout>{'transform' if dfc else 'normal'}</layout><side>{'back' if d['k'] in FRONT else 'front'}</side><type>{full}</type><maintype>{mt(t)}</maintype>"+(f"<manacost>{d['cost']}</manacost>" if d['cost'] else '')+f'<cmc>{cmc}</cmc>'+(f'<colors>{col}</colors>' if col else '')+(f'<coloridentity>{idn}</coloridentity>' if idn else '')+(f"<pt>{d['pt']}</pt>" if d['pt'] else '')+(f"<loyalty>{d['loy']}</loyalty>" if 'loy' in d else '')
    s=f'<set rarity="{RAR[d["rar"]]}" uuid="{uuid.uuid5(uuid.NAMESPACE_URL,"DID"+d["k"])}" num="{num[d["k"]]}" picurl="{url(d)}">DID</set>'
    ex=f"<related attach=\"transform\">{escape(by[o]['n'])}</related>" if o else ''
    if d['layout']=='token': ex=''.join('<reverse-related'+(f' count="{q}"' if q else '')+f'>{escape(n)}</reverse-related>' for n,q in TOK[d['k']])+'<token>1</token>'
    tail='<cipt>1</cipt>' if re.match(re.escape(d['n'])+r' enters the battlefield tapped',d['text']) else ''
    x.append(f"<card><name>{escape(name(d))}</name><text>{escape(text(d))}</text><prop>{p}</prop>{s}{ex}<tablerow>{row[mt(t)]}</tablerow>{tail}</card>")
for d in main:
    add(d)
    if d['k'] in BACK: add(by[BACK[d['k']]])
for d in toks: add(d)
x+=['</cards>','</cockatrice_carddatabase>']; X='\n'.join(x); E.fromstring(X.encode())
def face(d,full=True):
    t,ty,col,idn,cmc=info(d)
    f={'name':d['n'],'mana_cost':''.join('{'+k+'}' for k in re.findall(r'\d+|[WUBRGX]',d['cost'])),'type':t}
    if d['sub']: f['subtypes']=d['sub'].split()
    if d['text']: f['oracle_text']=text(d)
    if d['pt']: f['power'],f['toughness']=d['pt'].split('/')
    if 'loy' in d: f['loyalty']=d['loy']
    f['image']=url(d)
    if full: f.update(colors=list(col),set='did',collector_number=num[d['k']],rarity=RAR[d['rar']])
    return f
rel=C.defaultdict(list)
for k,v in TOK.items():
    for n,_ in v: rel[n].append(face(by[k],False))
out=[];sh=C.defaultdict(list)
for d in main:
    f=face(d)
    if d['k'] in BACK: b=face(by[BACK[d['k']]],False); b.pop('mana_cost'); f['back']=b
    if d['n'] in rel: f['related_cards']=rel[d['n']]
    out.append(f); sh['Land' if f['rarity'] in('common','uncommon') and d['type']=='Land' else f['rarity'].title()].append(d['n'])
b={'Common':10,'Uncommon':3,'Land':1}
S={'name':'Descent Into Dark','boostersPerPlayer':3,'withReplacement':True,'layouts':{'Rare':{'weight':7,'slots':{**b,'Rare':1}},'Mythic':{'weight':1,'slots':{**b,'Mythic':1}}}}
L=['[Settings]',json.dumps(S,indent=1),'[CustomCards]',json.dumps(out,ensure_ascii=False,indent=1)]
for k in('Common','Uncommon','Rare','Mythic','Land'):L+=[f'[{k}]']+[f'1 {n}' for n in sh[k]]
for p in(O+'06.DescentIntoDark.xml',R+'cockatrice/06.DescentIntoDark.xml'): open(p,'w',encoding='utf8').write(X)
for p in(O+'DescentIntoDark-Draftmancer.txt',R+'cockatrice/DescentIntoDark-Draftmancer.txt'): open(p,'w',encoding='utf8').write('\n'.join(L)+'\n')
print(len(out),{k:len(v) for k,v in sh.items()},sh['Land'])
allc=C.Counter()
import glob
for f in glob.glob(O+'0*.xml'):
    for c in E.parse(f).findall('.//card'): allc[c.findtext('name')]+=1
print('name clashes',[n for n,k in allc.items() if k>1])
