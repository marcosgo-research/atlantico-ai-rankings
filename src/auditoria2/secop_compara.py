"""Compare the audit's blind labels with the repo's manual and automatic labels (audit 2).

Reads results/auditoria2/secop_etiquetas_ciegas_raw.txt (aid|label|alt|note, written before any
label was looked at) and results/auditoria2/secop_ciego_ids.csv. Writes
results/auditoria2/secop_comparacion.csv (ids and labels only, no contract text) and prints
agreement, Cohen's kappa and counts.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "secop"))
import anonimo  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
A2 = ROOT / "results/auditoria2"


def kappa(x, y):
    cats = sorted(set(x) | set(y))
    t = pd.crosstab(pd.Categorical(x, cats), pd.Categorical(y, cats), dropna=False).to_numpy()
    n = t.sum()
    po = np.trace(t) / n
    pe = (t.sum(0) * t.sum(1)).sum() / n**2
    return (po - pe) / (1 - pe)


def main():
    lab = pd.read_csv(A2 / "secop_etiquetas_ciegas_raw.txt", sep="|", header=None,
                      names=["aid", "aud", "aud_alt", "nota"], dtype={"aud_alt": str}, keep_default_na=False)
    ids = anonimo.restituir(pd.read_csv(A2 / "secop_ciego_ids.csv", dtype=str))
    ids["aid"] = ids["aid"].astype(int)
    x = ids.merge(lab, on="aid")
    man = anonimo.restituir(pd.read_csv(ROOT / "results/secop/etiquetas_manuales.csv", dtype=str))
    man = man.drop_duplicates("id_contrato")
    x = x.merge(man[["id_contrato", "manual", "motivo"]], on="id_contrato", how="left")
    a2 = pd.read_csv(ROOT / "data/raw/secop/aciertos.csv", dtype=str)[["id_contrato", "auto", "proceso_de_compra"]]
    a1 = pd.read_csv(ROOT / "data/raw/secop/aciertos_s1.csv", dtype=str)[["id_contrato", "auto", "proceso_de_compra"]]
    x = x.merge(pd.concat([a2, a1]).drop_duplicates("id_contrato"), on="id_contrato", how="left")
    x["anio"] = x["anio"].astype(int)
    x["valor"] = pd.to_numeric(x["valor"], errors="coerce")
    anonimo.ocultar(x)[["aid", "conjunto", "plataforma", "id_contrato", "anio", "nit_entidad", "valor", "aud", "aud_alt",
       "manual", "auto", "nota"]].to_csv(A2 / "secop_comparacion.csv", index=False)
    print("missing repo manual label:", x["manual"].isna().sum())
    for conj, g in x.groupby("conjunto"):
        g = g[g["manual"].notna()]
        print(f"\n== {conj}: n={len(g)}  agree(aud,manual)={np.mean(g.aud == g.manual):.3f}  "
              f"kappa={kappa(g.aud, g.manual):.3f}  agree(aud,auto)={np.mean(g.aud == g['auto']):.3f}")
        print(pd.crosstab(g["aud"], g["manual"], rownames=["audit"], colnames=["repo manual"]))
        dis = g[g.aud != g.manual]
        print(dis[["aid", "anio", "plataforma", "aud", "aud_alt", "manual", "nota"]].to_string(index=False))
        # (a) agreement
        print("(a) audit:", (g.aud == "a").sum(), " (a) repo:", (g.manual == "a").sum(),
              " both:", ((g.aud == "a") & (g.manual == "a")).sum())
    p = x[(x.conjunto == "publico") & x.anio.between(2023, 2026)]
    print("\nPublic bodies 2023-2026: audit (a) =", (p.aud == "a").sum(), " repo manual (a) =", (p.manual == "a").sum(),
          " auto (a) =", (p["auto"] == "a").sum())
    print("  audit (a) if doubtful a/c resolved to a:", ((p.aud == "a") | (p.aud_alt == "a")).sum(),
          "; if resolved to c:", ((p.aud == "a") & (p.aud_alt != "c")).sum())
    print("  audit (a) values sum COP:", p.loc[p.aud == "a", "valor"].sum())
    print(p[p.aud.eq("a") | p.manual.eq("a") | p.aud_alt.eq("a")][["aid", "anio", "nit_entidad", "valor", "aud", "aud_alt", "manual", "auto", "nota"]].to_string(index=False))
    c = x[x.conjunto == "camara_muestra"]
    print("\nCamara sample: audit counts", c.aud.value_counts().to_dict(), " repo manual", c.manual.value_counts().to_dict())


if __name__ == "__main__":
    main()
