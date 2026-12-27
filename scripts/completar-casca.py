#!/usr/bin/env python3
import re,json,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; BASE='e286ff0'
LINK={'/casos/':'/casos-de-sucesso/','/depoimentos/':'/depoimentos-adestradores/','/adestramento-brasilia/':'/como-adestrar-cachorro/','/contato/':'/vilmar-jose/','/privacidade/':'/vilmar-jose/'}
FALLBACK='''<section class="search" aria-label="Busca de temas"><h2>Buscar tema</h2><input type="search" id="busca" placeholder="Digite um tema: reatividade, filhote, passeio..." aria-label="Buscar tema"><div class="ticker" aria-label="Carrossel de temas"><div class="links"><a href="/casos-de-sucesso/">Casos de clientes</a><a href="/depoimentos-adestradores/">Depoimentos</a><a href="/imprensa/">Imprensa</a><a href="/como-adestrar-cachorro/">Adestramento</a><a href="/vilmar-jose/">Vilmar José</a></div></div></section>'''
def base(rel):
 r=subprocess.run(['git','show',BASE+':'+rel],cwd=ROOT,capture_output=True,text=True); return r.stdout if r.returncode==0 else ''
def balanced(b,pos,tag):
 depth=0
 for m in re.finditer(r'</?'+tag+r'\b[^>]*>',b[pos:],flags=re.I):
  depth+=-1 if m.group(0).startswith('</') else 1
  if depth==0: return b[pos:pos+m.end()]
 return ''
def styles(b):
 return ''.join(m.group(0) for m in re.finditer(r'<style\b[^>]*>.*?</style>',b,flags=re.I|re.S) if 'ticker' in m.group(0).lower())
def extract(b):
 if 'type="search"' not in b: return styles(b)+FALLBACK
 idx=b.find('type="search"')
 starts=[m.start() for m in re.finditer(r'<section\b',b[:idx],flags=re.I)]
 block=balanced(b,starts[-1],'section') if starts else ''
 if 'type="search"' not in block: block+=FALLBACK
 for m in re.finditer(r'<(div|section)\b[^>]*class="[^"]*ticker[^"]*"[^>]*>',b,flags=re.I):
  el=balanced(b,m.start(),m.group(1))
  if el and el not in block: block+=el
 for tag in ('style','script'):
  for m in re.finditer(r'<'+tag+r'\b[^>]*>.*?</'+tag+r'>',b,flags=re.I|re.S):
   if ('ticker' in m.group(0).lower() or 'search' in m.group(0).lower()) and m.group(0) not in block: block+=m.group(0)
 return block
def counts(s):
 low=s.lower(); return {'mp4':low.count('.mp4'),'video':low.count('<video'),'data_video':low.count('data-video'),'busca':low.count('type="search"'),'ticker':low.count('ticker'),'desce':low.count('desce daí'),'yt':low.count('youtube.com')+low.count('youtu.be'),'ig':low.count('instagram.com')}
files=sorted(f for f in ROOT.rglob('*.html') if '.git' not in f.parts)
changed=[]; restored=0; before={}; after={}; problems=[]
for f in files:
 rel=str(f.relative_to(ROOT)); s=f.read_text(encoding='utf-8',errors='ignore'); orig=s; b=base(rel); before[rel]=counts(b or s)
 for a,c in LINK.items(): s=s.replace('href="'+a+'"','href="'+c+'"')
 s=re.sub(r'<figcaption>[^<]*Foto de época[^<]*</figcaption>','',s,flags=re.I); s=s.replace('>Como adestrar</a>','>Adestramento</a>').replace('>Contato</a>','>Vilmar José</a>')
 if rel in ('casos-de-sucesso/index.html','depoimentos-adestradores/index.html'):
  s=re.sub(r'<figcaption>[^<]*Foto de época[^<]*</figcaption>','',s,flags=re.I); s=re.sub(r'href="https?://(?:www\.)?(?:youtube\.com|youtu\.be|instagram\.com)[^"]*"','href="/depoimentos-adestradores/"',s,flags=re.I)
 block=''
 if before[rel]['busca'] and 'type="search"' not in s: block=extract(b)
 elif counts(s)['ticker']<before[rel]['ticker']: block=styles(b)
 if block:
  restored+=1; s=s.replace('<footer id="fd-footer">',block+'<footer id="fd-footer">',1) if '<footer id="fd-footer">' in s else s.replace('</body>',block+'</body>',1)
 if not re.search(r'<h1[ >]',s,flags=re.I):
  t=re.search(r'<title>([^<]+)</title>',s,flags=re.I); title=t.group(1).split('|')[0].strip() if t else 'Funcionaldog'
  h1='<h1 style="max-width:1180px;margin:18px auto;padding:0 16px;font-family:system-ui,Arial,sans-serif">'+title+'</h1>'
  s=s.replace('</header>','</header>'+h1,1) if 'id="fd-nav"' in s else s
 if s!=orig: f.write_text(s,encoding='utf-8'); changed.append(rel)
for f in files:
 rel=str(f.relative_to(ROOT)); s=f.read_text(encoding='utf-8',errors='ignore'); after[rel]=counts(s)
 for k in ('mp4','video','data_video','busca','ticker','desce'):
  if after[rel][k]<before[rel][k]: problems.append(rel+':'+k+' '+str(before[rel][k])+'->'+str(after[rel][k]))
 if 'id="fd-nav"' not in s or 'id="fd-footer"' not in s: problems.append(rel+':sem casca')
tot=lambda d,k:sum(v[k] for v in d.values())
print(json.dumps({'html':len(files),'changed':len(changed),'restored_pages':restored,'busca_base':tot(before,'busca'),'busca_after':tot(after,'busca'),'ticker_base':tot(before,'ticker'),'ticker_after':tot(after,'ticker'),'mp4_base':tot(before,'mp4'),'mp4_after':tot(after,'mp4'),'video_after':tot(after,'video'),'data_video_after':tot(after,'data_video'),'casos':after.get('casos-de-sucesso/index.html'),'depoimentos':after.get('depoimentos-adestradores/index.html'),'home':after.get('index.html'),'desce_after':tot(after,'desce'),'problems':problems},ensure_ascii=False,indent=2))
for f in files:  # seção removida a pedido do Vilmar em 2026-12-26; nao reintroduzir
    s=f.read_text(encoding='utf-8',errors='ignore'); s2=re.sub(r'<h2[^>]*>\s*Como usar esta página na sua decisão\s*</h2>\s*<p[^>]*>.*?</p>','',s,flags=re.I|re.S)
    if s2!=s: f.write_text(s2,encoding='utf-8')
sys.exit(1 if problems else 0)
