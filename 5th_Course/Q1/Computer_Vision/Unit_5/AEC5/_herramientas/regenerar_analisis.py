#!/usr/bin/env python3
"""Regenera análisis, figuras y errores desde la caché de la mejor configuración.

Herramienta interna de trabajo: sirve para actualizar las causas asignadas a mano
en la galería sin repetir el entrenamiento. El script entregable sigue siendo
`codigo/transfer_instrumentado.py --modo completo`, que con las causas ya
incorporadas en el código produce exactamente estos mismos ficheros.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "U5_Practica_Hernandez_Ismael" / "codigo"))
import transfer_instrumentado as m  # noqa: E402

m.configurar_entorno("completo")
datos = m.cargar_datos()
con_payload = np.load(m.CACHE / "best_payload.npz")
probs_test = con_payload["probs_test"]
probs_val = con_payload["probs_val"]
y_test = con_payload["y_test"]
y_val = con_payload["y_val"]
info = json.loads((m.CACHE / "best_info.json").read_text(encoding="utf-8"))
curvas = pd.read_csv(m.SALIDA / "curvas.csv")
f1_det = pd.read_csv(m.SALIDA / "fase1_detalle.csv")
f2_det = pd.read_csv(m.SALIDA / "fase2_detalle.csv")

m_met, matriz_larga, errores, cm_dict, ranking = m.analizar_errores(
    y_test, probs_test, datos["x_test"], n_galeria=12
)
pd.DataFrame(
    [
        {"metrica": "exactitud", "valor": m_met["accuracy"]},
        {"metrica": "f1_macro", "valor": m_met["f1_macro"]},
        {"metrica": "f1_ponderado", "valor": m_met["f1_ponderado"]},
    ]
).to_csv(m.SALIDA / "metricas_best.csv", index=False)
pd.DataFrame(
    {
        "clase": m.CLASES,
        "precision": m_met["precision"],
        "recall": m_met["recall"],
        "f1": m_met["f1"],
        "soporte": m_met["soporte"],
    }
).to_csv(m.SALIDA / "f1_por_clase.csv", index=False)
matriz_larga.to_csv(m.SALIDA / "matriz_confusion.csv", index=False)
ranking.to_csv(m.SALIDA / "ranking_confusiones.csv", index=False)
errores.to_csv(m.SALIDA / "errores.csv", index=False)
m.figura_matriz(cm_dict["cm_norm"])
m.figura_galeria(datos["x_test"], y_test, probs_test, errores)

lectura = m.lectura_de_curvas(
    curvas,
    fase1_opt=int(info["epoca_optima_f1"]),
    fase2_opt=int(info["epoca_optima_f2"]),
    fase1_test_acc=float(info["test_acc_f1"]),
    fase2_test_acc=float(info["test_acc_f2"]),
    tiempo_f1=float(info["tiempo_f1_s"]),
    tiempo_f2=float(info["tiempo_f2_s"]),
    val_acc_f1_opt=float(info["val_acc_f1"]),
    val_acc_f2_opt=float(info["val_acc_f2"]),
)
lectura.update(
    {
        "backbone": info["backbone"],
        "bloques_descongelados": info["bloques_descongelados"],
        "learning_rate": float(info["learning_rate"]),
        "bn_modo": info["bn_modo"],
    }
)
pd.DataFrame(
    [{"cifra": k, "valor": v} for k, v in lectura.items() if not isinstance(v, str)]
).to_csv(m.SALIDA / "lectura_curvas.csv", index=False)
m.figura_curvas(curvas, lectura)
print("Análisis regenerado. Errores:")
print(errores[["indice_test", "clase_real", "clase_predicha", "confianza", "causa"]].to_string(index=False))
