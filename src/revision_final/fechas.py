"""¿Traen los archivos publicos de la ECV alguna fecha por registro? Cabeceras y, si existe, distribucion."""
import zipfile, glob, io, subprocess, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(glob.glob("data/raw/ecv_previas/20*/*.zip")) + sorted(glob.glob("data/raw/ecv2025/*.zip")):
    z = zipfile.ZipFile(f); n = next(i for i in z.namelist() if i.lower().endswith(".csv"))
    try: h = z.open(n)
    except NotImplementedError: h = subprocess.Popen(["unzip", "-p", f, "*.csv", "*.CSV"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    cab = h.readline().decode("latin-1").strip(); sep = ";" if cab.count(";") > cab.count(",") else ","; c = [x.strip('"').upper() for x in cab.split(sep)]
    r = [x for x in c if any(k in x for k in ("FECHA", "DIA", "MES", "HORA", "ENCUESTADOR", "SUPERV", "INFORM", "CARGUE", "USUARIO"))]
    if r:
        print(f, r)
        for k in [x for x in r if "FECHA" in x]:
            j, C, i = c.index(k), collections.Counter(), 0
            for L in h:
                p = L.decode("latin-1").rstrip("\r\n").split(sep)
                if len(p) > j: C[p[j][:10]] += 1
            print("  ", k, "valores distintos:", len(C), C.most_common(8), "min/max", min(C), max(C)); break
