#!/usr/bin/env python3
"""Regenera informe.pdf y hallazgos.md desde los CSV de una ejecución completa.

Herramienta de trabajo: no forma parte de la entrega. El código entregado no
lee resultados previos; esta utilidad solo sirve para revisar el texto sin
repetir los 33 minutos de entrenamiento.
"""
from pathlib import Path
import sys
import pandas as pd

RAIZ = Path("Unit_3/AEC3/U3_Practica_Hernandez_Ismael").resolve()
sys.path.insert(0, str(RAIZ / "codigo"))
import ablacion_mlp as a

a.OUTPUTS = RAIZ / "outputs"
a.MEMORIA = RAIZ / "memoria"
a.CONFIG_BASE["epocas"] = 30
a.CONFIGS = a.construir_configuraciones()
OUT = a.OUTPUTS

df = pd.read_csv(OUT / "experimentos.csv")
abl = pd.read_csv(OUT / "ablacion.csv")
ext = pd.read_csv(OUT / "ablacion_extendida.csv")
cap_det = pd.read_csv(OUT / "capacidad_detalle.csv")
cap_res = pd.read_csv(OUT / "capacidad.csv")
kf = pd.read_csv(OUT / "kfold.csv")
kfr = pd.read_csv(OUT / "kfold_resumen.csv").iloc[0].to_dict()
sep = pd.read_csv(OUT / "separacion_base.csv")
cur = pd.read_csv(OUT / "curvas_entrenamiento.csv")
hist = cur[cur.bloque == "ablacion"].copy()
resumen = a.resumen_por_config(df)
umbral = float(df[df.configuracion == "base"].val_acc.std(ddof=1))
analisis = a.analizar_ablacion(df, ext, hist, umbral)
cols = ["ancho", "val_acc", "train_acc", "brecha", "n_params", "tiempo_epoca_s", "semilla"]
_, regiones = a.criterios_capacidad(cap_det[cols].copy(), df[df.configuracion == "base"][["brecha"]].copy(), umbral)
finalistas = pd.read_csv(OUT / "finalistas.csv")["finalista"].tolist()
hallazgos = a.construir_hallazgos(df, resumen, umbral, regiones, kfr, analisis)
a.escribir_hallazgos(hallazgos, umbral)
ctx = {
    "df_experimentos": df,
    "resumen": resumen,
    "umbral": umbral,
    "analisis": analisis,
    "regiones": regiones,
    "cap_resumen": cap_res,
    "kfold": kf,
    "kf_resumen": kfr,
    "separacion": sep,
    "hallazgos": hallazgos,
    "finalistas": finalistas,
    "hash_validacion": df.hash_particion.iloc[0],
}
a.generar_informe(ctx)
print("Regenerado", a.MEMORIA / "informe.pdf")
