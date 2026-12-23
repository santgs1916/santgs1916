# ¿Por qué un avión de 400 toneladas puede volar?

Video vertical para TikTok: 1080 × 1920, 30 fps, 1 min 28 s. Guion, voz, dibujos, animación, música y sonidos creados desde cero.

| Archivo | Qué es |
|---|---|
| `avion_tiktok.mp4` | Video final, con voz, efectos y música |
| `avion_tiktok_sin_musica.mp4` | El mismo video solo con voz y efectos, para ponerle un sonido de moda desde TikTok |
| `portada.jpg` | Portada; el título queda completo en la cuadrícula del perfil |
| `proyecto/` | Código de las escenas, los sonidos y la voz, para poder hacer cambios |

## Texto para publicar

> ¿Por qué un avión de 400 toneladas puede volar si una moneda se cae? ✈️ Son 5 secretos, y el último te quita el miedo a volar. ¿Ventana o pasillo? 👇
> #aviones #sabiasque #curiosidades #ciencia #miedoavolar

- La voz es sintética. Al publicar, activa la opción «Contenido generado por IA».
- Si usas la versión sin música, baja el sonido que agregues a 10–15 % para que la voz se entienda.

## Guion

| Tiempo | Voz | En pantalla |
|---|---|---|
| 0:00 | ¿Por qué un avión de 400 toneladas puede volar… si una moneda se cae? | El avión despega sobre la cámara; una moneda cae al piso |
| 0:05 | Hay cinco secretos. Y el último te va a quitar el miedo a volar. | Tablero de aeropuerto con los 5 secretos |
| 0:09 | **Número uno:** los motores no lo levantan. Empujando hacia arriba, no pueden ni con la tercera parte de su peso. Solo lo hacen correr, a casi 300 kilómetros por hora, para que el aire haga el resto. | Turbina; el avión parado como un cohete que no despega (400 t contra 113 t); velocímetro |
| 0:21 | **Número dos:** las alas lanzan aire hacia abajo. ¿Has sacado la mano por la ventana del carro? La inclinas… y sube sola. El ala hace lo mismo: empuja el aire hacia abajo, y el aire la empuja hacia arriba. | Corte del ala en un túnel de viento; mano fuera del carro |
| 0:33 | **Número tres:** el aire aprieta más de lo que crees. Ahora mismo te aprieta con 10 toneladas por metro cuadrado. Y encima del ala pasa más rápido… y aprieta menos. Con solo un 7 % de diferencia, 400 toneladas despegan. | Lata sin aire que se aplasta; 2 elefantes sobre 1 m²; presión arriba y abajo del ala; despegue |
| 0:48 | **Número cuatro:** el ala crece. ¿Has visto esas piezas que se abren? Son los flaps: más ala, para poder volar despacio. Y arriba, a 11 kilómetros, hay menos de un tercio del aire. Por eso vuelan tan alto: gastan menos combustible. | Los flaps desde la ventanilla; subida junto al Everest a escala; aire abajo y a 11 km |
| 1:03 | **Y número cinco:** ¿qué pasa si se apagan los motores? No cae como una piedra: ¡planea! En 2001, un avión con 306 personas voló 19 minutos sin motores… y todos sobrevivieron. | Motores apagados de noche; piedra contra avión; mapa Canadá–Azores; aterrizaje |
| 1:18 | Así que no es magia: ¡es aire! Envíaselo a ese amigo que le tiene miedo a volar. ¿Y tú, qué eliges? ¿Ventana, o pasillo? | Amanecer; el amigo asustado que termina sonriendo; ventana contra pasillo |

## Datos y fuentes

| Dato del video | De dónde sale |
|---|---|
| 400 toneladas | Peso máximo de despegue de un Boeing 747-400: ≈397 t ([Boeing](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/airports/acaps/747-400_Rev_F.pdf), [Wikipedia](https://www.wikipedia.com/wiki/747-400)) |
| Los motores no pueden ni con un tercio | Empuje total ≈113 t, un 28–29 % del peso (misma fuente) |
| Casi 300 km/h | Velocidad de despegue ≈296 km/h ([Flying Magazine](https://www.flyingmag.com/guides/how-fast-do-airplanes-take-off/)) |
| 10 toneladas por m² | Presión del aire a nivel del mar: 10,3 t/m² |
| 7 % de diferencia | 397 t repartidas en 525 m² de ala son 0,76 t/m², un 7,3 % de la presión del aire |
| Menos de un tercio del aire a 11 km | Densidad del aire a 11 km: ≈30 % de la del nivel del mar (atmósfera estándar) |
| Vuelan alto para gastar menos | [Migflug](https://migflug.com/afterburner/why-airliners-cruise-at-35000-feet-optimum-altitude-step-climb-explained/) |
| Baja 1 km, avanza 15 km | Valor aproximado de un 747 sin viento ([fuente](https://unanswered.io/guide/boeing-747-glide-distance-ratio-performance)) |
| 306 personas, 19 minutos, 2001 | Vuelo 236 de Air Transat, 24 de agosto de 2001 ([FAA](https://faa.gov/lessons_learned/transport_airplane/accidents/C-GITS), [Wikipedia](https://en.wikipedia.org/wiki/Air_Transat_Flight_236)) |

Dos aclaraciones, por si preguntan en los comentarios:

- El avión real de 2001 era un Airbus A330 de dos motores. En el video se usa el mismo avión de cuatro motores en todas las escenas.
- El video no dice que el aire de arriba «se apura para alcanzar» al de abajo. Esa explicación es muy común, pero es falsa ([NASA](https://www.nasa.gov/aeronautics/aeronautics-stem/bga/equal-transit-theory-interactive/)).

## Cómo hacer cambios

En `proyecto/` cada escena tiene su archivo dentro de `js/` y los tiempos están en `js/shots.js`. `./exportar.sh` vuelve a crear todo: necesita Node, Python 3, ffmpeg y Chromium.

La voz se creó con Supertonic 2 (licencia MIT). `voz/guion.py` tiene el texto exacto; si cambia una frase, hay que generar la voz otra vez y actualizar `timeline.json`, que marca el segundo de cada palabra.
