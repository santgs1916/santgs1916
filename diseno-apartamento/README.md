# Apartamento por dentro

![La sala con el sol de la tarde y Miami al fondo](web/img/portada.jpg)

Recorrido 3D interactivo de un apartamento grande para una sola persona, en el piso 45 de una torre en Miami. Parte de la imagen vista desde arriba: conserva todos sus muebles y su distribución, con mucho más espacio. Se ve a la altura de los ojos, cuarto por cuarto.

**Para abrirlo:** descarga [`apartamento.html`](apartamento.html) y haz doble clic. Es un solo archivo de unos 65 MB y funciona sin internet. Está hecho para computador y lo probé en Chrome.

## Qué se puede hacer

| Vista | Para qué sirve |
| --- | --- |
| **Recorrido** | Ver cada espacio de frente, como si estuvieras parado ahí. Hay 32 puntos de vista y también se puede caminar haciendo clic en el piso. |
| **Maqueta** | Ver todo desde arriba, en plano, desde las cuatro esquinas o con un corte a la altura que quieras. |
| **Luz natural** | Saber cuánta luz le entra a cada espacio, hora por hora, según la fecha y el clima. |
| **Instalaciones** | Entender por pasos la electricidad, el gas y el desagüe, con los cables y tubos a la vista. |
| **Inventario** | Buscar cualquiera de los 174 muebles y objetos, y caminar hasta él. |

Con un clic se abren y se cierran 97 partes: gavetas, cajones, nevera, horno, lavavajillas, clósets, ventanales y puertas.

### Luces y televisores

El botón **Prender luces** o **Apagar luces** maneja todo el apartamento. En **Luces** está cada grupo por separado, con su intensidad, seis ambientes ya armados y el color de las tiras LED. También se puede hacer clic en cualquier lámpara o interruptor.

Hay un televisor de 98 pulgadas en la sala y otro de 85 en la habitación, los dos con luz LED por detrás.

| Atardecer | Noche |
| --- | --- |
| ![Sala al atardecer](fotos/atardecer.jpg) | ![Sala de noche](fotos/noche.jpg) |
| ![Terraza al atardecer](fotos/terraza.jpg) | ![Habitación de noche](fotos/habitacion.jpg) |

**Ver caer el sol** muestra el atardecer completo en 26 segundos. La vista también se puede cambiar al piso 20 o al 60.

### Mascotas

Un bulldog francés y un gato bengalí viven en el apartamento. Caminan, juegan, comen, duermen y se quedan mirando la bahía por su cuenta. En **Mascotas** se puede ir a verlos o pedirles algo, y con un clic se dejan acariciar.

| Bulldog francés | Gato bengalí |
| --- | --- |
| ![Bulldog francés sentado en el tapete](fotos/bulldog.jpg) | ![Gato bengalí sentado en el sofá](fotos/gato.jpg) |

### Electricidad, gas y desagüe

| Electricidad | Gas |
| --- | --- |
| ![Circuitos eléctricos](fotos/electrico.jpg) | ![Detector de gas y válvula automática](fotos/gas.jpg) |

- **Electricidad:** 20 circuitos con su breaker, consumo en vivo y qué pasa si se prende demasiado en el mismo circuito.
- **Gas:** medidor, llaves, consumo y una fuga simulada, con el detector que cierra la válvula solo.
- **Desagüe:** por dónde se va el agua de cada aparato.

### Más vistas

| Cocina | Baño | Maqueta |
| --- | --- | --- |
| ![Cocina](fotos/cocina.jpg) | ![Baño](fotos/bano.jpg) | ![Maqueta](fotos/maqueta.jpg) |

Si se siente lento, en Ajustes (el botón de los dos deslizadores) elige la imagen «Ligera».

## Lo que viene de la imagen y lo que tuve que suponer

Los espacios, los muebles y los colores salen de la imagen. Para que fuera un apartamento grande amplié los espacios: ahora tiene unos 172 m² por dentro, más 25 m² de terraza.

Esto no está en la imagen y es una suposición:

- Los televisores grandes, las tiras LED, el mármol, los listones de madera y los demás acabados nuevos.
- Lo que hay dentro de gavetas, cajones y clósets.
- Los focos del techo, los interruptores y las tomas.
- Todo el recorrido de los tubos y los cables. Es un trazado típico para esta distribución y sirve para entender cómo funciona. **No reemplaza los planos de un edificio.**

Miami es una recreación: la bahía, las islas, la playa y el centro están en su lugar, pero los edificios no son copias de los reales. La terraza mira al occidente, porque así caen las sombras en la imagen y porque de ese lado se ve el atardecer.

Las cifras de luz vienen de una simulación. Sirven para comparar espacios y horas, no como una medición.

## Qué hay en la carpeta

- `apartamento.html`: la página completa en un solo archivo.
- `web/`: la misma página en archivos separados, para ponerla en internet.
- `fotos/`: las imágenes de esta guía.
- `modelo/`: los programas que construyen el apartamento y calculan la luz.

<details>
<summary>Cómo volver a generarlo</summary>

Se necesita Python 3 con `numpy`, `scipy`, `scikit-image`, `fast-simplification`, `pillow`, `shapely`, `mapbox_earcut` y `xatlas`, un compilador de C++ con OpenMP y Embree 4. El tendido de la cama y las almohadas ya vienen calculados; solo para rehacerlos (`telas.py`) hace falta `bpy`.

```bash
cd modelo
python texturas.py        # maderas, mármoles, telas y cuadros
python hornear.py 1.4     # construye el modelo y calcula la luz
python empacar.py         # deja todo listo en web/
python mascotas.py        # el bulldog y el gato
node fotos.mjs            # portada, plano, miniaturas y fotos (necesita Playwright)
python unico.py           # vuelve a crear apartamento.html
```

Los muebles están en `cocina.py`, `muebles.py`, `humedos.py` y `nuevos.py`; los muros, puertas y ventanales en `obra.py`; los animales en `bulldog.py` y `bengali.py`. Las medidas están en metros.

</details>
