"""Gráficos del análisis exploratorio (informe §5). Cifras calculadas con streamview.py."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import streamview as sv

OUT = Path(__file__).resolve().parents[1] / "docs" / "entregables" / "graficos_eda"
AZUL, NARANJA, GRIS, TXT, TXT2 = "#257de0", "#f47230", "#b8b8b8", "#191919", "#666666"
SEM = {"alto": "#0aac23", "medio": "#9c9c9c", "bajo": "#ec4647"}
ICO = {"alto": "▲", "medio": "●", "bajo": "▼"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#cccccc",
    "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#ececec", "grid.linewidth": 0.8, "axes.axisbelow": True,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
})
es = lambda x, d=1: f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
pct = FuncFormatter(lambda v, _: f"{es(v, 0)}%")


def _guardar(fig, nombre, nota):
    fig.text(0.01, 0.01, nota, color=TXT2, fontsize=8, ha="left")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / nombre, dpi=200, facecolor="white")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df, _ = sv.limpiar(sv.cargar_crudos())
    ev = df[df["evaluado"]]
    corte = sv.corte_popularidad(df)

    # 1. Valoración
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    ax.hist(ev["vote_average"], bins=np.arange(0, 10.25, 0.25), color=AZUL, edgecolor="white", linewidth=1)
    for x, lab, dx, ha in [(sv.UMBRAL_DEPURAR, "depurar < 5,5★", -0.08, "right"), (sv.UMBRAL_ACIERTO, "acierto ≥ 7,0★", 0.08, "left")]:
        ax.axvline(x, color=TXT, linestyle="--", linewidth=1)
        ax.text(x + dx, ax.get_ylim()[1] * 0.93, lab, fontsize=8.5, color=TXT, ha=ha)
    ax.set_title(f"Los títulos evaluados se concentran entre 6 y 8★ (media {es(ev.vote_average.mean(), 2)}★)")
    ax.set_xlabel("Nota (vote_average)"); ax.set_ylabel("Títulos")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: es(v, 0)))
    _guardar(fig, "01_valoracion.png", f"n = {es(len(ev), 0)} títulos evaluados. Los {es(len(df) - len(ev), 0)} sin votos se excluyen del histograma.")

    # 2. Popularidad (escala log)
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    p = df["popularity"].clip(lower=0.1)
    ax.hist(p, bins=np.logspace(np.log10(p.min()), np.log10(p.max()), 50), color=AZUL, edgecolor="white", linewidth=0.8)
    ax.set_xscale("log")
    ax.axvline(corte, color=TXT, linestyle="--", linewidth=1)
    ax.text(corte * 1.1, ax.get_ylim()[1] * 0.93, f"mediana {es(corte, 2)}", fontsize=8.5, color=TXT)
    ax.set_title(f"Popularidad muy asimétrica: media {es(df.popularity.mean())} vs mediana {es(corte, 2)}")
    ax.set_xlabel("Popularidad (escala logarítmica)"); ax.set_ylabel("Títulos")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: es(v, 0) if v >= 1 else es(v)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: es(v, 0)))
    _guardar(fig, "02_popularidad.png", f"n = {es(len(df), 0)} títulos. Por esta asimetría el dashboard usa la mediana.")

    # 3. Formato
    fig, ax = plt.subplots(figsize=(7.5, 2.8))
    tot = df["popularity"].sum()
    filas = [("Series TV", "TV Show"), ("Películas", "Movie")]
    y = np.arange(len(filas)); h = 0.36
    for i, (lab, t) in enumerate(filas):
        sub = df[df["type"] == t]
        a, b = 100 * len(sub) / len(df), 100 * sub.popularity.sum() / tot
        ax.barh(i - h / 2, a, h - 0.04, color=GRIS, label="% de títulos" if i == 0 else None)
        ax.barh(i + h / 2, b, h - 0.04, color=AZUL, label="% de la popularidad" if i == 0 else None)
        ax.text(a + 1, i - h / 2, f"{es(a)}%", va="center", fontsize=9, color=TXT)
        ax.text(b + 1, i + h / 2, f"{es(b)}%", va="center", fontsize=9, color=TXT)
    ax.set_yticks(y, [f[0] for f in filas]); ax.invert_yaxis()
    ax.set_xlim(0, 100); ax.xaxis.set_major_formatter(pct); ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.set_title("Series: la mitad de los títulos y 3 de cada 4 puntos de popularidad")
    _guardar(fig, "03_formato.png", "El 50/50 de títulos viene del diseño de la base (1.000 películas y 1.000 series por año).")

    # 4. Acierto por segmento
    seg = sv.metricas_segmentos(df).sort_values("acierto_pct")
    base = 100 * (df["evaluado"] & (df["vote_average"] >= sv.UMBRAL_ACIERTO)).mean()
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.barh(range(len(seg)), seg["acierto_pct"], 0.7, color=[SEM[s] for s in seg["semaforo"]])
    for i, r in enumerate(seg.itertuples()):
        ax.text(r.acierto_pct + 0.8, i, f"{ICO[r.semaforo]} {es(r.acierto_pct)}%", va="center", fontsize=8.5, color=TXT)
    ax.axvline(base, color=TXT, linestyle="--", linewidth=1)
    ax.text(base + 0.6, -0.9, f"catálogo {es(base)}%", fontsize=8.5, color=TXT)
    ax.set_yticks(range(len(seg)), seg["segmento"]); ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 80); ax.set_ylim(-1.3, len(seg) - 0.5); ax.xaxis.set_major_formatter(pct)
    ax.set_title("Series Sci-Fi/Acción, Animation y Family lideran el acierto")
    ax.set_xlabel("Acierto (% de títulos con nota ≥ 7,0★)")
    _guardar(fig, "04_acierto_segmentos.png", "▲ alto · ● medio · ▼ bajo retorno. Un título puede estar en varios segmentos.")

    # 5. Sin votos por año
    sv_anio = df.groupby("release_year")["evaluado"].apply(lambda s: 100 * (~s).mean())
    fig, ax = plt.subplots(figsize=(7.5, 3.0))
    cols = [NARANJA if a == sv_anio.index.max() else AZUL for a in sv_anio.index]
    ax.bar(sv_anio.index, sv_anio.values, 0.7, color=cols)
    ult = sv_anio.index.max()
    ax.text(ult, sv_anio[ult] + 2, f"{es(sv_anio[ult])}%", ha="center", fontsize=9, color=TXT)
    ax.set_ylim(0, 80); ax.yaxis.set_major_formatter(pct); ax.grid(axis="x", visible=False)
    ax.set_xticks(sv_anio.index, [str(a) if a % 5 == 0 else "" for a in sv_anio.index])
    ax.set_title(f"{ult} es preliminar: la mayoría de sus títulos aún no tiene votos")
    ax.set_ylabel("% sin votos")
    _guardar(fig, "05_sin_votos_anio.png", f"Los sin votos cuentan como no acierto y se excluyen de los promedios de nota.")


if __name__ == "__main__":
    main()
