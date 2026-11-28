"""Genera el mockup de la portada de StreamView antes y después de aplicar las acciones.

Uso:  python src/mockup_catalogo.py
Escribe docs/entregables/mockup_catalogo.html. Las imágenes PNG se obtienen abriendo el HTML
y capturando cada pantalla (#antes, #despues, #comparacion, #distribucion).

Portada: 1 banner, carrusel líder de 4 y fila de contenido popular de 8.
- Antes: los 13 espacios por popularidad, sin filtro de nota ni de votos.
- Después (catálogo sin los 4.105 títulos bajo 5,5★; solo títulos con al menos 100 votos):
  · Banner: el líder (≥ 7,5★ y popularidad sobre la mediana) más popular del segmento ▲ de mayor acierto.
  · Carrusel líder: el líder más popular de cada segmento ▲, en orden de acierto.
  · Contenido popular: 8 cupos repartidos según el peso en inventario de los segmentos que no son ▼
    (mayor resto); cada cupo es el título ≥ 7,0★ más popular de su segmento que no esté ya en portada.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamview as sv  # noqa: E402

DESTINO = sv.RAIZ / "docs" / "entregables" / "mockup_catalogo.html"
PLANTILLA = Path(__file__).resolve().parent / "mockup_catalogo_plantilla.html"
# Portadas: show_id del CSV = id de TMDB. Rutas de póster y fondo tomadas de themoviedb.org.
PORTADAS = json.loads((Path(__file__).resolve().parent / "portadas_tmdb.json").read_text(encoding="utf-8"))
N_CARRUSEL = 4
N_POPULAR = 8
MIN_VOTOS = 100

# Nombre de cada segmento en la interfaz de la plataforma
ETIQUETA = {
    "Sci-Fi & Fantasy (TV)": "Series de ciencia ficción y fantasía",
    "Action & Adventure (TV)": "Series de acción y aventura",
    "Animation": "Animación",
    "Family": "Para toda la familia",
    "Drama": "Drama",
    "Crime": "Crimen",
    "Comedy": "Comedia",
    "Romance": "Romance",
    "Action (Películas)": "Películas de acción",
    "Thriller": "Thriller",
    "Horror": "Terror",
}

# Color de la carátula según el primer género que coincida
PALETA = [
    ("Sci-Fi & Fantasy", "scifi"), ("Science Fiction", "scifi"), ("Fantasy", "scifi"),
    ("Animation", "anim"), ("Family", "family"), ("Kids", "family"),
    ("Horror", "horror"), ("Thriller", "thriller"), ("Crime", "crime"), ("Mystery", "crime"),
    ("Action & Adventure", "action"), ("Action", "action"), ("Adventure", "action"),
    ("Romance", "romance"), ("Comedy", "comedy"), ("Drama", "drama"),
]


def n(v: float, d: int = 0) -> str:
    """Formato chileno: miles con punto y decimales con coma."""
    s = f"{v:,.{d}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def tono(generos: list[str]) -> str:
    for g, t in PALETA:
        if g in generos:
            return t
    return "otro"


def tarjeta(r, seg: str | None = None, criterio: str = "") -> dict:
    return {
        "t": r.title,
        "id": str(r.show_id),
        "img": PORTADAS.get(str(r.show_id)),
        "tipo": "Serie" if r.type == "TV Show" else "Película",
        "anio": int(r.release_year),
        "nota": n(r.vote_average, 1) if r.evaluado else None,
        "votos": n(r.vote_count),
        "pop": n(r.popularity),
        "dep": bool(r.q == "depurar"),
        "tono": tono(r.generos),
        "gen": ", ".join(r.generos[:2]),
        "seg": ETIQUETA.get(seg, "") if seg else "",
        "criterio": criterio,
    }


def cupos(pesos: dict[str, float], total: int) -> dict[str, int]:
    """Reparte `total` cupos en proporción a `pesos` por el método del mayor resto."""
    suma = sum(pesos.values())
    exacto = {k: total * v / suma for k, v in pesos.items()}
    base = {k: int(v) for k, v in exacto.items()}
    resto = sorted(exacto, key=lambda k: exacto[k] - base[k], reverse=True)
    for k in resto[: total - sum(base.values())]:
        base[k] += 1
    return {k: v for k, v in base.items() if v > 0}


def main() -> Path:
    df, _ = sv.limpiar(sv.cargar_crudos())
    corte = sv.corte_popularidad(df)
    df["q"] = sv.cuadrante(df, corte)
    despues = df[df.q != "depurar"]
    m0 = sv.metricas_segmentos(df).set_index("segmento")
    m1 = sv.metricas_segmentos(despues).set_index("segmento")
    en = {k: df.apply(f, axis=1) for k, f in sv.SEGMENTOS.items()}

    # ---------- Antes: todo por popularidad ----------
    a = df.sort_values("popularity", ascending=False).head(1 + N_CARRUSEL + N_POPULAR)
    filas = [tarjeta(r) for r in a.itertuples()]
    antes = {"banner": filas[0], "carrusel": filas[1:1 + N_CARRUSEL], "popular": filas[1 + N_CARRUSEL:]}

    # ---------- Después ----------
    pool = despues[despues.evaluado & (despues.vote_count >= MIN_VOTOS)].sort_values("popularity", ascending=False)
    altos = sorted((s for s in m1.index if m1.loc[s, "semaforo"] == "alto"), key=lambda s: -m1.loc[s, "acierto_pct"])
    usados: set[int] = set()

    def elegir(seg: str, nota_min: float, solo_lider: bool = False):
        sub = pool[en[seg].loc[pool.index] & (pool.vote_average >= nota_min) & ~pool.index.isin(usados)]
        if solo_lider:
            sub = sub[sub.q == "lider"]
        r = sub.iloc[0]
        usados.add(r.name)
        return r

    hit = lambda s: f"acierto {n(m1.loc[s, 'acierto_pct'], 1)}%"
    banner = tarjeta(elegir(altos[0], sv.UMBRAL_JOYA, True), altos[0], f"Líder del segmento ▲ de mayor acierto ({hit(altos[0])})")
    carrusel = [tarjeta(elegir(s, sv.UMBRAL_JOYA, True), s, f"Líder más popular del segmento ▲ ({hit(s)})") for s in altos]

    pesos = {s: m1.loc[s, "peso_inventario_pct"] for s in m1.index if m1.loc[s, "semaforo"] != "bajo"}
    reparto = cupos(pesos, N_POPULAR)
    popular = []
    for s in sorted(reparto, key=lambda s: -pesos[s]):
        for _ in range(reparto[s]):
            r = elegir(s, sv.UMBRAL_ACIERTO)
            popular.append((r.popularity, tarjeta(r, s, f"Cupo por peso en inventario ({n(pesos[s], 1)}%)")))
    popular = [t for _, t in sorted(popular, key=lambda x: -x[0])]
    desp = {"banner": banner, "carrusel": carrusel, "popular": popular}

    espacios = [banner] + carrusel + popular
    ev0, ev1 = df[df.evaluado], despues[despues.evaluado]
    simbolo = {"alto": "▲", "medio": "●", "bajo": "▼"}
    datos = {
        "antes": {**antes, "regla": "Los 13 espacios por popularidad, sin filtro de nota ni de votos"},
        "despues": {**desp, "regla": "Sin títulos bajo 5,5★ · banner y carrusel con líderes de segmentos ▲ · populares ≥ 7,0★ con cupos por género"},
        "reparto": [{"seg": ETIQUETA[s], "sem": simbolo[m1.loc[s, "semaforo"]], "cupos": c, "peso": n(pesos[s], 1)}
                    for s, c in sorted(reparto.items(), key=lambda x: -pesos[x[0]])],
        "resumen": {
            "segmentos": len({e["seg"] for e in espacios}),
            "series": sum(e["tipo"] == "Serie" for e in espacios),
            "peliculas": sum(e["tipo"] == "Película" for e in espacios),
            "nota_min": n(min(float(e["nota"].replace(",", ".")) for e in espacios), 1),
            "dep_antes": sum(e["dep"] for e in [antes["banner"]] + antes["carrusel"] + antes["popular"]),
            "sinvotos_antes": sum(e["nota"] is None for e in [antes["banner"]] + antes["carrusel"] + antes["popular"]),
            "fuera": [ETIQUETA[s] for s in m1.index if s not in {e_s for e_s in [*altos, *reparto]}],
        },
        "kpi": {
            "titulos": [n(len(df)), n(len(despues)), n(len(df) - len(despues))],
            "nota": [n(ev0.vote_average.mean(), 2), n(ev1.vote_average.mean(), 2)],
            "acierto": [n(sv._acierto(df), 1), n(sv._acierto(despues), 1)],
            "drama": [n(m0.loc["Drama", "acierto_pct"], 1), n(m1.loc["Drama", "acierto_pct"], 1)],
        },
    }
    html = PLANTILLA.read_text(encoding="utf-8").replace("__DATOS__", json.dumps(datos, ensure_ascii=False))
    DESTINO.write_text(html, encoding="utf-8")
    return DESTINO


if __name__ == "__main__":
    print(main())
