#!/usr/bin/env python3
"""Trava da segunda auditoria editorial: uma mencao de autoridade por pagina, no rodape (data-autoridade), sem marcadores visiveis fora do rodape. Schema/meta nao contam (dados estruturados)."""
import glob, re, sys
MARCADORES = re.compile(r"35 anos|2\.000 casos|desde 1990|três décadas", re.I)
BLOCO = re.compile(r"<[^>]+data-autoridade[^>]*>(.*?)</[^>]+>", re.S)
def visivel(h):
    h = h.split("</head>", 1)[-1]
    h = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    return re.sub(r"<[^>]+>", " ", h)
def main():
    erros = []
    paginas = [p for p in sorted(glob.glob("**/*.html", recursive=True)) if not p.split("/")[-1].startswith("google") and not p.startswith("imprensa/")]
    for caminho in paginas:
        html = open(caminho, encoding="utf-8", errors="ignore").read()
        blocos = BLOCO.findall(html)
        if len(blocos) != 1:
            erros.append(caminho + ": " + str(len(blocos)) + " bloco(s) data-autoridade, esperado 1")
            continue
        rodape = re.search(r"<footer.*?</footer>", html, flags=re.S)
        if not rodape or "data-autoridade" not in rodape.group(0):
            erros.append(caminho + ": autoridade fora do rodape")
        texto = re.sub(r"<[^>]+>", " ", blocos[0])
        for trecho in ("35 anos", "1990", "2.000 casos"):
            if trecho not in texto:
                erros.append(caminho + ": rodape sem " + trecho)
        fora = re.sub(r"<footer.*?</footer>", " ", html, flags=re.S)
        achados = MARCADORES.findall(visivel(fora))
        if achados:
            erros.append(caminho + ": fora do rodape: " + str(sorted(set(achados))))
    if erros:
        print("AUDITORIA DE AUTORIDADE: FALHOU")
        print("\n".join(erros))
        return 1
    print("AUDITORIA DE AUTORIDADE: OK (" + str(len(paginas)) + " paginas)")
    return 0
if __name__ == "__main__":
    sys.exit(main())
