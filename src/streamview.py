"""Limpieza y métricas del catálogo StreamView.

Este módulo concentra toda la lógica que usan los notebooks y el dashboard,
para que cada cifra publicada salga de un único lugar.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
PROCESSED = RAIZ / "data" / "processed"
DASHBOARD_DATA = RAIZ / "dashboard" / "data"

ARCHIVOS = {
    "Movie": "netflix_movies_detailed_up_to_2025.csv",
    "TV Show": "netflix_tv_shows_detailed_up_to_2025.csv",
}

# Umbrales de negocio (los mismos que usa el dashboard)
UMBRAL_ACIERTO = 7.0      # título "bien calificado"
UMBRAL_JOYA = 7.5         # calidad alta
UMBRAL_DEPURAR = 5.5      # calidad baja

# Segmentos de portafolio. Un título puede pertenecer a varios (multi-género).
SEGMENTOS = {
    "Sci-Fi & Fantasy (TV)": lambda r: r.type == "TV Show" and "Sci-Fi & Fantasy" in r.generos,
    "Action & Adventure (TV)": lambda r: r.type == "TV Show" and "Action & Adventure" in r.generos,
    "Animation": lambda r: "Animation" in r.generos,
    "Family": lambda r: "Family" in r.generos,
    "Drama": lambda r: "Drama" in r.generos,
    "Crime": lambda r: "Crime" in r.generos,
    "Comedy": lambda r: "Comedy" in r.generos,
    "Romance": lambda r: "Romance" in r.generos,
    "Action (Películas)": lambda r: r.type == "Movie" and "Action" in r.generos,
    "Thriller": lambda r: "Thriller" in r.generos,
    "Horror": lambda r: "Horror" in r.generos,
}


def cargar_crudos() -> pd.DataFrame:
    """Lee los dos CSV originales y los une, marcando el formato por archivo."""
    partes = []
    for tipo, archivo in ARCHIVOS.items():
        df = pd.read_csv(RAW / archivo)
        df["type"] = tipo
        partes.append(df)
    return pd.concat(partes, ignore_index=True)


def _separar_generos(valor) -> list[str]:
    if not isinstance(valor, str) or not valor.strip():
        return []
    vistos = []
    for g in valor.split(","):
        g = g.strip()
        if g and g not in vistos:  # elimina géneros repetidos dentro del mismo título
            vistos.append(g)
    return vistos


def limpiar(crudo: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Devuelve el catálogo limpio y un registro de cada decisión aplicada."""
    log = {"registros_originales": len(crudo)}
    df = crudo.copy()

    # 1. Duplicados: mismo show_id dentro del mismo formato. Se conserva el de más votos.
    df = df.sort_values(["vote_count", "popularity"], ascending=False)
    dup = df.duplicated(["show_id", "type"], keep="first")
    log["duplicados_eliminados"] = int(dup.sum())
    df = df[~dup].sort_index()

    # 2. Columnas sin información útil para el análisis
    vacias = [c for c in ["budget", "revenue", "duration"] if c in df.columns]
    log["columnas_descartadas"] = vacias + ["rating (copia exacta de vote_average)"]
    df = df.drop(columns=vacias + ["rating"], errors="ignore")

    # 3. Géneros: lista sin repetidos; vacío si no viene informado
    df["generos"] = df["genres"].apply(_separar_generos)
    df["n_generos"] = df["generos"].str.len()
    log["titulos_sin_genero"] = int((df["n_generos"] == 0).sum())

    # 4. Evaluación: un título está evaluado solo si tiene votos y nota > 0
    df["evaluado"] = (df["vote_count"] > 0) & (df["vote_average"] > 0)
    log["titulos_sin_evaluar"] = int((~df["evaluado"]).sum())

    # 5. Tipos y textos
    df["language"] = df["language"].fillna("xx").str.upper()
    df["release_year"] = df["release_year"].astype(int)

    log["titulos_finales"] = len(df)
    return df.reset_index(drop=True), log


def corte_popularidad(df: pd.DataFrame) -> float:
    """Mediana de popularidad del catálogo: separa visibilidad alta y baja."""
    return float(df["popularity"].median())


def cuadrante(df: pd.DataFrame, corte: float) -> pd.Series:
    """Regla única de clasificación (la misma del dashboard)."""
    r = df["vote_average"]
    p = df["popularity"]
    out = np.select(
        [~df["evaluado"], (r >= UMBRAL_JOYA) & (p < corte), r >= UMBRAL_JOYA, r < UMBRAL_DEPURAR],
        ["sin_evaluar", "joya", "lider", "depurar"],
        default="estandar",
    )
    return pd.Series(out, index=df.index)


def semaforo(acierto: float, pop_media: float) -> str:
    """Clasificación de segmentos por rendimiento (no por tamaño)."""
    if acierto >= 42.0 or pop_media >= 45.0:
        return "alto"
    if acierto < 20.0 and pop_media < 30.0:
        return "bajo"
    return "medio"


def metricas_segmentos(df: pd.DataFrame) -> pd.DataFrame:
    filas = []
    n = len(df)
    peso = df["n_generos"].replace(0, np.nan)
    for nombre, regla in SEGMENTOS.items():
        mask = df.apply(regla, axis=1)
        sub = df[mask]
        ev = sub[sub["evaluado"]]
        acierto = 100 * (sub["evaluado"] & (sub["vote_average"] >= UMBRAL_ACIERTO)).mean()
        pop = sub["popularity"].mean()
        filas.append({
            "segmento": nombre,
            "titulos": len(sub),
            "presencia_pct": 100 * len(sub) / n,                        # % de títulos que incluyen el género
            "peso_inventario_pct": 100 * (mask / peso).fillna(0).sum() / n,  # cada título reparte 1 entre sus géneros
            "solo_ese_genero": int((sub["n_generos"] == 1).sum()),
            "acierto_pct": acierto,
            "pop_media": pop,
            "nota_evaluados": ev["vote_average"].mean(),
            "nota_bruta": sub["vote_average"].where(sub["evaluado"], 0).mean(),
            "bajo_5_pct": 100 * (ev["vote_average"] < 5.0).mean(),
            "depurar": int((sub["evaluado"] & (sub["vote_average"] < UMBRAL_DEPURAR)).sum()),
            "semaforo": semaforo(acierto, pop),
        })
    return pd.DataFrame(filas)


def exportar_dashboard(df: pd.DataFrame, destino: Path = DASHBOARD_DATA / "catalogo.js") -> Path:
    """Escribe el catálogo limpio en formato columnar para el dashboard (funciona con file://)."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    generos = sorted({g for gs in df["generos"] for g in gs})
    idx = {g: i for i, g in enumerate(generos)}
    datos = {
        "generado_desde": "notebooks/01_limpieza.ipynb",
        "generos": generos,
        "id": df["show_id"].astype(str).tolist(),
        "tipo": (df["type"] == "TV Show").astype(int).tolist(),  # 1 = Serie, 0 = Película
        "titulo": df["title"].fillna("Sin título").tolist(),
        "anio": df["release_year"].tolist(),
        "g": [[idx[g] for g in gs] for gs in df["generos"]],
        "pop": df["popularity"].round(3).tolist(),
        "nota": df["vote_average"].round(3).tolist(),
        "votos": df["vote_count"].astype(int).tolist(),
        "idioma": df["language"].tolist(),
    }
    destino.write_text("window.CATALOGO = " + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n",
                       encoding="utf-8")
    return destino


def guardar_limpio(df: pd.DataFrame) -> Path:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    out = df.drop(columns=["generos"]).copy()
    out["genres"] = df["generos"].str.join(", ")
    ruta = PROCESSED / "catalogo_limpio.csv"
    out.to_csv(ruta, index=False)
    return ruta
