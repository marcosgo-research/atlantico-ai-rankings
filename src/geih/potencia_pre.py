"""Hechos del periodo previo para calcular la potencia del diseño H4. SOLO antes de nov. 2022.

Uso: python -I src/geih/potencia_pre.py <ocupados_persona.parquet> <cruce_ciuo_exposicion.csv> <carpeta_salida>

El análisis de H4 debe quedar ciego: este script lee del parquet únicamente los meses
anteriores a noviembre de 2022 (filtro en la lectura y comprobación explícita) y nunca
toca meses posteriores. Usa los trimestres completos 2021T1 a 2022T3; octubre de 2022
queda fuera porque su trimestre mezcla meses previos y posteriores.

Para Barranquilla A.M. (AREA 08) informa:
- ocupados encuestados (n sin ponderar) por trimestre, en total y por grupo de exposición;
- la brecha alta - baja en log del empleo ponderado, de las horas normales medias y del
  ingreso laboral medio (ingreso > 0), por trimestre;
- su desviación estándar entre trimestres (nivel) y la de sus cambios trimestrales;
- lo mismo para la diferencia entre la brecha de Barranquilla y la del resto de las
  22 ciudades juntas (la comparación del diseño);
- el error de muestreo de una brecha trimestral por remuestreo de viviendas
  (subestima el verdadero: el conglomerado de muestreo, el segmento, no se publica);
- un efecto mínimo detectable aproximado, 2,8 x DE x raíz(1/T_pre + 1/T_post), que
  supone ruido trimestral independiente. Es orientativo, no el cálculo del plan.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CORTE = "2022-11"
TRIM_PRE = ["2021T1", "2021T2", "2021T3", "2021T4", "2022T1", "2022T2", "2022T3"]
T_POST = 15  # trimestres completos 2023T1-2026T3 disponibles en los datos (sin mirarlos)
REPS = 300


def resumen(d: pd.DataFrame) -> pd.Series:
    w = d["fex_c18"] / 3
    h = d["horas_normales"].where(d["horas_normales"] > 0)
    y = d["ingreso_laboral"].where(d["ingreso_laboral"] > 0)
    return pd.Series({
        "n": len(d), "empleo": w.sum(),
        "horas": (w * h).sum() / w[h.notna()].sum(),
        "ingreso": (w * y).sum() / w[y.notna()].sum(),
    })


def brechas(d: pd.DataFrame, grupo: str) -> pd.Series:
    a = resumen(d[d[grupo] == "alta"])
    b = resumen(d[d[grupo] == "baja"])
    return pd.Series({f"brecha_log_{k}": np.log(a[k]) - np.log(b[k]) for k in ("empleo", "horas", "ingreso")})


def bootstrap(d: pd.DataFrame, grupo: str, rng: np.random.Generator) -> pd.Series:
    """Remuestreo de viviendas con reemplazo: sumas por vivienda x conteos multinomiales."""
    w = d["fex_c18"] / 3
    h = d["horas_normales"].where(d["horas_normales"] > 0)
    y = d["ingreso_laboral"].where(d["ingreso_laboral"] > 0)
    cols = {}
    for g in ("alta", "baja"):
        en = (d[grupo] == g).astype(float)
        cols[f"w_{g}"] = w * en
        cols[f"wh_{g}"] = (w * h).fillna(0) * en
        cols[f"whv_{g}"] = w.where(h.notna(), 0) * en
        cols[f"wy_{g}"] = (w * y).fillna(0) * en
        cols[f"wyv_{g}"] = w.where(y.notna(), 0) * en
    s = pd.DataFrame(cols).groupby(d["id_vivienda"].values).sum()
    n_viv = len(s)
    conteos = rng.multinomial(n_viv, np.full(n_viv, 1 / n_viv), size=REPS)
    t = pd.DataFrame(conteos @ s.to_numpy(), columns=s.columns)
    reps = pd.DataFrame({
        "brecha_log_empleo": np.log(t["w_alta"]) - np.log(t["w_baja"]),
        "brecha_log_horas": np.log(t["wh_alta"] / t["whv_alta"]) - np.log(t["wh_baja"] / t["whv_baja"]),
        "brecha_log_ingreso": np.log(t["wy_alta"] / t["wyv_alta"]) - np.log(t["wy_baja"] / t["wyv_baja"]),
    })
    return reps.std(ddof=1)


def main(parquet: Path, cruce_csv: Path, salida: Path) -> None:
    p = pd.read_parquet(parquet, filters=[("periodo", "<", CORTE)])
    assert p["periodo"].max() < CORTE, "se leyó un mes posterior"
    p = p[p["trimestre"].isin(TRIM_PRE) & p["en_23_ciudades"]].copy()
    assert sorted(p["trimestre"].unique()) == TRIM_PRE
    cruce = pd.read_csv(cruce_csv, dtype={"oficio_c8": str})
    p = p.merge(cruce[["oficio_c8", "grupo_a", "grupo_b"]], on="oficio_c8", how="left")
    p[["grupo_a", "grupo_b"]] = p[["grupo_a", "grupo_b"]].fillna("sin_dato")
    baq = p[p["area"] == "08"]
    resto = p[p["area"] != "08"]

    # 1. Tamaños de muestra por trimestre en Barranquilla A.M.
    n = baq.groupby("trimestre").size().rename("n_ocupados").to_frame()
    for g in ("grupo_a", "grupo_b"):
        t = baq.groupby(["trimestre", g]).size().unstack(fill_value=0)
        t.columns = [f"n_{g}_{c}" for c in t.columns]
        n = n.join(t)
    emp = baq.groupby(["trimestre", "grupo_a"])["fex_c18"].sum().unstack() / 3
    for c in emp.columns:
        n[f"pct_empleo_grupo_a_{c}"] = 100 * emp[c] / emp.sum(axis=1)

    # 2. Brechas por trimestre y su variabilidad
    rng = np.random.default_rng(20221130)
    filas_res = []
    series = {}
    for g in ("grupo_a", "grupo_b"):
        b_baq = baq.groupby("trimestre").apply(lambda d: brechas(d, g), include_groups=False)
        b_resto = resto.groupby("trimestre").apply(lambda d: brechas(d, g), include_groups=False)
        dif = b_baq - b_resto
        boot = pd.DataFrame({t: bootstrap(d, g, rng) for t, d in baq.groupby("trimestre")}).T
        series[g] = b_baq.add_prefix("baq_").join(b_resto.add_prefix("resto22_")).join(dif.add_prefix("dif_"))
        for k in ("empleo", "horas", "ingreso"):
            c = f"brecha_log_{k}"
            for nombre, s in (("Barranquilla A.M.", b_baq[c]), ("Barranquilla - resto 22 ciudades", dif[c])):
                de_nivel = s.std(ddof=1)
                filas_res.append({
                    "grupos": g, "resultado": k, "serie": nombre, "trimestres": len(s),
                    "media_brecha": s.mean(), "de_nivel": de_nivel, "de_cambio_trimestral": s.diff().std(ddof=1),
                    "ee_muestreo_trimestral_bootstrap_viviendas": boot[c].mean() if nombre.startswith("Barr") else np.nan,
                    "efecto_min_detectable_aprox": 2.8 * de_nivel * np.sqrt(1 / len(s) + 1 / T_POST),
                })
    res = pd.DataFrame(filas_res)
    tabla = n.join(series["grupo_a"].add_prefix("A_")).join(series["grupo_b"].add_prefix("B_"))
    tabla.to_csv(salida / "potencia_pre_barranquilla_trimestral.csv")
    res.to_csv(salida / "potencia_pre_resumen.csv", index=False)
    pd.set_option("display.width", 200)
    print(n.round(1).to_string())
    print(res.round(4).to_string(index=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
