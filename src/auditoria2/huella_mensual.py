"""Audit 2 (exploratory): monthly Barranquilla gap in log(high/low) employment, 2022-06 to 2023-03,
relative to each city's 2021T1-2022T3 mean, vs the mean of the other 22; plus share of unpaid family
workers (posicion 6) by exposure group. Writes results/auditoria2/huella_mensual.csv."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import huella_rep as H

d = H.load(extra_cols=("posicion",))
s = d[d["grupo_a"].isin(["alta", "baja"])]
t = s.groupby(["area", "mesid", "grupo_a"])["fex_c18"].sum().unstack("grupo_a")
r = np.log(t["alta"] / t["baja"]).unstack("mesid")
pre_cols = [c for c in r.columns if c <= 202209]
rel = r.sub(r[pre_cols].mean(axis=1), axis=0)
rows = []
for m in [c for c in r.columns if 202206 <= c <= 202303]:
    g = pd.Series({a: rel.loc[a, m] - rel.drop(a)[m].mean() for a in rel.index})
    rows.append(dict(mes=m, gap_baq=g[H.BAQ], rango=int((g.abs() >= abs(g[H.BAQ])).sum()), sd_otras=g.drop(H.BAQ).std()))
out = pd.DataFrame(rows)
fam = s.assign(f=s["posicion"].eq(6) * s["fex_c18"]).groupby([s["area"].eq(H.BAQ).map({True: "BAQ", False: "otras"}),
       s["mesid"].ge(202210).map({True: "desde 2022-10", False: "antes"}), "grupo_a"])[["f", "fex_c18"]].sum()
fam["pct_familiar_sin_pago"] = 100 * fam["f"] / fam["fex_c18"]
print(out.round(3).to_string()); print(fam["pct_familiar_sin_pago"].round(2).to_string())
out.to_csv(H.OUT / "huella_mensual.csv", index=False)
