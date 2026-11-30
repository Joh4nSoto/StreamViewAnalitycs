# StreamView Analytics

Análisis del catálogo de películas y series 2010–2025 y dashboard ejecutivo para la Gerencia de Contenido y Adquisiciones.

**Ver en línea:** https://joh4nsoto.github.io/StreamViewAnalitycs/ (dashboard, mockup, infografía e informe).

**Autores:** Johan Soto Bobadilla y Fernanda Alcaíno · Evaluación Final Transversal, Visualización de Datos (sección 002D).

## Estructura

```
data/
  raw/                  CSV originales (no se modifican)
  processed/            catalogo_limpio.csv, generado por el notebook 01
notebooks/
  01_limpieza.ipynb     diagnóstico, reglas de limpieza y exportación
  02_metricas.ipynb     cálculo de cada cifra usada en el dashboard y el informe
src/
  streamview.py         reglas de limpieza, segmentos y clasificación (fuente única)
  infografia.py         genera la infografía con cifras calculadas
  graficos_eda.py       genera los gráficos del análisis exploratorio del informe
  mockup_catalogo.py    genera el mockup de la portada antes y después de las acciones
dashboard/
  index.html            dashboard interactivo (funciona sin internet)
  data/catalogo.js      catálogo limpio que lee el dashboard, generado por el notebook 01
  vendor/               copias locales de Chart.js, Tailwind, PapaParse y Lucide
images/                 capturas de las 4 vistas del dashboard (respaldo si falla el navegador)
docs/
  entregables/          informe_ejecutivo (.docx y .pdf), infografía y gráficos del EDA (la presentación de la defensa está en Canva)
  guia_defensa.md       respuestas cortas para la defensa y guion de 10 minutos
  correcciones_feedback.md
```

## Cómo reproducir

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/01_limpieza.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_metricas.ipynb
python src/graficos_eda.py
python src/infografia.py
python src/mockup_catalogo.py
```

Luego abrir `dashboard/index.html` en el navegador. No necesita servidor ni internet: las librerías están en `dashboard/vendor/` y los datos en `dashboard/data/catalogo.js`. Si el equipo de la presentación falla, las capturas de `images/` muestran las cuatro vistas. También acepta cargar los CSV a mano con el botón **Cargar CSVs**; se aplican las mismas reglas de limpieza.

## Mockup de la portada

`docs/entregables/mockup_catalogo.html` muestra la portada de StreamView antes y después de aplicar las acciones, con 1 banner, un carrusel líder de 4 y una fila de contenido popular de 8. Las capturas están en `docs/entregables/mockup_catalogo/` (antes, después, comparación 16:9 y tabla de distribución). Las portadas son de The Movie Database (TMDB), uso académico: el `show_id` del CSV es el id de TMDB y las rutas de cada imagen están en `src/portadas_tmdb.json`; las copias locales están en `docs/entregables/mockup_catalogo/portadas/`.

- **Antes:** los 13 espacios por popularidad, sin filtro de nota ni de votos.
- **Después:** sin títulos bajo 5,5★ y solo títulos con 100 votos o más. Banner y carrusel con el líder (≥ 7,5★) más popular de cada segmento ▲. Contenido popular con títulos ≥ 7,0★ y cupos según el peso en inventario de los segmentos que no son ▼ (Drama 3, Comedia 2, Animación, Crimen y Family 1).

## Datos y reglas

- Fuente: `netflix_movies_detailed_up_to_2025.csv` y `netflix_tv_shows_detailed_up_to_2025.csv` (16.000 registros cada uno).
- La base trae 1.000 películas y 1.000 series por año, así que el equilibrio 50/50 entre formatos viene de la muestra.
- Limpieza: se eliminan 9 duplicados (`show_id` + formato), quedan **31.991 títulos únicos**. Un título está *evaluado* si tiene votos y nota mayor a 0.
- **Acierto:** % de títulos de un segmento con nota ≥ 7,0★ (los no evaluados cuentan como no acierto).
- **Multi-género:** un título puede pertenecer a varios géneros. *Presencia* es el % de títulos que incluyen un género (no suma 100%). *Peso en inventario* reparte cada título entre sus géneros (sí suma 100%).
- **Popularidad:** se usa la **mediana** porque la distribución es asimétrica. Mediana del catálogo: 22,07. Series 36,2 vs Películas 10,9 (3,3×).
- **Semáforo de segmentos:** ▲ alto (acierto ≥ 42% y popularidad mediana ≥ mediana del catálogo), ▼ bajo retorno (acierto < 20% y popularidad mediana bajo la del catálogo), ● medio (resto). Depende del rendimiento, no del tamaño, y se lee sin color por la forma del ícono.
- **Cuadrantes de curaduría:** ✦ joya oculta (≥ 7,5★ y popularidad bajo la mediana), ▲ líder (≥ 7,5★ y popularidad sobre la mediana), ✕ depurar (< 5,5★), ● estándar, ○ sin evaluar. Tarjetas y tabla usan estos símbolos; en la matriz todos los puntos son círculos y el cuadrante se lee por color, leyenda y posición respecto de las líneas de corte.

## Acciones, dato que las respalda e impacto

**■ Calculado** = simulación sobre el catálogo actual (`sv.impacto_acciones`, notebook 02, sección 8). **◆ Hipótesis** = efecto en audiencia; la base no tiene reproducciones, así que se mide después de aplicar la acción.

| Acción | Dato que la respalda | Impacto |
|---|---|---|
| Depurar 4.105 títulos bajo 5,5★ | 15,0% de los 27.414 evaluados | ■ Nota media 6,63★ → 7,02★; acierto 36,0% → 41,3% |
| Depurar Drama, sin recorte general | Acierto Drama 40,8% vs 36,0% del catálogo; 1.496 títulos bajo 5,5★ | ■ Acierto Drama 40,8% → 45,4% |
| Activar 1.764 joyas ocultas | Nota media 8,12★; popularidad mediana 14,2 vs 45,8 de los líderes | ◆ Más reproducciones. Medir clics del carrusel |
| Priorizar Sci-Fi/Action TV, Animation y Family | Acierto 53,8% (n = 7.543) | ◆ Mejor acierto en compras nuevas |
| Reducir Thriller y Horror | Acierto 13,2% (n = 3.769) y 6,9% (n = 2.425) | ◆ Menos compras de bajo retorno |

## Mapa de la rúbrica

| Apartado | Dónde está |
|---|---|
| 1. Problema, audiencia y objetivos | Informe §1–3 · Presentación lámina 2 |
| 2. Fuentes, integración y variables | Notebook 01 · Informe §4 · Lámina «Dos fuentes, una base limpia» |
| 3. EDA | Notebook 02 · Informe §5 (figuras 1–5) · Lámina «Qué muestran los datos» |
| 4. Visualizaciones y por qué | Informe §6 · Lámina «Cada gráfico responde una pregunta» |
| 5. Dashboard: KPIs, filtros, navegación | `dashboard/` · `images/` · Informe §8 · Lámina «Dashboard» |
| 6. Storytelling | Informe §7 · Lámina «La historia para la Gerencia» · Infografía |
| 7. Evaluación crítica | Informe §9 · Lámina «Evaluación crítica» |
| 8. Conclusiones y recomendaciones | Informe §10 · Láminas de conclusiones y acciones · Informe §10.2 (tabla de acciones) |

Las cifras de informe, presentación, infografía y dashboard salen de `src/streamview.py`.

## Limitaciones y sesgos

- **Sin consumo real:** no hay reproducciones, retención ni costos de licencias. La popularidad es un índice de la fuente, no visualizaciones en la plataforma; por eso el efecto en audiencia de cada acción queda como hipótesis.
- **Títulos sin votos:** 4.577 títulos (14,3%) no tienen votos y el 80,4% de ellos son Series. Se excluyen de las notas medias y cuentan como no acierto, lo que castiga a los segmentos con más estrenos recientes.
- **2025 incompleto:** el 68,4% de los títulos de 2025 aún no tiene votos (frente a 7–16% en 2010–2024), así que sus cifras son preliminares (la infografía lo marca con línea punteada).
- **Muestra diseñada:** 1.000 películas y 1.000 series por año, así que el 50/50 entre formatos y el volumen anual no representan el catálogo real.
- **Multi-género:** un título cuenta en cada género que tiene, por eso la presencia no suma 100%.
- **Idioma:** el 43,7% de los títulos está en inglés, lo que limita las conclusiones por región.

## Uso de herramientas de IA

Se usó Claude como herramienta colaborativa para escribir parte del código. El análisis, la interpretación de los datos y las conclusiones fueron realizados por los autores.
