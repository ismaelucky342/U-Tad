#!/usr/bin/env python3
"""Verificación externa de la entrega U3 (no forma parte del zip)."""
from __future__ import annotations
import re
import sys
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(sys.argv[1] if len(sys.argv) > 1 else "Unit_3/AEC3/U3_Practica_Hernandez_Ismael").resolve()
OUT = RAIZ / "outputs"
ERR = []

def check(cond, msg):
    print(("OK  " if cond else "FALLA ") + msg)
    if not cond:
        ERR.append(msg)

# Recuentos y columnas -------------------------------------------------------
exp = pd.read_csv(OUT / "experimentos.csv")
abl = pd.read_csv(OUT / "ablacion.csv")
cap = pd.read_csv(OUT / "capacidad.csv")
kf = pd.read_csv(OUT / "kfold.csv")
kfr = pd.read_csv(OUT / "kfold_resumen.csv")
cur = pd.read_csv(OUT / "curvas_entrenamiento.csv")
check(len(exp) == 30, f"experimentos.csv tiene 30 filas ({len(exp)})")
check(len(abl) == 10, f"ablacion.csv tiene 10 filas ({len(abl)})")
check(len(cap) == 8, f"capacidad.csv tiene 8 filas ({len(cap)})")
check(len(kf) == 10, f"kfold.csv tiene 10 filas ({len(kf)})")
columnas = ["variante", "val_acc_media", "val_acc_std", "delta_vs_base", "supera_ruido",
            "epoca_optima_media", "gap_medio", "test_acc_media"]
check(list(abl.columns) == columnas, f"columnas exactas de ablacion.csv: {list(abl.columns)}")
check(exp["hash_particion"].nunique() == 1, "la partición es única en los 30 experimentos")
base = exp[exp["configuracion"] == "base"]
umbral = float(base["val_acc"].std(ddof=1))
check(abs(umbral - float(abl.loc[abl.variante == "base", "val_acc_std"].iloc[0])) < 5e-5,
      f"umbral de ruido coherente ({umbral:.6f})")
# supera_ruido recalculado con valores de experimentos
for _, fila in abl.iterrows():
    if fila["variante"] == "base":
        continue
    nombre = fila["variante"]
    delta = exp[exp.configuracion == nombre]["val_acc"].mean() - base["val_acc"].mean()
    esperado = "SI" if abs(delta) > umbral else "NO"
    check(esperado == fila["supera_ruido"], f"{nombre}: supera_ruido={fila['supera_ruido']} (Δ={delta:+.4f})")
# épocas esperadas en curvas
check(len(cur[cur.bloque == "ablacion"]) == 30 * exp.epocas_ejecutadas.iloc[0],
      f"curvas de ablación = 30 × {exp.epocas_ejecutadas.iloc[0]}")
check(set(cur.bloque) == {"ablacion", "capacidad", "kfold"}, f"bloques en curvas: {sorted(cur.bloque.unique())}")
# kfold pareado
for p in range(1, 6):
    sub = kf[kf.particion == p]
    check(len(sub) == 2 and sub.hash_particion.nunique() == 1, f"partición {p} pareada con el mismo hash")
check(kfr["victorias_a"].iloc[0] + kfr["victorias_b"].iloc[0] + kfr["empates"].iloc[0] == 5,
      "victorias y empates suman 5")

# PDF -----------------------------------------------------------------------
from pypdf import PdfReader
pdf = RAIZ / "memoria" / "informe.pdf"
reader = PdfReader(str(pdf))
check(len(reader.pages) <= 10, f"informe.pdf tiene {len(reader.pages)} páginas (≤ 10)")
texto = "\n".join((p.extract_text() or "") for p in reader.pages)
for token in ["*", "#", "`"]:
    check(token not in texto, f"sin restos de formato {token!r} en el PDF")
figs = [int(m.group(1)) for m in re.finditer(r"Figura\s+(\d+)\.", texto)]
check(figs == list(range(1, 11)), f"figuras numeradas 1..10 sin duplicados: {figs}")
imagenes = sum(len(p.images) for p in reader.pages)
check(imagenes >= 10, f"imágenes incrustadas en el PDF: {imagenes}")
tabs = [int(m.group(1)) for m in re.finditer(r"Tabla\s+(\d+)\.", texto)]
check(tabs == list(range(1, 5)), f"tablas numeradas 1..4: {tabs}")

# Nombres de fichero citados -------------------------------------------------
docs = [texto]
for ruta in [RAIZ / "memoria" / "hallazgos.md", RAIZ / "codigo" / "README.md"]:
    docs.append(ruta.read_text(encoding="utf-8"))
patron = re.compile(r"(?<![\w/])(?:[\w.-]+/)*[\w.-]+\.(?:csv|png|pdf|txt|py|md|ipynb)\b")
citados = {}
for doc in docs:
    for m in patron.finditer(doc):
        token = m.group(0)
        if token.startswith("http") or token.startswith("~"):
            continue
        citados[token] = citados.get(token, 0) + 1
faltan = []
for token in sorted(citados):
    if (RAIZ / token).exists():
        continue
    if list(RAIZ.rglob(Path(token).name)):
        continue
    faltan.append(token)
check(not faltan, f"todos los nombres citados existen: faltan {faltan}")
check((RAIZ / "codigo" / "requirements.txt").exists(), "requirements.txt existe")
md = RAIZ / "memoria" / "informe.md"
check(md.exists(), "informe.md existe")
if md.exists():
    texto_md = md.read_text(encoding="utf-8")
    enlaces = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", texto_md)
    check(len(enlaces) == 10, f"informe.md enlaza 10 figuras ({len(enlaces)})")
    rotos = [enlace for enlace in enlaces if not (md.parent / enlace).resolve().exists()]
    check(not rotos, f"enlaces de figuras de informe.md válidos: {rotos}")
    check("\n- •" not in texto_md, "informe.md no tiene viñetas duplicadas")
    check(texto_md.count("## ") >= 8, "informe.md conserva las secciones")

# Cifras de hallazgos --------------------------------------------------------
hallazgos = (RAIZ / "memoria" / "hallazgos.md").read_text(encoding="utf-8")
check(len(re.findall(r"^\d+\.\s+\*\*", hallazgos, flags=re.M)) == 5, "hallazgos.md tiene 5 afirmaciones")
numeros_csv = set()
for df in (exp, abl, cap, kf):
    for col in df.select_dtypes(include=[np.number]).columns:
        for v in df[col].dropna().to_numpy():
            for signo in ("", "+"):
                numeros_csv.add(f"{signo}{v:.4f}")
                numeros_csv.add(f"{v:+.4f}")
            numeros_csv.add(f"{v:.4f}".replace(".", ","))
            numeros_csv.add(f"{v:+.4f}".replace(".", ","))
numeros_csv.add(f"{umbral:.4f}")
numeros_csv.add(f"{umbral:.4f}".replace(".", ","))
# deltas y desviaciones calculadas, no almacenadas como celdas numéricas
b = exp[exp.configuracion == "base"]
for nombre in abl.variante:
    if nombre == "base":
        continue
    d = exp[exp.configuracion == nombre].val_acc.mean() - b.val_acc.mean()
    numeros_csv.add(f"{d:+.4f}")
    numeros_csv.add(f"{d:+.4f}".replace(".", ","))
    numeros_csv.add(f"{abl[abl.variante == nombre].val_acc_std.iloc[0]:+.4f}")
# extremos del barrido de capacidad
c = cap.set_index("ancho").val_acc_media
for d in (c.loc[1024] - c.loc[128], c.loc[1024] - c.loc[512]):
    numeros_csv.add(f"{d:+.4f}")
    numeros_csv.add(f"{d:+.4f}".replace(".", ","))
# resumen de la validación cruzada
for d in (kfr.diferencia_medias.iloc[0], kfr.std_diferencias_pareadas.iloc[0]):
    numeros_csv.add(f"{d:+.4f}")
    numeros_csv.add(f"{d:+.4f}".replace(".", ","))
citadas = set(re.findall(r"[-+]?\d+[.,]\d{4}", hallazgos))
normalizadas = set()
for n in citadas:
    normalizadas.add(n if "." in n else n.replace(",", "."))
no_encontradas = sorted(n for n in normalizadas if n.lstrip("+") not in {x.lstrip("+") for x in numeros_csv})
check(not no_encontradas, f"cifras de hallazgos rastreables a CSV: no encontradas {no_encontradas}")

print("\nRESULTADO:", "TODO OK" if not ERR else f"{len(ERR)} FALLOS")
sys.exit(1 if ERR else 0)
