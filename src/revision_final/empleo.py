"""H4 recalculada desde el archivo por persona de la GEIH, con codigo propio. uv run --with pyarrow python src/revision_final/empleo.py"""
import numpy as np, pandas as pd, pyarrow.parquet as pq
f = pq.ParquetFile("data/processed/geih/ocupados_persona.parquet"); c = pd.read_csv("data/processed/geih/cruce_ciuo_exposicion.csv", dtype=str).set_index("oficio_c8").grupo_a
S = []
for b in f.iter_batches(300000, columns=["trimestre", "area", "en_23_ciudades", "id_vivienda", "fex_c18", "oficio_c8"]):
    d = b.to_pandas(); d = d[d.en_23_ciudades & (d.trimestre != "2022T4")]; d["g"] = d.oficio_c8.map(c); d = d[d.g.isin(["alta", "baja"])]
    d["post"] = d.trimestre >= "2023T1"
    S.append(d.groupby(["area", "post", "g", "id_vivienda"]).fex_c18.sum())
s = pd.concat(S).groupby(level=[0, 1, 2, 3]).sum(); T = s.groupby(level=[0, 1, 2]).sum().unstack(2); L = np.log(T.alta / T.baja).unstack(1); ch = L[True] - L[False]
u = s / s.index.droplevel(3).map(T.stack()).to_numpy() * np.where(s.index.get_level_values(2) == "alta", 1, -1); V = (u.groupby(level=[0, 1, 3]).sum() ** 2).groupby(level=0).sum()
b, o = ch["08"], ch.drop("08"); tau2 = max(0, o.var() - V.drop("08").mean()); ee = np.sqrt(V["08"] + tau2 + o.var() / len(o))
print(len(ch), "ciudades; efecto", round(b - o.mean(), 4), "ee", round(ee, 4), "IC", round(b - o.mean() - 1.96 * ee, 4), round(b - o.mean() + 1.96 * ee, 4), "EMD", round(2.8 * ee, 3))
