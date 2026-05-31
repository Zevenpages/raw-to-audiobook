---
name: pdf-visual-a-audio
description: Convertir un PDF visual (slide deck, manual, presentación con capturas/diagramas/código donde el texto no es extraíble directamente) en un PDF único optimizado para Speechify u otra herramienta TTS de audio. Usar cuando el usuario tiene material visual técnico o educativo y quiere estudiarlo/consumirlo como audio (frases como "pasar esto a audio", "convertir slides a Speechify", "armar versión escuchable", "material para escuchar mientras camino/manejo", "TTS de este PDF"). También cuando el usuario menciona Speechify, audio learning, o pedir que un material visual se transforme en algo "listo para escuchar". No usar para PDFs cuyo texto ya es extraíble como prosa fluida (papers, libros) — esos no necesitan reescritura, solo limpieza.
---

# PDF visual → audio aprendible (Speechify)

Convierte material visual denso (slides, manuales con capturas, diagramas, código) en un PDF único pensado para ser escuchado, no leído. El objetivo no es transcribir fielmente sino **reescribir el contenido para que funcione en audio**.

## Por qué no es "solo extraer texto"

La tentación es OCR el PDF, juntar todo y mandarlo a Speechify. No funciona. El material visual está lleno de cosas intransitables en audio:

- Capturas de pantalla referenciadas como "ver figura"
- Bloques de código y output de terminal
- Diagramas y flowcharts
- Tablas
- Listas con bullets que en voz se vuelven monótonas
- Headers, índices, copyrights, portadas que rompen el flujo

Si lees eso tal cual a velocidad 2x, sale algo inseguible. El valor de la skill está en la **reescritura para el formato destino**, no en la extracción. Las primeras fases son mecánicas; donde el material se transforma de verdad es en la fase 4.

## Proceso — 5 fases

Seguir las fases en orden. No saltear validaciones (especialmente Fase 3).

### Fase 1 — Extracción del material original

El PDF tiene texto no extraíble directamente (es visual). Rasterizar cada página a imagen y transcribir leyendo las imágenes.

```bash
# Rasterizar a PNG, 150 dpi es buen balance
pdftoppm -png -r 150 entrada.pdf /tmp/pagina
```

Luego leer las imágenes con la herramienta `view` y transcribir a markdown estructurado.

**Trabajar en tandas de ~50 páginas a la vez.** No procesar todo de una. Por qué:
- Contexto se satura y baja la calidad de transcripción
- Se acumulan errores que se vuelven caros de revisar
- Cada tanda como archivo separado mantiene trazabilidad con páginas del original

Para cada tanda, archivo separado tipo `tanda-01_p001-050.md`, con marcadores claros de página (`## Página 12`) para poder volver al original si hace falta.

### Fase 2 — Consolidación

Concatenar las tandas en un único documento de referencia.

```bash
# Ver scripts/consolidar.sh
bash scripts/consolidar.sh /tmp/tandas /tmp/consolidado.md
```

El script junta las tandas, limpia headers redundantes y marcadores de "fin de tanda". El resultado mantiene la estructura del original pero ya es manejable como un solo cuerpo.

### Fase 3 — Reagrupación temática — VALIDAR CON EL USUARIO

Antes de tocar el formato final, reorganizar el contenido **por tema, no por orden del documento original**. Acá se filtra todo lo que no aporta:

- Portadas
- Índices de subsecciones
- Slides de transición ("Ahora veremos...")
- Copyrights, créditos, agradecimientos
- Repeticiones del slide anterior
- Slides puramente decorativos

Decidir en cuántos bloques agrupar (típicamente 5-12 según volumen) según afinidad conceptual, no según largo parejo.

**Presentar el índice temático propuesto al usuario y esperar OK antes de reescribir.** Este es un paso de validación obligatorio. Formato sugerido:

```
Propuesta de reagrupación en N bloques:

Bloque 1 — [Título conceptual]
  Fuentes: páginas 12-18, 34-37 del original
  Cubre: [resumen en una línea]

Bloque 2 — [Título]
  ...

Se descartan: portada (p.1-2), índice (p.3), transiciones (p.45, 67, 89), copyrights (p.últimas)

¿Te suena esta agrupación o querés ajustar antes de reescribir?
```

Por qué la validación es obligatoria: corregir la estructura después de reescribir es carísimo. Si el usuario quería los temas agrupados distinto, mejor saberlo ahora.

### Fase 4 — Reescritura para audio

**Acá es donde se gana o se pierde la skill.** Cambio de registro fuerte. No estamos transcribiendo, estamos reescribiendo para una voz sintética que se va a escuchar probablemente a 1.5x o 2x.

Reglas duras de reescritura:

**Cero sintaxis literal.** Nada de comandos textuales, nombres de funciones, paths, URLs. Si aparece `pdftoppm -png -r 150`, se reescribe como "se rasteriza el PDF a imagen con la herramienta pdftoppm, ajustando la resolución". El comando exacto no sirve en audio.

**Código y terminal → acción narrada.** Un bloque de código se vuelve "el script primero lee el archivo, después recorre cada línea, y al final escribe el resultado en un nuevo archivo". Nunca leer código literal.

**Diagramas → imagen mental verbal.** "Imaginate tres cajas en línea: a la izquierda el input, en el medio el procesamiento, a la derecha el output. Una flecha conecta cada caja con la siguiente."

**Tablas → prosa comparativa.** Nunca leer fila por fila. Sintetizar el insight: "La diferencia clave entre A y B es que A prioriza velocidad mientras B prioriza precisión."

**Oraciones cortas. Mucho punto.** El TTS a velocidad alta necesita pausas naturales. Frases largas con comas se vuelven una pared de sonido. Cortar.

**Tono conversacional, no tutorial.** Evitar "En esta sección veremos...", "A continuación...". Hablar como si le explicaras a un colega caminando.

**Cierres puenteados entre bloques.** Cada bloque termina anticipando el siguiente sin numerarlo. Algo tipo "...y eso lleva naturalmente al problema de cómo medir esto, que es lo que viene ahora." Así cuando se concatena en el reproductor se siente continuo, no como capítulos separados.

**Reintroducir conceptos clave al inicio de cada bloque.** En texto la repetición molesta. En audio la repetición es la herramienta principal de memorización, y además compensa que el oyente puede haber pausado horas entre bloques. Al arrancar un bloque, recordar brevemente el concepto que se conecta con lo anterior.

Producir un archivo `.md` por bloque o un único `.md` con separadores claros, según preferencia.

### Fase 5 — Empaquetado a PDF para Speechify

Concatenar todo en un único PDF.

**Sin headers, sin separadores visibles, sin numeración de bloques entre el contenido.** La idea es que fluya como un solo texto continuo cuando Speechify lo lea.

Especificaciones del PDF:

- Fuente: Arial 14 (si Arial no está disponible, usar Liberation Sans, DejaVu Sans, o Helvetica como alternativa open source — registrar cuál se usó)
- Márgenes generosos (2.5 cm aprox)
- Interlineado amplio (1.5 o más)
- Texto justificado o alineado a izquierda, ambos funcionan
- Sin tablas, sin imágenes, sin código formateado — todo es prosa

Ver `scripts/empaquetar_pdf.py` para generación con ReportLab.

```bash
python scripts/empaquetar_pdf.py /tmp/bloques_reescritos.md /tmp/final.pdf
```

## Resumen del recorrido

Material visual → rasterización → transcripción manual estructurada por tandas → consolidación → **reagrupación temática validada con el usuario** → reescritura para audio → empaquetado a PDF.

## Errores comunes que esta skill previene

- **Traducir literal el material original al formato destino.** Si se hubiera leído tal cual, salía algo lleno de descripciones de capturas y sintaxis técnica imposible de seguir. Las primeras cuatro fases son preparación; la quinta y especialmente la reescritura de Fase 4 es donde el material se transforma.
- **Quedarse con la estructura original por inercia.** Perder la oportunidad de reorganizar para el formato destino.
- **Saturar contexto procesando demasiadas páginas a la vez.** Tandas chicas o nada.
- **Producir un resultado fiel pero inutilizable.** La fidelidad al original no es el objetivo; la consumibilidad en audio sí.
- **No validar el índice temático antes de reescribir.** Si la agrupación está mal, todo el trabajo de Fase 4 se reescribe.

## Tono y comunicación con el usuario durante el proceso

Avisar al usuario al inicio del proceso completo cuánto va a llevar aproximadamente y en qué fases vas a pedir input (solo Fase 3, idealmente). Después de cada fase mecánica (1, 2), un update breve es suficiente. La Fase 3 es donde se para y se espera respuesta.
