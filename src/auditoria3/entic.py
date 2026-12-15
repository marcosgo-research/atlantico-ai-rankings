"""Lector propio de ENTIC Hogares 2024 (auditoría 3). No importa src/brecha.py."""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
F = RAIZ / "data/raw/entic/BASE DEFINITIVA ENTIC HOGARES 2024.csv"
# IV.10 "¿Durante los últimos 12 meses, para cuáles ... utiliza Internet?" Sí/No por ítem (31 ítems)
ITEM = {1: "info_bienes", 2: "llamadas_mensajeria", 3: "correo", 4: "nube", 5: "redes", 6: "redes_laborales",
        7: "comprar", 8: "vender", 9: "banca", 10: "wikis", 11: "educacion", 12: "buscar_trabajo",
        13: "info_entidades", 14: "tramites", 15: "descargar_software", 16: "ver_videos_musica", 17: "juegos",
        18: "chat_foros", 19: "periodicos", 20: "seguridad_social", 21: "tv_linea", 22: "radio_linea",
        23: "opinar", 24: "apostar", 25: "examenes", 26: "info_salud", 27: "citas_medicas", 28: "subir",
        29: "opinion_civica", 30: "ia", 31: "trabajar"}
SOLO_18 = {6, 7, 8, 9, 12, 14, 20, 24}  # formulario: "solo habilitadas para personas con 18 años o más"


def cargar():
    cab = F.open(encoding="latin-1").readline()
    d = pd.read_csv(F, sep=";" if cab.count(";") > 3 else ",", encoding="latin-1", dtype=str)
    d.columns = [c.replace("ï»¿", "").replace("﻿", "").strip().lower() for c in d.columns]
    num = {"p1r1c1": "dep", "p2r1c1": "mun", "p3r1c1": "zona", "iii4r1c1": "sexo", "iii7r1c1": "edad",
           "iii10r1c1": "educ", "iii14r1c1": "activ", "iii15r1c1": "posic", "ii4r1c1": "ingreso",
           "iii2r1c1": "informante", "iv5r1c1": "frec_internet", "id": "id"}
    o = pd.DataFrame({n: pd.to_numeric(d[c], errors="coerce") for c, n in num.items()})
    o["w"] = pd.to_numeric(d["fex_c"].str.replace(",", "."), errors="coerce")
    o["hogar"] = d["uuid"]
    o["orden"] = d["uuid_1"].str.extract(r"Personas\[(\d+)\]")[0].astype(float)
    o["propio"] = (o["informante"] == o["orden"]).astype(float)
    for k, n in ITEM.items():
        o[f"r{k}"] = pd.to_numeric(d[f"iv10r{k}c1"], errors="coerce")  # 1 sí, 2 no, vacío no preguntado
        o[n] = (o[f"r{k}"] == 1).astype(float)
    o["internet"] = o["r30"].notna().astype(float)  # como en el repositorio: respondió la pregunta de IA
    o["mpio"] = o["dep"] * 1000 + o["mun"]
    return o
