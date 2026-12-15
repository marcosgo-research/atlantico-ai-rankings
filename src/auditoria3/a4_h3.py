"""Parte A4: prueba principal de H3 (n = 115) y uso de IA en ocupaciones expuestas, ECV 2025, reescritas.

Salida: results/auditoria3/a4_h3.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ecv_anual as E  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    e = E.base(pd.read_pickle(E.RAIZ / "data/raw/ecv_previas/p2025.pkl"))
    c = pd.read_csv(E.RAIZ / "data/processed/geih/cruce_ciuo_exposicion.csv", dtype={"oficio_c8": str})
    e["oficio"] = e["P6370S2"].map(lambda v: f"{int(v):05d}"[:4] if pd.notna(v) else None)
    e = e.merge(c[["oficio_c8", "grupo_a"]], left_on="oficio", right_on="oficio_c8", how="left")
    e["economica"] = ((e["vender"] == 1) | (e["trabajar"] == 1)).astype(float)
    emp = e[(e["posic"] > 0) & (e["asiste"] != 1)].reset_index(drop=True)
    filas = []
    for nom, base, y in (("H3 principal: vende o trabaja en línea | usa IA", emp[emp["ia"] == 1], "economica"),
                         ("uso de IA, ocupados que no estudian", emp, "ia"),
                         ("uso de IA, exposición alta", emp[emp["grupo_a"] == "alta"], "ia"),
                         ("uso de IA, exposición media", emp[emp["grupo_a"] == "media"], "ia"),
                         ("uso de IA, exposición baja", emp[emp["grupo_a"] == "baja"], "ia")):
        base = base.reset_index(drop=True)
        t = E.brechas_todas(base, y, exactos=(E.ATL,))
        a = t[t["dep"] == E.ATL].iloc[0]
        s = base[base["dep"] == E.ATL]
        mde = 2.8 * a.ee_diseno
        filas.append((nom, len(base), a.n, s["SEGMENTO"].nunique(), a.observado, a.esperado, a.brecha, a.ee_diseno,
                      a.brecha - 1.96 * a.ee_diseno, a.brecha + 1.96 * a.ee_diseno, a.puesto, len(t), mde))
        print(f"{nom:50s} n_total={len(base):6d} n_ATL={a.n:5d} segmentos={s['SEGMENTO'].nunique():4d} obs={a.observado:5.1f} "
              f"esp={a.esperado:5.1f} brecha={a.brecha:+5.1f} ({a.brecha - 1.96 * a.ee_diseno:+.1f}, "
              f"{a.brecha + 1.96 * a.ee_diseno:+.1f}) puesto {a.puesto}/{len(t)} | efecto mínimo detectable 80%: {mde:.1f}")
    pd.DataFrame(filas, columns=["prueba", "n_total", "n_atl", "segmentos_atl", "observado", "esperado", "brecha", "ee",
                                 "ic_inf", "ic_sup", "puesto", "deps", "mde80"]).round(3).to_csv(
        E.RAIZ / "results/auditoria3/a4_h3.csv", index=False)


if __name__ == "__main__":
    main()
