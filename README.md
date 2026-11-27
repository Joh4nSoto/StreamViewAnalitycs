# StreamView Analytics

Análisis del catálogo de películas y series 2010–2025 y dashboard ejecutivo para la Gerencia de Contenido y Adquisiciones.

**Autores:** Johan Soto Bobadilla y Fernanda Alcaíno · Evaluación 3, Visualización de Datos (sección 002D).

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
dashboard/
  index.html            dashboard interactivo
  data/catalogo.js      catálogo limpio que lee el dashboard, generado por el notebook 01
docs/
  entregables/          informe, presentación e infografía
  correcciones_feedback.md
```

## Cómo reproducir

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/01_limpieza.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_metricas.ipynb
```

Luego abrir `dashboard/index.html` en el navegador (funciona sin servidor). También acepta cargar los CSV a mano con el botón **Cargar CSVs**; se aplican las mismas reglas de limpieza.

## Datos y reglas

- Fuente: `netflix_movies_detailed_up_to_2025.csv` y `netflix_tv_shows_detailed_up_to_2025.csv` (16.000 registros cada uno).
- La base trae 1.000 películas y 1.000 series por año, así que el equilibrio 50/50 entre formatos viene de la muestra.
- Limpieza: se eliminan 9 duplicados (`show_id` + formato), quedan **31.991 títulos únicos**. Un título está *evaluado* si tiene votos y nota mayor a 0.
- **Acierto:** % de títulos de un segmento con nota ≥ 7,0★ (los no evaluados cuentan como no acierto).
- **Multi-género:** un título puede pertenecer a varios géneros. *Presencia* es el % de títulos que incluyen un género (no suma 100%). *Peso en inventario* reparte cada título entre sus géneros (sí suma 100%).
- **Semáforo de segmentos:** ▲ alto (acierto ≥ 42% o popularidad media ≥ 45), ▼ bajo retorno (acierto < 20% y popularidad < 30), ● medio (resto). Depende del rendimiento, no del tamaño.
- **Cuadrantes de curaduría:** ✦ joya oculta (≥ 7,5★ y popularidad bajo la mediana), ▲ líder (≥ 7,5★ y popularidad sobre la mediana), ✕ depurar (< 5,5★), ● estándar, ○ sin evaluar.

## Limitaciones

No hay datos de reproducción, retención ni costos de licencias. La popularidad es una métrica de la fuente, no de visualizaciones en la plataforma. El 68% de los títulos de 2025 aún no tiene votos.
