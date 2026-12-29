# Guion del vídeo · Práctica final

**Duración objetivo: 5 min 35 s** (margen válido: 4–6 min; el texto hablado son unas 800 palabras a 145 palabras por minuto). Habla en primera persona, en español, con un tono tranquilo y sin leer literalmente: el guion es una ayuda, no un teleprompter. El vídeo lo grabas y lo locutas tú; la IA no interviene en la grabación ni en la narración.

**Antes de grabar**

- Sitio abierto en la versión publicada: **<https://pabloagudo01.github.io/pf-salud-desigual/>**. Deja la barra de direcciones visible al empezar; si grabas a pantalla completa, muestra la URL en los primeros segundos y vuelve a ella al final.
- Cámara (opcional pero recomendable): graba el primer medio minuto a cámara y luego corta a la pantalla. Si el enunciado no exige cámara durante todo el vídeo, no la mantengas tapando los gráficos.
- Pestañas preparadas: la historia en 2025, la memoria en PDF (`assets/memoria.pdf`) y, si quieres enseñarlo, el repositorio en GitHub.
- Ventana a 1920 × 1080, notificaciones cerradas, zoom del navegador al 100 %. Pon el selector de ola en **2025** antes de empezar.
- Ensayo cronometrado. Si se pasa de 6:00, recorta por la demo de las secciones 04 y 07 o el ejemplo del explorador (no toques la reflexión final).

---

## 0:00 – 0:31 · Apertura

**En pantalla:** tu plano a cámara durante la presentación (si la usas); al terminar, corta a la portada con la URL visible. Si no usas cámara, empieza directamente en la portada.

> Hola, soy Pablo Agudo. Presento la práctica final de Visualización de datos: una historia interactiva sobre la desigualdad en salud en España.
>
> La pregunta que la ordena es: **¿a quién le va peor y por qué?** La salud sigue la línea de la clase y del género, entre 2023 y 2025 casi todo ha empeorado, y las barreras de acceso también discriminan.
>
> Está publicada en GitHub Pages; el enlace está en la portada de la memoria.

## 0:31 – 1:31 · Datos, preguntas y método

**En pantalla:** portada y sección 01 (contexto). Baja despacio hasta la ficha de la muestra. Deja el selector de ola a la vista.

> Los datos son los microdatos de la **Encuesta de Salud de España de 2023 y 2025**, del INE y Sanidad: **21.032 adultos en 2023 y 21.641 en 2025**, que con el factor oficial representan a 41,9 y 42,8 millones de personas de 15 o más años. Trabajo con adultos para cruzar salud con clase, ingresos, sexo, edad y territorio; la obesidad, desde los 18. Construyo **21 indicadores** con un mismo pipeline en Python, sin cifras escritas a mano.
>
> Me guían cuatro preguntas: ¿la salud baja con la clase y con la edad?, ¿ellas enferman, esperan y cuidan más?, ¿hábitos y barreras dependen de la renta?, ¿qué ha cambiado entre 2023 y 2025?
>
> Concilio con el INE: con la misma base reproduzco sus cifras. La web dice 65,1 % de buena salud y el INE 68,3 % porque incluye a los menores, que declaran un 89,8 %.

## 1:31 – 2:29 · Proceso de creación y correcciones

**En pantalla:** sección 06 (evolución) y aviso de la anomalía de 2023 en la sección 05. Si quieres, enseña un segundo la tabla de conciliación de la sección 09.

> El proceso cambió la historia. Corregí variables: la salud percibida es `C1`; las horas de cuidado ya no se promedian como códigos, sino que mido el porcentaje de cuidadores con 20 o más horas semanales; y los antidepresivos respetan la pregunta filtrada.
>
> La brecha de depresión entre mujeres y hombres es de **3,1 puntos en la clase alta y de 9,6 en la trabajadora**. Y la **lista de espera sube 12,7 puntos**, del 22,1 % al 34,8 %, mientras la buena salud baja 5,8.
>
> Hubo decisiones difíciles: la limitación cae 6,1 puntos, pero el cuestionario cambió; la marco con † y no la leo como mejora. Y la depresión de 2023 por comunidades tiene una anomalía en Valencia y Melilla: la web avisa y no saco conclusiones. Además, la lista de espera no mira la renta; el coste sí.

## 2:29 – 4:22 · Recorrido en vivo por la visualización

**En pantalla:** recorre la historia de arriba abajo, con calma. Haz clic de verdad en lo que anuncias y deja 1–2 segundos para que el lector vea el cambio.

> Esta es la portada. La barra superior cambia entre 2023 y 2025; ahora estoy en 2025. Pulso 2023 y las cifras clave pasan a 70,9 % de buena salud, 14,6 % de depresión y 22,1 % de lista de espera. Vuelvo a 2025.
>
> Sección 02: el **mapa de calor** cruza edad y clase. El selector cambia de mala salud a limitación o depresión, y el sexo entre todos, hombres y mujeres. Elijo depresión, con el sexo en mujeres: sube hacia abajo y hacia la derecha; en las mayores de 75 años pasa del 14,7 % en la clase I al 38,2 % en la VI.
>
> Sección 03: las **mancuernas** comparan mujeres y hombres en cada clase; la línea es la brecha. Ellas son el 57,6 % de los 5,8 millones de cuidadores; el 36,5 % de las que cuidan dedica 20 o más horas.
>
> Sección 04: cuatro mini-múltiplos. Obesidad, sedentarismo y tabaco bajan al subir la renta; el alcohol intensivo no: es más frecuente en hombres y en renta alta.
>
> Sección 05: el **mapa de fichas**. Selecciono Galicia y la dispersión de la derecha se sincroniza; con el tabulador y las flechas cambio de comunidad sin ratón. Si elijo depresión y ola 2023, salta el aviso de anomalía.
>
> Sección 06: punto claro 2023, oscuro 2025. Arriba, la lista de espera; abajo, tabaquismo y sedentarismo. Las cruces marcan los cambios de cuestionario.
>
> Sección 07: agrupo por ingresos y luego por tamaño de municipio. La espera es plana; el coste dental va del 19,0 % al 5,7 %.
>
> Y el explorador: mujeres, 45 a 59 años, clases trabajadoras; nueve indicadores frente a la media nacional.

## 4:22 – 4:47 · Interactividad y accesibilidad

**En pantalla:** vuelve un momento al mapa o al explorador y abre una tabla desplegable («Ver los datos»).

> Cada control responde a una pregunta, y todo lo que se ve en un gráfico está también en una **tabla desplegable**. Los gráficos tienen descripción accesible, el mapa se maneja con teclado, los resultados se anuncian con regiones `aria-live` y respeto `prefers-reduced-motion`. D3 y los datos van en local; la página abre sin servidor y se adapta a móvil y escritorio.

## 4:47 – 5:35 · Reflexión final y límites

**En pantalla:** sección 06 o 08; termina en el titular de la portada. Si quieres, vuelve a cámara para el «Gracias».

> Tres conclusiones: la desigualdad es estructural —clase, género y edad se acumulan—; casi todo ha empeorado entre olas y el deterioro castiga más a quien ya estaba peor; y el acceso a la sanidad es parte del problema.
>
> He aprendido a distinguir una señal de un artefacto: renunciar a la caída de la limitación como buena noticia y no dibujar la depresión de 2023 por comunidades valió más que cualquier titular. Los límites: datos autoinformados, dos olas independientes, muestras pequeñas en Ceuta y Melilla y ninguna causalidad. La IA me ayudó a programar y a pulir textos; las decisiones y la verificación son mías.
>
> Gracias. La memoria, el código con licencia abierta y los datos están en el repositorio.

---

## Mapa del vídeo respecto a la rúbrica

| Criterio (peso) | Momento |
|---|---|
| Proceso de creación (20 %) | 1:31–2:29 y 4:47–5:35 |
| Presentación en vivo navegando la visualización (20 %) | 2:29–4:22 |
| Datos y preparación (10 %) | 0:31–1:31 |
| Preguntas clave y cómo se responden (20 %) | 0:31–1:31, 2:29–4:22 y 4:47–5:35 |
| Interactividad y accesibilidad (15 %) | 2:29–4:22 y 4:22–4:47 |
| Reflexión final (10 %) | 4:47–5:35 |
| Duración y ritmo (5 %) | Todo el vídeo |

## Si hay que recortar

1. El detalle de las secciones 04 y 07 en la demo: dejar solo una frase de cada una (20 s).
2. El ejemplo del explorador (15 s).
3. La segunda frase de la sección 03, sobre cuidados (10 s).

No recortes la explicación de las correcciones (limitación, cuidado, depresión de 2023) ni la reflexión final: son los bloques con más peso en la rúbrica.

## Después de grabar

1. Exporta el vídeo en MP4 (H.264, 1920 × 1080, audio inteligible) y comprueba que dura entre 4 y 6 minutos.
2. Cópialo como `entrega/PF_Video_Pablo_Agudo.mp4` (o `video/PF_Video_Pablo_Agudo.mp4` y una copia en `entrega/`).
3. Revisa que se vean la URL y el selector de ola, y que el audio se entienda sin auriculares.
