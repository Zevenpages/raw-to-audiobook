#!/bin/bash
# Consolida las tandas de transcripción en un único archivo.
# Uso: bash consolidar.sh <dir_tandas> <archivo_salida>
#
# Asume que los archivos de tanda siguen el patrón tanda-NN_*.md
# y los procesa en orden alfabético (que coincide con el orden de páginas).

set -euo pipefail

DIR_TANDAS="${1:-}"
SALIDA="${2:-}"

if [[ -z "$DIR_TANDAS" || -z "$SALIDA" ]]; then
  echo "Uso: bash consolidar.sh <dir_tandas> <archivo_salida>"
  exit 1
fi

if [[ ! -d "$DIR_TANDAS" ]]; then
  echo "Error: $DIR_TANDAS no es un directorio"
  exit 1
fi

# Vaciar archivo de salida
> "$SALIDA"

# Concatenar tandas en orden, limpiando marcadores de fin de tanda
# y headers redundantes tipo "# Tanda N - Páginas X-Y"
for tanda in "$DIR_TANDAS"/tanda-*.md; do
  [[ -f "$tanda" ]] || continue
  echo "Procesando: $tanda"

  # Filtros aplicados:
  #  - quitar líneas tipo "# Tanda NN - Páginas X-Y" o similares al inicio
  #  - quitar marcadores "<!-- fin de tanda -->" o "---FIN TANDA---"
  #  - quitar líneas en blanco múltiples al final
  sed -E '/^#\s*Tanda\s+[0-9]+/Id; /<!--\s*fin de tanda\s*-->/Id; /---\s*FIN\s+TANDA\s*---/Id' "$tanda" >> "$SALIDA"
  echo "" >> "$SALIDA"
done

# Colapsar líneas en blanco múltiples
awk 'BEGIN{blank=0} /^$/{blank++; if(blank<=1) print; next} {blank=0; print}' "$SALIDA" > "$SALIDA.tmp"
mv "$SALIDA.tmp" "$SALIDA"

echo ""
echo "Consolidado en: $SALIDA"
wc -l "$SALIDA"
