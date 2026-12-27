#!/usr/bin/env python3
"""Gera o sitemap.xml sem duplicidade e sem inflar o lastmod.

Regras:
- Cada URL entra uma unica vez (duplicidades sao removidas).
- O lastmod existente e preservado; ele so avanca quando o
  index.html daquela pagina foi alterado depois da data registrada
  (data do ultimo commit do arquivo no git). Paginas nao alteradas
  mantem a data que ja tinham -- nunca recebem a data de hoje.
- Pagina nova entra com a data do ultimo commit do seu arquivo.
- Nao altera o conteudo de nenhuma pagina.

Uso: python3 scripts/gerar-sitemap.py
"""
import re
import subprocess
from datetime import date
from pathlib import Path

BASE = "https://funcionaldog.com.br"
ROOT = Path(__file__).resolve().parent.parent
SITEMAP = ROOT / "sitemap.xml"
IGNORAR = {".git", ".github", "assets", "docs", "node_modules", "scripts"}


def data_git(arquivo):
    rel = arquivo.relative_to(ROOT).as_posix()
    try:
        saida = subprocess.run(
            ["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", rel],
            capture_output=True, text=True, timeout=30,
        ).stdout.strip()
    except Exception:
        return None
    return saida or None


def existentes():
    entradas = {}
    if SITEMAP.exists():
        texto = SITEMAP.read_text(encoding="utf-8")
        for loc, lastmod in re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", texto):
            if loc not in entradas or lastmod > entradas[loc]:
                entradas[loc] = lastmod
    return entradas


def paginas():
    vistas = set()
    for arquivo in sorted(ROOT.rglob("index.html")):
        rel = arquivo.relative_to(ROOT)
        if any(p in IGNORAR or p.startswith(".") for p in rel.parts):
            continue
        pasta = rel.parent.as_posix()
        url = BASE + "/" if pasta == "." else f"{BASE}/{pasta}/"
        if url in vistas:
            continue
        vistas.add(url)
        yield url, arquivo


def main():
    entradas = existentes()
    for url, arquivo in paginas():
        alterada_em = data_git(arquivo)
        if url not in entradas:
            entradas[url] = alterada_em or date.today().isoformat()
        elif alterada_em and alterada_em > entradas[url]:
            entradas[url] = alterada_em
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    linhas += [f"  <url><loc>{url}</loc><lastmod>{lastmod}</lastmod></url>" for url, lastmod in entradas.items()]
    linhas.append("</urlset>")
    SITEMAP.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"sitemap.xml: {len(entradas)} URLs unicas")


if __name__ == "__main__":
    main()
