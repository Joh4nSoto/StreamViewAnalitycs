# Guía de defensa · StreamView Analytics

Respuestas cortas, cada una con su dato y el gráfico donde se ve. Todas las cifras salen de `notebooks/02_metricas.ipynb`.

## Guion de 10 minutos

| Min | Lámina | Qué decir |
|---|---|---|
| 0–1 | Portada y problema | La Gerencia de Contenido decide licencias sin una vista común del catálogo. |
| 1–2 | Dos fuentes, una base limpia | 32.000 registros → 31.991 títulos únicos. Una sola regla de limpieza para todo. |
| 2–3 | Alcance y límites | No hay reproducciones ni costos: medimos interés (popularidad) y calidad (nota). |
| 3–4 | Qué muestran los datos | Series: 50% de títulos, popularidad mediana 3,3× la de películas. Acierto 67,4% Sci-Fi TV vs 6,9% Horror. |
| 4–6 | Dashboard (en vivo o `images/`) | Filtros globales, 4 vistas por rol, semáforo ▲ ● ▼, matriz de curaduría. |
| 6–7 | Cada gráfico responde una pregunta | Por qué barras y no donas; por qué mediana. |
| 7–8 | Narrativa y evaluación crítica | Qué ocurre, qué lo sustenta, qué limita, qué decidir. |
| 8–10 | Conclusiones y acciones | Cada acción con su dato y su impacto, calculado o hipótesis. |

## Preguntas probables

**¿Cuál es el problema y para quién?**
La Gerencia de Contenido y Adquisiciones no sabe qué renovar, qué promover y qué dejar ir. El dashboard le da una sola vista del catálogo 2010–2025.

**¿De dónde salen los datos y qué hicieron con ellos?**
Dos CSV de 16.000 registros (películas y series). Se unieron, se quitaron 9 duplicados y quedaron 31.991 títulos. Un título está evaluado si tiene votos y nota mayor a 0. Todo está en `src/streamview.py` y el notebook 01.

**¿Por qué la mediana y no la media?**
La popularidad es muy asimétrica: pocos títulos extremos inflan la media. Con la mediana, Series 36,2 vs Películas 10,9 (3,3×). Gráfico: «Volumen vs. popularidad».

**¿Por qué dicen que Drama no se recorta?**
Drama aparece en el 46,2% de los títulos pero pesa 26,5% del inventario, y su acierto (40,8%) está sobre el del catálogo (36,0%). Lo que sí se depura son sus 1.496 títulos bajo 5,5★. Gráfico: semáforo de portafolio.

**¿Cómo se lee el semáforo sin color?**
Cada nivel tiene forma y texto: ▲ alto, ● medio, ▼ bajo. Regla: ▲ si acierto ≥ 42% y popularidad mediana ≥ 22,07; ▼ si acierto < 20% y popularidad mediana bajo 22,07.

**¿Qué impacto tienen las acciones?**
Dos son calculadas sobre el catálogo: depurar 4.105 títulos bajo 5,5★ sube la nota media de 6,63★ a 7,02★ y el acierto de 36,0% a 41,3%; depurar Drama sube su acierto de 40,8% a 45,4%. Las demás son hipótesis: el efecto en audiencia no se puede medir sin reproducciones, por eso cada una dice qué medir.

**¿Qué son las joyas ocultas?**
1.764 títulos con nota ≥ 7,5★ y popularidad bajo la mediana. Nota media 8,12★, pero popularidad mediana 14,2 frente a 45,8 de los líderes. Activarlas no requiere comprar licencias.

**¿Cuál es la principal limitación?**
No hay reproducciones, retención ni costos. 14,3% de los títulos no tiene votos y 2025 es preliminar (68,4% sin votos). Por eso separamos impacto calculado de impacto esperado.

**¿Qué pasa si falla el dashboard?**
Funciona sin internet (librerías en `dashboard/vendor/`). Si el equipo falla, `images/` tiene las cuatro vistas.

**¿Qué decisión debería tomar la Gerencia mañana?**
Depurar los 4.105 títulos bajo 5,5★ al vencer su licencia y lanzar el carrusel de joyas ocultas, midiendo sus clics.
