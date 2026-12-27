#!/usr/bin/env python3
import re, json, sys
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent.parent
STYLE='''<style id="fd-shell-style">#fd-nav{position:fixed;inset:0 0 auto 0;z-index:9999;background:#fff;color:#350f11;box-shadow:0 2px 14px rgba(0,0,0,.18);font-family:system-ui,Arial,sans-serif}#fd-nav .fd-nav-in{max-width:1180px;margin:auto;display:flex;align-items:center;gap:14px;padding:8px 14px}#fd-nav a.fd-logo{display:flex;align-items:center;gap:8px;color:#350f11;text-decoration:none;font-weight:800;white-space:nowrap}#fd-nav a.fd-logo img{height:42px;width:auto;max-width:150px;object-fit:contain;display:block}#fd-nav nav{display:flex;gap:4px;overflow-x:auto;white-space:nowrap;scrollbar-width:none;margin-left:auto}#fd-nav nav a{color:#350f11;text-decoration:none;font-weight:700;font-size:15px;padding:9px 10px;border-radius:999px}body{padding-top:66px!important}.topbar{top:66px!important}#fd-back{max-width:1180px;margin:0 auto;padding:12px 16px 0;font-family:system-ui,Arial,sans-serif}#fd-back a{display:inline-block;background:#350f11;color:#fff;text-decoration:none;font-weight:800;padding:10px 16px;border-radius:999px}#fd-footer{background:#0d1526;color:#fff;margin-top:48px;padding:34px 18px 96px;font-family:system-ui,Arial,sans-serif;text-align:center}#fd-footer a{color:#fff8e6;font-weight:700}#fd-footer .fd-foot-logo{height:64px;width:auto;max-width:220px;object-fit:contain;background:#fff;border-radius:12px;padding:6px}#fd-footer .fd-selos{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:16px auto;max-width:900px}#fd-footer .fd-selo{border:1.5px solid #fff8e6;color:#fff;border-radius:999px;padding:7px 13px;font-weight:800;font-size:14px;background:rgba(255,209,102,.12)}#fd-footer nav{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin:14px 0}@media(max-width:640px){#fd-nav a.fd-logo span{display:none}#fd-nav a.fd-logo img{height:38px;max-width:118px}body{padding-top:60px!important}.topbar{top:60px!important}}</style>'''
NAV='''<header id="fd-nav"><div class="fd-nav-in"><a class="fd-logo" href="/" aria-label="Funcionaldog - voltar para a home"><img src="/assets/logo-funcionaldog.png" alt="Logomarca oficial Funcionaldog"><span>Funcionaldog®</span></a><nav aria-label="Navegação principal"><a href="/">Início</a><a href="/casos/">Casos de clientes</a><a href="/depoimentos/">Depoimentos</a><a href="/imprensa/">Imprensa</a><a href="/adestramento-brasilia/">Adestramento</a><a href="/contato/">Contato</a></nav></div></header>'''
VIDEOS_HOME='' # removido pelo Vilmar: nao reintroduzir
BACK='<div id="fd-back"><a href="/">← Voltar para a home</a></div>'
FOOTER='''<footer id="fd-footer"><a href="/" aria-label="Funcionaldog - voltar para a home"><img class="fd-foot-logo" src="/assets/logo-funcionaldog.png" alt="Logomarca oficial Funcionaldog"></a><div class="fd-selos" aria-label="Selos e dados oficiais"><span class="fd-selo">Funcionaldogk9</span><span class="fd-selo">CNPJ 17.305.373/0001-73</span><span class="fd-selo">INPI 918200792</span><span class="fd-selo">Marca registrada®</span><span class="fd-selo">Brasília · DF</span></div><p data-autoridade>Vilmar José · 35 anos de experiência, desde 1990 · mais de 2.000 casos atendidos.</p><nav aria-label="Navegação do rodapé"><a href="/">Início</a><a href="/casos/">Casos de clientes</a><a href="/depoimentos/">Depoimentos</a><a href="/imprensa/">Imprensa</a><a href="/adestramento-brasilia/">Adestramento</a><a href="/contato/">Contato</a><a href="/privacidade/">Privacidade</a></nav><p>© Funcionaldog® · Funcionaldogk9 · CNPJ 17.305.373/0001-73 · INPI 918200792 · Brasília/DF</p><p><a href="/">← Voltar para a home</a></p></footer>'''
for a,b in [('/casos/','/casos-de-sucesso/'),('/depoimentos/','/depoimentos-adestradores/'),('/adestramento-brasilia/','/como-adestrar-cachorro/'),('/contato/','/vilmar-jose/'),('/privacidade/','/vilmar-jose/')]: NAV=NAV.replace(a,b); FOOTER=FOOTER.replace(a,b)

MARKERS=r'(?:PRÉVIA LOCAL|prévia enriquecida|Nada publicado|Lote [A-Z]\b|rascunho interno|Lorem ipsum|TODO[:\s]|a preencher)'
AUTH=[(r'Vilmar José com um macaco na mão[^<]*Foto de época[^<]*',''),(r'mais de 2\.000 casos','muitos casos'),(r'2\.000 casos','muitos casos'),(r'mais de 2\.000','muitos'),(r'2\.000','muitos'),(r'2 mil casos','muitos casos'),(r'há 35 anos','há anos'),(r'35 anos','anos'),(r'três décadas','décadas'),(r'desde 1990','desde o início da trajetória'),(r'em 1990','no início da trajetória'),(r'\b1990\b','início da trajetória')]
def strip_markers(s):
    s=re.sub(r'<!--(?:(?!-->).)*?'+MARKERS+r'(?:(?!-->).)*?-->','',s,flags=re.I|re.S)
    for _ in range(6):
        n=re.sub(r'<(div|p|span|aside|section|li)[^>]*class="[^"]*preview[^"]*"[^>]*>(?:(?!</\1>).)*?</\1>','',s,flags=re.I|re.S)
        n=re.sub(r'<(p|span|li|aside)[^>]*>(?:(?!</\1>).)*?'+MARKERS+r'(?:(?!</\1>).)*?</\1>','',n,flags=re.I|re.S)
        n=re.sub(r'<div[^>]*>(?:(?!</?div[ >]).)*?'+MARKERS+r'(?:(?!</?div[ >]).)*?</div>','',n,flags=re.I|re.S)
        if n==s: break
        s=n
    return re.sub(r'[^<>\n]*'+MARKERS+r'[^<>\n]*','',s,flags=re.I)
def strip_authority(s):
    parts=re.split(r'(<[^>]+>)',s); skip=0; out=[]
    for p in parts:
        if p.startswith('<'):
            low=p.lower()
            if re.match(r'<(head|script|style)[ >]',low): skip+=1
            elif re.match(r'</(head|script|style)>',low) and skip: skip-=1
            out.append(p); continue
        if not skip:
            for pat,rep in AUTH: p=re.sub(pat,rep,p,flags=re.I)
        out.append(p)
    return ''.join(out)
SEARCH_CSS='<style id="fd-busca-temas">.search{background:#ffd8b4!important;border:1px solid #e3a97e;border-radius:24px;padding:22px 18px!important;margin:24px auto!important;color:#350f11;box-shadow:0 10px 28px rgba(53,15,17,.10)}.search small,.search>p:first-child{display:inline-block;background:#350f11;color:#ffd8b4;padding:6px 11px;border-radius:999px;letter-spacing:.12em;font-size:12px;font-weight:800;text-transform:uppercase;margin:0 0 10px}.search h2{color:#350f11!important;margin:4px 0 8px!important;line-height:1.15}.search input{width:100%;box-sizing:border-box;padding:14px 16px!important;border:2px solid #c97b4a!important;border-radius:14px!important;background:#fffaf5!important;color:#350f11!important;font-size:16px;margin:10px 0 16px!important}.search .ticker{height:auto!important;max-height:none!important;overflow:visible!important}.search .links{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px!important;padding:0!important;margin:0!important;animation:none!important;transform:none!important}.search .links a{display:flex;align-items:center;min-height:52px;box-sizing:border-box;background:#fffaf5!important;color:#350f11!important;text-decoration:none!important;border:1px solid #e3a97e;border-radius:14px;padding:11px 13px!important;font-weight:700;line-height:1.25;white-space:normal!important;box-shadow:0 3px 10px rgba(53,15,17,.07)}.search .links a:active,.search .links a:focus{background:#350f11!important;color:#ffd8b4!important}@media(max-width:380px){.search{padding:18px 14px!important}.search .links{gap:8px!important}.search .links a{padding:10px!important;font-size:14px}}</style>'
SEARCH_JS='<script id="fd-busca-js">(function(){var i=document.querySelector(".search input");if(!i)return;var a=[].slice.call(document.querySelectorAll(".search .links a"));function n(s){return s.normalize("NFD").replace(/[^ -~]/g,"").toLowerCase()}i.addEventListener("input",function(){var q=n(i.value.trim());a.forEach(function(x){x.style.display=!q||n(x.textContent).indexOf(q)>-1?"":"none"})})})();</script>'
def fix_search(h):
 if 'class="search"' not in h: return h
 h=re.sub(r'<style id="fd-busca-temas">.*?</style>','',h,flags=re.S)
 if '</head>' in h: h=h.replace('</head>',SEARCH_CSS+'</head>',1)
 def dedupe(m):
  seen=set(); keep=[]
  for a in re.findall(r'<a\b[^>]*>.*?</a>',m.group(2),flags=re.S):
   k=re.search(r'href="([^"]+)"',a); key=k.group(1) if k else a
   if key not in seen: seen.add(key); keep.append(a)
  return m.group(1)+''.join(keep)+m.group(3) if keep else m.group(0)
 h=re.sub(r'(<div class="links">)(.*?)(</div>\s*</div>\s*</section>)',dedupe,h,count=1,flags=re.S)
 idx=h.find('class="search"')
 if idx>0:
  head,rest=h[:idx],h[idx:]
  head=head.replace('>O que está acontecendo com o seu cão?<','>Entenda o comportamento do seu cão<').replace('>O que está acontecendo com seu cão?<','>Entenda o comportamento do seu cão<')
  h=head+rest
 h=h.replace('aria-label="Temas de A a Z girando"','aria-label="Temas de A a Z"').replace('aria-label="Temas de comportamento girando"','aria-label="Temas de comportamento"')
 h=re.sub(r'<script id="fd-busca-js">.*?</script>','',h,flags=re.S)
 if '</body>' in h: h=h.replace('</body>',SEARCH_JS+'</body>',1)
 return h
def counts(s):
    low=s.lower()
    return {'mp4':len(re.findall(r'\.mp4',low)),'video_tag':len(re.findall(r'<video',low)),'data_video':low.count('data-video'),'busca':low.count('fd-busca')+low.count('type="search"'),'carrossel':low.count('carrossel')+low.count('carousel'),'desce_dai':low.count('desce daí'),'youtube':low.count('youtube.com')+low.count('youtu.be'),'instagram':low.count('instagram.com')}
def main():
    sm=(ROOT/'sitemap.xml').read_text(encoding='utf-8',errors='ignore')
    urls=re.findall(r'<loc>([^<]+)</loc>',sm); published=[]
    for u in urls:
        path=urlparse(u).path.strip('/')
        published.append(ROOT/(path+'/index.html' if path else 'index.html'))
    files=sorted(set(published+list(ROOT.rglob('*.html'))))
    files=[f for f in files if '.git' not in f.parts and f.exists() and 'casos-de-sucesso' not in str(f) and 'imprensa' not in str(f)]  # PAGINA-TRAVADA: nao reescrever casos
    before={str(f.relative_to(ROOT)):counts(f.read_text(encoding='utf-8',errors='ignore')) for f in files}
    changed=[]; markers=0
    for f in files:
        rel=str(f.relative_to(ROOT)); s=f.read_text(encoding='utf-8',errors='ignore'); orig=s
        markers+=len(re.findall(MARKERS,s,flags=re.I)); s=strip_markers(s)
        s=re.sub(r'<style id="fd-shell-style">.*?</style>','',s,flags=re.S)
        s=re.sub(r'<header id="fd-nav">.*?</header>','',s,flags=re.S)
        s=re.sub(r'<div id="fd-back">.*?</div>','',s,flags=re.S)
        s=re.sub(r'<section id="fd-videos-home".*?</section>','',s,flags=re.S)
        s=re.sub(r'<footer\b[^>]*>.*?</footer>','',s,flags=re.I|re.S)
        s=strip_authority(s)
        s=strip_decisao(s)
        if rel in ('casos/index.html','depoimentos/index.html'):
            s=re.sub(r'href="https?://(?:www\.)?(?:youtube\.com|youtu\.be|instagram\.com)[^"]*"','href="/depoimentos/"',s,flags=re.I)
            s=re.sub(r'<video(?![^>]*\bcontrols\b)([^>]*)>',r'<video controls playsinline\1>',s,flags=re.I)
            s=s.replace('</head>',STYLE+'</head>',1) if '</head>' in s else STYLE+s
            extra=NAV+(VIDEOS_HOME if rel=='index.html' else BACK)
            s,n=re.subn(r'(<body[^>]*>)',lambda m:m.group(1)+extra,s,count=1,flags=re.I)
            if not n: s=extra+s
            s=s.replace('</body>',FOOTER+'</body>',1) if '</body>' in s else s+FOOTER
        _h=re.search(r'<h1\b.*?</h1>',orig,flags=re.I|re.S)
        if _h and '<h1' not in s.lower(): s=s.replace('</header>','</header>'+_h.group(0),1)
        s=fix_search(s)
        if s!=orig: f.write_text(s,encoding='utf-8'); changed.append(rel)
    after={}; problems=[]
    for f in files:
        rel=str(f.relative_to(ROOT)); s=f.read_text(encoding='utf-8',errors='ignore'); after[rel]=counts(s)
        for needle,label in [('id="fd-nav"','nav'),('logo-funcionaldog.png','logo'),('id="fd-footer"','footer'),('17.305.373/0001-73','cnpj'),('918200792','inpi'),('data-autoridade','autoridade')]:
            if needle not in s: problems.append(rel+':sem '+label)
        if rel!='index.html' and '← Voltar para a home' not in s: problems.append(rel+':sem voltar-home')
        if re.search(MARKERS,s,flags=re.I): problems.append(rel+':marcador restante')
        foot=re.search(r'<footer\b[^>]*>.*?</footer>',s,flags=re.I|re.S)
        if foot and 'Daniel Braga' in foot.group(0): problems.append(rel+':Daniel Braga no rodape')
        for k in ('mp4','video_tag','data_video','busca','carrossel'):
            if after[rel][k]<before[rel][k]: problems.append(rel+':'+k+' diminuiu')
    tot=lambda d,k:sum(v[k] for v in d.values())
    print(json.dumps({'sitemap_urls':len(urls),'html_total':len(files),'changed':len(changed),'changed_files':changed,'markers_before':markers,'mp4_before':tot(before,'mp4'),'mp4_after':tot(after,'mp4'),'video_tags_after':tot(after,'video_tag'),'data_video_after':tot(after,'data_video'),'casos':after.get('casos/index.html'),'depoimentos':after.get('depoimentos/index.html'),'home':after.get('index.html'),'busca_after':tot(after,'busca'),'carrossel_after':tot(after,'carrossel'),'desce_dai_after':tot(after,'desce_dai'),'problems':problems},ensure_ascii=False,indent=2))
    return 1 if problems else 0
def strip_decisao(s):  # seção removida a pedido do Vilmar em 2026-12-26; nao reintroduzir
    return re.sub(r'<h2[^>]*>\s*Como usar esta página na sua decisão\s*</h2>\s*<p[^>]*>.*?</p>','',s,flags=re.I|re.S)
if __name__=='__main__': raise SystemExit(main())
