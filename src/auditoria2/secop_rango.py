"""Audit 2: sensitivity of the Atlántico's error-corrected rank (2023-2026, SECOP I+II, no chambers,
class a) to (i) the Atlántico hand count and (ii) the precision used to correct the other departments.

Re-implements the repo's correction (expected a = sum over automatic labels of n_label * P(manual a |
auto label) from the 250-contract sample, Beta(1/2,1/2) prior, Poisson on top) without importing it.
Writes results/auditoria2/secop_rango.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "secop"))
import anonimo  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/secop"
A2 = ROOT / "results/auditoria2"
REPS = 10000


def load():
    h2 = pd.read_csv(RAW / "aciertos.csv", dtype=str)
    h1 = pd.read_csv(RAW / "aciertos_s1.csv", dtype=str)
    h = pd.concat([h2, h1], ignore_index=True)
    h["anio"] = pd.to_numeric(h["anio"])
    nom = h["nombre_entidad"].fillna("").str.upper().str.replace("Á", "A")
    h = h[h["anio"].between(2023, 2026) & ~nom.str.contains("CAMARA DE COMERCIO")]
    dep = pd.read_csv(ROOT / "results/secop/departamentos.csv")
    dep = dep[(dep.ventana == "2023-2026") & (dep.version == "principal") & (dep.clase == "a") &
              (dep.etiqueta == "auto") & (dep.camaras == "sin cámaras") & (dep.cobertura == "SECOP I + SECOP II")]
    N = dep.set_index("departamento")["N"]
    man = anonimo.restituir(pd.read_csv(ROOT / "results/secop/etiquetas_manuales.csv", dtype=str)).drop_duplicates("id_contrato")
    muestra = h2[h2["muestra"] == "True"].merge(man[["id_contrato", "manual"]], on="id_contrato")
    return h, N, muestra


def run(h, N, muestra, atl_k, override=None, seed=1):
    rng = np.random.default_rng(seed)
    p_sim, p_med = {}, {}
    for lab in "abcd":
        m = muestra[muestra["auto"] == lab]
        si = int((m["manual"] == "a").sum())
        if override and lab in override:
            si = override[lab]
        p_sim[lab] = rng.beta(si + 0.5, len(m) - si + 0.5, REPS)
        p_med[lab] = (si + 0.5) / (len(m) + 1)
    deps = list(N.index)
    sim = np.zeros((REPS, len(deps)))
    pt = []
    for j, d in enumerate(deps):
        if d == "Atlántico":
            sim[:, j] = rng.poisson(atl_k, REPS) / N[d]
            pt.append(atl_k)
            continue
        sub = h[h["departamento"] == d]
        e = np.zeros(REPS)
        p = 0.0
        for lab in "abcd":
            n = int((sub["auto"] == lab).sum())
            e += n * p_sim[lab]
            p += n * p_med[lab]
        sim[:, j] = rng.poisson(e) / N[d]
        pt.append(p)
    j = deps.index("Atlántico")
    rate = np.array(pt) / N.to_numpy() * 1e4
    ranks = 1 + (sim > sim[:, [j]]).sum(axis=1)
    return dict(atl_k=atl_k, atl_tasa=rate[j], puesto=int(1 + (rate > rate[j]).sum()),
                puesto_lo=int(np.percentile(ranks, 2.5)), puesto_hi=int(np.percentile(ranks, 97.5)),
                mediana_otros=float(np.median(np.delete(rate, j))), n=len(deps))


def main():
    h, N, muestra = load()
    rows = []
    n_auto_a = int((muestra["auto"] == "a").sum())
    for prec_name, ov in (("muestra, etiquetas del repo (51/65 auto-a son a)", None),
                          ("muestra releida por la auditoria (47/65)", {"a": 47}),
                          ("muestra, regla de duda estricta (32/65)", {"a": 32})):
        for k in (11, 13, 15, 17, 20):
            r = run(h, N, muestra, k, ov)
            rows.append(dict(precision_otros=prec_name, **r))
            print(prec_name, r, flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(A2 / "secop_rango.csv", index=False)
    print("sample auto-a n =", n_auto_a)


if __name__ == "__main__":
    main()
