"""Parte A3: ¿cuántas coincidencias entre ENTIC 2024 y ECV 2025 daría el azar o un estilo de respuesta del departamento?

Parte del archivo del repositorio results/ecv/coincidencia_por_departamento.csv (16 pares × 33 departamentos) y
de una versión corregida de ENTIC: los ítems que ENTIC solo pregunta a mayores de 18 años (comprar, vender, banca,
buscar trabajo, trámites) se estiman con personas de 18 a 64 (el repositorio contaba a los de 15 a 17 como "no").
Salida: results/auditoria3/a3_*.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2_conglomerados as A2  # noqa: E402
import ecv_anual as E  # noqa: E402
import entic  # noqa: E402

OUT = E.RAIZ / "results/auditoria3"
PARES = {"obtener información": (1, 1), "correo": (3, 2), "nube": (4, 13), "redes sociales": (5, 3), "comprar": (7, 4),
         "vender": (8, 14), "banca": (9, 5), "educación": (11, 6), "buscar trabajo": (12, 12),
         "trámites con el Estado": (14, 7), "video y entretenimiento": (16, 10), "opinar sobre productos": (23, 17),
         "gestiones médicas": (27, 20), "subir contenido": (28, 18), "IA": (30, 21),
         "trabajar en línea por requisito": (31, 15)}
SEIS = ["obtener información", "correo", "nube", "buscar trabajo", "trámites con el Estado",
        "trabajar en línea por requisito"]
DEFT = 1.448  # razón de diseño de la pregunta de IA en ENTIC (results/resumen.json), como en el repositorio


def clasif(z24, z25):
    return np.where((z24 < -1.96) & (z25 < -1.96), "debajo", np.where((z24 > 1.96) & (z25 > 1.96), "encima",
                    np.where((np.abs(z24) > 1.96) & (np.abs(z25) > 1.96) & (np.sign(z24) != np.sign(z25)), "contra", "")))


def conteos(m):
    m = m.assign(c=clasif(m["brecha_24"] / m["ee_24"], m["brecha_25"] / m["ee_25"]))
    return m.groupby("dep")["c"].value_counts().unstack(fill_value=0).reindex(columns=["debajo", "encima", "contra"],
                                                                               fill_value=0)


def nulo_cruzado(m):
    """Para cada departamento i: coincidencias entre su perfil ENTIC y el perfil ECV de cada otro departamento j."""
    deps = sorted(m["dep"].unique())
    z24 = m.pivot(index="dep", columns="actividad", values="z24")
    z25 = m.pivot(index="dep", columns="actividad", values="z25")
    filas = []
    for i in deps:
        for j in deps:
            c = clasif(z24.loc[i].to_numpy(), z25.loc[j].to_numpy())
            filas.append((i, j, int(((c == "debajo") | (c == "encima")).sum()), int((c == "contra").sum())))
    return pd.DataFrame(filas, columns=["dep_entic", "dep_ecv", "coinciden", "contra"])


def brechas_entic(o, y, edad_min):
    """Brecha ENTIC por departamento (un paso de Newton sin el departamento), error por hogar × DEFT."""
    e = o[o["edad"].between(edad_min, 64)].reset_index(drop=True)
    x = A2.x_entic(e)
    yv, w, dep = e[y].to_numpy(float), e["w"].to_numpy(float), e["dep"].to_numpy()
    wn = w / w.mean()
    b0 = E.logit(x, yv, w)
    p0 = E.pred(x, b0)
    r = np.full(x.shape[1], 1e-6 * len(yv)); r[0] = 0
    H = {k: (x[dep == k] * (wn * p0 * (1 - p0))[dep == k][:, None]).T @ x[dep == k] for k in np.unique(dep)}
    Ht = sum(H.values()) + np.diag(r)
    f = []
    for k in np.unique(dep):
        s = dep == k
        p = E.pred(x[s], b0 - np.linalg.solve(Ht - H[k], x[s].T @ (wn[s] * (yv[s] - p0[s]))))
        res, ws = yv[s] - p, w[s]
        u = ws * (res - np.average(res, weights=ws)) / ws.sum()
        f.append((int(k), 100 * np.average(res, weights=ws), 100 * DEFT * E.ee_hogar(u, e.loc[s, "hogar"])))
    return pd.DataFrame(f, columns=["dep", "brecha_24", "ee_24"])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    m = pd.read_csv(E.RAIZ / "results/ecv/coincidencia_por_departamento.csv")
    versiones = {"repositorio": m}
    # Versión corregida: ítems de ENTIC con filtro de edad, solo 18 a 64
    o = pd.read_pickle(E.RAIZ / "data/raw/ecv_previas/entic.pkl")
    o = o[o["dep"].notna()]
    c = m.copy()
    for act, (k24, _) in PARES.items():
        if k24 in entic.SOLO_18:
            cache = OUT / f"a3_entic18_{entic.ITEM[k24]}.csv"
            t = pd.read_csv(cache) if cache.exists() else brechas_entic(o, entic.ITEM[k24], 18)
            t.to_csv(cache, index=False)
            c = c.merge(t.assign(actividad=act), on=["dep", "actividad"], how="left", suffixes=("", "_n"))
            hay = c["brecha_24_n"].notna()
            c.loc[hay, "brecha_24"], c.loc[hay, "ee_24"] = c.loc[hay, "brecha_24_n"], c.loc[hay, "ee_24_n"]
            c = c.drop(columns=["brecha_24_n", "ee_24_n"])
            a = t[t["dep"] == E.ATL].iloc[0]
            v = m[(m["dep"] == E.ATL) & (m["actividad"] == act)].iloc[0]
            print(f"ENTIC {act:24s} repo (15-64, 15-17 como no): {v.brecha_24:+5.1f} ({v.ee_24:.1f}) | "
                  f"corregido 18-64: {a.brecha_24:+5.1f} ({a.ee_24:.1f})")
    versiones["corregida_18"] = c
    res = []
    for nom, v in versiones.items():
        v = v.assign(z24=v["brecha_24"] / v["ee_24"], z25=v["brecha_25"] / v["ee_25"])
        cnt = conteos(v)
        cnt["coinciden"] = cnt["debajo"] + cnt["encima"]
        a = cnt.loc[E.ATL]
        print(f"\n[{nom}] Atlántico: debajo en ambas {a.debajo}, encima en ambas {a.encima}, se contradicen {a.contra}")
        print(f"  33 departamentos: coincidencias media {cnt['coinciden'].mean():.1f}, mediana {cnt['coinciden'].median():.0f},"
              f" máx {cnt['coinciden'].max()}; Atlántico supera o iguala a {int((cnt['coinciden'] <= a.coinciden).sum())} de 33;"
              f" contradicciones media {cnt['contra'].mean():.1f}")
        nc = nulo_cruzado(v)
        q = nc[(nc["dep_entic"] == E.ATL) & (nc["dep_ecv"] != E.ATL)]
        print(f"  Nulo cruzado (ENTIC del Atlántico frente a ECV de otro departamento): coincidencias media {q['coinciden'].mean():.1f},"
              f" p(>= {a.coinciden}) = {(q['coinciden'] >= a.coinciden).mean():.2f}")
        allp = nc[nc["dep_entic"] != nc["dep_ecv"]]
        own = nc[nc["dep_entic"] == nc["dep_ecv"]].set_index("dep_entic")["coinciden"]
        exceso = own - allp.groupby("dep_entic")["coinciden"].mean()
        print(f"  Coincidencias propias − cruzadas (33 deptos): media {exceso.mean():+.2f}; Atlántico {exceso[E.ATL]:+.2f}"
              f" (puesto {int(exceso.rank(ascending=False)[E.ATL])} de 33)")
        # Estilo: restar a cada departamento su brecha media en las 15 actividades (sin IA), en cada encuesta
        s = v[v["actividad"] != "IA"].copy()
        for k in ("24", "25"):
            s[f"brecha_{k}"] = s[f"brecha_{k}"] - s.groupby("dep")[f"brecha_{k}"].transform("mean")
        s = s.assign(z24=s["brecha_24"] / s["ee_24"], z25=s["brecha_25"] / s["ee_25"])
        cs = conteos(s)
        st = v[v["actividad"] != "IA"].groupby("dep")[["brecha_24", "brecha_25"]].mean()
        print(f"  Estilo del Atlántico (brecha media de 15 actividades): ENTIC {st.loc[E.ATL, 'brecha_24']:+.1f}, "
              f"ECV {st.loc[E.ATL, 'brecha_25']:+.1f}; correlación del estilo entre encuestas (33 deptos): "
              f"{st['brecha_24'].rank().corr(st['brecha_25'].rank()):.2f}")
        print(f"  Sin estilo, Atlántico: debajo {cs.loc[E.ATL, 'debajo']}, encima {cs.loc[E.ATL, 'encima']}, "
              f"contra {cs.loc[E.ATL, 'contra']}; deptos con ≥ esas coincidencias: "
              f"{int(((cs['debajo'] + cs['encima']) >= cs.loc[E.ATL, ['debajo', 'encima']].sum()).sum())}")
        # Perfil: correlación entre encuestas de las 15 brechas del mismo departamento
        perf = v[v["actividad"] != "IA"].groupby("dep").apply(
            lambda g: g["brecha_24"].rank().corr(g["brecha_25"].rank()), include_groups=False)
        print(f"  Correlación del perfil de 15 actividades entre encuestas: Atlántico {perf[E.ATL]:.2f}; "
              f"mediana 33 deptos {perf.median():.2f}; puesto {int(perf.rank(ascending=False)[E.ATL])} de 33")
        sa = v[(v["dep"] == E.ATL)].assign(clase=lambda q: clasif(q["z24"], q["z25"]))
        sa["seis"] = sa["actividad"].isin(SEIS)
        print(sa[["actividad", "brecha_24", "ee_24", "brecha_25", "ee_25", "clase"]].round(1).to_string(index=False))
        cnt.assign(version=nom).to_csv(OUT / f"a3_conteos_{nom}.csv")
        res.append(sa.assign(version=nom))
    pd.concat(res).round(3).to_csv(OUT / "a3_atlantico_pares.csv", index=False)


if __name__ == "__main__":
    main()
