"""Descarga euribor y tipo fijo medio de la API del Banco de Espana y escribe datos.json."""
import gzip, json, sys, urllib.request

API = "https://app.bde.es/bierest/resources/srdatosapp/"
EURIBOR, FIJO = "DPUDNBAF172", "DN_1TI2T0006"


def pide(ruta):
    r = urllib.request.Request(API + ruta, headers={"User-Agent": "calculamihipoteca.es", "Accept": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as f:
        b = f.read()
    # La API responde comprimida aunque no se pida
    return json.loads(gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b)


def prepara(diario, fijo):
    d = sorted((f[:10], float(v)) for f, v in zip(diario["fechas"], diario["valores"]) if v is not None)
    mes = d[-1][0][:7]
    vals = [v for f, v in d if f[:7] == mes]
    out = {
        "euribor": round(sum(vals) / len(vals), 3), "euriborDia": d[-1][1], "euriborFecha": d[-1][0],
        "fijo": round(float(fijo["valor"]), 2), "fijoMes": fijo["fechaValor"][:7],
    }
    # Si llega algo raro, falla y la web conserva el ultimo dato bueno
    if not (-2 < out["euribor"] < 12 and 0 < out["fijo"] < 15):
        raise ValueError(f"Valores fuera de rango: {out}")
    return out


if __name__ == "__main__":
    diario = next(x for x in pide(f"listaSeries?idioma=es&series={EURIBOR}&rango=3M") if x.get("serie") == EURIBOR)
    fijo = next(x for x in pide(f"favoritas?idioma=es&series={FIJO}") if x.get("serie") == FIJO)
    datos = prepara(diario, fijo)
    with open(sys.argv[1] if len(sys.argv) > 1 else "datos.json", "w") as f:
        json.dump(datos, f, indent=1)
        f.write("\n")
    print(datos)
