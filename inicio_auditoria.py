"""Test 09. Ejecutar con Python 3 y pandas desde cualquier carpeta."""
from pathlib import Path
from itertools import combinations
import hashlib
import json
import random

import pandas as pd

BASE = Path(__file__).resolve().parent
ENTRADA = BASE / "datos_calidad_test09.csv"
GEOMETRIA = ["L_m", "b_m", "h_m"]
CLAVE = ["beam_id", "case_id"]


def escribir_json(nombre, contenido):
    texto = json.dumps(contenido, ensure_ascii=False, indent=2, allow_nan=False)
    (BASE / nombre).write_bytes((texto + "\n").encode("utf-8"))


def dividir_por_viga(limpio):
    ids = sorted(limpio.beam_id.unique())
    random.Random(9).shuffle(ids)
    n_reserva = max(1, round(0.15 * len(ids)))
    if len(ids) <= 2 * n_reserva:
        raise ValueError("Muestra insuficiente para tres grupos.")
    grupos = {"train": sorted(ids[2*n_reserva:]),
              "validation": sorted(ids[:n_reserva]),
              "test": sorted(ids[n_reserva:2*n_reserva])}
    cruces = {f"{a}_{b}": sorted(set(grupos[a]) & set(grupos[b]))
              for a, b in combinations(grupos, 2)}
    filas = {g: int(limpio.beam_id.isin(lista).sum()) for g, lista in grupos.items()}
    if (any(cruces.values()) or set().union(*grupos.values()) != set(ids)
            or sum(filas.values()) != len(limpio)):
        raise ValueError("Falló la verificación de cobertura o independencia.")
    return {**grupos, "filas": filas, "intersecciones": cruces, "semilla": 9,
            "metodo": "IDs ordenados y barajados con random.Random(9). Primera reserva: validation; segunda: test; resto: train."}


def auditar():
    df = pd.read_csv(ENTRADA, float_precision="round_trip")
    df.index += 2  # Línea física del CSV entregado, contando el encabezado como 1.
    faltan = df.isna()
    repetida = df.duplicated(keep="first")
    geometria = df[GEOMETRIA].le(0).any(axis=1)
    desconocida = df.unidad_delta.notna() & ~df.unidad_delta.isin(["m", "mm"])
    excluir = faltan.any(axis=1) | repetida | geometria | desconocida
    rechazadas = []
    for linea, fila in df[excluir].iterrows():
        motivos = []
        if faltan.loc[linea].any():
            motivos.append("Faltante: " + ", ".join(df.columns[faltan.loc[linea]]))
        if repetida.loc[linea]:
            motivos.append("Duplicado exacto posterior a la primera aparición")
        if geometria.loc[linea]:
            motivos.append("Dimensión no positiva")
        if desconocida.loc[linea]:
            motivos.append("Unidad desconocida")
        rechazadas.append({"linea": linea, **fila[CLAVE].to_dict(), "motivos": motivos})

    limpio = df.loc[~excluir].copy()
    en_metros = limpio.unidad_delta.eq("m")
    limpio["delta_mm"] = limpio.delta_valor * limpio.unidad_delta.map({"m": 1000, "mm": 1})
    conversiones = [{"linea": i, **r[CLAVE].to_dict(), "delta_m": r.delta_valor,
                     "delta_mm": r.delta_mm} for i, r in limpio[en_metros].iterrows()]
    limpio = limpio.drop(columns=["unidad_delta", "delta_valor"])
    if (limpio.duplicated(CLAVE).any() or limpio.isna().any().any()
            or limpio[GEOMETRIA].le(0).any().any()):
        raise ValueError("Revisar claves conflictivas, faltantes o dimensiones.")
    grupos = dividir_por_viga(limpio)
    informe = {
        "archivo": ENTRADA.name, "sha256_original": hashlib.sha256(ENTRADA.read_bytes()).hexdigest(),
        "numeracion": "Encabezado en línea 1; primera observación en línea 2.",
        "politica": {"faltantes": "Excluir registro incompleto, sin imputar.",
                     "duplicados": "Comparar todas las columnas originales y conservar la primera aparición. Detener ante clave residual repetida.",
                     "geometria": "Exigir L_m, b_m y h_m estrictamente positivos.",
                     "unidades": "m: multiplicar por 1000; mm: conservar; otra unidad: excluir."},
        "antes": {"filas": len(df), "vigas": df.beam_id.nunique(),
                  "faltantes_por_columna": faltan.sum().to_dict(),
                  "filas_con_faltantes": int(faltan.any(axis=1).sum()), "copias_excedentes": int(repetida.sum()),
                  "geometrias_invalidas": int(geometria.sum()), "unidades": df.unidad_delta.value_counts().to_dict()},
        "despues": {"filas": len(limpio), "vigas": limpio.beam_id.nunique(),
                    "faltantes_por_columna": limpio.isna().sum().to_dict(),
                    "copias_excedentes": int(limpio.duplicated().sum()),
                    "geometrias_invalidas": int(limpio[GEOMETRIA].le(0).any(axis=1).sum()),
                    "unidad_delta_mm": "mm", "filas_en_mm": len(limpio)},
        "n_rechazadas": len(rechazadas), "rechazadas": rechazadas,
        "n_conversiones": len(conversiones), "conversiones_m_a_mm": conversiones}
    limpio.to_csv(BASE / "datos_limpios.csv", index=False, lineterminator="\n")
    escribir_json("reporte_calidad.json", informe)
    escribir_json("particiones.json", grupos)
    print(f"{len(df)} filas originales; {len(rechazadas)} excluidas; {len(limpio)} limpias.")
    print(f"{len(conversiones)} conversiones de m a mm.")
    for g in ["train", "validation", "test"]:
        print(f"{g}: {len(grupos[g])} vigas, {grupos['filas'][g]} filas.")
    print("Intersecciones vacías y cobertura completa.")


if __name__ == "__main__":
    auditar()
