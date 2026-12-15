"""Print contract texts for blind re-labelling (audit 2), without any label column.

Shows only: audit id, platform, year, entity, value, contract type, person-service flag,
and object/description text with digit runs of 6 or more masked. Never shows the
automatic label ('auto', 'auto_reg') nor the manual labels in results/secop/.

Usage:
  python -I src/auditoria2/secop_ciego.py list            # writes the id list (no text)
  python -I src/auditoria2/secop_ciego.py show START END  # prints texts for rows START..END-1
"""
import re
import sys
from pathlib import Path

import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "secop"))
import anonimo  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/secop"
OUT = ROOT / "results/auditoria2"
SEED = 4242  # audit's own seed, chosen before looking at any label
KEEP = ["id_contrato", "departamento", "nombre_entidad", "nit_entidad", "anio", "valor",
        "tipo_de_contrato", "persona_servicios", "objeto_del_contrato", "descripcion_del_proceso"]


def frame():
    a = pd.read_csv(RAW / "aciertos.csv", dtype=str)
    s = pd.read_csv(RAW / "aciertos_s1.csv", dtype=str)
    a = a[a["atl"] == "True"][KEEP].assign(plataforma="S2")
    s = s[s["atl"] == "True"][KEEP].assign(plataforma="S1")
    camara = s["nit_entidad"].fillna("").str.startswith("890102010") | s["nombre_entidad"].str.contains(
        "CAMARA DE COMERCIO|C.MARA DE COMERCIO", case=False, regex=True)
    pub = pd.concat([a, s[~camara]], ignore_index=True)
    pub["conjunto"] = "publico"
    cam = s[camara & s["anio"].isin(["2025", "2026"])]
    cam = cam.sample(n=80, random_state=SEED)
    cam["conjunto"] = "camara_muestra"
    df = pd.concat([pub, cam], ignore_index=True)
    df["aid"] = range(len(df))
    return df


def mask(t):
    if not isinstance(t, str):
        return ""
    return re.sub(r"\d{6,}", "#", t)


if __name__ == "__main__":
    df = frame()
    if sys.argv[1] == "list":
        OUT.mkdir(parents=True, exist_ok=True)
        anonimo.ocultar(df)[["aid", "conjunto", "plataforma", "id_contrato", "anio", "nombre_entidad", "nit_entidad",
            "valor"]].to_csv(OUT / "secop_ciego_ids.csv", index=False)
        print(df.groupby(["conjunto", "plataforma"]).size())
    else:
        i0, i1 = int(sys.argv[2]), int(sys.argv[3])
        for _, r in df.iloc[i0:i1].iterrows():
            o = mask(r["objeto_del_contrato"])
            d = mask(r["descripcion_del_proceso"])
            if d.strip().upper() == o.strip().upper():
                d = "(=)"
            print(f"[{r['aid']}] {r['plataforma']} {r['anio']} | {r['nombre_entidad'][:45]} | "
                  f"{r['tipo_de_contrato']} | pers={r['persona_servicios']} | ${r['valor']}")
            print("  O:", o[:600])
            print("  D:", d[:600])
