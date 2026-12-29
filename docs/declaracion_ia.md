# Declaración de uso de inteligencia artificial

**Actividad:** Práctica final · Visualización de datos (UOC)  
**Estudiante:** Pablo Agudo Moreno  
**Fecha:** 29 de diciembre de 2026  
**Entrega:** `PF_Memoria_Pablo_Agudo.pdf`, `PF_Video_Pablo_Agudo.mp4` y `PF_Declaracion_IA_Pablo_Agudo.pdf` (esta declaración)

## 1. Herramientas utilizadas

- **Asistente de IA generativa** (modelo de lenguaje, en el entorno de desarrollo) como apoyo para: (a) la redacción y la claridad de los textos de la web, la memoria y la documentación (README, fuentes, guion y checklist); (b) la implementación y revisión del frontend en HTML, CSS y D3.js (estructura, estilos, gráficos y accesibilidad); y (c) resolver dudas técnicas del pipeline en Python (lectura de parquet, agregación ponderada con pandas, validación y pruebas).
- Es una ayuda más amplia que la declarada en la PR1 (donde solo se usó para redactar y pulir el texto) y coherente con la declarada en la PEC 3 (frontend, dudas de código y redacción). Ninguna aportación se incorporó sin verificarla.
- **Ninguna herramienta de IA generó el vídeo ni lo locutó:** el vídeo lo grabé, lo presenté y lo narré yo.

## 2. Interacciones significativas

| Fase de trabajo | Consulta realizada | Aportación de la IA | Verificación y decisión final |
|---|---|---|---|
| Exploración y carga de datos | «¿Cómo leer los parquet de la ESdE 2023 y 2025, deduplicar hogares y enlazar adulto y hogar por `IDENTHOGAR`?» | Esquema inicial de `src/load.py`: lectura con diccionario, deduplicación de hogar y comprobaciones de constancia. | Ejecuté el pipeline, comprobé que las variables de hogar son constantes y que la comunidad coincide entre adulto y hogar en el 100 % de los casos, y contrasté las sumas de pesos con la población representada. |
| Construcción de indicadores | «¿Cómo definir la limitación en 2025 (`C3a1` + `C3a2`), el consumo intensivo de alcohol (`R3`, blancos y 99), los antidepresivos (`K1`, `K3_14a`) y el cuidado ≥ 20 h con tramos distintos?» | Borradores de reglas y de pruebas con casos límite. | Revisé los códigos en los diccionarios del INE, decidí las bases (excluir el 99 en alcohol y documentar la base INE; `K1` = 2 cuenta como no), validé contra las notas de prensa y escribí las 21 pruebas. |
| Cálculo y conciliación | «¿Cómo calcular proporciones y medias ponderadas con `FACTORADULTO` y correlaciones por comunidad?» | Esquemas de agregación con pandas y NumPy y estructura de la tabla de conciliación. | Recalculé todo con `validate.py` y contrasté las cifras con las notas del INE. Detecté que el 73,6 % / 63,1 % oficial incluye a menores: en 15+ es 71,1 % / 59,4 %, y lo corregí en textos y web. |
| Frontend y accesibilidad | «Implementa la página con HTML, CSS y D3: mapa de fichas con teclado, dispersión sincronizada, explorador, leyendas y tablas.» | Estructura y código inicial de `web/index.html`, `styles.css` y `charts.js`; revisión de contraste, foco y etiquetas. | Revisé y ajusté el código, fijé la identidad visual y los gráficos, y probé en Chromium (1440, 768 y 390 px) todas las combinaciones sin errores de consola ni desbordamiento. |
| Redacción y documentación | «Ordena y pule la memoria, el README, las fuentes y el guion del vídeo.» | Reescritura, estructura y detección de frases poco claras. | Comprobé que cada cifra coincide con `story_data.json`; corregí afirmaciones (por ejemplo, la variación de visitas al médico de familia) y asumí el texto final. |
| Publicación | «Configura GitHub Pages con validación previa.» | Flujo `.github/workflows/pages.yml`, que ejecuta `validate.py`, `pytest` y despliega `web/`. | Verifiqué el despliegue y las URL publicadas (web, datos y PDF de la memoria). |

## 3. Qué se verificó

- `./run_all.sh` regenera los agregados y supera **5.408 comprobaciones** de `src/validate.py` y **21 pruebas** de `pytest`.
- **Conciliación con el INE:** con la misma base, los microdatos reproducen las cifras publicadas de 2023 y 2025 (74,0/68,3; 57,7/66,2; 14,6/16,2; 16,6/15,4; 15,2/17,2; 7,8/10,2). La única diferencia es la base del consumo intensivo de alcohol (10,53 % frente a 10,21 % en 2025), documentada.
- **Auditoría en Chromium:** sin errores de consola; 11 gráficos SVG y todas las combinaciones de ola × indicador × sexo revisadas sin `NaN`, `undefined` ni huecos; sin desbordamiento horizontal a 1440, 768 y 390 px.
- **Revisión editorial:** todas las cifras de los textos de la web y de la memoria se contrastaron con `data/processed/story_data.json` y los CSV.
- **Vídeo:** grabado y narrado por el estudiante; la IA solo ayudó a preparar el guion como texto de apoyo.

## 4. Qué se descartó o se corrigió

1. **Leer el 73,6 % / 63,1 % de buena salud como si fueran adultos.** Es la cifra de toda la población, incluidos menores; en 15+ es 71,1 % / 59,4 %. Se corrigió en la web, la memoria y el guion, y se explica en la sección 01 y en la conciliación.
2. **Presentar la caída de la limitación (−6,1 puntos) como una mejora.** Era la lectura fácil; al comprobar el cuestionario (2023 `C3a`; 2025 `C3a1` + `C3a2`) se descartó como titular y se marcó con †.
3. **Promediar los códigos ordinales de horas de cuidado.** `T3` pasa de tres a seis tramos; se sustituyó por el umbral comparable «≥ 20 h» (`care20`), marcado con †.
4. **Construir un mapa de depresión por comunidades en 2023.** Los valores de Comunitat Valenciana (27,3 %) y Melilla (2,2 %) no se reproducen en 2025; se añadió un aviso visible y no se sacan conclusiones territoriales de ese cruce.
5. **Un titular de mejora en 2025.** Se descartó: solo bajan la depresión mayor, el tabaquismo diario y el sedentarismo, y las otras dos caídas son cambios de cuestionario o de tramos. La historia dice que «casi todo ha empeorado».
6. **Atribuir a la lista de espera un sesgo por renta.** Los datos muestran lo contrario (32,6 %–36,3 % en todos los tramos); la desigualdad económica aparece en el coste (dental, medicación, médica) y en el transporte. Se reescribió el mensaje.
7. **Lenguaje causal.** Se revisaron todos los textos para hablar de asociación y no de causa: son dos olas transversales independientes y datos autoinformados.

## 5. Responsabilidad

La formulación de las preguntas e hipótesis, las decisiones metodológicas (población, bases, tratamiento de la no respuesta, cambios de cuestionario, anomalía de 2023), la selección de indicadores y gráficos, la interpretación de los resultados, las conclusiones y la grabación del vídeo son responsabilidad del estudiante. La IA se usó como apoyo de redacción, implementación y revisión, nunca como sustituto del análisis ni de la verificación.

**Firma:** ______________________________  
**Nombre:** Pablo Agudo Moreno  
**Fecha:** 29 de diciembre de 2026
