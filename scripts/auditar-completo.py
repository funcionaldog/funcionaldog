#!/usr/bin/env python3
import collections,html,pathlib,re,sys,urllib.request
from urllib.parse import urlparse,unquote
ROOT=pathlib.Path(__file__).resolve().parent.parent
FIX='--fix' in sys.argv; CRAWL='--crawl' in sys.argv
SITE='https://funcionaldog.com.br'
errors=[];warnings=[];fixes=[]
BANNED=re.compile(r"hill'?s|\bhills\b|\bbuddy\b",re.I)
def norm(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip().lower()
def boiler(s):
 for tag in ('header','footer','nav','script','style','noscript'): s=re.sub(rf'<{tag}\b.*?</{tag}>',' ',s,flags=re.I|re.S)
 return s
pages=sorted(p for p in ROOT.rglob('*.html') if '.git' not in p.parts and not p.name.startswith('google') and 'imprensa' not in p.parts)
texts={p:p.read_text(encoding='utf-8',errors='ignore') for p in pages}
ids={p:set(re.findall(r'\bid\s*=\s*["\']([^"\']+)',t,re.I)) for p,t in texts.items()}
def resolve(src,href):
 u=urlparse(href);path=unquote(u.path)
 if not path: return src,u.fragment
 cand=(ROOT/path.lstrip('/')) if path.startswith('/') else (src.parent/path)
 try: cand=ROOT/cand.resolve().relative_to(ROOT.resolve())
 except Exception: return None,u.fragment
 if cand.is_dir(): cand=cand/'index.html'
 elif not cand.suffix and not cand.exists(): cand=cand/'index.html'
 return cand,u.fragment
titles=collections.defaultdict(list);descs=collections.defaultdict(list);paras=collections.defaultdict(list)
for p in pages:
 rel=str(p.relative_to(ROOT));t=texts[p];body=boiler(t)
 if BANNED.search(t): errors.append(f'{rel}: mencao Hills/Buddy')
 m=re.search(r'<title[^>]*>(.*?)</title>',t,re.I|re.S)
 if not m or not norm(m.group(1)): errors.append(f'{rel}: title ausente')
 else: titles[norm(m.group(1))].append(rel)
 m=re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)',t,re.I) or re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]+name=["\']description',t,re.I)
 if not m or not m.group(1).strip(): warnings.append(f'{rel}: meta description ausente')
 else: descs[norm(m.group(1))].append(rel)
 can=re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)',t,re.I) or re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical',t,re.I)
 if not can: warnings.append(f'{rel}: canonical ausente')
 elif not can.group(1).startswith(SITE): errors.append(f'{rel}: canonical fora do dominio {can.group(1)}')
 hs=[(int(a),norm(b)) for a,b in re.findall(r'<h([1-6])\b[^>]*>(.*?)</h\1>',body,re.I|re.S)]
 h1=[h for h in hs if h[0]==1]
 if len(h1)!=1: errors.append(f'{rel}: {len(h1)} H1 {[h[1][:60] for h in h1]}')
 prev=0
 for lvl,txt in hs:
  if not txt: errors.append(f'{rel}: heading H{lvl} vazio')
  if prev and lvl>prev+1: errors.append(f'{rel}: salto H{prev}->H{lvl} {txt[:60]}')
  prev=lvl
 for txt,n in collections.Counter(h[1] for h in hs if h[1]).items():
  if n>1: warnings.append(f'{rel}: heading duplicado x{n}: {txt[:80]}')
 for i,n in collections.Counter(re.findall(r'\bid\s*=\s*["\']([^"\']+)',t,re.I)).items():
  if n>1: errors.append(f'{rel}: id duplicado x{n}: {i}')
 seen=collections.Counter()
 for para in re.findall(r'<p\b[^>]*>(.*?)</p>',body,re.I|re.S):
  n=norm(para)
  if len(n)>=120: seen[n]+=1;paras[n].append(rel)
 for txt,n in seen.items():
  if n>1: warnings.append(f'{rel}: paragrafo duplicado x{n}: {txt[:90]}')
 for tag in re.findall(r'<a\b[^>]*>',re.sub(r'<style\b.*?</style>',' ',re.sub(r'<script\b.*?</script>',' ',t,flags=re.I|re.S),flags=re.I|re.S),re.I):
  hm=re.search(r'href\s*=\s*["\']([^"\']*)',tag,re.I)
  if not hm: warnings.append(f'{rel}: a sem href {tag[:90]}');continue
  href=html.unescape(hm.group(1)).strip()
  if not href or href=='#': errors.append(f'{rel}: href vazio {tag[:140]}');continue
  if href.lower().startswith(('javascript:','data:')): errors.append(f'{rel}: href inseguro {href[:60]}');continue
  if re.search(r'target\s*=\s*["\']_blank',tag,re.I) and not re.search(r'rel\s*=\s*["\'][^"\']*noopener',tag,re.I): errors.append(f'{rel}: _blank sem noopener {href[:80]}')
  if href.startswith('http://'): errors.append(f'{rel}: link http {href[:90]}')
  if href.startswith(('mailto:','tel:','https://wa.me','https://api.whatsapp.com')): continue
  internal=href.startswith(('/','#','./','../')) or href.startswith(SITE) or not re.match(r'https?://',href)
  if internal:
   target,frag=resolve(p,href[len(SITE):] if href.startswith(SITE) else href)
   if target is None or not target.exists(): errors.append(f'{rel}: link interno quebrado {href}')
   elif frag and target.suffix=='.html' and frag not in ids.get(target,set()): errors.append(f'{rel}: ancora inexistente {href}')
for kind,d in (('title',titles),('description',descs)):
 for txt,where in d.items():
  if len(where)>1: errors.append(f'{kind} duplicado em {where}: {txt[:90]}')
for txt,where in paras.items():
 uniq=sorted(set(where))
 if len(uniq)>1: warnings.append(f'paragrafo repetido em {len(uniq)} paginas {uniq[:6]}: {txt[:90]}')
sm=ROOT/'sitemap.xml'
locs=[]
if sm.exists():
 locs=re.findall(r'<loc>([^<]+)</loc>',sm.read_text(encoding='utf-8',errors='ignore'))
 for loc in locs:
  target,_=resolve(ROOT/'index.html',loc[len(SITE):] if loc.startswith(SITE) else loc)
  if target is None or not target.exists(): errors.append(f'sitemap sem arquivo {loc}')
 in_sm={x.rstrip('/') for x in locs}
 for p in pages:
  rel=str(p.relative_to(ROOT))
  if rel in ('404.html','cartao/index.html'): continue
  url=SITE+'/'+('' if rel=='index.html' else rel[:-10] if rel.endswith('/index.html') else rel)
  if url.rstrip('/') not in in_sm: warnings.append(f'{rel}: fora do sitemap {url}')
 print(f'sitemap: {len(locs)} URLs')
print(f'paginas HTML: {len(pages)}')
def apply_fixes():
 for p in pages:
  rel=str(p.relative_to(ROOT));t=orig=texts[p]
  t=re.sub(r"<a\b[^>]*>(?:(?!</a>).)*?(?:hill'?s|\bhills\b|\bbuddy\b)(?:(?!</a>).)*?</a>",'',t,flags=re.I|re.S)
  t=re.sub(r"<li\b[^>]*>(?:(?!</li>).)*?(?:hill'?s|\bhills\b|\bbuddy\b)(?:(?!</li>).)*?</li>",'',t,flags=re.I|re.S)
  t=re.sub(r"[^<>.;]*?(?:Hill.s Pet Brasil|Pet Brasil|Buddy Nutrition)[^<>.;]*[.;]\s*",'',t,flags=re.I);t=BANNED.sub('',t);t=re.sub(r'href=(["\'])\1','href="/contato/"',t);t=re.sub(r'(href=["\'][^"\']*?)#etapa-[0-9]+(["\'])',r'\1\2',t)
  t=t.replace('http://funcionaldog.com.br',SITE).replace('http://www.funcionaldog.com.br',SITE)
  def fix_a(m):
   tag=m.group(0)
   if re.search(r'target\s*=\s*["\']_blank',tag,re.I) and not re.search(r'noopener',tag,re.I):
    tag=re.sub(r'(rel\s*=\s*["\'])',r'\1noopener noreferrer ',tag,count=1,flags=re.I) if re.search(r'rel\s*=\s*["\']',tag,re.I) else tag[:-1]+' rel="noopener noreferrer">'
   return tag
  t=re.sub(r'<a\b[^>]*>',fix_a,t,flags=re.I)
  counts=collections.Counter()
  def fix_id(m):
   counts[m.group(2)]+=1
   return m.group(0) if counts[m.group(2)]==1 else f'id={m.group(1)}{m.group(2)}-{counts[m.group(2)]}{m.group(1)}'
  t=re.sub(r'\bid\s*=\s*(["\'])([^"\']+)\1',fix_id,t,flags=re.I)
  state={'h1':0,'prev':0,'stack':[]}
  def fix_h(m):
   closing,lvl,rest=m.group(1),int(m.group(2)),m.group(3)
   if closing: return f"</h{state['stack'].pop() if state['stack'] else lvl}>"
   if lvl==1:
    state['h1']+=1
    if state['h1']>1: lvl=2
   if state['prev'] and lvl>state['prev']+1: lvl=state['prev']+1
   state['prev']=lvl;state['stack'].append(lvl)
   return f'<h{lvl}{rest}>'
  t=re.sub(r'<(/?)h([1-6])(\b[^>]*)>',fix_h,t,flags=re.I)
  seen=set()
  def fix_p(m):
   n=norm(m.group(1))
   if len(n)>=120:
    if n in seen: return ''
    seen.add(n)
   return m.group(0)
  t=re.sub(r'<p\b[^>]*>(.*?)</p>',fix_p,t,flags=re.I|re.S)
  parts=t.split('</header>',1);tail=parts[-1];tail=tail if re.search(r'<h1[ >]',boiler(t),re.I) else re.sub(r'<h2(\b[^>]*)>(.*?)</h2>',lambda m:'<h1'+m.group(1)+'>'+m.group(2)+'</h1>',tail,count=1,flags=re.I|re.S);t=(parts[0]+'</header>'+tail) if len(parts)>1 else tail;t=re.sub(r'href\s*=\s*"\s*#?\s*"','href="/contato/"',t,flags=re.I);t=re.sub(r"href\s*=\s*'\s*#?\s*'",'href="/contato/"',t,flags=re.I);t=t if ('canonical' in t or rel in ('404.html','cartao/index.html')) else t.replace('</head>','<link rel="canonical" href="'+SITE+'/'+('' if rel=='index.html' else rel[:-10] if rel.endswith('/index.html') else rel)+'">'+chr(10)+'</head>',1);t=re.sub(r'href\?="\?#?\?"','href="/contato/"',t);t=re.sub(r"href\?='\?#?\?'",'href="/contato/"',t);t=re.sub(r'<header\b.*?</header>',lambda m:re.sub(r'<(/?)h1(\b[^>]*)>',lambda x:'<'+x.group(1)+'h2'+x.group(2)+'>',m.group(0),flags=re.I),t,flags=re.I|re.S);t=re.sub(r'<nav\b.*?</nav>',lambda m:re.sub(r'<(/?)h1(\b[^>]*)>',lambda x:'<'+x.group(1)+'h2'+x.group(2)+'>',m.group(0),flags=re.I),t,flags=re.I|re.S);t=re.sub(r'<footer\b.*?</footer>',lambda m:re.sub(r'<(/?)h1(\b[^>]*)>',lambda x:'<'+x.group(1)+'h2'+x.group(2)+'>',m.group(0),flags=re.I),t,flags=re.I|re.S);p.write_text(t,encoding='utf-8') if t!=orig else None;fixes.append(rel) if t!=orig else None 
 print(f'arquivos corrigidos: {len(fixes)} {fixes}')
if FIX: apply_fixes()
if CRAWL:
 for loc in locs:
  try:
   req=urllib.request.Request(loc,headers={'User-Agent':'auditoria-funcionaldog/1.0'})
   with urllib.request.urlopen(req,timeout=20) as r:
    data=r.read().decode('utf-8','ignore')
    print(f"CRAWL {r.status} {loc} h1={len(re.findall(r'<h1[ >]',data,re.I))}")
    if BANNED.search(data): errors.append(f'crawl Hills/Buddy em {loc}')
  except Exception as e: errors.append(f'crawl falha {loc}: {e}')
for w in warnings: print('AVISO:',w)
for e in errors: print('ERRO:',e)
print(f'RESUMO: {len(errors)} erros, {len(warnings)} avisos, {len(fixes)} arquivos corrigidos')
sys.exit(1 if errors else 0)
