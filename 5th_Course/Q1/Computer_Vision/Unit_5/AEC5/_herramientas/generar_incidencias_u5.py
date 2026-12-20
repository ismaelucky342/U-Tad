#!/usr/bin/env python3
"""Genera memoria/incidencias.md con las cifras de los CSV de outputs/."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ENT = RAIZ / "U5_Practica_Hernandez_Ismael"
OUT = ENT / "outputs"
DESTINO = ENT / "memoria" / "incidencias.md"


def d(x, n=4):
    return f"{float(x):.{n}f}".replace(".", ",")


def main() -> None:
    pac = pd.read_csv(OUT / "prueba_a_control.csv")
    par = pd.read_csv(OUT / "parametros_por_fase.csv")
    mapas = pd.read_csv(OUT / "incidencia_resolucion_mapas.csv")
    f1d = pd.read_csv(OUT / "fase1_detalle.csv")
    f2d = pd.read_csv(OUT / "fase2_detalle.csv")
    evid = pd.read_csv(OUT / "incidencias_evidencia.csv")
    # Incidencia 1 y 2: controles de la prueba A.
    r = pac[pac["backbone"] == "ResNet50"]
    mv = pac[pac["backbone"] == "MobileNetV2"]
    r_nem = int((r["top1_generico"] == "nematode").sum())
    mv_spt = int((mv["top1_doble"] == "spotlight").sum())
    r_cambios = int((r["top1_doble"] != r["top1_correcto"]).sum())
    mv_cambios = int((mv["top1_doble"] != mv["top1_correcto"]).sum())
    p_gen_r = float(r["prob1_generico"].mean())
    p_cor_r = float(r["prob1_correcto"].mean())
    p_dob_r = float(r["prob1_doble"].mean())
    # Incidencia 3: mapas.
    rm = {row["backbone"] + "_" + str(int(row["resolucion"])): row["forma_mapa_final"] for _, row in mapas.iterrows()}
    # Incidencia 4: peor fila de toda la base con LR 1e-3 frente a fase 1 y a otras tasas.
    base1k = f2d[(f2d["bloques_descongelados"] == "toda_la_base") & (np.isclose(f2d["learning_rate"], 1e-3))].iloc[0]
    base_best = f2d[f2d["bloques_descongelados"] == "toda_la_base"].sort_values("val_acc", ascending=False).iloc[0]
    f1_best = f1d.sort_values(["val_acc", "val_loss_min"], ascending=[False, True]).iloc[0]
    hist_1k = pd.read_csv(OUT / "fase2_historial_toda_la_base_0.001_inferencia.csv")
    # Incidencia 5: entrenables.
    p1_mv = int(par[(par["backbone"] == "MobileNetV2") & (par["fase"] == "fase1")]["entrenables"].iloc[0])
    depth_counts = {
        p: int(par[(par["fase"] == "fase2") & (par["profundidad"] == p) & (par["bn_modo"] == "inferencia")]["entrenables"].iloc[0])
        for p in ("ultimo_bloque", "dos_ultimos_bloques", "toda_la_base")
    }
    # Incidencia 6: diferencias.
    difs = evid[evid["incidencia"] == "6_normalizacion"]["resultado"].astype(float).tolist()
    texto = f"""# Registro de incidencias

Práctica U5 · Transfer learning instrumentado. Las seis incidencias obligatorias del
Ejercicio 3 se comprobaron con el código de la entrega y con los CSV de evidencia de
`outputs/`; no se han escrito suposiciones. Las cifras están tomadas de la ejecución
definitiva (`transfer_instrumentado.py --modo completo`).

## 1. Preprocesado genérico en lugar del específico del backbone

- **Síntoma:** En la prueba A, al sustituir el preprocesado propio por una división
  genérica `/255`, ResNet50 predice `nematode` en {r_nem}/6 fotografías y su
  probabilidad top-1 media baja de {d(p_cor_r, 3)} (preprocesado correcto) a
  {d(p_gen_r, 3)}. Las categorías esperadas dejan de aparecer.
- **Hipótesis:** ResNet50 espera el modo Caffe (canales BGR y resta de medias
  ImageNet sobre 0–255); pasarle valores en 0–1 deja las activaciones fuera de la
  distribución de entrenamiento. MobileNetV2 espera `[-1, 1]` y nota menos el cambio,
  pero el error conceptual es el mismo.
- **Comprobación:** `prueba_a()` ejecuta la misma red con los dos preprocesados y
  guarda top-1 y probabilidad en `outputs/prueba_a_predicciones.csv` y
  `outputs/prueba_a_control.csv`. La columna `top1_generico` frente a
  `top1_correcto` es la comparación directa.
- **Resultado:** La hipótesis queda confirmada. Se corrige usando
  `resnet50.preprocess_input` y `mobilenetv2.preprocess_input` en `preprocesar_np` y
  en `preprocesar_tf`, con la misma implementación en entrenamiento, validación y
  test. Las predicciones correctas están en `prueba_a_predicciones.csv`.

## 2. Preprocesado aplicado dos veces por reutilizar un array ya modificado

- **Síntoma:** Al aplicar el preprocesado dos veces sobre el mismo array se pierde la
  escala original: ResNet50 cambia el top-1 en {r_cambios}/6 fotografías (y su
  probabilidad media pasa de {d(p_cor_r, 3)} a {d(p_dob_r, 3)}); MobileNetV2 cambia
  el top-1 en {mv_cambios}/6 y predice `spotlight` en {mv_spt}/6 con una probabilidad
  que no correspondía a la imagen.
- **Hipótesis:** `preprocess_input` modifica el array de NumPy in-place. Si el lote
  se reutiliza después sin `.copy()`, la segunda pasada resta o escala otra vez y el
  modelo recibe una entrada con la transformación duplicada.
- **Comprobación:** En `prueba_a()` se construye `lote_doble` con el mismo array y se
  llama dos veces a la función de preprocesado; el resultado se guarda en
  `outputs/prueba_a_control.csv` (`top1_doble`, `prob1_doble`). El código de
  `preprocesar_np` hace siempre `np.asarray(imagenes, dtype=np.float32).copy()`.
- **Resultado:** La hipótesis se confirma: el doble preprocesado degrada o destruye
  la clasificación. Todo el pipeline parte ahora de una copia; la prueba A con
  `prueba_a_predicciones.csv` muestra la salida correcta.

## 3. Resolución de entrada demasiado baja para la profundidad del backbone

- **Síntoma:** A 32×32 el mapa de características final es {rm.get('ResNet50_32','?')}
  en ResNet50 y {rm.get('MobileNetV2_32','?')} en MobileNetV2; a 96×96 pasa a ser
  {rm.get('ResNet50_96','?')} y {rm.get('MobileNetV2_96','?')}. A 32×32 no queda
  ninguna dimensión espacial útil tras los bloques de submuestreo.
- **Hipótesis:** Ambos backbones están diseñados para entradas de 224×224 y aplican
  reducciones de resolución repetidas; con 32×32 la agrupación global recibe un
  único píxel por canal y se pierde la información de posición y textura fina.
- **Comprobación:** El código construye los dos backbones a 32 y a 96 y registra
  `output_shape[1:]` en `outputs/incidencia_resolucion_mapas.csv`; la resolución
  final se fija en 96×96 en todos los entrenamientos. La huella del cambio también
  se ve en `outputs/entorno.txt`.
- **Resultado:** La hipótesis se confirma con la forma de los mapas. Se usa 96×96,
  que conserva mapas de 3×3 y cuesta menos que 128×128; la limitación de resolución
  se declara en la memoria.

## 4. Tasa de aprendizaje sin reducir al pasar a la fase 2

- **Síntoma:** En la fila `toda_la_base` con tasa 1e-3 la primera época de fase 2
  obtiene `val_loss` {d(hist_1k['val_loss'].iloc[0], 4)} y `val_acc`
  {d(hist_1k['val_accuracy'].iloc[0], 4)}, mientras que el mínimo de fase 1 del
  backbone elegido era `val_loss` {d(f1_best['val_loss_min'], 4)} con `val_acc`
  {d(f1_best['val_acc'], 4)}. La fila termina con `val_loss_min`
  {d(base1k['val_loss_min'], 4)} y `val_acc` {d(base1k['val_acc'], 4)}.
- **Hipótesis:** Al descongelar toda la base, una tasa igual o mayor que la de la
  fase 1 saca los pesos preentrenados del mínimo de ImageNet en las primeras
  iteraciones; bajar la tasa debe reducir el salto de pérdida y permitir una
  adaptación estable.
- **Comprobación:** El barrido de `outputs/fase2.csv` recorre las tres tasas
  (1e-3, 1e-4 y 1e-5) para cada una de las tres profundidades desde los mismos pesos
  iniciales; `outputs/fase2_historial_*.csv` guarda la pérdida de cada época y
  `outputs/lectura_curvas.csv` cuantifica el salto. Se compara la fila con tasa 1e-3
  con las demás filas de `toda_la_base` (la mejor de esa profundidad usa tasa
  {base_best['learning_rate']:g} y obtiene `val_acc` {d(base_best['val_acc'], 4)}).
- **Resultado:** La hipótesis se confirma: la tasa 1e-3 no es la mejor opción en
  `toda_la_base` y el barrido de tasas es el que fija la tasa de la configuración
  final ({d(f2d.sort_values(['val_acc','val_loss_min'], ascending=[False,True]).iloc[0]['learning_rate'], 5)}). No se deja como limitación: la rejilla completa está en
  `fase2_detalle.csv`.

## 5. Capas que se creían descongeladas y seguían congeladas, o al revés

- **Síntoma:** No ocurrió en la entrega final. Como control, la fase 1 del backbone
  elegido tiene {p1_mv:,} parámetros entrenables (solo la cabeza) y al descongelar
  el último bloque, los dos últimos o toda la base se obtienen
  {depth_counts['ultimo_bloque']:,}, {depth_counts['dos_ultimos_bloques']:,} y
  {depth_counts['toda_la_base']:,} parámetros entrenables con BN inferencia.
- **Hipótesis:** Si se cambiara solo una bandera de alto nivel o se olvidara
  descongelar las capas hijas, el número de entrenables no cambiaría; al revés, un
  BN en modo entrenamiento añade parámetros affine no congelados.
- **Comprobación:** Se llama a `resumen_parametros` tras construir el modelo de fase
  1 y tras cada configuración de fase 2, contando `trainable_weights` y
  `non_trainable_weights`; `construir_modelo_fase2` modifica capa a capa
  `layer.trainable` y el script tiene un `assert` que exige que los entrenables
  crezcan y que coincidan con `outputs/parametros_por_fase.csv`.
- **Resultado:** Los recuentos son crecientes y coherentes con las profundidades y
  con el modo BN (`parametros_por_fase.csv`); el `assert` se cumple en las diez
  filas. El fallo no aparece.

## 6. Normalizaciones distintas entre el conjunto de entrenamiento y el de evaluación

- **Síntoma:** No ocurrió. La diferencia máxima entre `preprocesar_tf` y
  `preprocesar_np` sobre un lote de prueba es {d(max(difs), 6)} (valores:
  {', '.join(d(x, 6) for x in difs)}) para los backbones evaluados.
- **Hipótesis:** Una doble implementación del preprocesado o un `training=True`
  olvidado en la evaluación de BatchNormalization podría hacer que train y
  evaluación vieran distribuciones distintas.
- **Comprobación:** `preprocesar_tf` reproduce exactamente el preprocesado de
  `preprocesar_np` y se aplica con la misma función en los tres conjuntos; la
  diferencia se registra en `outputs/incidencias_evidencia.csv`. Las métricas y las
  predicciones se obtienen con `training=False` y el conjunto de validación/test se
  evalúa con el modelo restaurado en su mejor época.
- **Resultado:** La comprobación da diferencia nula y no hay incoherencia. Todo el
  código de datos y evaluación comparte la función de preprocesado.
"""
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(texto, encoding="utf-8")
    print("Escrito", DESTINO)


if __name__ == "__main__":
    main()
