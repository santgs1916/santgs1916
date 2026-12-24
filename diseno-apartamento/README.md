# Apartamento por dentro

![Sala con el sol de la tarde](web/img/portada.jpg)

Recorrido 3D interactivo del apartamento de una habitación, hecho a partir de la imagen vista desde arriba. Se ve a la altura de los ojos, espacio por espacio, con todos los muebles de la imagen.

**Para abrirlo:** descarga [`apartamento.html`](apartamento.html) y haz doble clic. Es un solo archivo de 35 MB y funciona sin internet. Está hecho para computador y lo probé en Chrome.

## Qué se puede hacer

| Vista | Para qué sirve |
| --- | --- |
| **Recorrido** | Ver cada espacio de frente, como si estuvieras parado ahí. Hay 22 puntos de vista y también se puede caminar haciendo clic en el piso. |
| **Maqueta** | Ver todo desde arriba, como en la imagen original, en plano, desde las cuatro esquinas o con un corte a la altura que quieras. |
| **Luz natural** | Saber cuánta luz le entra a cada espacio, hora por hora, según la fecha, el clima, la ciudad y hacia dónde mira el balcón. |
| **Instalaciones** | Entender por pasos el desagüe, la electricidad y el gas, con los tubos y cables a la vista. |
| **Inventario** | Buscar cualquier mueble u objeto y caminar hasta él. |

Con un clic se abren y se cierran 70 partes: gavetas, cajones, nevera, horno, lavavajillas, clósets, ventanas, puertas y hasta la tapa del sanitario. También se prenden las lámparas y el televisor.

El balcón puede dar a una ciudad con cerros, al mar, a una montaña con lago o quedar en blanco.

| Cocina | Habitación | Visto desde arriba |
| --- | --- | --- |
| ![Cocina](web/img/cocina.jpg) | ![Habitación](web/img/habitacion.jpg) | ![Plano](web/img/plano.jpg) |

Si se siente lento, en Ajustes (el botón de los dos deslizadores) elige la imagen «Ligera».

## Lo que se ve en la imagen y lo que tuve que suponer

Los espacios, los muebles, los colores y su lugar salen de la imagen. Las medidas son aproximadas: están calculadas a partir del tamaño normal de las puertas, la cama y la estufa. El apartamento da unos 53 m² por dentro, más 13,5 m² de balcón.

Esto no se ve en la imagen y es una suposición:

- Lo que hay dentro de gavetas, cajones y clósets.
- Los focos del techo, los interruptores, las tomas y la luz del balcón.
- Que el aparato del rincón de ropas es una torre de lavadora y secadora.
- Todo el recorrido de los tubos y los cables. Es un trazado típico para esta distribución y sirve para entender cómo funciona. **No reemplaza los planos del edificio**: antes de perforar o remodelar, pídelos a la administración.

Las cifras de luz vienen de una simulación. Sirven para comparar espacios y horas, no como una medición.

## Qué hay en la carpeta

- `apartamento.html`: la página completa en un solo archivo.
- `web/`: la misma página en archivos separados, para publicarla en internet.
- `modelo/`: los programas que construyen el apartamento y calculan la luz.

<details>
<summary>Cómo volver a generarlo</summary>

Se necesita Python 3 con `numpy`, `scipy`, `pillow`, `shapely`, `mapbox_earcut` y `xatlas`, un compilador de C++ con OpenMP y Embree 4. El tendido de la cama y las almohadas ya vienen calculados; solo para rehacerlos (`telas.py`) hace falta `bpy`.

```bash
cd modelo
python texturas.py        # maderas, telas, granito y cuadros
python hornear.py 1.4     # construye el modelo y calcula la luz (unos 3 minutos)
python empacar.py         # deja todo listo en web/
node fotos.mjs            # portada, plano y miniaturas (necesita Playwright)
python unico.py           # vuelve a crear apartamento.html
```

Los muebles están en `cocina.py`, `muebles.py` y `humedos.py`; los muros, puertas y ventanas en `obra.py`. Las medidas están en metros.

</details>
