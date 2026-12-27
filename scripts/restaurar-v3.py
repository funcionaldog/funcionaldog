#!/usr/bin/env python3
import re,json,sys,subprocess,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; BASE='e286ff0'
spec=importlib.util.spec_from_file_location('casca',ROOT/'scripts/restaurar-casca.py'); casca=importlib.util.module_from_spec(spec); spec.loader.exec_module(casca)
LINK={'/casos/':'/casos-de-sucesso/','/depoimentos/':'/depoimentos-adestradores/','/adestramento-brasilia/':'/como-adestrar-cachorro/','/contato/':'/vilmar-jose/','/privacidade/':'/vilmar-jose/'}
def fixlinks(s):
 for a,b in LINK.items(): s=s.replace('href="'+a+'"','href="'+b+'"')
 return s.replace('>Adestramento</a>','>Como adestrar</a>').replace('>Contato</a>','>Vilmar José</a>')
NAV=fixlinks(casca.NAV); FOOTER=fixlinks(casca.FOOTER); VIDEOS=fixlinks(casca.VIDEOS_HOME)
def base(rel):
 r=subprocess.run(['git','show',BASE+':'+rel],cwd=ROOT,capture_output=True,text=True); return r.stdout if r.returncode==0 else ''
def balanced_remove(s,pattern):
 while True:
  m=re.search(pattern,s,flags=re.I)
  if not m: return s
  tag=m.group(1).lower(); pos=m.start(); depth=0; end=None
  for t in re.finditer(r'</?'+tag+r'\b[^>]*>',s[pos:],flags=re.I):
   depth+=-1 if t.group(0).startswith('</') else 1
   if depth==0: end=pos+t.end(); break
  if end is None: return s
  s=s[:pos]+s[end:]
def clean(s):
 s=balanced_remove(s,r'<(div|p|blockquote|section|aside|span)\b[^>]*class="[^"]*preview[^"]*"[^>]*>')
 s=re.sub(r'<blockquote\b[^>]*>(?:(?!</blockquote>).)*?(?:PRÉVIA LOCAL|Nada publicado)(?:(?!</blockquote>).)*?</blockquote>','',s,flags=re.I|re.S)
 s=re.sub(r'<!--(?:(?!-->).)*?(?:PRÉVIA LOCAL|prévia enriquecida|Nada publicado|Lote [A-Z]\b)(?:(?!-->).)*?-->','',s,flags=re.I|re.S)
 for phrase in [r'⚠️?\s*PRÉVIA LOCAL[^<]*',r'prévia enriquecida[^<]*',r'Nada publicado[^<]*',r'—\s*Lote [A-Z]\b',r'\bLote [A-Z]\b']:
  s=re.sub(phrase,'',s,flags=re.I)
 return s
def counts(s):
 low=s.lower(); return {'chars':len(s),'mp4':low.count('.mp4'),'mov':low.count('.mov'),'webm':low.count('.webm'),'video':low.count('<video'),'iframe':low.count('<iframe'),'busca':low.count('type="search"'),'ticker':low.count('ticker'),'desce':low.count('desce daí'),'img':low.count('<img'),'a':low.count('<a ')}
files=sorted(f for f in ROOT.rglob('*.html') if '.git' not in f.parts)
changed=[]; before={}; after={}; problems=[]
for f in files:
 rel=str(f.relative_to(ROOT)); b=base(rel); s=b or f.read_text(encoding='utf-8',errors='ignore'); before[rel]=counts(s)
 s=clean(s)
 s=re.sub(r'<footer\b[^>]*>.*?</footer>','',s,flags=re.I|re.S)
 s=casca.strip_authority(s); s=fixlinks(s)
 if rel in ('casos-de-sucesso/index.html','depoimentos-adestradores/index.html'):
  s=re.sub(r'href="https?://(?:www\.)?(?:youtube\.com|youtu\.be|instagram\.com)[^"]*"','href="/depoimentos-adestradores/"',s,flags=re.I)
 s=re.sub(r'<video(?![^>]*\bcontrols\b)([^>]*)>',r'<video controls playsinline\1>',s,flags=re.I)
 s=s.replace('</head>',casca.STYLE+'</head>',1) if '</head>' in s else casca.STYLE+s
 extra=NAV+(VIDEOS if rel=='index.html' else casca.BACK)
 if not re.search(r'<h1[ >]',s,flags=re.I):
  t=re.search(r'<title>([^<]+)</title>',s,flags=re.I); title=t.group(1).split('|')[0].strip() if t else 'Funcionaldog'
  extra+='<h1 style="max-width:1180px;margin:18px auto;padding:0 16px;font-family:system-ui,Arial,sans-serif">'+title+'</h1>'
 s,n=re.subn(r'(<body[^>]*>)',lambda m:m.group(1)+extra,s,count=1,flags=re.I)
 if not n: s=extra+s
 s=s.replace('</body>',FOOTER+'</body>',1) if '</body>' in s else s+FOOTER
 old=f.read_text(encoding='utf-8',errors='ignore')
 if s!=old: f.write_text(s,encoding='utf-8'); changed.append(rel)
for f in files:
 rel=str(f.relative_to(ROOT)); s=f.read_text(encoding='utf-8',errors='ignore'); after[rel]=counts(s)
 for k in ('mp4','mov','webm','video','iframe','busca','ticker','desce','img'):
  if after[rel][k]<before[rel][k]: problems.append(rel+':'+k+' '+str(before[rel][k])+'->'+str(after[rel][k]))
 if after[rel]['chars']<before[rel]['chars']*0.85: problems.append(rel+':chars '+str(before[rel]['chars'])+'->'+str(after[rel]['chars']))
 if re.search(r'PRÉVIA LOCAL|prévia enriquecida|Nada publicado|Lote [A-Z]\b',s,flags=re.I): problems.append(rel+':marcador')
 if 'id="fd-nav"' not in s or 'id="fd-footer"' not in s or '17.305.373/0001-73' not in s: problems.append(rel+':sem casca')
 foot=re.search(r'<footer\b[^>]*>.*?</footer>',s,flags=re.I|re.S)
 if foot and 'Daniel Braga' in foot.group(0): problems.append(rel+':Daniel Braga rodape')
tot=lambda d,k:sum(v[k] for v in d.values())
print(json.dumps({'html':len(files),'changed':len(changed),'chars_base':tot(before,'chars'),'chars_after':tot(after,'chars'),'busca':[tot(before,'busca'),tot(after,'busca')],'ticker':[tot(before,'ticker'),tot(after,'ticker')],'mp4':[tot(before,'mp4'),tot(after,'mp4')],'video':[tot(before,'video'),tot(after,'video')],'iframe':[tot(before,'iframe'),tot(after,'iframe')],'img':[tot(before,'img'),tot(after,'img')],'casos':after.get('casos-de-sucesso/index.html'),'depoimentos':after.get('depoimentos-adestradores/index.html'),'imprensa':after.get('imprensa/index.html'),'home':after.get('index.html'),'problems':problems},ensure_ascii=False,indent=2))
sys.exit(1 if problems else 0)
