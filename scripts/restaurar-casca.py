#!/usr/bin/env python3
import re, json, sys
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent.parent
STYLE='''<style id="fd-shell-style">#fd-nav{position:fixed;inset:0 0 auto 0;z-index:9999;background:#fff;color:#14213d;box-shadow:0 2px 14px rgba(0,0,0,.18);font-family:system-ui,Arial,sans-serif}#fd-nav .fd-nav-in{max-width:1180px;margin:auto;display:flex;align-items:center;gap:14px;padding:8px 14px}#fd-nav a.fd-logo{display:flex;align-items:center;gap:8px;color:#14213d;text-decoration:none;font-weight:800;white-space:nowrap}#fd-nav a.fd-logo img{height:42px;width:auto;max-width:150px;object-fit:contain;display:block}#fd-nav nav{display:flex;gap:4px;overflow-x:auto;white-space:nowrap;scrollbar-width:none;margin-left:auto}#fd-nav nav a{color:#14213d;text-decoration:none;font-weight:700;font-size:15px;padding:9px 10px;border-radius:999px}body{padding-top:66px!important}.topbar{top:66px!important}#fd-back{max-width:1180px;margin:0 auto;padding:12px 16px 0;font-family:system-ui,Arial,sans-serif}#fd-back a{display:inline-block;background:#14213d;color:#fff;text-decoration:none;font-weight:800;padding:10px 16px;border-radius:999px}#fd-videos-home{max-width:1180px;margin:14px auto;padding:18px;border-radius:18px;background:#14213d;color:#fff;font-family:system-ui,Arial,sans-serif;box-sizing:border-box;width:calc(100% - 28px)}#fd-videos-home h2{margin:0 0 8px;color:#fff}#fd-videos-home p{margin:0 0 12px}#fd-videos-home a{display:inline-block;background:#ffb703;color:#14213d;font-weight:800;text-decoration:none;padding:11px 16px;border-radius:999px;margin:0 8px 8px 0}#fd-footer{background:#0d1526;color:#fff;margin-top:48px;padding:34px 18px 96px;font-family:system-ui,Arial,sans-serif;text-align:center}#fd-footer a{color:#ffd166;font-weight:700}#fd-footer .fd-foot-logo{height:64px;width:auto;max-width:220px;object-fit:contain;background:#fff;border-radius:12px;padding:6px}#fd-footer .fd-selos{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:16px auto;max-width:900px}#fd-footer .fd-selo{border:1.5px solid #ffd166;color:#fff;border-radius:999px;padding:7px 13px;font-weight:800;font-size:14px;background:rgba(255,209,102,.12)}#fd-footer nav{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin:14px 0}@media(max-width:640px){#fd-nav a.fd-logo span{display:none}#fd-nav a.fd-logo img{height:38px;max-width:118px}body{padding-top:60px!important}.topbar{top:60px!important}}</style>'''
NAV='''<header id="fd-nav"><div class="fd-nav-in"><a class="fd-logo" href="/" aria-label="Funcionaldog - voltar para a home"><img src="/assets/logo-funcionaldog.png" alt="Logomarca oficial Funcionaldog"><span>Funcionaldog®</span></a><nav aria-label="Navegação principal"><a href="/">Início</a><a href="/casos/">Casos de clientes</a><a href="/depoimentos/">Depoimentos</a><a href="/imprensa/">Imprensa</a><a href="/adestramento-brasilia/">Adestramento</a><a href="/contato/">Contato</a></nav></div></header>'''
BACK='<div id="fd-back"><a href="/">← Voltar para a home</a></div>'
VIDEOS_HOME='''<section id="fd-videos-home" aria-label="Vídeos de depoimentos"><h2>Vídeos de depoimentos — assista aqui no site</h2><p>Casos de clientes e mentorias/depoimentos de adestradores, tocando dentro do site, sem sair para YouTube ou Instagram.</p><a href="/casos/">▶ Casos de clientes em vídeo</a><a href="/depoimentos/">▶ Depoimentos e mentorias em vídeo</a></section>'''
FOOTER='''<footer id="fd-footer"><a href="/" aria-label="Funcionaldog - voltar para a home"><img class="fd-foot-logo" src="/assets/logo-funcionaldog.png" alt="Logomarca oficial Funcionaldog"></a><div class="fd-selos" aria-label="Selos e dados oficiais"><span class="fd-selo">Funcionaldogk9</span><span class="fd-selo">CNPJ 17.305.373/0001-73</span><span class="fd-selo">INPI 918200792</span><span class="fd-selo">Marca registrada®</span><span class="fd-selo">Brasília · DF</span></div><p data-autoridade>Vilmar José · 35 anos de experiência, desde 1990 · mais de 2.000 casos atendidos.</p><nav aria-label="Navegação do rodapé"><a href="/">Início</a><a href="/casos/">Casos de clientes</a><a href="/depoimentos/">Depoimentos</a><a href="/imprensa/">Imprensa</a><a href="/adestramento-brasilia/">Adestramento</a><a href="/contato/">Contato</a><a href="/privacidade/">Privacidade</a></nav><p>© Funcionaldog® · Funcionaldogk9 · CNPJ 17.305.373/0001-73 · INPI 918200792 · Brasília/DF</p><p><a href="/">← Voltar para a home</a></p></footer>'''
MARKERS=r'(?:PRÉVIA LOCAL|prévia enriquecida|Nada publicado|Lote [A-Z]\b|rascunho interno|PLACEHOLDER|Lorem ipsum|TODO[:\s]|a preencher)'
AUTH=[(r'mais de 2\.000 casos','muitos casos'),(r'2\.000 casos','muitos casos'),(r'mais de 2\.000','muitos'),(r'2\.000','muitos'),(r'2 mil casos','muitos casos'),(r'há 35 anos','há anos'),(r'35 anos','anos'),(r'três décadas','décadas'),(r'desde 1990','desde o início da trajetória'),(r'em 1990','no início da trajetória'),(r'\b1990\b','início da trajetória')]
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
    files=[f for f in files if '.git' not in f.parts and f.exists()]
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
        if rel in ('casos/index.html','depoimentos/index.html'):
            s=re.sub(r'href="https?://(?:www\.)?(?:youtube\.com|youtu\.be|instagram\.com)[^"]*"','href="/depoimentos/"',s,flags=re.I)
        s=re.sub(r'<video(?![^>]*\bcontrols\b)([^>]*)>',r'<video controls playsinline\1>',s,flags=re.I)
        s=s.replace('</head>',STYLE+'</head>',1) if '</head>' in s else STYLE+s
        extra=NAV+(VIDEOS_HOME if rel=='index.html' else BACK)
        s,n=re.subn(r'(<body[^>]*>)',lambda m:m.group(1)+extra,s,count=1,flags=re.I)
        if not n: s=extra+s
        s=s.replace('</body>',FOOTER+'</body>',1) if '</body>' in s else s+FOOTER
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
        for k in ('mp4','video_tag','data_video','busca','carrossel','desce_dai'):
            if after[rel][k]<before[rel][k]: problems.append(rel+':'+k+' diminuiu')
    tot=lambda d,k:sum(v[k] for v in d.values())
    print(json.dumps({'sitemap_urls':len(urls),'html_total':len(files),'changed':len(changed),'changed_files':changed,'markers_before':markers,'mp4_before':tot(before,'mp4'),'mp4_after':tot(after,'mp4'),'video_tags_after':tot(after,'video_tag'),'data_video_after':tot(after,'data_video'),'casos':after.get('casos/index.html'),'depoimentos':after.get('depoimentos/index.html'),'home':after.get('index.html'),'busca_after':tot(after,'busca'),'carrossel_after':tot(after,'carrossel'),'desce_dai_after':tot(after,'desce_dai'),'problems':problems},ensure_ascii=False,indent=2))
    return 1 if problems else 0
if __name__=='__main__': sys.exit(main())
