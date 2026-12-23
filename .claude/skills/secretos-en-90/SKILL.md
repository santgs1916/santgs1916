---
name: secretos-en-90
description: Crear videos verticales explicativos para TikTok (pregunta inicial, 5 secretos, menos de 90 s) con guion, voz, animación por código, sonidos y portada. Usar cuando se pida un video de "por qué…", "cómo funciona…" o "como el del avión".
---

# Secretos en 90

Ejemplo completo y código reutilizable: `video-avion/` (guion en `README.md`, motor en `proyecto/`).

## Formato
- 1080 × 1920, 30 fps, máximo 1:30. Ritmo de voz: unas 2,7 palabras por segundo (≈230 palabras).
- Estructura: pregunta con una cifra que sorprende → «hay cinco secretos, y el último…» → 5 secretos numerados → frase de cierre → «envíaselo a ese amigo que…» → pregunta para comentar con dos opciones.
- Cada secreto responde una parte de la pregunta y explica algo más, con una comparación cotidiana y un dato comprobado. El último es una historia real.
- Subtítulos palabra por palabra arriba, con la palabra clave en recuadro. Tarjeta y etiqueta con el número del secreto.
- Un plano nuevo cada 2–4 s. Lo importante dentro de x 60–930, y 160–1480 (TikTok tapa el resto).

## Orden de trabajo
1. Ver los videos de ejemplo: guion, cortes, subtítulos, sonidos.
2. Verificar cada cifra con fuentes antes de escribir el guion.
3. **Voz antes que animación.** Pedir que se apruebe una muestra corta; todo lo demás se ajusta a sus tiempos.
4. Sacar el segundo de cada palabra a `timeline.json`. Escenas, subtítulos y sonidos leen de ahí.
5. Dibujar escena por escena (`js/s_*.js`, orden y tiempos en `js/shots.js`) y revisar con imágenes fijas (`still.js`, `full.js`).
6. Generar los cuadros en 3 procesos (`render.js`), crear el audio (`audio/`) y exportar (`exportar.sh`).
7. Entregar video, versión sin música, portada, descripción con hashtags y fuentes.

## Revisión antes de entregar
- Tiras de cuadros de todo el video: textos encimados, cortes, elementos fuera de la zona segura.
- Voz contra fondo, palabra por palabra (`audio/margen.py`): los golpes suelen tapar palabras clave.
- Transcribir la mezcla final y compararla con el guion. Volumen ≈ −14 LUFS, pico ≤ −1 dB.
- No más de 3 destellos grandes por segundo. Archivo por debajo de 50 MB (H.264, CRF 22).

## Lecciones del video del avión
- Toda comparación del inicio debe retomarse después. La moneda que caía no volvía a aparecer y confundió.
- Las voces gratuitas probadas (Supertonic, Kokoro, Piper) no gustaron. Claude no puede oír el audio: las mediciones no dicen si una voz agrada. Funciona mejor recibir el audio hecho por la persona o en una app que elija.
- No repetir el mismo plano: el corte del ala sobre fondo oscuro salió demasiadas veces.
- Los planos finales también necesitan movimiento.
