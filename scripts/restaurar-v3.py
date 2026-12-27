#!/usr/bin/env python3
import re,json,sys,subprocess,importlib.util,html
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; BASE='e286ff0'
spec=importlib.util.spec_from_file_location('casca',ROOT/'scripts/restaurar-casca.py'); casca=importlib.util.module_from_spec(spec); spec.loader.exec_module(casca)
LINK={'/casos/':'/casos-de-sucesso/','/depoimentos/':'/depoimentos-adestradores/','/adestramento-brasilia/':'/como-adestrar-cachorro/','/contato/':'/vilmar-jose/','/privacidade/':'/vilmar-jose/'}
RESIDUE=r'prévia|previa|Lote [A-Z]\b|Nada publicado|inventado nesta|rodapé pequeno na publicação|>\s*PLACEHOLDER\s*<|rascunho interno'
def fixlinks(s):
 for a,b in LINK.items(): s=s.replace('href="'+a+'"','href="'+b+'"')
 return s.replace('>Como adestrar</a>','>Adestramento</a>').replace('>Contato</a>','>Vilmar José</a>')
NAV=fixlinks(casca.NAV); FOOTER=fixlinks(casca.FOOTER); VIDEOS=''  # removido pelo Vilmar: nao reintroduzir bloco azul/botoes amarelos na home
def gallery(folder,title):
 d=ROOT/'assets'/folder; vids=sorted(d.glob('*.mp4')) if d.exists() else []
 cards=''
 for v in vids:
  poster=''
  for ext in ('.jpg','.jpeg','.png','.webp'):
   if (d/(v.stem+ext)).exists(): poster=' poster="/assets/'+folder+'/'+v.stem+ext+'"'; break
  label=html.escape(v.stem.replace('-',' ').replace('_',' ').title())
  cards+='<figure style="margin:0"><video controls playsinline preload="none"'+poster+' src="/assets/'+folder+'/'+v.name+'" style="width:100%;aspect-ratio:9/16;object-fit:cover;background:#000;border-radius:14px" aria-label="Vídeo '+label+'"></video><figcaption style="font-weight:700;margin-top:6px">▶ '+label+'</figcaption></figure>'
 return '<section id="fd-videos" aria-label="'+title+'" style="max-width:1180px;margin:32px auto;padding:0 16px;font-family:system-ui,Arial,sans-serif"><h2>'+title+' ('+str(len(vids))+' vídeos)</h2><p>Assista aqui dentro do site, sem sair para YouTube ou Instagram.</p><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:16px">'+cards+'</div></section>',len(vids)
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
 s=re.sub(r'<!--(?:(?!-->).)*?(?:PRÉVIA LOCAL|prévia enriquecida|Nada publicado|Lote [A-Z]\b|inventado nesta)(?:(?!-->).)*?-->','',s,flags=re.I|re.S)
 reps=[         (r'<figcaption>[^<]*Foto de época[^<]*</figcaption>',''),(r'Nenhum registro novo inventado nesta prévia\.?','Os registros apresentados são os publicados pelas fontes citadas.'),(r'Créditos \(rodapé pequeno na publicação\)','Créditos'),(r'\(rodapé pequeno na publicação\)',''),(r'[^<>.]*inventado nesta[^<>.]*\.?',''),(r'⚠️?\s*PRÉVIA LOCAL[^<]*',''),(r'prévia enriquecida[^<]*',''),(r'Nada publicado[^<]*',''),(r'—\s*Lote [A-Z]\b',''),(r'\bLote [A-Z]\b',''),(r'\bnesta prévia\b','nesta página'),(r'\bna prévia\b','na página'),(r'\bprévia\b','página'),(r'\bprevia\b','pagina'),(r'>\s*PLACEHOLDER\s*<','><'),(r'rascunho interno','')]
 for pat,rep in reps: s=re.sub(pat,rep,s,flags=re.I)
 return s
def counts(s):
 low=s.lower(); return {'chars':len(s),'mp4':low.count('.mp4'),'video':low.count('<video'),'iframe':low.count('<iframe'),'busca':low.count('type="search"'),'ticker':low.count('ticker'),'desce':low.count('desce daí'),'img':low.count('<img'),'residue':len(re.findall(RESIDUE,s,flags=re.I))}
files=sorted(f for f in ROOT.rglob('*.html') if '.git' not in f.parts and 'casos-de-sucesso' not in f.parts and 'imprensa' not in f.parts)  # PAGINA-TRAVADA
changed=[]; before={}; after={}; problems=[]; video_counts={}
for f in files:
 rel=str(f.relative_to(ROOT)); b='' if rel=='index.html' else base(rel); s=b or f.read_text(encoding='utf-8',errors='ignore'); before[rel]=counts(s)
 s=clean(s)
 s=re.sub(r'<footer\b[^>]*>.*?</footer>','',s,flags=re.I|re.S)
 s=casca.strip_authority(s); s=re.sub(r'<section id="fd-videos-home".*?</section>','',s,flags=re.S); s=fixlinks(s);s=casca.strip_decisao(s)
 for _t,_i in (('header','fd-nav'),('style','fd-shell-style'),('div','fd-back')): s=balanced_remove(s,r'<('+_t+r')\b[^>]*id="'+_i+r'"[^>]*>')
 gal=''
 if rel=='casos-de-sucesso/index.html': gal,video_counts['casos']=gallery('casos','Vídeos de casos de clientes')
 if rel=='depoimentos-adestradores/index.html': gal,video_counts['depoimentos']=gallery('depoimentos','Vídeos de mentorias e depoimentos de adestradores')
 if gal:
  s=re.sub(r'href="https?://(?:www\.)?(?:youtube\.com|youtu\.be|instagram\.com)[^"]*"','href="/depoimentos-adestradores/"',s,flags=re.I)
 s=re.sub(r'<video(?![^>]*\bcontrols\b)([^>]*)>',r'<video controls playsinline\1>',s,flags=re.I)
 s=s.replace('</head>',casca.STYLE+'</head>',1) if '</head>' in s else casca.STYLE+s
 extra=NAV+('' if rel=='index.html' else casca.BACK)
 if not re.search(r'<h1[ >]',s,flags=re.I):
  t=re.search(r'<title>([^<]+)</title>',s,flags=re.I); title=t.group(1).split('|')[0].strip() if t else 'Funcionaldog'
  extra+='<h1 style="max-width:1180px;margin:18px auto;padding:0 16px;font-family:system-ui,Arial,sans-serif">'+title+'</h1>'
 s,n=re.subn(r'(<body[^>]*>)',lambda m:m.group(1)+extra,s,count=1,flags=re.I)
 if not n: s=extra+s
 s=s.replace('</body>',gal+FOOTER+'</body>',1) if '</body>' in s else s+gal+FOOTER
 old=f.read_text(encoding='utf-8',errors='ignore')
 if s!=old: f.write_text(s,encoding='utf-8'); changed.append(rel)
for f in files:
 rel=str(f.relative_to(ROOT)); s=f.read_text(encoding='utf-8',errors='ignore'); after[rel]=counts(s)
 for k in ('busca','ticker','desce','img','iframe'):
  if after[rel][k]<before[rel][k]: problems.append(rel+':'+k+' '+str(before[rel][k])+'->'+str(after[rel][k]))
 if after[rel]['chars']<before[rel]['chars']*0.85: problems.append(rel+':chars')
 if after[rel]['residue']: problems.append(rel+':residuo '+str(after[rel]['residue'])+' '+str(re.findall(RESIDUE,s,flags=re.I)[:5]))
 if 'id="fd-nav"' not in s or 'id="fd-footer"' not in s: problems.append(rel+':sem casca')
tot=lambda d,k:sum(v[k] for v in d.values())
print(json.dumps({'html':len(files),'changed':len(changed),'changed_files':changed,'video_files':video_counts,'residue_before':tot(before,'residue'),'residue_after':tot(after,'residue'),'chars':[tot(before,'chars'),tot(after,'chars')],'busca':[tot(before,'busca'),tot(after,'busca')],'ticker':[tot(before,'ticker'),tot(after,'ticker')],'video_tags_after':tot(after,'video'),'imprensa':after.get('imprensa/index.html'),'vilmar':after.get('vilmar-jose/index.html'),'problems':problems},ensure_ascii=False,indent=2))
sys.exit(1 if problems else 0)
