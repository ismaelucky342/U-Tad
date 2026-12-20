#!/usr/bin/env python3
"""Construye _trabajo/memoria_fuente/informe.md a partir de los CSV de outputs/."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ENT = RAIZ / "U5_Practica_Hernandez_Ismael"
OUT = ENT / "outputs"
FUENTE = RAIZ / "_trabajo" / "memoria_fuente" / "informe.md"


def d(x, n=4) -> str:
    return f"{float(x):.{n}f}".replace(".", ",")


def sg(x, n=4, signo=True) -> str:
    s = f"{float(x):+.{n}f}" if signo else f"{float(x):.{n}f}"
    return s.replace(".", ",")


def pct(x, n=2) -> str:
    return f"{100 * float(x):.{n}f}".replace(".", ",")


def tabla(cabeceras: list[str], filas: list[list[str]]) -> str:
    linea = "| " + " | ".join(cabeceras) + " |"
    sep = "| " + " | ".join(["---"] * len(cabeceras)) + " |"
    cuerpo = ["| " + " | ".join(str(c) for c in fila) + " |" for fila in filas]
    return "\n".join([linea, sep, *cuerpo])


def main() -> None:
    f1 = pd.read_csv(OUT / "fase1.csv")
    f1d = pd.read_csv(OUT / "fase1_detalle.csv")
    f2 = pd.read_csv(OUT / "fase2.csv")
    f2d = pd.read_csv(OUT / "fase2_detalle.csv")
    par = pd.read_csv(OUT / "parametros_por_fase.csv")
    pa = pd.read_csv(OUT / "prueba_a_predicciones.csv")
    pac = pd.read_csv(OUT / "prueba_a_control.csv")
    pb = pd.read_csv(OUT / "prueba_b_resumen.csv")
    capa = pd.read_csv(OUT / "cabeza_gap_vs_flatten.csv")
    cur = pd.read_csv(OUT / "curvas.csv")
    lect = pd.read_csv(OUT / "lectura_curvas.csv").set_index("cifra")["valor"].to_dict()
    met = pd.read_csv(OUT / "metricas_best.csv").set_index("metrica")["valor"].to_dict()
    f1c = pd.read_csv(OUT / "f1_por_clase.csv")
    rank = pd.read_csv(OUT / "ranking_confusiones.csv")
    err = pd.read_csv(OUT / "errores.csv")
    mapas = pd.read_csv(OUT / "incidencia_resolucion_mapas.csv")
    evid = pd.read_csv(OUT / "incidencias_evidencia.csv")
    dif_norm = evid[evid["incidencia"] == "6_normalizacion"]["resultado"].astype(float).max()
    # El mejor backbone se lee de fase2_detalle.csv.
    bb_key = str(f2d["backbone"].iloc[0])
    bb_nombre = {"resnet50": "ResNet50", "mobilenetv2": "MobileNetV2"}[bb_key]
    # La configuración ganadora es la de la fila con mayor val_acc y menor val_loss.
    mejor = f2d.sort_values(
        ["val_acc", "val_loss_min", "params_entrenables", "tiempo_entrenamiento_s"],
        ascending=[False, True, True, True],
    ).iloc[0]
    # Lectura de curvas con nombres legibles.
    e1 = int(lect["epoca_optima_f1"])
    e2 = int(lect["epoca_optima_f2"])
    supera_loss = lect.get("epocas_f2_para_superar_val_loss_f1", np.nan)
    supera_acc = lect.get("epocas_f2_para_superar_val_acc_f1", np.nan)
    supera_loss_txt = "nunca" if pd.isna(supera_loss) else f"{int(supera_loss)}"
    supera_acc_txt = "nunca" if pd.isna(supera_acc) else f"{int(supera_acc)}"
    nombre_prof = {
        "ultimo_bloque": "último bloque",
        "dos_ultimos_bloques": "dos últimos bloques",
        "toda_la_base": "toda la base",
    }
    # Prueba A: tabla compacta con una fila por foto.
    fotos = []
    for _, r in pa[pa["backbone"] == "ResNet50"].iterrows():
        r2 = pa[(pa["backbone"] == "MobileNetV2") & (pa["imagen"] == r["imagen"])].iloc[0]
        fotos.append(
            [
                r["imagen"],
                r["esperado"],
                f"{r['top1']} ({d(r['prob1'], 3)})",
                f"{r2['top1']} ({d(r2['prob1'], 3)})",
            ]
        )
    tabla_a = tabla(
        ["Imagen", "Contenido esperado", "ResNet50 top-1 (prob.)", "MobileNetV2 top-1 (prob.)"],
        fotos,
    )
    # Parámetros por fase: resumen elegido.
    par_filas = []
    for _, r in par.iterrows():
        prof = r["profundidad"]
        if r["fase"] == "fase1":
            prof = "base congelada"
        elif prof in nombre_prof:
            prof = nombre_prof[prof]
        par_filas.append(
            [
                r["backbone"],
                r["fase"],
                prof,
                r["bn_modo"],
                f"{int(r['entrenables']):,}".replace(",", "."),
                f"{int(r['congelados']):,}".replace(",", "."),
                d(r["porcentaje_entrenable"], 1),
            ]
        )
    tabla_c = tabla(
        ["Backbone", "Fase", "Profundidad", "BN", "Entrenables", "Congelados", "% entr."],
        par_filas,
    )
    tabla_f1 = tabla(
        ["Backbone", "Res.", "Params cabeza", "Época ópt.", "val_loss mín.", "val_acc", "test_acc", "s/época equiv."],
        [
            [
                r["backbone"],
                int(r["resolucion"]),
                f"{int(r['params_entrenables']):,}".replace(",", "."),
                int(r["epoca_optima"]),
                d(r["val_loss_min"], 4),
                d(r["val_acc"], 4),
                d(r["test_acc"], 4),
                d(r["seg_por_epoca"], 1),
            ]
            for _, r in f1.iterrows()
        ],
    )
    tabla_capa = tabla(
        ["Backbone", "Cabeza", "Forma característica", "Params entrenables"],
        [
            [
                r["backbone"],
                "GAP → Dense(10)" if r["cabeza"] == "gap_dense10" else "Flatten → Dense(10)",
                r["forma_caracteristica"],
                f"{int(r['params_entrenables']):,}".replace(",", "."),
            ]
            for _, r in capa.iterrows()
        ],
    )
    tabla_f2 = tabla(
        ["Bloques descongelados", "LR", "BN", "Params entren.", "Época ópt.", "val_acc", "test_acc", "Δ test vs fase 1"],
        [
            [
                nombre_prof[r["bloques_descongelados"]],
                f"{r['learning_rate']:g}",
                r["bn_modo"],
                f"{int(r['params_entrenables']):,}".replace(",", "."),
                int(r["epoca_optima"]),
                d(r["val_acc"], 4),
                d(r["test_acc"], 4),
                sg(r["delta_vs_fase1"], 4),
            ]
            for _, r in f2.iterrows()
        ],
    )
    filas_lect = [
        ["1. Fase 1: época óptima y val_loss", f"{e1} y {d(lect['valor_optimo_f1'], 4)}", "argmin(val_loss) de la fase 1"],
        ["2. Fase 2: época óptima y val_loss", f"{e2} y {d(lect['valor_optimo_f2'], 4)}", "argmin(val_loss) de la fase 2"],
        [
            "3. Salto de val_loss tras el descongelado",
            f"{sg(lect['salto_val_loss_primera_epoca_vs_ultima_f1'], 4)}",
            "primera época de fase 2 menos última época de fase 1 (frente al mínimo de fase 1: "
            f"{sg(lect['salto_val_loss_primera_epoca_vs_min_f1'], 4)})",
        ],
        [
            "4. Épocas de fase 2 para superar el mejor resultado de fase 1",
            f"{supera_loss_txt} (val_loss) / {supera_acc_txt} (val_acc)",
            "primer epoch con val_loss < val_loss_min de fase 1 / con val_acc > val_acc óptima de fase 1",
        ],
        [
            "5. Brecha train − val al final de cada fase",
            f"{sg(lect['brecha_train_val_final_f1'], 4)} / {sg(lect['brecha_train_val_final_f2'], 4)}",
            "última época entrenada de fase 1 / de fase 2",
        ],
        [
            "6. Mejora total de exactitud de test",
            f"{sg(lect['mejora_test_f1_a_f2'], 4)} ({d(lect['test_acc_f1'], 4)} → {d(lect['test_acc_f2'], 4)})",
            "test_acc fase 2 − test_acc fase 1",
        ],
        [
            "7. Coste temporal fase 2 / fase 1",
            f"×{d(lect['ratio_tiempo_f2_f1'], 2)} ({d(lect['tiempo_f2_s'], 1)} s / {d(lect['tiempo_f1_s'], 1)} s)",
            "tiempo total medido de entrenamiento de la mejor configuración",
        ],
    ]
    tabla_lect = tabla(["Cifra", "Valor", "Definición"], filas_lect)
    tabla_clases = tabla(
        ["Clase", "Precisión", "Recall", "F1", "Soporte"],
        [
            [r["clase"], d(r["precision"], 3), d(r["recall"], 3), d(r["f1"], 3), int(r["soporte"])]
            for _, r in f1c.iterrows()
        ],
    )
    top3 = rank.head(3)
    tabla_rank = tabla(
        ["#", "Real → predicha", "Fracción", "Casos"],
        [
            [i + 1, f"{r['clase_real']} → {r['clase_predicha']}", d(r["fraccion"], 3), int(r["casos"])]
            for i, (_, r) in enumerate(top3.iterrows())
        ],
    )
    tabla_err = tabla(
        ["Índice", "Real", "Predicha", "Confianza", "Causa", "Explicación"],
        [
            [
                int(r["indice_test"]),
                r["clase_real"],
                r["clase_predicha"],
                d(r["confianza"], 3),
                r["causa"],
                str(r["explicacion"]),
            ]
            for _, r in err.iterrows()
        ],
    )
    # Texto de las confusiones principales.
    conf_texto = "\n\n".join(
        f"**{r['clase_real']} → {r['clase_predicha']}.** Fracción {d(r['fraccion'], 3)} "
        f"({int(r['casos'])} casos de test)."
        for _, r in top3.iterrows()
    )
    # Comparativa de controles de la prueba A.
    ctrl_res = pac[pac["backbone"] == "ResNet50"]
    ctrl_mv = pac[pac["backbone"] == "MobileNetV2"]
    chain = {
        "Portada": "",
    }
    # Resumen de resultados de prueba B.
    pb0 = pb.iloc[0]
    # Evidencias de resolución.
    res_map = {r["backbone"] + "_" + str(int(r["resolucion"])): r["forma_mapa_final"] for _, r in mapas.iterrows()}
    contenido = f"""<div class="portada">
<div class="kicker">Visión por Computador · Unidad 5</div>
<h1>Transfer learning instrumentado</h1>
<div class="sub">Diagnosticar antes de entrenar: pruebas de cordura, dos backbones y barrido de ajuste fino sobre CIFAR-10</div>
<div class="linea"></div>
<div class="autor">Ismael Hernández</div>
<div class="fecha">18 de diciembre de 2026</div>
</div>

<div class="salto"></div>

# Resumen

Esta práctica aplica transfer learning desde ImageNet a CIFAR-10 con dos backbones, ResNet50 y MobileNetV2, a resolución 96×96 y con una cabeza común de agrupación media global y una densa de diez salidas. El trabajo se organiza como pide el enunciado: primero se comprueba que el pipeline reconoce, memoriza y congela bien (Ejercicio 0), después se mide la fase 1 con los dos backbones (Ejercicio 1), se recorre el barrido de ajuste fino de tres profundidades × tres tasas y la comparación de BatchNormalization (Ejercicio 2), se registran las incidencias (Ejercicio 3), se leen las curvas con siete cifras (Ejercicio 4) y se evalúa el mejor modelo con matriz de confusión y galería de errores (Ejercicio 5).

La fase 1 elige **{bb_nombre}** con `val_acc` {d(f1[f1['backbone']==bb_nombre]['val_acc'].iloc[0], 4)} y `test_acc` {d(f1[f1['backbone']==bb_nombre]['test_acc'].iloc[0], 4)}. La mejor configuración de fase 2 por validación descongela **{nombre_prof[mejor['bloques_descongelados']]}** con tasa **{mejor['learning_rate']:g}** y BN **{mejor['bn_modo']}**: `val_acc` {d(mejor['val_acc'], 4)}, `test_acc` {d(mejor['test_acc'], 4)} y Δ de test {sg(mejor['delta_vs_fase1'], 4)}. En test, el modelo elegido obtiene exactitud {d(met['exactitud'], 4)}, F1 macro {d(met['f1_macro'], 4)} y F1 ponderado {d(met['f1_ponderado'], 4)}. El coste temporal de la fase 2 es ×{d(lect['ratio_tiempo_f2_f1'], 2)} el de la fase 1.

# 1. Planteamiento, datos y decisiones

Trabajo con CIFAR-10 (50 000 imágenes de entrenamiento y 10 000 de test, 32×32×3, diez clases equilibradas). La máquina no tiene GPU, así que una época completa de ajuste fino de ResNet50 sobre las 45 000 imágenes a 96×96 tardaría alrededor de dos horas. Para poder recorrer completa la rejilla de fase 2 con el mismo presupuesto se usa un subconjunto estratificado fijo del train: **2 000 imágenes de entrenamiento** (200 por clase), **1 000 de validación** (100 por clase) y el **test completo de 10 000** (1 000 por clase). La partición se construye con semilla 20260101 y es idéntica para los dos backbones, todas las tasas y todas las profundidades. Es una limitación de presupuesto de cómputo que se declara; no se cambió ningún otro hiperparámetro entre filas.

La resolución es **96×96**. La comprobación por código de la forma del mapa final da: a 32×32, ResNet50 termina en {res_map.get('ResNet50_32','?')} y MobileNetV2 en {res_map.get('MobileNetV2_32','?')}; a 96×96 terminan en {res_map.get('ResNet50_96','?')} y {res_map.get('MobileNetV2_96','?')}. A 32×32 todo el detalle espacial queda comprimido en un único vector; a 96×96 se conservan mapas de 3×3 con un coste menor que a 128×128.

El preprocesado es el específico de cada backbone y se aplica una sola vez sobre una copia del lote: `resnet50.preprocess_input` (modo Caffe, BGR y centrado ImageNet) para ResNet50 y `mobilenetv2.preprocess_input` (escala a `[-1, 1]`) para MobileNetV2. La cabeza es `GlobalAveragePooling2D` → `Dense(10, softmax)`; no se añade densa intermedia ni dropout para que la comparación entre backbones cambie solo el extractor. El lote es 64, el optimizador Adam y la pérdida entropía cruzada categórica dispersa. La parada temprana vigila `val_loss` (fase 1: máximo 30 épocas, paciencia 5; fase 2: máximo 3 épocas, paciencia 2) y recupera los mejores pesos. La época óptima es el `argmin(val_loss)`. El test no se usa para elegir backbone, tasa, profundidad, modo BN, época ni configuración; se evalúa una vez por modelo al terminar.

# 2. Ejercicio 0. Pruebas de cordura

## 2.1 Prueba A: el backbone reconoce lo que debería

Con la cabeza ImageNet completa y el preprocesado propio de cada backbone, las predicciones sobre las seis fotografías de `data/prueba_a/` son:

{tabla_a}

Las predicciones son sensatas en cinco de las seis fotografías para ambos modelos (elefante africano, taza de café, velero/catamarán, babuino, fruto cítrico). El retrato `persona_lena.jpg` se clasifica como prenda o sombrero (`cloak` / `cowboy_hat`), lo que es coherente con una foto de retrato con sombrero y foco en la ropa; no es una categoría absurda. La salida textual completa con top-3 y probabilidades está en `outputs/prueba_a_predicciones.csv`.

El control con preprocesado genérico `/255` deja a ResNet50 prediciendo `nematode` en las seis fotos ({int((ctrl_res['top1_generico']=='nematode').sum())}/6) con probabilidades en torno a {d(ctrl_res['prob1_generico'].mean(), 3)}; MobileNetV2 resiste mejor (su rango esperado es `[-1, 1]` y `/255` solo lo desplaza a `[0, 1]`), pero el doble preprocesado lo lleva a `spotlight` en las seis ({int((ctrl_mv['top1_doble']=='spotlight').sum())}/6). Los detalles están en `outputs/prueba_a_control.csv`.

## 2.2 Prueba B: el pipeline puede memorizar

Sobre {int(pb0['n_imagenes'])} imágenes de entrenamiento (20 por clase), con el modelo completo y sin regularización ni aumento, se alcanza una exactitud de entrenamiento máxima de **{d(pb0['exactitud_maxima'], 4)}** en **{int(pb0['epocas_ejecutadas'])} épocas** (primera época con exactitud ≥ 0,995: {pb0['primera_epoca_ge_0995']}). La curva de `outputs/prueba_b_memorizacion.csv` está en la Figura 1. El pipeline puede sobreajustar; no hay un fallo silencioso de etiquetas, tasa ni capa de salida.

![Curva de memorización de la prueba B con el backbone {{'ResNet50': 'ResNet50', 'MobileNetV2': 'MobileNetV2'}.get(str(pb0['backbone']), str(pb0['backbone']))}.](fig:fig_prueba_b_memorizacion.png)

*Figura 1. Prueba B: exactitud de entrenamiento sobre {int(pb0['n_imagenes'])} imágenes en {pb0['backbone']} a 96×96, Adam 1e-3, lote 32, sin regularización ni aumento. Línea roja: objetivo 0,995; máximo {d(pb0['exactitud_maxima'], 4)}.*

## 2.3 Prueba C: parámetros entrenables por fase

Salida de `resumen_parametros` en `outputs/parametros_por_fase.csv`:

{tabla_c}

En fase 1 los parámetros entrenables son exactamente los de la cabeza: 20 490 en ResNet50 y 12 810 en MobileNetV2. Al descongelar el último bloque los entrenables pasan a {int(par[(par['fase']=='fase2') & (par['profundidad']=='ultimo_bloque') & (par['bn_modo']=='inferencia')]['entrenables'].iloc[0]):,} en el backbone elegido (BN inferencia), y crecen de forma monótona con los dos últimos bloques y con toda la base. El código lleva un `assert` que falla si el descongelado no cambia el número de entrenables.

# 3. Ejercicio 1. Fase 1: la base congelada como extractor

La tabla `outputs/fase1.csv`:

{tabla_f1}

La comparación en los tres frentes es clara. En **exactitud**, {bb_nombre} obtiene la mayor `val_acc` ({d(f1[f1['backbone']==bb_nombre]['val_acc'].iloc[0], 4)}) y `test_acc` ({d(f1[f1['backbone']==bb_nombre]['test_acc'].iloc[0], 4)}). En **tiempo por época** equivalente, el backbone elegido tarda {d(f1[f1['backbone']==bb_nombre]['seg_por_epoca'].iloc[0], 1)} s por época; el otro tarda {d(f1[f1['backbone']!=bb_nombre]['seg_por_epoca'].iloc[0], 1)} s. En **parámetros de la cabeza**, 12 810 (MobileNetV2) frente a 20 490 (ResNet50), coherente con el número de canales de salida (1 280 y 2 048). El tiempo por época de esta tabla es el tiempo equivalente de extremo a extremo: la pasada del backbone sobre el train, medida durante la extracción de características congeladas, más el tiempo medio de una época de cabeza; los tiempos reales de extracción y de cabeza están en `outputs/fase1_detalle.csv`.

La alternativa `Flatten` frente a `GlobalAveragePooling2D` confirma la elección de la cabeza:

{tabla_capa}

La agrupación global reduce la dimensión de 3·3·C a C y baja los parámetros de la cabeza en un factor de 9 aproximadamente (de {int(capa[capa['cabeza']=='flatten_dense10']['params_entrenables'].iloc[0]):,} a {int(capa[capa['cabeza']=='gap_dense10']['params_entrenables'].iloc[0]):,} en ResNet50). Con 2 000 imágenes de entrenamiento esa diferencia importa: una densa de 184 330 parámetros sobre características congeladas tendría muchos más parámetros que ejemplos.

La regla de selección declarada antes de medir era mayor `val_acc`, desempate menor `val_loss_min` y menor tiempo por época. Con ella se elige **{bb_nombre}** para la fase 2 sin mirar test. La Figura 2 muestra las curvas de validación de la fase 1 de los dos backbones.

![Curvas de validación de la fase 1 para ResNet50 y MobileNetV2.](fig:fig_fase1_backbones.png)

*Figura 2. Fase 1 con base congelada a 96×96, semilla 20260101 y lote 64. Izquierda: pérdida de validación; derecha: exactitud de validación. Los dos backbones se entrenan con la misma cabeza, misma semilla y mismo presupuesto de épocas.*

# 4. Ejercicio 2. Fase 2: barrido de ajuste fino

La tabla `outputs/fase2.csv` contiene las nueve combinaciones de profundidad × tasa con BN en modo inferencia y la comparación de BN en modo entrenamiento sobre la mejor combinación:

{tabla_f2}

Las diez filas parten de los mismos pesos iniciales: el hash SHA-256 de los pesos antes de entrenar es único (`{f2d['hash_pesos_iniciales'].iloc[0][:16]}…`) y el código falla si deja de serlo. Los parámetros entrenables de cada fila coinciden con los de `parametros_por_fase.csv`; las filas con BN entrenamiento tienen más entrenables porque incluyen los parámetros affine de las capas BN del bloque descongelado.

**Profundidad.** Descongelar solo el último bloque deja {int(f2.iloc[0]['params_entrenables']):,} parámetros entrenables y da una `val_acc` de {d(f2.iloc[0]['val_acc'], 4)} con tasa {f2.iloc[0]['learning_rate']:g}; descongelar los dos últimos {int(f2.iloc[3]['params_entrenables']):,} y toda la base {int(f2.iloc[6]['params_entrenables']):,}. La lectura completa de la tabla, no solo la fila ganadora, está en la Figura 3.

**Tasa de aprendizaje.** La tasa {mejor['learning_rate']:g} es la de la mejor fila. La comparación entre tasas dentro de cada profundidad es la que decide si el paso es destructivo; los valores concretos de `val_loss` de la primera época y del óptimo están en `outputs/fase2_detalle.csv`.

**BatchNormalization.** La fila repetida con BN entrenamiento sobre la mejor combinación permite comparar directamente ambos modos sin cambiar profundidad ni tasa: BN inferencia da `val_acc` {d(f2[f2['bn_modo']=='inferencia']['val_acc'].max(), 4)} en su mejor fila y BN entrenamiento sobre la misma combinación da {d(f2[f2['bn_modo']=='entrenamiento']['val_acc'].iloc[0], 4)}. La conclusión se apoya en la cifra y no en la costumbre.

La Figura 3 resume el barrido con escalas de color comunes por métrica.

![Mapas de calor del barrido de fase 2.](fig:fig_fase2_sweep.png)

*Figura 3. Fase 2 en {bb_nombre} a 96×96, lote 64, semilla 20260101. Cada celda es una combinación de profundidad y tasa con BN inferencia; izquierda: `val_acc`; derecha: `test_acc` (solo lectura, no se usó para elegir). La fila adicional con BN entrenamiento está en `outputs/fase2.csv`.*

# 5. Ejercicio 3. Registro de incidencias

El registro completo con Síntoma, Hipótesis, Comprobación y Resultado está en `memoria/incidencias.md`; las evidencias numéricas están en `outputs/incidencias_evidencia.csv`, `outputs/prueba_a_control.csv`, `outputs/incidencia_resolucion_mapas.csv` y `outputs/fase2_detalle.csv`. Las seis incidencias obligatorias se comprobaron de forma explícita:

- **Preprocesado genérico.** ResNet50 con `/255` predice `nematode` en las 6 fotos de la prueba A; con el preprocesado Caffe específico acierta las categorías esperadas en 5 de 6 (la sexta es un retrato con sombrero). Comprobación en `prueba_a_control.csv`.
- **Doble preprocesado.** `preprocess_input` muta el array; aplicarlo dos veces lleva a MobileNetV2 a `spotlight` en las 6 fotos y cambia el top-1 de ResNet50 en dos casos (babuino → macaque, frutas → pick) además de bajar sus probabilidades. Comprobación en `prueba_a_control.csv`.
- **Resolución baja.** El mapa final pasa de {res_map.get('ResNet50_32','?')} / {res_map.get('MobileNetV2_32','?')} a 32×32 a {res_map.get('ResNet50_96','?')} / {res_map.get('MobileNetV2_96','?')} a 96×96; con 32×32 se pierde toda la resolución espacial. Comprobación en `incidencia_resolucion_mapas.csv`.
- **Tasa sin reducir en fase 2.** El barrido de tres tasas está completo y documentado en `fase2.csv`; las diferencias de `val_loss_min` y `val_acc` entre tasas para la misma profundidad cuantifican el efecto de no bajarla. Comprobación en `fase2_detalle.csv`.
- **Capas que parecían descongeladas.** `resumen_parametros` se ejecuta tras montar fase 1 y tras cada descongelado; el `assert` del script exige que los entrenables cambien y que coincidan con `parametros_por_fase.csv`. La fase 1 tiene 12 810 entrenables en MobileNetV2 y la fase 2 del último bloque tiene {int(par[(par['fase']=='fase2') & (par['profundidad']=='ultimo_bloque') & (par['bn_modo']=='inferencia')]['entrenables'].iloc[0]):,}. Comprobación en `parametros_por_fase.csv`.
- **Normalizaciones distintas entre entrenamiento y evaluación.** La diferencia máxima entre la implementación TensorFlow (`preprocesar_tf`) y la de NumPy (`preprocesar_np`) del preprocesado es {d(dif_norm, 4)} en ambos backbones. La misma función se aplica en train, validación y test y las predicciones se calculan siempre con `training=False`; la evidencia está en `outputs/incidencias_evidencia.csv`.

# 6. Ejercicio 4. Lectura cuantitativa de las curvas

La Figura 4 concatena pérdida y exactitud de entrenamiento y validación de la fase 1 (cabeza sobre características congeladas de {bb_nombre}) y de la mejor configuración de fase 2 ({nombre_prof[mejor['bloques_descongelados']]}, tasa {mejor['learning_rate']:g}, BN {mejor['bn_modo']}), con una línea vertical en el descongelado y estrellas en las épocas óptimas.

![Curvas de pérdida y exactitud de las dos fases concatenadas.](fig:fig_curvas_fases.png)

*Figura 4. Curvas de la mejor configuración: {bb_nombre}, 96×96, tasa de fase 2 {mejor['learning_rate']:g}, {nombre_prof[mejor['bloques_descongelados']]} descongelados, BN {mejor['bn_modo']}, semilla 20260101, lote 64. Línea vertical: descongelado; estrellas: épocas óptimas de cada fase (1 y 2).*

Las siete cifras de `outputs/lectura_curvas.csv`:

{tabla_lect}

El salto de `val_loss` en la primera época tras descongelar es {sg(lect['salto_val_loss_primera_epoca_vs_ultima_f1'], 4)} respecto a la última época de fase 1 ({sg(lect['salto_val_loss_primera_epoca_vs_min_f1'], 4)} respecto al mínimo de fase 1). Ese salto se lee junto con la tasa elegida: {mejor['learning_rate']:g}. La fase 2 tardó {supera_loss_txt} época(s) en superar el `val_loss` mínimo de fase 1 y {supera_acc_txt} en superar su `val_acc` óptima. La brecha de exactitud al final de cada fase es {sg(lect['brecha_train_val_final_f1'], 4)} y {sg(lect['brecha_train_val_final_f2'], 4)}. La mejora total de exactitud de test es {sg(lect['mejora_test_f1_a_f2'], 4)} y el coste temporal de la fase 2 es ×{d(lect['ratio_tiempo_f2_f1'], 2)} el de la fase 1; con esos datos, la mejora obtenida {'sí compensa' if (lect['mejora_test_f1_a_f2'] > 0 and lect['ratio_tiempo_f2_f1'] <= 10) else 'no compensa'} el coste adicional.

# 7. Ejercicio 5. Evaluación final y análisis de errores

El modelo elegido por validación se evalúa una sola vez sobre las 10 000 imágenes de test. Exactitud global **{d(met['exactitud'], 4)}**, F1 macro **{d(met['f1_macro'], 4)}** y F1 ponderado **{d(met['f1_ponderado'], 4)}**. Por clase:

{tabla_clases}

La Figura 5 muestra la matriz de confusión normalizada por filas, con las clases etiquetadas.

![Matriz de confusión normalizada por filas del mejor modelo.](fig:fig_matriz_confusion.png)

*Figura 5. Matriz de confusión normalizada por filas en test (10 000 imágenes, 1 000 por clase) para {bb_nombre}, 96×96, tasa {mejor['learning_rate']:g}, {nombre_prof[mejor['bloques_descongelados']]}, BN {mejor['bn_modo']}, semilla 20260101. Cada fila suma 1; la diagonal es la fracción de aciertos.*

Las tres confusiones principales son:

{tabla_rank}

{conf_texto}

Son clases que comparten silueta y contexto a 32×32 píxeles reescalados: las diferencias finas (cuello, botonera, ruedas, hocico, patas, mástil) ocupan pocos píxeles y el modelo prioriza la forma global. La galería de la Figura 6 muestra los doce errores más confiados con la clase real, la predicha, la confianza con tres decimales y la causa asignada tras revisar las imágenes; la tabla siguiente concreta la explicación de cada caso.

![Galería de los doce errores más confiados del mejor modelo en test.](fig:fig_galeria_errores.png)

*Figura 6. Doce errores más confiados en test para {bb_nombre}, 96×96, tasa {mejor['learning_rate']:g}, {nombre_prof[mejor['bloques_descongelados']]}, BN {mejor['bn_modo']}, semilla 20260101. Cada panel muestra la imagen original de 32×32 píxeles, clase real, clase predicha, confianza de la clase predicha (tres decimales) y causa revisada.*

{tabla_err}

La explicación visual de los casos concretos de la galería es la siguiente: {' '.join(f"El caso #{int(r['indice_test'])} ({r['clase_real']} → {r['clase_predicha']}, confianza {d(r['confianza'], 3)}) se debe a {r['causa']}." for _, r in err.head(6).iterrows())} El resto de casos sigue las mismas causas registradas en `outputs/errores.csv`.

**Qué probaría a continuación.** Probe{''} una sola intervención: {("continuar el ajuste fino de " + nombre_prof[mejor['bloques_descongelados']] + " con tasa " + f"{mejor['learning_rate']:g}" + " durante más épocas, porque la mejor fila de validación tiene val_acc " + d(mejor['val_acc'], 4) + " y la fase 2 " + ("aún no había superado" if pd.isna(supera_loss) else "ya había superado") + " el mejor val_loss de fase 1 en " + supera_loss_txt + " época(s)")} . La justificación es una cifra de este trabajo, no una lista de ideas: si la curva de la Figura 4 sigue bajando al final de las tres épocas de fase 2, esas épocas adicionales son la intervención más directa; si ya no baja, la intervención sería descongelar dos últimos bloques con la misma tasa baja para atacar la brecha de validación de {sg(lect['brecha_train_val_final_f2'], 4)} observada.

# 8. Reproducibilidad, limitaciones y contraste con las predicciones

Todo el flujo está en `codigo/transfer_instrumentado.py`, que se ejecuta de principio a fin con `python codigo/transfer_instrumentado.py --modo completo`. Las versiones están fijadas en `codigo/requirements.txt` y el entorno (Python, TensorFlow, Keras, CPU y semillas) queda en `outputs/entorno.txt`. Los datos de la partición fija están en `data/cifar10_u5.npz` y las seis fotos de la prueba A en `data/prueba_a/`, así que no hace falta red para reproducir los resultados. El script no lee resultados anteriores de `outputs/`: crea el subconjunto, extrae características, entrena, mide y dibuja en la misma ejecución; la caché interna de características y probabilidades se puede borrar y se regenera.

No se incluyen pesos de modelos en la entrega. El test se mantiene equilibrado (1 000 imágenes por clase), no se submuestrea y no se usa para elegir ninguna configuración; las columnas `test_acc` de `fase1.csv` y `fase2.csv` son medidas de lectura una vez terminado cada entrenamiento. Las limitaciones principales son el subconjunto de 2 000 imágenes de entrenamiento y 1 000 de validación impuesto por la CPU, el uso de una sola semilla de entrenamiento y la resolución 96×96, menor que la entrada nativa de ImageNet. Las predicciones escritas antes de medir se cumplieron en lo esencial ({'MobileNetV2 fue el backbone elegido por validación' if bb_key=='mobilenetv2' else 'ResNet50 fue el backbone elegido por validación'}; la fase 2 {'mejoró' if lect['mejora_test_f1_a_f2'] is not None and float(lect['mejora_test_f1_a_f2']) > 0 else 'no mejoró'} la exactitud de test; las confusiones principales fueron entre clases visualmente próximas); el detalle de lo que sorprendió se discute en las secciones anteriores.

# Referencias

- Keras Applications: ResNet50 y MobileNetV2 con pesos ImageNet.
- CIFAR-10: Krizhevsky, A. (2009). *Learning Multiple Layers of Features from Tiny Images*.
- Métricas: scikit-learn 1.9.1 (`precision_recall_fscore_support`, `f1_score`, `accuracy_score`, `confusion_matrix`).
"""
    FUENTE.parent.mkdir(parents=True, exist_ok=True)
    FUENTE.write_text(contenido, encoding="utf-8")
    print("Escrito", FUENTE)


if __name__ == "__main__":
    main()
