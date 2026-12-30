#!/usr/bin/env bash
# Construye los PDF de entrega de la Práctica final:
#   entrega/PF_Memoria_Pablo_Agudo.pdf        (portada + memoria)
#   entrega/PF_Declaracion_IA_Pablo_Agudo.pdf (declaración; si ya existe una copia firmada, no se pisa)
# y actualiza web/assets/memoria.pdf con la última versión de la memoria.
#
# Requiere: pandoc, xelatex (con las fuentes Iowan Old Style, Avenir Next y Menlo)
# y python3 con pymupdf. Si el python3 del PATH no tiene pymupdf, se usa /opt/anaconda3/bin/python3
# o el que indique la variable PYTHON.
set -euo pipefail
cd "$(dirname "$0")/.."

PY=""
for cand in "${PYTHON:-}" python3 /opt/anaconda3/bin/python3; do
  [ -n "$cand" ] || continue
  if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "import pymupdf" >/dev/null 2>&1; then
    PY="$cand"
    break
  fi
done
if [ -z "$PY" ]; then
  echo "Error: hace falta python3 con pymupdf (pip install pymupdf)." >&2
  exit 1
fi

mkdir -p entrega docs/entrega web/assets

echo "1/5 · Memoria"
pandoc docs/memoria.md -o docs/memoria.pdf \
  --pdf-engine=xelatex --resource-path=docs \
  -V geometry:margin=2.1cm -V fontsize=11pt \
  -V mainfont="Iowan Old Style" -V sansfont="Avenir Next" -V monofont=Menlo \
  -V colorlinks=true -V linkcolor=teal -V urlcolor=teal -V lang=es

MEM_PAGES=$("$PY" -c "import pymupdf; print(len(pymupdf.open('docs/memoria.pdf')))")
TOTAL=$((MEM_PAGES + 1))
echo "    memoria: $MEM_PAGES páginas; con portada: $TOTAL"

echo "2/5 · Portada"
# Mantiene sincronizado el rango de páginas de la portada con la memoria recién compilada.
"$PY" - "$TOTAL" <<'PY'
import re, sys
total = sys.argv[1]
p = "docs/entrega/portada.tex"
t = open(p, encoding="utf-8").read()
t2 = re.sub(r"(páginas 1)--\d+", r"\g<1>--" + total, t)
if t2 != t:
    open(p, "w", encoding="utf-8").write(t2)
    print(f"    portada: rango actualizado a páginas 1–{total}")
PY
( cd docs/entrega && xelatex -interaction=nonstopmode -halt-on-error portada.tex >/dev/null )
rm -f docs/entrega/portada.aux docs/entrega/portada.log docs/entrega/portada.out

echo "3/5 · Declaración de IA"
pandoc docs/declaracion_ia.md -o docs/declaracion_ia.pdf \
  --pdf-engine=xelatex -H docs/entrega/decl_head.tex \
  -V geometry:margin=1.5cm -V fontsize=10pt \
  -V mainfont="Iowan Old Style" -V sansfont="Avenir Next" -V monofont=Menlo \
  -V colorlinks=true -V linkcolor=teal -V urlcolor=teal -V lang=es

echo "4/5 · Unión portada + memoria"
"$PY" - <<'PY'
import pymupdf
out = pymupdf.open()
for p in ["docs/entrega/portada.pdf", "docs/memoria.pdf"]:
    out.insert_pdf(pymupdf.open(p))
out.set_metadata({
    "title": "La salud desigual de la población española · Práctica final",
    "author": "Pablo Agudo Moreno",
    "subject": "Visualización de datos (UOC) · Práctica final",
    "keywords": "Encuesta de Salud de España, desigualdad, salud, visualización, storytelling, D3",
})
out.save("entrega/PF_Memoria_Pablo_Agudo.pdf", garbage=4, deflate=True)
print("    entrega/PF_Memoria_Pablo_Agudo.pdf:", len(out), "páginas")
PY

echo "5/5 · Copias"
cp docs/memoria.pdf web/assets/memoria.pdf

DEST="entrega/PF_Declaracion_IA_Pablo_Agudo.pdf"
if [ -f "$DEST" ]; then
  echo "    $DEST ya existe (copia firmada): no se sobrescribe."
else
  cp docs/declaracion_ia.pdf "$DEST"
  echo "    $DEST creado desde docs/declaracion_ia.pdf (pendiente de firma)."
fi

echo "OK · PDF de entrega actualizados"
