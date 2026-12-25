#!/usr/bin/env python3
"""Aplica SEO completo (auditoria 25/12/2026) em todas as páginas do repo funcionaldog.
Idempotente: rodar 2x não duplica. Uso: python3 aplicar-seo.py <raiz-do-repo>
Preço: NÃO insere faixa de preço (decisão de Vilmar: qualidade/capacidade, não volume)."""
import os, re, sys, json

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
BASE = "https://funcionaldog.com.br"
OG = BASE + "/assets/og-funcionaldog.jpg"

GRAPH_BASE = [
 {"@type":"LocalBusiness","@id":BASE+"/#negocio","name":"Funcionaldog®","url":BASE+"/",
  "telephone":"+55-61-98318-6653",
  "areaServed":["Asa Sul, Brasília, DF","Asa Norte, Brasília, DF","Sudoeste, Brasília, DF","Noroeste, Brasília, DF"],
  "address":{"@type":"PostalAddress","addressLocality":"Brasília","addressRegion":"DF","addressCountry":"BR"},
  "founder":{"@id":BASE+"/#vilmar"},
  "sameAs":["https://www.instagram.com/funcional_dog/","https://www.youtube.com/@funcionaldog"]},
 {"@type":"Person","@id":BASE+"/#vilmar","name":"Vilmar José","url":BASE+"/vilmar-jose/",
  "jobTitle":"Adestrador e especialista em comportamento canino",
  "worksFor":{"@id":BASE+"/#negocio"},
  "knowsAbout":["comportamento canino","adestramento em apartamento","ansiedade por separação","educação de filhotes"]},
]

def slug_of(path):
    rel = os.path.relpath(path, ROOT)
    d = os.path.dirname(rel)
    return "" if d == "." else d.replace(os.sep, "/")

def patch(path):
    html = open(path, encoding="utf-8").read()
    orig = html
    slug = slug_of(path)
    url = BASE + ("/" if not slug else f"/{slug}/")
    title_m = re.search(r"<title>(.*?)</title>", html, re.S|re.I)
    title = (title_m.group(1).strip() if title_m else "Funcionaldog® — adestramento canino em Brasília")
    desc_m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)', html, re.I)
    desc = desc_m.group(1) if desc_m else "Adestramento e comportamento canino presencial em Brasília. Vilmar José, +35 anos e +2.000 casos em apartamentos. Contrate uma avaliação funcional."

    # canonical autorreferente
    if 'rel="canonical"' not in html and "rel='canonical'" not in html:
        html = html.replace("</head>", f'<link rel="canonical" href="{url}">\n</head>', 1)
    # robots
    if 'name="robots"' not in html:
        html = html.replace("</head>", '<meta name="robots" content="index,follow,max-image-preview:large">\n</head>', 1)
    # OG/Twitter
    if 'property="og:image"' not in html:
        og = (f'<meta property="og:type" content="{"website" if not slug else "article"}">\n'
              f'<meta property="og:locale" content="pt_BR">\n'
              f'<meta property="og:site_name" content="Funcionaldog®">\n'
              f'<meta property="og:title" content="{title}">\n'
              f'<meta property="og:description" content="{desc}">\n'
              f'<meta property="og:url" content="{url}">\n'
              f'<meta property="og:image" content="{OG}">\n'
              f'<meta name="twitter:card" content="summary_large_image">\n')
        html = html.replace("</head>", og + "</head>", 1)
    # JSON-LD grafo completo (só se ainda não houver o @id do negócio)
    if "#negocio" not in html:
        graph = list(GRAPH_BASE)
        if slug:
            graph.append({"@type":"Article","headline":title,
                          "author":{"@id":BASE+"/#vilmar"},
                          "publisher":{"@id":BASE+"/#negocio"},
                          "inLanguage":"pt-BR","mainEntityOfPage":url})
            graph.append({"@type":"BreadcrumbList","itemListElement":[
                {"@type":"ListItem","position":1,"name":"Início","item":BASE+"/"},
                {"@type":"ListItem","position":2,"name":title.split("|")[0].strip()}]})
        ld = '<script type="application/ld+json">\n' + json.dumps(
            {"@context":"https://schema.org","@graph":graph}, ensure_ascii=False) + "\n</script>\n"
        html = html.replace("</head>", ld + "</head>", 1)
    # link visível para página de autor (artigos)
    if slug and slug != "vilmar-jose" and "/vilmar-jose/" not in html and "</body>" in html:
        html = html.replace("</body>",
            '<p style="text-align:center"><a href="/vilmar-jose/">Sobre o autor: Vilmar José, adestrador em Brasília desde 1990</a></p>\n</body>', 1)
    # coerência de copy (auditoria): sem promessa absoluta
    html = html.replace("A Funcionaldog® resolve o comportamento do seu cão",
                        "A Funcionaldog® avalia e organiza o comportamento do seu cão")
    html = html.replace("Frequently Asked Questions", "Perguntas frequentes")

    if html != orig:
        open(path, "w", encoding="utf-8").write(html)
        return True
    return False

changed = 0
for dirpath, dirs, files in os.walk(ROOT):
    if ".git" in dirpath:
        continue
    for f in files:
        if f == "index.html":
            if patch(os.path.join(dirpath, f)):
                changed += 1
                print("patch:", os.path.relpath(os.path.join(dirpath, f), ROOT))
print(f"Total alteradas: {changed}")
