"""Brecha de digitalización de los micronegocios por ciudad (plan, sección 9.3; especificación en
docs/datos_emicron.md, sección 5, fijada antes de calcular ningún resultado de Barranquilla).

Uso: python -I src/emicron/brecha.py data/raw/emicron results/emicron
Escribe results/emicron/brechas_ciudades.csv (todas las ciudades), results/emicron/resumen_barranquilla.csv
y results/emicron/resumen.json (resultado principal).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import BAQ, CIUDAD, RESULTADOS, construir, media_ee  # noqa: E402

BOGOTA = 11
SEMILLA = 20251215
PRINCIPAL = ("venta_linea", 2025, "base")


def matriz(d: pd.DataFrame, forma: str) -> np.ndarray:
    cat = pd.DataFrame({"rama": d["rama"], "tamano": d["tamano"], "sexo": d["sexo"], "edad": d["tramo_edad"]})
    if forma == "interacciones":
        cat["sexo_edad"] = d["sexo"].astype(str) + "_" + d["tramo_edad"].astype(str)
        cat["rama_solo"] = d["rama"].astype(str) + "_" + (d["personas"] > 1).astype(int).astype(str)
    x = pd.get_dummies(cat.astype(str).astype("category"), drop_first=True).to_numpy(float)
    return np.column_stack([np.ones(len(d)), x])


def logit(x, y, w, b=None, it=50):
    w = w / w.mean()
    b = np.zeros(x.shape[1]) if b is None else b.copy()
    r = np.full(x.shape[1], 1e-3)
    r[0] = 0  # cresta mínima (como src/brecha.py): solo estabilidad numérica
    for _ in range(it):
        p = 1 / (1 + np.exp(-np.clip(x @ b, -30, 30)))
        g = x.T @ (w * (y - p)) - r * b
        h = (x * (w * p * (1 - p))[:, None]).T @ x + np.diag(r)
        s = np.linalg.solve(h, g)
        b += s
        if np.abs(s).max() < 1e-7:
            return b
    raise RuntimeError("el modelo logístico no convergió")


def mco(x, y, w):
    w = w / w.mean()
    r = np.full(x.shape[1], 1e-3)
    r[0] = 0
    return np.linalg.solve((x * w[:, None]).T @ x + np.diag(r), (x * w[:, None]).T @ y)


def brechas(d: pd.DataFrame, y: str, forma: str = "logit", deft: float = 1.0) -> pd.DataFrame:
    x = matriz(d, "interacciones" if forma == "interacciones" else "base")
    yv, w, area = d[y].to_numpy(float), d["w"].to_numpy(float), d["area"].to_numpy()
    lineal = forma == "lineal"
    b0 = None if lineal else logit(x, yv, w)
    filas = []
    for c in sorted(set(area)):
        e = area == c
        if lineal:
            p = x[e] @ mco(x[~e], yv[~e], w[~e])
        else:
            p = 1 / (1 + np.exp(-np.clip(x[e] @ logit(x[~e], yv[~e], w[~e], b0), -30, 30)))
        obs = np.average(yv[e], weights=w[e])
        esp = np.average(p, weights=w[e])
        _, ee = media_ee(yv[e] - p, w[e], d.loc[e, "conglomerado"])
        filas.append([c, CIUDAD[c], int(e.sum()), int(yv[e].sum()), 100 * obs, 100 * esp, 100 * (obs - esp), 100 * ee * deft])
    t = pd.DataFrame(filas, columns=["area", "ciudad", "n", "n_si", "observado", "esperado", "brecha", "ee"])
    t["ic_inf"], t["ic_sup"] = t["brecha"] - 1.96 * t["ee"], t["brecha"] + 1.96 * t["ee"]
    t["puesto"] = t["brecha"].rank(ascending=False, method="min").astype(int)
    return t


def contraste(t: pd.DataFrame) -> dict:
    """Barranquilla frente a las demás ciudades, con la dispersión entre ciudades (como src/huella.py)."""
    b, o = t[t["area"] == BAQ].iloc[0], t[t["area"] != BAQ]
    v = t["ee"] ** 2
    vo = o["brecha"].var(ddof=1)
    tau2 = max(0.0, vo - (o["ee"] ** 2).mean())
    ee = float(np.sqrt(b["ee"] ** 2 + tau2 + vo / len(o)))
    delta = float(b["brecha"] - o["brecha"].mean())
    z = []
    for i in range(len(t)):
        r = t.drop(t.index[i])
        vr = r["brecha"].var(ddof=1)
        z.append(abs(t["brecha"].iloc[i] - r["brecha"].mean())
                 / np.sqrt(v.iloc[i] + max(0.0, vr - (r["ee"] ** 2).mean()) + vr / len(r)))
    z = np.array(z)
    p = float((z >= z[(t["area"] == BAQ).to_numpy()][0] - 1e-12).mean())
    rng = np.random.default_rng(SEMILLA)
    sim = rng.normal(t["brecha"].to_numpy(), t["ee"].to_numpy(), size=(2000, len(t)))
    j = int(np.flatnonzero((t["area"] == BAQ).to_numpy())[0])
    puestos = 1 + (sim > sim[:, [j]]).sum(axis=1)
    n = len(t)
    corte = n - n // 3 + 1  # tercio inferior: 17 a 24 con 24 ciudades; 16 a 23 con 23
    return dict(n_ciudades=n, observado=b["observado"], esperado=b["esperado"], brecha=b["brecha"], ee=b["ee"],
                ic_inf=b["ic_inf"], ic_sup=b["ic_sup"], media_otras=float(o["brecha"].mean()), tau=float(np.sqrt(tau2)),
                delta=delta, ee_delta=ee, delta_inf=delta - 1.96 * ee, delta_sup=delta + 1.96 * ee, p_perm=p,
                puesto=int(b["puesto"]), puesto_p025=int(np.percentile(puestos, 2.5)),
                puesto_p975=int(np.percentile(puestos, 97.5)), corte_tercio=corte,
                tercio_inferior=bool(b["puesto"] >= corte),
                regla_93=bool(b["brecha"] < 0 and b["puesto"] >= corte),
                excluye_cero_delta=bool(delta + 1.96 * ee < 0 or delta - 1.96 * ee > 0),
                excluye_cero_muestral=bool(b["ic_sup"] < 0 or b["ic_inf"] > 0),
                n_baq=int(b["n"]), n_si_baq=int(b["n_si"]))


def variantes(d: pd.DataFrame):
    yield "base", d, "logit"
    yield "sin_vivienda_calle", d[~d["sitio"].isin([1, 3, 4])], "logit"
    yield "industria", d[d["grupos4"] == 2], "logit"
    yield "comercio", d[d["grupos4"] == 3], "logit"
    yield "servicios", d[d["grupos4"] == 4], "logit"
    yield "patrones", d[d["patron"] == 1], "logit"
    yield "cuenta_propia", d[d["patron"] == 0], "logit"
    yield "sin_bogota", d[d["area"] != BOGOTA], "logit"
    yield "lineal", d, "lineal"
    yield "interacciones", d, "interacciones"


def main(raiz, salida):
    raiz, salida = Path(raiz), Path(salida)
    fd = pd.read_csv(salida / "factor_diseno.csv").set_index("anio")["median"]
    todas, resumen = [], []
    for anio in (2025, 2024, 2023, 2022):
        d = construir(raiz, anio)
        deft = 1.0 if anio == 2025 else float(fd[anio])  # 2025 tiene segmento; antes, vivienda × factor
        for nombre, sub, forma in (variantes(d) if anio == 2025 else [("base", d, "logit")]):
            sub = sub.reset_index(drop=True)
            for y in RESULTADOS:
                t = brechas(sub, y, forma, deft)
                t.insert(0, "variante", nombre)
                t.insert(0, "resultado", y)
                t.insert(0, "anio", anio)
                todas.append(t)
                r = contraste(t)
                resumen.append(dict(anio=anio, resultado=y, variante=nombre, deft=deft, **r))
                print(anio, nombre, y, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()
                                        if k in ("observado", "esperado", "brecha", "ee", "delta", "ee_delta", "tau",
                                                 "puesto", "puesto_p025", "puesto_p975", "p_perm")}, flush=True)
    pd.concat(todas).to_csv(salida / "brechas_ciudades.csv", index=False, float_format="%.4f")
    rs = pd.DataFrame(resumen)
    rs.to_csv(salida / "resumen_barranquilla.csv", index=False, float_format="%.4f")
    p = rs[(rs["resultado"] == PRINCIPAL[0]) & (rs["anio"] == PRINCIPAL[1]) & (rs["variante"] == PRINCIPAL[2])].iloc[0]
    (salida / "resumen.json").write_text(json.dumps({k: (v.item() if hasattr(v, "item") else v)
                                                     for k, v in p.to_dict().items()}, ensure_ascii=False, indent=1),
                                         encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
