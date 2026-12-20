#!/usr/bin/env python3
"""Verificación externa de la entrega U5 (no forma parte del zip)."""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else "Unit_5/AEC5/U5_Practica_Hernandez_Ismael"
).resolve()
OUT = RAIZ / "outputs"
ERR: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("OK    " if cond else "FALLA ") + msg)
    if not cond:
        ERR.append(msg)


# Estructura obligatoria ----------------------------------------------------
for rel in [
    "memoria/informe.pdf",
    "memoria/incidencias.md",
    "codigo/transfer_instrumentado.py",
    "codigo/requirements.txt",
    "outputs/parametros_por_fase.csv",
    "outputs/fase1.csv",
    "outputs/fase2.csv",
    "outputs/curvas.csv",
]:
    check((RAIZ / rel).exists(), f"existe {rel}")
check(
    not list(RAIZ.rglob("*.keras")) and not list(RAIZ.rglob("*.h5")),
    "no se incluyen pesos (.keras/.h5) en la entrega",
)

# Columnas y filas -----------------------------------------------------------
f1 = pd.read_csv(OUT / "fase1.csv")
cols_f1 = [
    "backbone",
    "resolucion",
    "params_entrenables",
    "epoca_optima",
    "val_loss_min",
    "val_acc",
    "test_acc",
    "seg_por_epoca",
]
check(list(f1.columns) == cols_f1, f"columnas exactas de fase1.csv: {list(f1.columns)}")
check(len(f1) == 2, f"fase1.csv tiene 2 filas ({len(f1)})")
check(set(f1["backbone"]) == {"ResNet50", "MobileNetV2"}, "fase1.csv contiene los dos backbones")
check(f1["resolucion"].nunique() == 1, "misma resolución en los dos backbones")

f2 = pd.read_csv(OUT / "fase2.csv")
cols_f2 = [
    "bloques_descongelados",
    "learning_rate",
    "bn_modo",
    "params_entrenables",
    "epoca_optima",
    "val_acc",
    "test_acc",
    "delta_vs_fase1",
]
check(list(f2.columns) == cols_f2, f"columnas exactas de fase2.csv: {list(f2.columns)}")
check(len(f2) == 10, f"fase2.csv tiene 10 filas ({len(f2)})")
check(
    set(f2["bloques_descongelados"]) == {"ultimo_bloque", "dos_ultimos_bloques", "toda_la_base"},
    "fase2.csv contiene las tres profundidades",
)
check(
    set(np.round(f2["learning_rate"].unique(), 6)) == {0.001, 0.0001, 0.00001},
    "fase2.csv contiene las tres tasas",
)
check(
    len(f2[f2["bn_modo"] == "entrenamiento"]) == 1,
    "fase2.csv tiene una única fila con BN entrenamiento (la comparación sobre la mejor)",
)
check(f2["params_entrenables"].nunique() > 1, "los parámetros entrenables varían con la configuración")
f2_det = pd.read_csv(OUT / "fase2_detalle.csv")
check(
    f2_det["hash_pesos_iniciales"].nunique() == 1,
    "las 10 filas de fase 2 parten de los mismos pesos iniciales (hash único)",
)
for _, fila in f2.iterrows():
    if fila["bloques_descongelados"] == "ultimo_bloque":
        esperado = min(f2[f2["bloques_descongelados"] == "ultimo_bloque"]["params_entrenables"])
        check(fila["params_entrenables"] >= esperado, "parámetros coherentes en último bloque")
        break

par = pd.read_csv(OUT / "parametros_por_fase.csv")
check(len(par) >= 4, f"parametros_por_fase.csv tiene {len(par)} filas")
p1 = par[(par["fase"] == "fase1") & (par["backbone"] == "ResNet50")]["entrenables"].iloc[0]
check(int(p1) == 20490, f"parámetros entrenables ResNet50 fase 1 = 20490 ({p1})")
p1m = par[(par["fase"] == "fase1") & (par["backbone"] == "MobileNetV2")]["entrenables"].iloc[0]
check(int(p1m) == 12810, f"parámetros entrenables MobileNetV2 fase 1 = 12810 ({p1m})")
p2 = par[par["fase"] == "fase2"]
check(
    p2.groupby("profundidad")["entrenables"].min().nunique() == 3,
    "las tres profundidades de fase 2 tienen parámetros distintos",
)
check(
    (p2[p2["bn_modo"] == "inferencia"]["entrenables"].to_numpy() <= p2[p2["bn_modo"] == "entrenamiento"]["entrenables"].to_numpy()).all(),
    "BN entrenamiento entrena al menos los mismos parámetros que BN inferencia",
)

cur = pd.read_csv(OUT / "curvas.csv")
check({"fase1", "fase2"} <= set(cur["fase"]), "curvas.csv contiene fase1 y fase2")
for col in ["epoca", "loss", "accuracy", "val_loss", "val_accuracy"]:
    check(col in cur.columns, f"curvas.csv tiene columna {col}")

# Prueba A, B y C ------------------------------------------------------------
pa = pd.read_csv(OUT / "prueba_a_predicciones.csv")
check(len(pa) == 12, f"prueba_a_predicciones.csv tiene 12 filas (2 backbones × 6 fotos): {len(pa)}")
pb = pd.read_csv(OUT / "prueba_b_resumen.csv")
check(len(pb) == 1, "prueba_b_resumen.csv tiene una fila")
check(
    float(pb["exactitud_maxima"].iloc[0]) >= 0.99,
    f"prueba B alcanza exactitud ≥ 0,99 ({pb['exactitud_maxima'].iloc[0]:.4f})",
)

# Lectura de curvas y análisis ----------------------------------------------
lect = pd.read_csv(OUT / "lectura_curvas.csv").set_index("cifra")["valor"].to_dict()
for k in [
    "epoca_optima_f1",
    "valor_optimo_f1",
    "epoca_optima_f2",
    "valor_optimo_f2",
    "salto_val_loss_primera_epoca_vs_ultima_f1",
    "brecha_train_val_final_f1",
    "brecha_train_val_final_f2",
    "mejora_test_f1_a_f2",
    "ratio_tiempo_f2_f1",
]:
    check(k in lect, f"lectura_curvas.csv contiene {k}")

met = pd.read_csv(OUT / "metricas_best.csv").set_index("metrica")["valor"].to_dict()
for k in ["exactitud", "f1_macro", "f1_ponderado"]:
    check(k in met, f"metricas_best.csv contiene {k}")
errores = pd.read_csv(OUT / "errores.csv")
check(len(errores) == 12, f"errores.csv contiene 12 errores de galería ({len(errores)})")
check(
    all((errores["causa"] != "pendiente_revision") & (errores["explicacion"].astype(str).str.len() > 0)),
    "todos los errores de la galería tienen causa y explicación asignadas",
)
check(
    not ((errores["confianza"].round(2) == 1.00).all()),
    "las confianzas de la galería no están redondeadas todas a 1.00",
)

# Figuras -------------------------------------------------------------------
figs = list((OUT / "figuras").glob("*.png"))
check(len(figs) >= 5, f"hay al menos 5 figuras PNG ({len(figs)})")
for nombre in [
    "fig_curvas_fases.png",
    "fig_matriz_confusion.png",
    "fig_galeria_errores.png",
    "fig_fase2_sweep.png",
    "fig_prueba_b_memorizacion.png",
]:
    check((OUT / "figuras" / nombre).exists(), f"existe figuras/{nombre}")

# Incidencias ---------------------------------------------------------------
inc = (RAIZ / "memoria" / "incidencias.md").read_text(encoding="utf-8")
for campo in ["Síntoma", "Hipótesis", "Comprobación", "Resultado"]:
    check(inc.count(campo) >= 6, f"incidencias.md contiene el campo {campo} en las seis entradas")
for num in range(1, 7):
    check(re.search(rf"^##\s+{num}\.|\b{num}\.\s", inc, flags=re.M) is not None, f"incidencias.md cubre la incidencia {num}")

# Memoria PDF ---------------------------------------------------------------
try:
    from pypdf import PdfReader

    reader = PdfReader(str(RAIZ / "memoria" / "informe.pdf"))
    texto = "\n".join((p.extract_text() or "") for p in reader.pages)
    check(len(reader.pages) <= 16, f"informe.pdf tiene {len(reader.pages)} páginas (≤ 16)")
    for tok in ["**", "##", "fig:", "```"]:
        check(tok not in texto, f"sin restos de formato {tok!r} en el PDF")
    figs_num = [int(m.group(1)) for m in re.finditer(r"Figura\s+(\d+)\.", texto)]
    check(figs_num == list(range(1, len(figs_num) + 1)), f"figuras numeradas 1..N sin duplicados: {figs_num}")
    imagenes = sum(len(p.images) for p in reader.pages)
    check(imagenes >= 5, f"imágenes incrustadas en el PDF: {imagenes}")
    docs = [texto, (RAIZ / "codigo" / "README.md").read_text(encoding="utf-8")]
    patron = re.compile(r"(?<![\w/])(?:[\w.-]+/)*[\w.-]+\.(?:csv|png|pdf|txt|py|md|npz)\b")
    citados = set()
    for doc in docs:
        for m in patron.finditer(doc):
            token = m.group(0)
            if token.startswith("http") or token.startswith("~"):
                continue
            citados.add(token)
    faltan = []
    for token in sorted(citados):
        if (RAIZ / token).exists() or list(RAIZ.rglob(Path(token).name)):
            continue
        faltan.append(token)
    check(not faltan, f"todos los nombres citados existen: faltan {faltan}")
except Exception as e:  # pragma: no cover
    check(False, f"no se pudo verificar el PDF: {e!r}")

print("\nRESULTADO:", "TODO OK" if not ERR else f"{len(ERR)} FALLOS")
sys.exit(1 if ERR else 0)
