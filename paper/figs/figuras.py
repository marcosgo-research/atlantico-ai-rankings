"""Figuras del artículo. Uso: uv run --locked python paper/figs/figuras.py
Lee results/; escribe PDF y SVG en paper/figs/."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI))
from orx_figstyle import BASELINE, PALETTE, TEXT, save, use_style  # noqa: E402

use_style()
coma = lambda v, _=None: f"{v:g}".replace(".", ",").replace("-", "−")
R = Path("results")


def dispersion():
    d = pd.read_csv(R / "ecv/estabilidad_2024_2025.csv")
    f, ax = plt.subplots(figsize=(TEXT, 3.9), layout="constrained")
    ax.axhline(0, color=BASELINE, lw=.7); ax.axvline(0, color=BASELINE, lw=.7)
    o = d[d["dep"] != 8]; a = d[d["dep"] == 8]
    for t, c, z in ((o, PALETTE["blue"], 2), (a, PALETTE["red"], 4)):
        ax.errorbar(t["brecha_2024"], t["brecha_2025"], xerr=1.96 * t["ee_2024"], yerr=1.96 * t["ee_2025"], fmt="o", ms=4,
                    color=c, ecolor=c, elinewidth=.6, alpha=1 if z == 4 else .55, zorder=z)
    n = {"Atlántico": (6, -10, "left"), "Quindío": (6, -10, "left"), "Santander": (6, 5, "left"), "Risaralda": (6, 5, "left"),
         "Valle del Cauca": (6, 5, "left"), "Huila": (6, -9, "left"), "San Andrés": (6, -9, "left"), "Casanare": (6, -10, "left"),
         "Bogotá": (6, 5, "left"), "Tolima": (6, -9, "left")}
    for _, q in d[d["nombre_2024"].isin(n)].iterrows():
        x, y, h = n[q["nombre_2024"]]
        ax.annotate(q["nombre_2024"], (q["brecha_2024"], q["brecha_2025"]), xytext=(x, y), textcoords="offset points", ha=h, zorder=6,
                    bbox=dict(fc="white", ec="none", pad=.6, alpha=.85),
                    fontsize=7.5, color=PALETTE["red"] if q["dep"] == 8 else "#333333", weight="bold" if q["dep"] == 8 else "normal")
    ax.set_xlabel("Brecha en uso de IA, ENTIC 2024 (puntos porcentuales)")
    ax.set_ylabel("Brecha en uso de IA, ECV 2025 (puntos porcentuales)")
    ax.xaxis.set_major_formatter(coma); ax.yaxis.set_major_formatter(coma)
    print(save(f, str(AQUI / "dos_encuestas")))


def control():
    d = pd.read_csv(R / "fiabilidad/descomposicion.csv")
    nom = {"info": "Obtener información", "correo": "Correo", "nube": "Nube", "buscar_trabajo": "Buscar trabajo",
           "tramites": "Trámites con el Estado", "trabajar": "Trabajar en línea", "video": "Video", "vender": "Vender", "banca": "Banca",
           "educ_sup": "Educación superior (35 a 64)", "nevera": "Nevera", "lavadora": "Lavadora", "estufa": "Estufa",
           "aire_acond": "Aire acondicionado", "carro": "Carro", "acueducto": "Acueducto", "alcantarillado": "Alcantarillado",
           "piso_tierra": "Piso de tierra", "apartamento": "Apartamento"}
    f, ax = plt.subplots(figsize=(TEXT, 3.9), layout="constrained"); y, pos, et = 0, [], []
    for g, c in (("control", PALETTE["blue"]), ("digital", PALETTE["red"])):
        for _, q in d[d["grupo"] == g].sort_values("kappa").iterrows():
            k, lo, hi = (max(0, q[v]) for v in ("kappa", "kappa_lo", "kappa_hi"))
            ax.errorbar(k, y, xerr=[[k - lo], [hi - k]], fmt="o" if g == "digital" else "s", ms=4, color=c, elinewidth=1)
            pos.append(y); et.append(nom[q["item"]]); y += 1
        y += .8
    ax.axvline(1, color=BASELINE, lw=.8, ls="--")
    ax.text(4.62, 4.5, "Características que\ncasi no cambian", color=PALETTE["blue"], ha="right", va="center", fontsize=8, bbox=dict(fc="white", ec="none", pad=1.5))
    ax.text(1.12, 14.8, "Actividades en internet", color=PALETTE["red"], ha="left", va="center", fontsize=8, bbox=dict(fc="white", ec="none", pad=1.5))
    ax.set_yticks(pos, et); ax.set_xlim(0, 4.7); ax.xaxis.set_major_formatter(coma)
    ax.set_xlabel("Variación anual no muestral / error muestral")
    print(save(f, str(AQUI / "control_negativo")))


def puestos():
    d = pd.read_csv(R / "fiabilidad/atlantico_puestos.csv")
    d = d[(d["encuesta"] == "ECV") & (d["grupo"] == "actividad principal ECV")]; d = d[d["anio"].astype(str).str.len() == 4]
    t = d.assign(anio=d["anio"].astype(int)).pivot(index="etiqueta", columns="anio", values="puesto").astype(int)
    assert t.shape == (9, 5), t.shape
    t = t.loc[(t.max(axis=1) - t.min(axis=1)).sort_values(ascending=False).index]
    f, ax = plt.subplots(figsize=(TEXT, 3.0), layout="constrained")
    ax.grid(False); im = ax.imshow(t.to_numpy(), cmap="RdBu_r", norm=plt.Normalize(1, 33), aspect="auto")
    for i in range(9):
        for j in range(5):
            v = t.iat[i, j]; ax.text(j, i, str(v), ha="center", va="center", fontsize=8, color="white" if v < 6 or v > 28 else "black")
    ax.set_xticks(range(5), [str(c) for c in t.columns]); ax.set_yticks(range(9), t.index); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel("Ronda de la ECV"); ax.set_ylabel("Actividad en internet")
    b = f.colorbar(im, ax=ax, ticks=[1, 11, 22, 33], pad=.02); b.set_label("Puesto entre 33"); b.ax.invert_yaxis()
    print(save(f, str(AQUI / "puestos_atlantico"))); print(t)


dispersion(); control(); puestos()
