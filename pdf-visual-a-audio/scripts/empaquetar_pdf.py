#!/usr/bin/env python3
"""
Empaqueta el material reescrito en un PDF optimizado para Speechify.

Uso:
    python empaquetar_pdf.py <entrada.md> <salida.pdf> [--titulo "Título"]

Especificaciones del PDF de salida:
- Fuente Arial 14 (con fallbacks open source si Arial no está)
- Márgenes generosos (2.5 cm)
- Interlineado 1.5
- Sin headers, sin separadores entre bloques
- Texto continuo para que Speechify lo lea como un solo cuerpo

Pip: reportlab
"""

import argparse
import os
import re
import sys
from pathlib import Path

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
except ImportError:
    print("ERROR: falta reportlab. Instalá con: pip install reportlab --break-system-packages")
    sys.exit(1)


# Candidatos de fuente, en orden de preferencia.
# Arial primero (es lo que pidió la receta); luego open source equivalentes.
FONT_CANDIDATES = [
    ("Arial", [
        "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]),
    ("LiberationSans", [
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
    ]),
    ("DejaVuSans", [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    ]),
    ("Helvetica", []),  # Helvetica es built-in en reportlab, no necesita archivo
]


def registrar_fuente():
    """Intenta registrar la mejor fuente disponible. Retorna el nombre usado."""
    for nombre, paths in FONT_CANDIDATES:
        if nombre == "Helvetica":
            # Helvetica viene built-in
            print(f"[fuente] Usando Helvetica (built-in de reportlab)")
            return "Helvetica"
        for p in paths:
            if os.path.exists(p):
                try:
                    pdfmetrics.registerFont(TTFont(nombre, p))
                    print(f"[fuente] Usando {nombre} desde {p}")
                    return nombre
                except Exception as e:
                    print(f"[fuente] Fallo registrando {nombre}: {e}")
                    continue
    # Último recurso
    print("[fuente] Cayendo a Helvetica built-in")
    return "Helvetica"


def limpiar_markdown(texto):
    """
    Convierte markdown a texto plano apto para audio.
    No conservamos formato: en audio no se escucha el bold ni los headers.
    Headers se transforman en oraciones normales para mantener el flujo.
    """
    # Quitar separadores de bloque tipo ---
    texto = re.sub(r"^---+\s*$", "", texto, flags=re.MULTILINE)
    # Headers: quitamos los # pero dejamos el texto. Speechify los leerá como prosa.
    texto = re.sub(r"^#{1,6}\s+", "", texto, flags=re.MULTILINE)
    # Bold y italic: quitar los marcadores pero conservar el texto
    texto = re.sub(r"\*\*(.+?)\*\*", r"\1", texto)
    texto = re.sub(r"\*(.+?)\*", r"\1", texto)
    texto = re.sub(r"__(.+?)__", r"\1", texto)
    texto = re.sub(r"_(.+?)_", r"\1", texto)
    # Inline code: quitar backticks
    texto = re.sub(r"`([^`]+)`", r"\1", texto)
    # Bloques de código: si quedaron, quitar las marcas (idealmente no hay)
    texto = re.sub(r"```[a-zA-Z]*\n", "", texto)
    texto = re.sub(r"```", "", texto)
    # Links markdown [texto](url) → solo texto
    texto = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", texto)
    # Bullets: los convertimos en saltos de párrafo (en audio no hay bullets)
    texto = re.sub(r"^\s*[-*+]\s+", "", texto, flags=re.MULTILINE)
    texto = re.sub(r"^\s*\d+\.\s+", "", texto, flags=re.MULTILINE)
    return texto


def texto_a_parrafos(texto):
    """Separa el texto en párrafos por líneas en blanco."""
    bloques = re.split(r"\n\s*\n", texto)
    parrafos = []
    for b in bloques:
        b = b.strip()
        if not b:
            continue
        # Colapsar saltos internos a espacios
        b = re.sub(r"\s*\n\s*", " ", b)
        parrafos.append(b)
    return parrafos


def construir_pdf(entrada_md, salida_pdf, titulo=None):
    """Genera el PDF a partir del markdown reescrito."""
    if not os.path.exists(entrada_md):
        print(f"ERROR: no existe {entrada_md}")
        sys.exit(1)

    fuente = registrar_fuente()

    with open(entrada_md, encoding="utf-8") as f:
        texto = f.read()

    texto = limpiar_markdown(texto)
    parrafos = texto_a_parrafos(texto)

    if not parrafos:
        print("ERROR: el archivo está vacío después de limpiar")
        sys.exit(1)

    doc = SimpleDocTemplate(
        salida_pdf,
        pagesize=A4,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
        title=titulo or "Material para audio",
    )

    estilo = ParagraphStyle(
        name="Cuerpo",
        fontName=fuente,
        fontSize=14,
        leading=14 * 1.5,  # interlineado 1.5
        spaceAfter=14,
        alignment=0,  # left
    )

    story = []
    for p in parrafos:
        # Reportlab usa XML básico; escapamos & < >
        p_safe = p.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        story.append(Paragraph(p_safe, estilo))

    doc.build(story)
    print(f"[ok] PDF generado: {salida_pdf}")
    print(f"[info] Fuente usada: {fuente}")
    print(f"[info] Párrafos: {len(parrafos)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada", help="Archivo .md con el material reescrito")
    ap.add_argument("salida", help="PDF de salida")
    ap.add_argument("--titulo", default=None, help="Título del PDF (metadata)")
    args = ap.parse_args()
    construir_pdf(args.entrada, args.salida, args.titulo)


if __name__ == "__main__":
    main()
