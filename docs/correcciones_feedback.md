# Correcciones según feedback EVA 3

Todas las cifras salen de `notebooks/02_metricas.ipynb`.

## 1. Cambios aplicados en el dashboard

| Observación | Corrección |
|---|---|
| Gráfico de formatos con valores fijos ([50, 50] y [76,1, 23,9]) | Se eliminó todo valor fijo del código. El dashboard lee el catálogo limpio (`dashboard/data/catalogo.js`) y recalcula cada KPI y gráfico con los filtros. |
| Drama "46,2% del catálogo" | Se separa **presencia** (46,2% de los títulos incluye Drama) de **peso en inventario** (26,5%). Drama deja de tener categoría propia de "sobreoferta" en el semáforo. |
| Recomendación "reducir Drama 20%" | Se reemplaza. El acierto de Drama (40,8%) está sobre el promedio del catálogo (36,0%), así que no hay base para un recorte general. Acción nueva: depurar los 1.496 títulos de Drama bajo 5,5★ y curar el resto por subgénero. |
| Gráfico de doble eje | Se cambió por barras con un solo eje y selector *Popularidad / Calificación*. La popularidad anual usa mediana, porque pocos títulos extremos inflan la media (2024: media 72,0, mediana 31,2). |
| Dona de idiomas | Se cambió por barras horizontales ordenadas (top 8, en % de títulos). |
| Semáforo solo por color | Cada segmento lleva forma y texto: ▲ Alto rendimiento, ● Rendimiento medio, ▼ Bajo retorno. Tarjetas y tabla de curaduría llevan símbolo por cuadrante (✦ ▲ ✕); en la matriz todos los puntos son círculos, con leyenda y líneas de corte. |
| Falta estructura de proyecto | Se agregó README, `requirements.txt`, notebooks de limpieza y métricas, `src/streamview.py` y carpetas `data/raw`, `data/processed`, `dashboard`, `docs`. |

Otros ajustes para que las cifras sean defendibles: se eliminan 9 duplicados (31.991 títulos únicos), el eje de calificación del gráfico de calidad parte en 0 y los textos explicativos ya no contienen cifras fijas.

## 2. Cifras actualizadas

| Antes | Ahora |
|---|---|
| 32.000 títulos | 31.991 títulos únicos (32.000 registros, 9 duplicados) |
| Drama concentra 46,2% del catálogo (14.776) | Drama aparece en el 46,2% de los títulos (14.769); peso en inventario 26,5% |
| 1.762 joyas ocultas | 1.764 |
| 5.066 líderes | 5.064 |
| 4.122 títulos a depurar | 4.105 |
| 4.568 sin votos (14,3%) | 4.577 sin votos (14,3%) |
| Brecha de 11,6 pp entre Sci-Fi TV y Horror | 60,5 pp (67,4% vs 6,9%) |
| Series 7,02★ vs Películas 6,31★ | 7,03★ vs 6,31★ |
| Family bruto 5,98★ | 5,97★ |
| Action & Adventure TV 66,8% | 66,7% |

Se mantienen: multiplicador 3,3× (popularidad mediana; con la media sería 3,2×), 76,1% de la popularidad acumulada en Series, acierto Sci-Fi TV 67,4%, Horror 6,9%, Thriller 13,2%, Animation 59,0%, inglés 43,7%.

## 3. Textos a reemplazar en la presentación (PDF/Canva)

**Lámina "Problema vs. Solución"**

- Quitar "70% menos tiempo en análisis" y "Alertas y predicciones inteligentes": no existen ni se midieron.
- "Dashboard en tiempo real" → "Filtros que recalculan todo el tablero".
- "Integración multi-fuente automática" → "Une películas y series en una base limpia".
- Bloque "Impacto medible" → "Lo que entrega hoy":
  - Regla única para clasificar 31.991 títulos
  - 1.764 joyas ocultas listas para promoción
  - 4.105 títulos candidatos a depurar
  - Decisiones respaldadas por datos reproducibles

**Lámina "Conclusiones y recomendaciones"**

- "Frenar compras genéricas de Drama (46,2% del catálogo)…" → "Drama está en el 46% de los títulos y rinde sobre el promedio (40,8% vs 36,0%). No recortar en bloque: depurar sus 1.496 títulos bajo 5,5★ y organizar el resto por subgénero."
- 1.762 → 1.764 joyas ocultas; 4.122 → 4.105 títulos.
- "Próximos pasos: …impacto medible… dentro del primer trimestre" → "Próximos pasos: medir clics y reproducciones del carrusel de joyas ocultas y la nota media del catálogo tras la depuración."

**Lámina "Impacto esperado"**

- Quitar "disminución del 10% de catálogo poco valorado en drama". Reemplazar por: "Depurar los 1.496 títulos de Drama bajo 5,5★ (10,1% de Drama)."
- Presentar las demás como hipótesis a medir, sin porcentajes no calculados.

## 4. Textos a reemplazar en el informe (.docx)

- 1.2, Balance por género: "Drama aparece en el 46,2% de los títulos (14.769), con un peso real de 26,5% del inventario y un acierto de 40,8%, sobre el promedio del catálogo (36,0%)."
- 1.2, Calidad percibida: "brechas de hasta 60,5 puntos porcentuales (Sci-Fi TV 67,4% vs Horror 6,9%)".
- Hallazgo del KPI de concentración: eliminar "sobreoferta de volumen sin tracción proporcional".
- Recomendación "Reducción programada de Drama (–20%)": reemplazar por "Depuración de Drama de bajo rendimiento: no renovar los 1.496 títulos de Drama bajo 5,5★".
- Tabla de gráficos: "Líneas con doble eje" → "Barras de una métrica por vez (popularidad mediana o calificación)"; "Dona de idiomas" → "Barras horizontales de idiomas: compara proporciones cercanas (ZH 8,9%, JA 8,7%, KO 7,0%) con más precisión que ángulos".
- Semáforo: agregar "cada color va acompañado de forma y texto (▲ ● ▼)".
- "Procesa los 32,000 registros en tiempo real" → "Procesa los 31.991 títulos en el navegador y recalcula con cada filtro".
- Agregar en metodología: "La limpieza es reproducible en `notebooks/01_limpieza.ipynb`; ver README del repositorio."
