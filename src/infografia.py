"""Genera la infografía del proyecto (docs/entregables/infografia.html) con cifras calculadas.

Uso:  python src/infografia.py
La imagen PNG se obtiene abriendo el HTML en el navegador (1440 × 810) y capturándolo.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamview as sv  # noqa: E402

DESTINO = sv.RAIZ / "docs" / "entregables" / "infografia.html"


def n(v: float, d: int = 0) -> str:
    """Formato chileno: miles con punto y decimales con coma."""
    s = f"{v:,.{d}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def main() -> Path:
    df, _ = sv.limpiar(sv.cargar_crudos())
    corte = sv.corte_popularidad(df)
    q = sv.cuadrante(df, corte)
    seg = sv.metricas_segmentos(df)
    ev = df[df.evaluado]
    acierto = lambda s: 100 * (s.evaluado & (s.vote_average >= sv.UMBRAL_ACIERTO)).mean()
    cat_hit = acierto(df)

    tv, mov = df[df.type == "TV Show"], df[df.type == "Movie"]
    pop_tv = 100 * tv.popularity.sum() / df.popularity.sum()
    mult = tv.popularity.median() / mov.popularity.median()

    anual = ev.groupby("release_year").vote_average.mean()
    sin_votos_ult = 100 * (~df[df.release_year == anual.index.max()].evaluado).mean()
    x0, x1 = anual.index.min(), anual.index.max()
    lo, hi = 6.0, 7.2  # escala fija con marcas visibles para no exagerar el alza
    px = lambda y: 36 + 350 * (y - x0) / (x1 - x0)
    py = lambda v: 66 - 56 * (v - lo) / (hi - lo)
    puntos = " ".join(f"{px(y):.1f},{py(v):.1f}" for y, v in anual.items() if y < x1)
    tramo_prel = f"{px(x1 - 1):.1f},{py(anual.loc[x1 - 1]):.1f} {px(x1):.1f},{py(anual.loc[x1]):.1f}"
    marcas = "".join(
        f'<line x1="36" x2="390" y1="{py(t):.1f}" y2="{py(t):.1f}" stroke="#222938"/>'
        f'<text x="30" y="{py(t) + 3:.1f}" text-anchor="end" font-size="9" fill="#64748B">{n(t, 1)}★</text>'
        for t in (6.0, 6.6, 7.2)
    )

    icon = {"alto": "▲", "medio": "●", "bajo": "▼"}
    color = {"alto": "#10B981", "medio": "#64748B", "bajo": "#E50914"}
    filas = "".join(
        f'<div class="row"><span class="lab">{icon[r.semaforo]} {r.segmento}</span>'
        f'<span class="bar"><i style="width:{r.acierto_pct / 70 * 100:.1f}%;background:{color[r.semaforo]}"></i>'
        f'<b style="left:{cat_hit / 70 * 100:.1f}%"></b></span>'
        f'<span class="v">{n(r.acierto_pct, 1)}%</span><span class="p">{n(r.presencia_pct, 1)}%</span></div>'
        for r in seg.sort_values("acierto_pct", ascending=False).itertuples()
    )
    drama = seg.set_index("segmento").loc["Drama"]
    d = df[df.generos.apply(lambda g: "Drama" in g)]
    d_dep = d.evaluado & (d.vote_average < sv.UMBRAL_DEPURAR)
    prior = df[((df.type == "TV Show") & df.generos.apply(lambda g: "Sci-Fi & Fantasy" in g or "Action & Adventure" in g))
               | df.generos.apply(lambda g: "Animation" in g or "Family" in g)]
    s = seg.set_index("segmento")
    c = {k: int((q == k).sum()) for k in ["joya", "lider", "depurar", "sin_evaluar"]}

    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><title>StreamView · Infografía</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1440px;height:810px;background:#0B0D12;color:#E2E8F0;font-family:Inter,'Segoe UI',system-ui,sans-serif;padding:26px 36px}}
.top{{font-size:12px;letter-spacing:.12em;color:#94A3B8;font-weight:700;border-left:4px solid #E50914;padding-left:10px}}
h1{{font-size:31px;line-height:1.2;font-weight:800;margin:8px 0 14px;max-width:1080px}}
.hd{{display:flex;justify-content:space-between;align-items:flex-start}}
.aud{{font-size:13px;color:#94A3B8;text-align:right;margin-top:30px}}
.g{{display:grid;grid-template-columns:400px 1fr 290px;gap:14px}}
.card{{background:#131720;border:1px solid #222938;border-radius:12px;padding:14px 16px}}
.k{{font-size:11px;letter-spacing:.1em;color:#94A3B8;font-weight:700}}
h2{{font-size:17px;font-weight:700;margin:4px 0 10px;color:#fff}}
.sm{{font-size:12px;color:#94A3B8}} .sm b{{color:#E2E8F0}}
.stk{{display:flex;height:26px;border-radius:5px;overflow:hidden;margin:4px 0 9px;font-size:12px;font-weight:700}}
.stk span{{display:flex;align-items:center;padding-left:8px}}
.row{{display:grid;grid-template-columns:190px 1fr 52px 48px;align-items:center;gap:8px;font-size:12.5px;height:21px}}
.lab{{text-align:right;color:#CBD5E1}} .bar{{position:relative;height:13px;background:#1A202C;border-radius:3px}}
.bar i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}} .bar b{{position:absolute;top:-3px;bottom:-3px;border-left:1.5px dashed #E2E8F0}}
.v{{font-weight:700;text-align:right}} .p{{color:#64748B;text-align:right}}
.q{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:6px}}
.qq{{background:#0B0D12;border:1px solid #222938;border-top:3px solid;border-radius:8px;padding:8px 10px}}
.qq strong{{font-size:28px;display:block;color:#fff}} .qq span{{font-size:11px;color:#94A3B8}}
.acts{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:14px}}
.act{{background:#131720;border:1px solid #222938;border-radius:12px;padding:12px 14px;font-size:12px;line-height:1.4}}
.act .t{{font-size:11px;font-weight:800;letter-spacing:.08em}} .act h3{{font-size:14.5px;color:#fff;margin:4px 0 6px}}
.calc{{color:#10B981;font-weight:700}} .hyp{{color:#F59E0B;font-weight:700}}
.ft{{display:flex;justify-content:space-between;gap:30px;font-size:11px;color:#64748B;margin-top:12px}}
</style></head><body>
<div class="hd"><div>
<div class="top">STREAMVIEW ANALYTICS · CATÁLOGO 2010–2025 · {n(len(df))} TÍTULOS ÚNICOS</div>
<h1>Priorizar <span style="color:#10B981">▲ series líderes</span>, depurar <span style="color:#E50914">✕ {n(c['depurar'])} títulos bajo 5,5★</span> y activar <span style="color:#F59E0B">✦ {n(c['joya'])} joyas ocultas</span></h1>
</div><div class="aud">Audiencia: Gerencia de Contenido<br>y Adquisiciones</div></div>

<div class="g">
 <div style="display:flex;flex-direction:column;gap:14px">
  <div class="card"><div class="k">HALLAZGO 1 · FORMATO</div>
   <h2>Mismo volumen, {n(pop_tv)}% de la popularidad en Series</h2>
   <div class="sm">% de títulos</div>
   <div class="stk"><span style="width:{100*len(tv)/len(df):.1f}%;background:#06B6D4;color:#0B0D12">Series {n(100*len(tv)/len(df))}%</span><span style="flex:1;background:#475569">Películas {n(100*len(mov)/len(df))}%</span></div>
   <div class="sm">% de popularidad acumulada</div>
   <div class="stk"><span style="width:{pop_tv:.1f}%;background:#06B6D4;color:#0B0D12">Series {n(pop_tv,1)}%</span><span style="flex:1;background:#475569">{n(100-pop_tv,1)}%</span></div>
   <div class="sm"><b style="color:#06B6D4">{n(mult,1)}×</b> más popularidad mediana ({n(tv.popularity.median(),1)} vs {n(mov.popularity.median(),1)}). El 50/50 de volumen viene del diseño de la muestra.</div>
  </div>
  <div class="card"><div class="k">TENDENCIA · CALIFICACIÓN MEDIA (EVALUADOS)</div>
   <h2>La nota media sube de {n(anual.iloc[0],2)}★ ({x0}) a {n(anual.loc[x1-1],2)}★ ({x1-1})</h2>
   <svg width="100%" height="84" viewBox="0 0 400 84">{marcas}<polyline points="{puntos}" fill="none" stroke="#F59E0B" stroke-width="2.5"/><polyline points="{tramo_prel}" fill="none" stroke="#F59E0B" stroke-width="2" stroke-dasharray="4 3"/><text x="36" y="80" font-size="9" fill="#64748B">{x0}</text><text x="390" y="80" text-anchor="end" font-size="9" fill="#64748B">{x1}</text></svg>
   <div class="sm">Línea punteada: {x1}, con {n(sin_votos_ult,1)}% de los títulos aún sin votos; su cifra es preliminar.</div>
  </div>
 </div>
 <div class="card"><div class="k">HALLAZGO 2 · PORTAFOLIO</div>
  <h2>{s.index[0]} acierta {n(s.acierto_pct.max(),0)}%; Horror solo {n(s.loc['Horror'].acierto_pct,0)}%</h2>
  <div class="sm" style="margin-bottom:6px">Acierto = % de títulos ≥7,0★ · línea punteada = catálogo ({n(cat_hit,1)}%) · gris claro = presencia (multi-género, no suma 100%)</div>
  {filas}
  <div class="sm" style="margin-top:8px"><b>▲</b> Alto: acierto ≥42% y popularidad mediana sobre la del catálogo · <b>▼</b> Bajo: acierto &lt;20% y popularidad mediana bajo ella · <b>●</b> Medio: resto.
  Drama está en el {n(drama.presencia_pct,1)}% de los títulos, pesa {n(drama.peso_inventario_pct,1)}% del inventario y acierta sobre el promedio.</div>
 </div>
 <div class="card"><div class="k">HALLAZGO 3 · CURADURÍA</div>
  <h2>Calidad con baja visibilidad</h2>
  <div class="q">
   <div class="qq" style="border-top-color:#F59E0B"><span>✦ Joyas ocultas</span><strong>{n(c['joya'])}</strong><span>≥7,5★ · pop &lt;{n(corte,1)}</span></div>
   <div class="qq" style="border-top-color:#10B981"><span>▲ Líderes</span><strong>{n(c['lider'])}</strong><span>≥7,5★ · pop ≥{n(corte,1)}</span></div>
   <div class="qq" style="border-top-color:#E50914"><span>✕ Depurar</span><strong>{n(c['depurar'])}</strong><span>&lt;5,5★ con votos</span></div>
   <div class="qq" style="border-top-color:#64748B"><span>○ Sin votos</span><strong>{n(c['sin_evaluar'])}</strong><span>{n(100*c['sin_evaluar']/len(df),1)}% · no clasificables</span></div>
  </div>
  <div class="sm" style="margin-top:10px">Corte de visibilidad = mediana de popularidad ({n(corte,2)}). Las joyas tienen nota media {n(df[q=='joya'].vote_average.mean(),2)}★ y popularidad mediana {n(df[q=='joya'].popularity.median(),1)}, frente a {n(df[q=='lider'].popularity.median(),1)} de los líderes.</div>
 </div>
</div>

<div class="acts">
 <div class="act"><div class="t" style="color:#E50914">01 · DEPURAR ✕</div><h3>No renovar {n(c['depurar'])} títulos bajo 5,5★</h3>
  <span class="calc">■ Calculado:</span> nota media {n(ev.vote_average.mean(),2)}★ → {n(ev[ev.vote_average>=sv.UMBRAL_DEPURAR].vote_average.mean(),2)}★; acierto {n(cat_hit,1)}% → {n(acierto(df[q!='depurar']),1)}%.</div>
 <div class="act"><div class="t" style="color:#F59E0B">02 · ACTIVAR ✦</div><h3>Carrusel con {n(c['joya'])} joyas ocultas</h3>
  <span class="hyp">◆ Hipótesis:</span> más reproducciones de títulos bien calificados. Medir clics y reproducciones del carrusel.</div>
 <div class="act"><div class="t" style="color:#94A3B8">03 · CURAR DRAMA ●</div><h3>Depurar {n(int(d_dep.sum()))} Drama bajo 5,5★, sin recorte general</h3>
  <span class="calc">■ Calculado:</span> acierto de Drama {n(acierto(d),1)}% → {n(acierto(d[~d_dep]),1)}%.</div>
 <div class="act"><div class="t" style="color:#10B981">04 · PRIORIZAR ▲ / REDUCIR ▼</div><h3>Licencias hacia Sci-Fi y Action TV, Animation y Family</h3>
  Acierto {n(acierto(prior),1)}% vs Thriller {n(s.loc['Thriller'].acierto_pct,1)}% y Horror {n(s.loc['Horror'].acierto_pct,1)}%. <span class="hyp">◆ Hipótesis:</span> medir acierto de nuevas adquisiciones.</div>
</div>
<div class="ft"><span>Fuente: netflix_movies / netflix_tv_shows_detailed_up_to_2025.csv ({n(len(mov))} + {n(len(tv))} títulos únicos). Cifras generadas por src/infografia.py.</span>
<span>■ Calculado = simulación sobre el catálogo. ◆ Hipótesis = requiere datos de uso, que esta base no tiene.</span></div>
</body></html>"""
    DESTINO.write_text(html, encoding="utf-8")
    return DESTINO


if __name__ == "__main__":
    print(main())
