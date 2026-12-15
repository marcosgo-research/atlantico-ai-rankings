"""Por qué ENTIC 2024 y ECV 2025 dan brechas opuestas (exploratorio, después de ver la réplica).

Uso: uv run --locked python src/diagnostico_encuestas.py
1) ECV: quien responde por sí mismo frente a quien es descrito por otra persona del hogar.
2) Actividades en internet comparables en ambas encuestas: ¿qué resultados coinciden en las dos?
"""
import numpy as np
import pandas as pd

import brecha as b
import replica_ecv as r

PARES = {"obtener información": (1, 1), "correo": (3, 2), "nube": (4, 13), "redes sociales": (5, 3), "comprar": (7, 4),
         "vender": (8, 14), "banca": (9, 5), "educación": (11, 6), "buscar trabajo": (12, 12),
         "trámites con el Estado": (14, 7), "video y entretenimiento": (16, 10), "opinar sobre productos": (23, 17),
         "gestiones médicas": (27, 20), "subir contenido": (28, 18), "IA": (30, 21),
         "trabajar en línea por requisito": (31, 15)}


def entic():
    t = b.leer_entic(); f = b.RAW / "entic" / "BASE DEFINITIVA ENTIC HOGARES 2024.csv"
    cab = f.open(encoding="latin-1").readline()
    q = pd.read_csv(f, sep=";" if cab.count(";") > 3 else ",", encoding="latin-1", dtype=str)
    q.columns = [c.replace("ï»¿", "").strip().lower() for c in q.columns]
    for k, _ in PARES.values():
        t[f"a{k}"] = (pd.to_numeric(q[f"iv10r{k}c1"], errors="coerce") == 1).astype(float)
    return t[t["edad"].between(15, 64)].reset_index(drop=True)


def brechas_entic(d, y):
    x, yv, w, dep = b.matriz(d, False), d[y].to_numpy(), d["w"].to_numpy(), d["dep"].to_numpy()
    b0 = b.logit(x, yv, w, it=300); p0 = b.pred(x, b0); wn = w / w.mean(); z = np.full(x.shape[1], 1e-3); z[0] = 0
    h = {k: (x[dep == k] * (wn * p0 * (1 - p0))[dep == k][:, None]).T @ x[dep == k] for k in np.unique(dep)}
    ht, f = sum(h.values()) + np.diag(z), []
    for k in np.unique(dep):
        e = dep == k
        p = b.pred(x[e], b0 - np.linalg.solve(ht - h[k], x[e].T @ (wn[e] * (yv[e] - p0[e]))))
        f.append((int(k), 100 * np.average(yv[e] - p, weights=w[e]),
                  145 * b.ee_hogar(yv[e] - p, w[e], d.loc[e, "hogar"])))
    return pd.DataFrame(f, columns=["dep", "brecha", "ee"])


def main():
    d = r.leer(); d = d[d["edad"].between(15, 64)].copy()
    o = d.sort_values("I_HOGAR"); ac = (o["w"].cumsum() - o["w"] / 2) / o["w"].sum()
    d["decil"] = np.minimum((ac * 10).astype(int), 9)
    d = d.merge(r.csv("composicion", ["DIRECTORIO", "SECUENCIA_P", "ORDEN", "P6016"]), on=["DIRECTORIO", "SECUENCIA_P", "ORDEN"])
    d = d.merge(r.csv("trabajo", ["DIRECTORIO", "SECUENCIA_P", "ORDEN", "P6230"]), on=["DIRECTORIO", "SECUENCIA_P", "ORDEN"], how="left")
    d["propio"] = (d["P6230"] == d["ORDEN"]).astype(int); d["ia"] = d["a21"]
    print("1) coincide informante de composición y de trabajo:", round((d["P6016"] == d["P6230"]).mean(), 3))
    g = d.groupby("dep").apply(lambda t: np.average(t["propio"], weights=t["w"]), include_groups=False)
    print("   responde por sí mismo: país", round(np.average(d["propio"], weights=d["w"]), 3), "| Atlántico", round(g[8], 3),
          "| rango", round(g.min(), 2), round(g.max(), 2))
    x = r.matriz(d, ("propio",)); be = b.logit(x, d["ia"].to_numpy(), d["w"].to_numpy(), it=300)
    x1, x0 = x.copy(), x.copy(); x1[:, -1] = 1; x0[:, -1] = 0
    print("   uso de IA ajustado: propio", round(100 * np.average(b.pred(x1, be), weights=d["w"]), 1),
          "| por otra persona", round(100 * np.average(b.pred(x0, be), weights=d["w"]), 1))
    for n, q in (("propio", d[d["propio"] == 1]), ("por otra persona", d[d["propio"] == 0])):
        t = r.brechas(q, "ia"); a = t[t["dep"] == 8].iloc[0]
        print(f"   brecha del Atlántico, {n}: país {100*np.average(q['ia'], weights=q['w']):.1f}; obs {a.observado:.1f} esp {a.esperado:.1f} "
              f"brecha {a.brecha:+.1f} ({a.ic_inf:+.1f}, {a.ic_sup:+.1f}) puesto {a.puesto}/33 n={a.n}")
    e, filas, dt = entic(), [], []
    for n, (k24, k25) in PARES.items():
        t24, t25 = brechas_entic(e, f"a{k24}"), r.brechas(d, f"a{k25}")
        m = t24.merge(t25[["dep", "brecha", "ee"]], on="dep", suffixes=("_24", "_25")); dt.append(m.assign(actividad=n))
        p24, p25 = m["brecha_24"].rank(ascending=False), m["brecha_25"].rank(ascending=False); i = m.index[m["dep"] == 8][0]
        a = m.loc[i]
        filas.append([n, 100 * np.average(e[f"a{k24}"], weights=e["w"]), 100 * np.average(d[f"a{k25}"], weights=d["w"]),
                      a.brecha_24, a.ee_24, int(p24[i]), a.brecha_25, a.ee_25, int(p25[i]),
                      np.corrcoef(p24, p25)[0, 1]])
    f = pd.DataFrame(filas, columns=["actividad", "pais_24", "pais_25", "brecha_24", "ee_24", "puesto_24", "brecha_25",
                                     "ee_25", "puesto_25", "spearman_dep"])
    z = lambda a: f[f"brecha_{a}"] / f[f"ee_{a}"]
    f["coincide"] = np.where((z(24) < -1.96) & (z(25) < -1.96), "debajo en ambas",
                             np.where((z(24) > 1.96) & (z(25) > 1.96), "encima en ambas",
                                      np.where((np.abs(z(24)) > 1.96) & (np.abs(z(25)) > 1.96), "se contradicen", "")))
    f.round(3).to_csv(r.OUT / "coincidencia_encuestas.csv", index=False)
    pd.concat(dt).round(3).to_csv(r.OUT / "coincidencia_por_departamento.csv", index=False)
    print("\n2) actividades comparables"); print(f.round(1).assign(spearman_dep=f["spearman_dep"].round(2)).to_string(index=False))


if __name__ == "__main__":
    main()
