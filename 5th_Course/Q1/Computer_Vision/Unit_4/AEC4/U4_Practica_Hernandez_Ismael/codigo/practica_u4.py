"""====================================================================================================#
#                                                                                                    #
#                                                        ██╗   ██╗   ████████╗ █████╗ ██████╗        #
#      VICO - AEC3                                       ██║   ██║   ╚══██╔══╝██╔══██╗██╔══██╗       #
#                                                        ██║   ██║█████╗██║   ███████║██║  ██║       #
#      created:        09/12/2026  -  01:04:30           ██║   ██║╚════╝██║   ██╔══██║██║  ██║       #
#      last change:    13/12/2026  -  10:11:23           ╚██████╔╝      ██║   ██║  ██║██████╔╝       #
#                                                         ╚═════╝       ╚═╝   ╚═╝  ╚═╝╚═════╝        #
#                                                                                                    #
#      Ismael Hernandez Clemente                         ismael.hernandez@live.u-tad.com             #
#                                                                                                    #
#      Github:                                           https://github.com/ismaelucky342            #
#                                                                                                    #
#===================================================================================================="""

"""Práctica U4: clasificación con clases desbalanceadas sobre Fashion-MNIST.

El módulo contiene todo lo necesario para preparar los datos, entrenar las cuatro
configuraciones, medir y generar las figuras. Los resultados se escriben en
outputs/ y la memoria se construye después a partir de esos CSV.
"""

from __future__ import annotations

import os

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import json
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split

RAIZ = Path(__file__).resolve().parents[1]
OUTPUTS = RAIZ / "outputs"
FIGURAS = OUTPUTS / "figuras"
MODELOS = OUTPUTS / "modelos"
DATOS = RAIZ / "data"
TRABAJO = RAIZ.parent / "_trabajo"

NOMBRES = [
    "camiseta",
    "pantalón",
    "jersey",
    "vestido",
    "abrigo",
    "sandalia",
    "camisa",
    "zapatilla",
    "bolso",
    "botín",
]
MINORITARIAS = [6, 2, 4]  # camisa, jersey, abrigo
FRACCION = 0.04
SEMILLA_DATOS = 20260201
SEMILLAS = (20260101, 20260102)
EPOCAS_MAX = 30
PACIENCIA = 5
LOTE = 256
CONFIGS = ["base", "I1_pesos", "I2_sobremuestreo", "I3_aumento"]
ETIQUETAS_CONFIG = {
    "base": "Base",
    "I1_pesos": "I1 · pesos de clase",
    "I2_sobremuestreo": "I2 · sobremuestreo",
    "I3_aumento": "I3 · aumento dirigido",
}
COLORES = {
    "base": "#4c566a",
    "I1_pesos": "#bf616a",
    "I2_sobremuestreo": "#d08770",
    "I3_aumento": "#5e81ac",
}
CATEGORIAS = [
    "ambiguedad_real",
    "etiqueta_discutible",
    "confusion_silueta",
    "detalle_perdido",
    "atipico",
]
ETIQUETAS_CATEGORIA = {
    "ambiguedad_real": "Ambigüedad real",
    "etiqueta_discutible": "Etiqueta discutible",
    "confusion_silueta": "Confusión de silueta",
    "detalle_perdido": "Detalle perdido",
    "atipico": "Atípico",
}

# Se rellena tras revisar visualmente la galería de errores. La clave es el índice
# de test (0-9999), no la posición en la galería.
CATEGORIAS_ASIGNADAS: dict[int, str] = {
    977: "detalle_perdido",
    3262: "confusion_silueta",
    1559: "detalle_perdido",
    3084: "ambiguedad_real",
    7915: "confusion_silueta",
    5474: "confusion_silueta",
    2580: "detalle_perdido",
    4817: "confusion_silueta",
    7829: "ambiguedad_real",
    1058: "confusion_silueta",
    9133: "detalle_perdido",
    1712: "detalle_perdido",
    4280: "detalle_perdido",
    3625: "detalle_perdido",
    7182: "detalle_perdido",
    2856: "detalle_perdido",
    4159: "confusion_silueta",
    1743: "confusion_silueta",
    8069: "detalle_perdido",
    7195: "detalle_perdido",
}

plt.rcParams.update(
    {
        "figure.dpi": 160,
        "savefig.dpi": 160,
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linewidth": 0.6,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def configurar_entorno() -> None:
    """Fija los hilos de TensorFlow y crea las carpetas de salida."""
    for carpeta in (OUTPUTS, FIGURAS, MODELOS, DATOS):
        carpeta.mkdir(parents=True, exist_ok=True)
    tf.config.threading.set_intra_op_parallelism_threads(8)
    tf.config.threading.set_inter_op_parallelism_threads(2)


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------


def cargar_fashion_mnist() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Carga Fashion-MNIST desde data/ y guarda una copia la primera vez."""
    ruta = DATOS / "fashion_mnist.npz"
    if ruta.exists():
        with np.load(ruta) as f:
            return f["x_train"], f["y_train"], f["x_test"], f["y_test"]
    (x_train, y_train), (x_test, y_test) = tf.keras.datasets.fashion_mnist.load_data()
    np.savez_compressed(
        ruta, x_train=x_train, y_train=y_train, x_test=x_test, y_test=y_test
    )
    return x_train, y_train, x_test, y_test


def submuestrear(
    y: np.ndarray, indices: np.ndarray, fraccion: float, semilla: int
) -> np.ndarray:
    """Reduce las clases minoritarias a una fracción de sus ejemplos."""
    rng = np.random.default_rng(np.random.SeedSequence([SEMILLA_DATOS, semilla]))
    elegidos = []
    for clase in range(10):
        idx = indices[y[indices] == clase]
        if clase in MINORITARIAS:
            n = int(round(len(idx) * fraccion))
            idx = rng.choice(idx, size=n, replace=False)
        elegidos.append(idx)
    salida = np.concatenate(elegidos)
    rng.shuffle(salida)
    return salida


def preparar_datos(fraccion: float = FRACCION, guardar: bool = True) -> dict:
    """Divide, submuestrea y normaliza. El test no se toca."""
    x_train_crudo, y_train_crudo, x_test, y_test = cargar_fashion_mnist()
    y_test = y_test.astype("int64")
    idx = np.arange(len(y_train_crudo))
    idx_train, idx_val = train_test_split(
        idx, test_size=6000, stratify=y_train_crudo, random_state=SEMILLA_DATOS
    )
    idx_train_sub = submuestrear(y_train_crudo, idx_train, fraccion, semilla=0)
    idx_val_sub = submuestrear(y_train_crudo, idx_val, fraccion, semilla=1)

    x_train = (x_train_crudo[idx_train_sub][..., None].astype("float32") / 255.0)
    y_train = y_train_crudo[idx_train_sub].astype("int64")
    x_val = (x_train_crudo[idx_val_sub][..., None].astype("float32") / 255.0)
    y_val = y_train_crudo[idx_val_sub].astype("int64")
    x_test_n = (x_test[..., None].astype("float32") / 255.0)
    assert np.all(np.bincount(y_test, minlength=10) == 1000), (
        "el test debe tener 1 000 imágenes por clase"
    )

    if guardar:
        filas = []
        for conjunto, y_antes, y_despues in [
            ("entrenamiento", y_train_crudo[idx_train], y_train),
            ("validación", y_train_crudo[idx_val], y_val),
            ("test", y_test, y_test),
        ]:
            antes = np.bincount(y_antes, minlength=10)
            despues = np.bincount(y_despues, minlength=10)
            for c in range(10):
                filas.append(
                    {
                        "conjunto": conjunto,
                        "clase": c,
                        "nombre": NOMBRES[c],
                        "antes": int(antes[c]),
                        "despues": int(despues[c]),
                        "fraccion_conservada": (
                            float(despues[c] / antes[c]) if antes[c] else 1.0
                        ),
                    }
                )
        pd.DataFrame(filas).to_csv(OUTPUTS / "desbalanceo.csv", index=False)

    return {
        "x_train": x_train,
        "y_train": y_train,
        "x_val": x_val,
        "y_val": y_val,
        "x_test": x_test_n,
        "y_test": y_test,
        "fraccion": fraccion,
    }


# ---------------------------------------------------------------------------
# Modelo
# ---------------------------------------------------------------------------


def construir_modelo() -> tf.keras.Model:
    """CNN pequeña, idéntica en las cuatro configuraciones."""
    modelo = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=(28, 28, 1)),
            tf.keras.layers.Conv2D(24, 3, padding="same", use_bias=False),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.ReLU(),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(48, 3, padding="same", use_bias=False),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.ReLU(),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Flatten(),
            tf.keras.layers.Dense(96),
            tf.keras.layers.BatchNormalization(),
            tf.keras.layers.ReLU(),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(10, activation="softmax"),
        ]
    )
    modelo.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return modelo


def _dataset(x, y, semilla: int, barajar: bool = True, lote: int = LOTE):
    ds = tf.data.Dataset.from_tensor_slices((x, y))
    if barajar:
        ds = ds.shuffle(len(y), seed=semilla, reshuffle_each_iteration=True)
    return ds.batch(lote).prefetch(tf.data.AUTOTUNE)


def _sobredimensionar_minoritarias(
    x: np.ndarray, y: np.ndarray, semilla: int
) -> tuple[np.ndarray, np.ndarray]:
    """Replica las minoritarias hasta igualar a la clase más frecuente."""
    rng = np.random.default_rng(np.random.SeedSequence([SEMILLA_DATOS, semilla, 7]))
    cuentas = np.bincount(y, minlength=10)
    objetivo = int(cuentas.max())
    trozos_x = [x]
    trozos_y = [y]
    for clase in MINORITARIAS:
        idx = np.where(y == clase)[0]
        extra = rng.choice(idx, size=objetivo - len(idx), replace=True)
        trozos_x.append(x[extra])
        trozos_y.append(y[extra])
    x_out = np.concatenate(trozos_x)
    y_out = np.concatenate(trozos_y)
    orden = rng.permutation(len(y_out))
    return x_out[orden], y_out[orden]


class SecuenciaAumentada(tf.keras.utils.PyDataset):
    """Aumenta solo las minoritarias, con una transformación distinta por época."""

    def __init__(self, x, y, semilla: int, lote: int = LOTE, **kwargs):
        super().__init__(**kwargs)
        self.x = x
        self.y = y
        self.lote = lote
        self.rng = np.random.default_rng(np.random.SeedSequence([SEMILLA_DATOS, semilla, 11]))
        self.orden = self.rng.permutation(len(y))
        # El relleno constante evita inventar píxeles en los bordes de la prenda.
        self.flip = tf.keras.layers.RandomFlip("horizontal")
        self.rot = tf.keras.layers.RandomRotation(0.03, fill_mode="constant")
        self.tras = tf.keras.layers.RandomTranslation(
            0.08, 0.08, fill_mode="constant"
        )
        self.zoom = tf.keras.layers.RandomZoom(0.08, fill_mode="constant")

    def __len__(self) -> int:
        return int(np.ceil(len(self.y) / self.lote))

    def __getitem__(self, i: int):
        idx = self.orden[i * self.lote : (i + 1) * self.lote]
        xb = self.x[idx].copy()
        yb = self.y[idx]
        mascara = np.isin(yb, MINORITARIAS)
        if mascara.any():
            xm = tf.convert_to_tensor(xb[mascara])
            xm = self.flip(xm, training=True)
            xm = self.rot(xm, training=True)
            xm = self.tras(xm, training=True)
            xm = self.zoom(xm, training=True)
            xb[mascara] = np.clip(xm.numpy(), 0.0, 1.0)
        return xb, yb

    def on_epoch_end(self) -> None:
        self.orden = self.rng.permutation(len(self.y))


def _pesos_clase(y: np.ndarray) -> dict[int, float]:
    cuentas = np.bincount(y, minlength=10)
    n = len(y)
    return {c: float(n / (10 * cuentas[c])) for c in range(10)}


def entrenar(config: str, semilla: int, datos: dict, verbose: int = 2) -> dict:
    """Entrena una configuración con una semilla y devuelve métricas y probabilidades."""
    tf.keras.utils.set_random_seed(semilla)
    modelo = construir_modelo()
    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=PACIENCIA,
            min_delta=1e-4,
            restore_best_weights=True,
            verbose=0,
        )
    ]
    x_train, y_train = datos["x_train"], datos["y_train"]
    x_val, y_val = datos["x_val"], datos["y_val"]
    val_ds = _dataset(x_val, y_val, semilla, barajar=False, lote=512)

    t0 = time.time()
    if config == "I1_pesos":
        hist = modelo.fit(
            _dataset(x_train, y_train, semilla),
            validation_data=val_ds,
            epochs=EPOCAS_MAX,
            callbacks=callbacks,
            class_weight=_pesos_clase(y_train),
            verbose=verbose,
        )
    elif config in {"I2_sobremuestreo", "I3_aumento"}:
        x_over, y_over = _sobredimensionar_minoritarias(x_train, y_train, semilla)
        if config == "I2_sobremuestreo":
            entrada = _dataset(x_over, y_over, semilla)
        else:
            entrada = SecuenciaAumentada(x_over, y_over, semilla)
        hist = modelo.fit(
            entrada,
            validation_data=val_ds,
            epochs=EPOCAS_MAX,
            callbacks=callbacks,
            verbose=verbose,
        )
    else:
        hist = modelo.fit(
            _dataset(x_train, y_train, semilla),
            validation_data=val_ds,
            epochs=EPOCAS_MAX,
            callbacks=callbacks,
            verbose=verbose,
        )

    segundos = time.time() - t0
    probs_test = modelo.predict(datos["x_test"], batch_size=512, verbose=0)
    probs_val = modelo.predict(x_val, batch_size=512, verbose=0)
    ruta_modelo = MODELOS / f"{config}_{semilla}.keras"
    modelo.save(ruta_modelo)

    historial = pd.DataFrame(hist.history)
    historial.insert(0, "epoca", np.arange(1, len(historial) + 1))
    historial.insert(0, "semilla", semilla)
    historial.insert(0, "configuracion", config)

    m_test = metricas(datos["y_test"], probs_test)
    m_val = metricas(y_val, probs_val)
    return {
        "configuracion": config,
        "semilla": semilla,
        "epocas_entrenadas": len(historial),
        "mejor_epoca": int(np.argmin(hist.history["val_loss"]) + 1),
        "segundos": segundos,
        "probs_test": probs_test,
        "probs_val": probs_val,
        "historial": historial,
        "metricas_test": m_test,
        "metricas_val": m_val,
        "modelo": str(ruta_modelo.relative_to(RAIZ)),
    }


# ---------------------------------------------------------------------------
# Métricas
# ---------------------------------------------------------------------------


def metricas(y_true: np.ndarray, probs: np.ndarray) -> dict:
    pred = probs.argmax(axis=1)
    p, r, f1, soporte = precision_recall_fscore_support(
        y_true, pred, average=None, labels=range(10), zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y_true, pred)),
        "f1_macro": float(f1_score(y_true, pred, average="macro", zero_division=0)),
        "f1_ponderado": float(
            f1_score(y_true, pred, average="weighted", zero_division=0)
        ),
        "precision": p.astype(float),
        "recall": r.astype(float),
        "f1": f1.astype(float),
        "soporte": soporte.astype(int),
    }


def matriz(y_true: np.ndarray, probs: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    pred = probs.argmax(axis=1)
    cm = confusion_matrix(y_true, pred, labels=range(10))
    with np.errstate(divide="ignore", invalid="ignore"):
        normalizada = np.where(cm.sum(axis=1, keepdims=True) > 0, cm / cm.sum(axis=1, keepdims=True), 0.0)
    return cm, normalizada


def tabla_metricas_base(resultados: list[dict]) -> pd.DataFrame:
    base = [r for r in resultados if r["configuracion"] == "base"]
    filas = []
    for clave in ["accuracy", "f1_macro", "f1_ponderado"]:
        vals = [r["metricas_test"][clave] for r in base]
        filas.append(
            {
                "metrica": clave,
                "valor": float(np.mean(vals)),
                "desv_tipica": float(np.std(vals, ddof=0)),
                "detalle": "media de las dos semillas",
            }
        )
    for c in range(10):
        vals = [r["metricas_test"]["f1"][c] for r in base]
        filas.append(
            {
                "metrica": f"f1_clase_{c}_{NOMBRES[c]}",
                "valor": float(np.mean(vals)),
                "desv_tipica": float(np.std(vals, ddof=0)),
                "detalle": "media de las dos semillas",
            }
        )
    return pd.DataFrame(filas)


def tabla_por_semilla(resultados: list[dict]) -> pd.DataFrame:
    filas = []
    for r in resultados:
        fila = {
            "configuracion": r["configuracion"],
            "semilla": r["semilla"],
            "epocas_entrenadas": r["epocas_entrenadas"],
            "mejor_epoca": r["mejor_epoca"],
            "segundos": r["segundos"],
            "accuracy": r["metricas_test"]["accuracy"],
            "f1_macro": r["metricas_test"]["f1_macro"],
            "f1_ponderado": r["metricas_test"]["f1_ponderado"],
            "val_accuracy": r["metricas_val"]["accuracy"],
            "val_f1_macro": r["metricas_val"]["f1_macro"],
            "val_f1_ponderado": r["metricas_val"]["f1_ponderado"],
        }
        for c in range(10):
            fila[f"f1_{NOMBRES[c]}"] = r["metricas_test"]["f1"][c]
        for c in MINORITARIAS:
            fila[f"recall_{NOMBRES[c]}"] = r["metricas_test"]["recall"][c]
            fila[f"precision_{NOMBRES[c]}"] = r["metricas_test"]["precision"][c]
        filas.append(fila)
    return pd.DataFrame(filas)


def tabla_por_clase(resultados: list[dict]) -> pd.DataFrame:
    filas = []
    for config in CONFIGS:
        runs = [r for r in resultados if r["configuracion"] == config]
        for c in range(10):
            filas.append(
                {
                    "configuracion": config,
                    "clase": c,
                    "nombre": NOMBRES[c],
                    "minoritaria": c in MINORITARIAS,
                    "precision": float(np.mean([r["metricas_test"]["precision"][c] for r in runs])),
                    "recall": float(np.mean([r["metricas_test"]["recall"][c] for r in runs])),
                    "f1": float(np.mean([r["metricas_test"]["f1"][c] for r in runs])),
                    "f1_desv": float(np.std([r["metricas_test"]["f1"][c] for r in runs], ddof=0)),
                }
            )
    return pd.DataFrame(filas)


def tabla_intervenciones(resultados: list[dict]) -> pd.DataFrame:
    filas = []
    for config in CONFIGS:
        runs = [r for r in resultados if r["configuracion"] == config]
        fila = {
            "intervencion": config,
            "accuracy": float(np.mean([r["metricas_test"]["accuracy"] for r in runs])),
            "f1_macro": float(np.mean([r["metricas_test"]["f1_macro"] for r in runs])),
            "f1_ponderado": float(np.mean([r["metricas_test"]["f1_ponderado"] for r in runs])),
            "f1_camisa": float(np.mean([r["metricas_test"]["f1"][6] for r in runs])),
            "f1_jersey": float(np.mean([r["metricas_test"]["f1"][2] for r in runs])),
            "f1_abrigo": float(np.mean([r["metricas_test"]["f1"][4] for r in runs])),
            "recall_min_medio": float(
                np.mean([r["metricas_test"]["recall"][MINORITARIAS].mean() for r in runs])
            ),
            "precision_min_media": float(
                np.mean([r["metricas_test"]["precision"][MINORITARIAS].mean() for r in runs])
            ),
        }
        filas.append(fila)
    return pd.DataFrame(filas)


def ranking_confusiones(
    matriz_norm: np.ndarray, matriz_conteos: np.ndarray, top: int = 10
) -> pd.DataFrame:
    filas = []
    for i in range(10):
        for j in range(10):
            if i == j:
                continue
            filas.append(
                {
                    "clase_real": NOMBRES[i],
                    "clase_predicha": NOMBRES[j],
                    "fraccion": float(matriz_norm[i, j]),
                    "n_casos": int(matriz_conteos[i, j]),
                    "indice_real": i,
                    "indice_predicha": j,
                }
            )
    df = pd.DataFrame(filas).sort_values(
        ["fraccion", "n_casos", "indice_real", "indice_predicha"],
        ascending=[False, False, True, True],
    )
    return df.head(top).reset_index(drop=True)


def analisis_simetria(ranking: pd.DataFrame, matriz_norm: np.ndarray) -> pd.DataFrame:
    filas = []
    for _, fila in ranking.head(5).iterrows():
        i, j = int(fila["indice_real"]), int(fila["indice_predicha"])
        ida, vuelta = float(matriz_norm[i, j]), float(matriz_norm[j, i])
        if min(ida, vuelta) >= 0.02 and min(ida, vuelta) / max(ida, vuelta) >= 0.5:
            tipo = "simetrica"
        elif max(ida, vuelta) >= 2 * min(ida, vuelta):
            tipo = "asimetrica"
        else:
            tipo = "intermedia"
        filas.append(
            {
                "par": f"{NOMBRES[i]} → {NOMBRES[j]}",
                "fraccion_ida": ida,
                "fraccion_vuelta": vuelta,
                "cociente": (min(ida, vuelta) / max(ida, vuelta)) if max(ida, vuelta) else 0.0,
                "tipo": tipo,
            }
        )
    return pd.DataFrame(filas)


def cota_mejora_f1(y_true: np.ndarray, probs: np.ndarray, i: int, j: int) -> dict:
    pred = probs.argmax(axis=1)
    f1_antes = f1_score(y_true, pred, average="macro", zero_division=0)
    pred_fix = pred.copy()
    pred_fix[(y_true == i) & (pred == j)] = i
    f1_despues = f1_score(y_true, pred_fix, average="macro", zero_division=0)
    n = int(np.sum((y_true == i) & (pred == j)))
    return {
        "clase_real": NOMBRES[i],
        "clase_predicha": NOMBRES[j],
        "n_casos": n,
        "f1_macro_antes": float(f1_antes),
        "f1_macro_despues": float(f1_despues),
        "ganancia": float(f1_despues - f1_antes),
    }


def analisis_errores_minoritarias(y_true: np.ndarray, probs: np.ndarray) -> dict:
    pred = probs.argmax(axis=1)
    errores = pred != y_true
    total = int(errores.sum())
    toca_min = int(np.sum(errores & (np.isin(y_true, MINORITARIAS) | np.isin(pred, MINORITARIAS))))
    mascara_min = np.isin(y_true, MINORITARIAS)
    tasa_min = float(np.mean(pred[mascara_min] != y_true[mascara_min]))
    tasa_may = float(np.mean(pred[~mascara_min] != y_true[~mascara_min]))
    return {
        "errores_totales": total,
        "errores_tocan_minoritaria": toca_min,
        "fraccion_errores_minoritarias": toca_min / total if total else 0.0,
        "tasa_error_minoritarias": tasa_min,
        "tasa_error_mayoritarias": tasa_may,
        "peso_minoritarias_test": float(np.mean(mascara_min)),
    }


def curva_pr(y_true: np.ndarray, probs: np.ndarray, clase: int = 6) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Curva binaria de una clase frente al resto y puntos de interés."""
    es_clase = y_true == clase
    p = probs[:, clase]
    umbrales = np.round(np.arange(0.05, 0.951, 0.01), 2)
    filas = []
    for t in umbrales:
        pred = p >= t
        tp = int(np.sum(pred & es_clase))
        fp = int(np.sum(pred & ~es_clase))
        fn = int(np.sum(~pred & es_clase))
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        filas.append(
            {
                "umbral": float(t),
                "precision": prec,
                "recall": rec,
                "f1": f1,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "n_predichos": tp + fp,
            }
        )
    curva = pd.DataFrame(filas)

    # Punto argmax multiclase: no usa umbral binario, pero sirve de referencia.
    pred_multi = probs.argmax(axis=1)
    tp = int(np.sum((pred_multi == clase) & es_clase))
    fp = int(np.sum((pred_multi == clase) & ~es_clase))
    fn = int(np.sum((pred_multi != clase) & es_clase))
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0

    idx_opt = int(curva["f1"].idxmax())
    umbral_opt = float(curva.loc[idx_opt, "umbral"])

    cumple_recall = curva[curva["recall"] >= 0.90]
    if len(cumple_recall):
        fila_recall = cumple_recall.sort_values("umbral", ascending=False).iloc[0]
    else:
        fila_recall = curva.iloc[int((curva["recall"] - 0.90).abs().idxmin())]

    cumple_precision = curva[curva["precision"] >= 0.90]
    if len(cumple_precision):
        fila_precision = cumple_precision.sort_values("umbral", ascending=True).iloc[0]
    else:
        fila_precision = curva.iloc[int((curva["precision"] - 0.90).abs().idxmin())]

    puntos = pd.DataFrame(
        [
            {
                "punto": "argmax_multiclase",
                "umbral": np.nan,
                "precision": prec,
                "recall": rec,
                "f1": f1,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "n_predichos": tp + fp,
                "alcanzado": np.nan,
            },
            {
                "punto": "max_f1",
                "umbral": umbral_opt,
                "precision": float(curva.loc[idx_opt, "precision"]),
                "recall": float(curva.loc[idx_opt, "recall"]),
                "f1": float(curva.loc[idx_opt, "f1"]),
                "tp": int(curva.loc[idx_opt, "tp"]),
                "fp": int(curva.loc[idx_opt, "fp"]),
                "fn": int(curva.loc[idx_opt, "fn"]),
                "n_predichos": int(curva.loc[idx_opt, "n_predichos"]),
                "alcanzado": True,
            },
            {
                "punto": "recall_0.90",
                "umbral": float(fila_recall["umbral"]),
                "precision": float(fila_recall["precision"]),
                "recall": float(fila_recall["recall"]),
                "f1": float(fila_recall["f1"]),
                "tp": int(fila_recall["tp"]),
                "fp": int(fila_recall["fp"]),
                "fn": int(fila_recall["fn"]),
                "n_predichos": int(fila_recall["n_predichos"]),
                "alcanzado": bool(len(cumple_recall)),
            },
            {
                "punto": "precision_0.90",
                "umbral": float(fila_precision["umbral"]),
                "precision": float(fila_precision["precision"]),
                "recall": float(fila_precision["recall"]),
                "f1": float(fila_precision["f1"]),
                "tp": int(fila_precision["tp"]),
                "fp": int(fila_precision["fp"]),
                "fn": int(fila_precision["fn"]),
                "n_predichos": int(fila_precision["n_predichos"]),
                "alcanzado": bool(len(cumple_precision)),
            },
        ]
    )
    return curva, puntos


def _punto_umbral(y_true: np.ndarray, probs: np.ndarray, clase: int, umbral: float) -> dict:
    """Métricas binarias de `clase` frente al resto para un umbral concreto."""
    es_clase = y_true == clase
    p = probs[:, clase]
    pred = p >= umbral
    tp = int(np.sum(pred & es_clase))
    fp = int(np.sum(pred & ~es_clase))
    fn = int(np.sum(~pred & es_clase))
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "n_predichos": tp + fp,
    }


def _punto_argmax(y_true: np.ndarray, probs: np.ndarray, clase: int) -> dict:
    """Métricas binarias de `clase` usando la predicción multiclase habitual."""
    pred = probs.argmax(axis=1)
    es_clase = y_true == clase
    tp = int(np.sum((pred == clase) & es_clase))
    fp = int(np.sum((pred == clase) & ~es_clase))
    fn = int(np.sum((pred != clase) & es_clase))
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "n_predichos": tp + fp,
    }


def evaluar_umbrales(
    y_val: np.ndarray,
    probs_val: np.ndarray,
    y_test: np.ndarray,
    probs_test: np.ndarray,
    clase: int = 6,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Elige umbrales en validación y los evalúa una sola vez en test.

    Devuelve la curva de validación, la de test, los puntos elegidos en
    validación y la tabla que compara selección y evaluación. El test no
    participa en la elección del umbral.
    """
    curva_val, puntos_val = curva_pr(y_val, probs_val, clase=clase)
    curva_test, _ = curva_pr(y_test, probs_test, clase=clase)

    filas = []
    for _, punto in puntos_val.iterrows():
        if punto["punto"] == "argmax_multiclase":
            medido = _punto_argmax(y_test, probs_test, clase)
        else:
            medido = _punto_umbral(y_test, probs_test, clase, float(punto["umbral"]))
        filas.append(
            {
                "punto": punto["punto"],
                "umbral": punto["umbral"],
                "alcanzado": punto["alcanzado"],
                "precision_val": punto["precision"],
                "recall_val": punto["recall"],
                "f1_val": punto["f1"],
                "precision_test": medido["precision"],
                "recall_test": medido["recall"],
                "f1_test": medido["f1"],
                "tp_test": medido["tp"],
                "fp_test": medido["fp"],
                "fn_test": medido["fn"],
            }
        )
    return curva_val, curva_test, puntos_val, pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------


def _guardar(fig, nombre: str) -> None:
    fig.savefig(FIGURAS / nombre, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def figura_muestras(datos: dict) -> None:
    fig, ejes = plt.subplots(2, 5, figsize=(8.2, 3.7))
    for c, ax in enumerate(ejes.ravel()):
        idx = np.where(datos["y_train"] == c)[0][:1]
        ax.imshow(datos["x_train"][idx[0], :, :, 0], cmap="gray", vmin=0, vmax=1)
        ax.set_title(NOMBRES[c], fontsize=9)
        ax.axis("off")
    fig.suptitle("Una muestra de cada clase de Fashion-MNIST (28×28)", fontsize=10)
    fig.tight_layout()
    _guardar(fig, "e0_muestras.png")


def figura_desbalanceo() -> None:
    df = pd.read_csv(OUTPUTS / "desbalanceo.csv")
    train = df[df["conjunto"] == "entrenamiento"].sort_values("clase")
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    x = np.arange(10)
    ax.bar(x - 0.2, train["antes"], width=0.4, color="#b8c0cc", label="Antes")
    ax.bar(x + 0.2, train["despues"], width=0.4, color="#bf616a", label="Después")
    ax.set_xticks(x)
    ax.set_xticklabels(NOMBRES, rotation=35, ha="right")
    ax.set_ylabel("Número de imágenes")
    ax.set_title(f"Entrenamiento por clase antes y después del submuestreo al {FRACCION:.0%}")
    ax.legend(frameon=False)
    for c in MINORITARIAS:
        ax.annotate(
            f"{int(train.iloc[c]['despues'])}",
            (c + 0.2, train.iloc[c]["despues"]),
            textcoords="offset points",
            xytext=(0, 3),
            ha="center",
            fontsize=7,
            color="#8f2f3f",
        )
    fig.tight_layout()
    _guardar(fig, "e1_desbalanceo.png")


def figura_f1_base(metricas_base: pd.DataFrame) -> None:
    filas = metricas_base[metricas_base["metrica"].str.startswith("f1_clase_")].copy()
    filas["clase"] = [int(m.split("_")[2]) for m in filas["metrica"]]
    filas = filas.sort_values("clase")
    colores = ["#bf616a" if c in MINORITARIAS else "#5e81ac" for c in filas["clase"]]
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    ax.bar(np.arange(10), filas["valor"], color=colores)
    ax.errorbar(
        np.arange(10), filas["valor"], yerr=filas["desv_tipica"], fmt="none", ecolor="#333333", capsize=2, lw=0.8
    )
    ax.set_xticks(np.arange(10))
    ax.set_xticklabels(NOMBRES, rotation=35, ha="right")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("F1")
    ax.set_title("F1 por clase de la base (media de dos semillas)")
    for i, v in enumerate(filas["valor"]):
        ax.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=7)
    fig.tight_layout()
    _guardar(fig, "e1_f1_por_clase_base.png")


def figura_matriz(norm: np.ndarray, titulo: str, nombre: str) -> None:
    fig, ax = plt.subplots(figsize=(7.4, 6.4))
    im = ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    ax.set_xticks(np.arange(10))
    ax.set_yticks(np.arange(10))
    ax.set_xticklabels(NOMBRES, rotation=45, ha="right")
    ax.set_yticklabels(NOMBRES)
    ax.set_xlabel("Clase predicha")
    ax.set_ylabel("Clase real")
    ax.set_title(titulo)
    for i in range(10):
        for j in range(10):
            valor = norm[i, j]
            ax.text(
                j,
                i,
                f"{valor:.2f}" if valor >= 0.005 else "",
                ha="center",
                va="center",
                fontsize=6.5,
                color="white" if valor > 0.55 else "#1a1a1a",
            )
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label("Fracción de la clase real")
    fig.tight_layout()
    _guardar(fig, nombre)


def figura_matriz_absoluta(cm: np.ndarray, titulo: str, nombre: str) -> None:
    """Matriz de confusión en conteos absolutos, anotada celda a celda."""
    fig, ax = plt.subplots(figsize=(7.4, 6.4))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(np.arange(10))
    ax.set_yticks(np.arange(10))
    ax.set_xticklabels(NOMBRES, rotation=45, ha="right")
    ax.set_yticklabels(NOMBRES)
    ax.set_xlabel("Clase predicha")
    ax.set_ylabel("Clase real")
    ax.set_title(titulo)
    for i in range(10):
        for j in range(10):
            valor = int(cm[i, j])
            if valor:
                ax.text(
                    j,
                    i,
                    str(valor),
                    ha="center",
                    va="center",
                    fontsize=6.5,
                    color="white" if valor > cm.max() * 0.55 else "#1a1a1a",
                )
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label("Número de imágenes")
    fig.tight_layout()
    _guardar(fig, nombre)


def figura_ranking(ranking: pd.DataFrame) -> None:
    df = ranking.iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    etiquetas = [f"{r.clase_real} → {r.clase_predicha}" for r in df.itertuples()]
    colores = ["#bf616a" if (r.indice_real in MINORITARIAS or r.indice_predicha in MINORITARIAS) else "#5e81ac" for r in df.itertuples()]
    ax.barh(np.arange(len(df)), df["fraccion"], color=colores)
    ax.set_yticks(np.arange(len(df)))
    ax.set_yticklabels(etiquetas, fontsize=8)
    ax.set_xlabel("Fracción de los ejemplos reales de la clase")
    ax.set_title("Diez confusiones más frecuentes de la base")
    for i, (frac, n) in enumerate(zip(df["fraccion"], df["n_casos"])):
        ax.text(frac + 0.003, i, f"{frac:.3f}  ({n})", va="center", fontsize=7)
    ax.set_xlim(0, max(df["fraccion"]) * 1.28)
    fig.tight_layout()
    _guardar(fig, "e2_ranking_confusiones.png")


def figura_ejemplos_confusion(ranking: pd.DataFrame, datos: dict, probs: np.ndarray) -> None:
    """Dos ejemplos de cada clase implicada en las cinco primeras confusiones."""
    y_true, y_pred = datos["y_test"], probs.argmax(axis=1)
    fig, ejes = plt.subplots(5, 4, figsize=(7.4, 9.2))
    for fila, r in ranking.head(5).iterrows():
        i, j = int(r["indice_real"]), int(r["indice_predicha"])
        idx_real = np.where(y_true == i)[0]
        idx_pred = np.where(y_true == j)[0]
        # Prioriza ejemplos reales que el modelo predijo como la otra clase.
        confundidos = [k for k in idx_real if y_pred[k] == j]
        elegidos_real = (confundidos + [k for k in idx_real if k not in confundidos])[:2]
        elegidos_pred = list(idx_pred[:2])
        for col, idx in enumerate(elegidos_real):
            ax = ejes[fila, col]
            ax.imshow(datos["x_test"][idx, :, :, 0], cmap="gray", vmin=0, vmax=1)
            ax.set_title(f"real: {NOMBRES[i]}", fontsize=7)
            ax.axis("off")
        for col, idx in enumerate(elegidos_pred, start=2):
            ax = ejes[fila, col]
            ax.imshow(datos["x_test"][idx, :, :, 0], cmap="gray", vmin=0, vmax=1)
            ax.set_title(f"real: {NOMBRES[j]}", fontsize=7)
            ax.axis("off")
        ejes[fila, 0].set_ylabel(
            f"{i}→{j}\n{float(r['fraccion']):.2f}", fontsize=7
        )
    fig.suptitle("Parejas de las cinco primeras confusiones: dos imágenes de cada clase", fontsize=9)
    fig.tight_layout()
    _guardar(fig, "e2_ejemplos_confusiones.png")


def figura_intervenciones(resumen: pd.DataFrame, por_semilla: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.9))
    x = np.arange(len(resumen))
    ancho = 0.26
    for k, (metrica, etiqueta, color) in enumerate(
        [
            ("accuracy", "Exactitud", "#4c566a"),
            ("f1_macro", "F1 macro", "#bf616a"),
            ("f1_ponderado", "F1 ponderado", "#a3be8c"),
        ]
    ):
        vals = resumen[metrica].values
        errs = [
            por_semilla[por_semilla["configuracion"] == c][metrica].std(ddof=0)
            for c in resumen["intervencion"]
        ]
        ax1.bar(x + (k - 1) * ancho, vals, width=ancho, label=etiqueta, color=color, yerr=errs, capsize=2)
    ax1.set_xticks(x)
    ax1.set_xticklabels([ETIQUETAS_CONFIG[c] for c in resumen["intervencion"]], rotation=15, ha="right", fontsize=8)
    ax1.set_ylim(0.7, 1.0)
    ax1.set_ylabel("Valor")
    ax1.set_title("Métricas globales")
    ax1.legend(frameon=False, fontsize=7)

    ax2.bar(x - 0.18, resumen["recall_min_medio"], width=0.36, label="Recall medio", color="#bf616a")
    ax2.bar(x + 0.18, resumen["precision_min_media"], width=0.36, label="Precisión media", color="#5e81ac")
    ax2.set_xticks(x)
    ax2.set_xticklabels([ETIQUETAS_CONFIG[c] for c in resumen["intervencion"]], rotation=15, ha="right", fontsize=8)
    ax2.set_ylim(0, 1.0)
    ax2.set_ylabel("Valor")
    ax2.set_title("Media de las tres clases minoritarias")
    ax2.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    _guardar(fig, "e3_intervenciones.png")


def figura_delta_confusion(norm_base: np.ndarray, norm_mejor: np.ndarray, nombre_mejor: str) -> None:
    delta = norm_mejor - norm_base
    lim = float(np.max(np.abs(delta)))
    fig, ax = plt.subplots(figsize=(7.4, 6.4))
    im = ax.imshow(delta, cmap="RdBu_r", vmin=-lim, vmax=lim)
    ax.set_xticks(np.arange(10))
    ax.set_yticks(np.arange(10))
    ax.set_xticklabels(NOMBRES, rotation=45, ha="right")
    ax.set_yticklabels(NOMBRES)
    ax.set_xlabel("Clase predicha")
    ax.set_ylabel("Clase real")
    ax.set_title(f"Cambio de la matriz normalizada: {ETIQUETAS_CONFIG[nombre_mejor]} − base")
    for i in range(10):
        for j in range(10):
            if abs(delta[i, j]) >= 0.01:
                ax.text(j, i, f"{delta[i, j]:+.2f}", ha="center", va="center", fontsize=6)
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label("Diferencia de fracción")
    fig.tight_layout()
    _guardar(fig, "e3_delta_confusion.png")


def figura_curvas_entrenamiento(historiales: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    for config in CONFIGS:
        for semilla in SEMILLAS:
            sub = historiales[
                (historiales["configuracion"] == config) & (historiales["semilla"] == semilla)
            ]
            ax.plot(
                sub["epoca"],
                sub["val_loss"],
                color=COLORES[config],
                alpha=0.45 if semilla == SEMILLAS[1] else 0.9,
                lw=1.0,
                label=ETIQUETAS_CONFIG[config] if semilla == SEMILLAS[0] else None,
            )
    ax.set_xlabel("Época")
    ax.set_ylabel("Pérdida de validación")
    ax.set_title("Curvas de validación de las ocho corridas")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    _guardar(fig, "e3_curvas_validacion.png")


def figura_galeria_errores(errores: pd.DataFrame, datos: dict, probs: np.ndarray) -> None:
    fig, ejes = plt.subplots(4, 5, figsize=(8.6, 7.6))
    for k, (_, fila) in enumerate(errores.iterrows()):
        ax = ejes.ravel()[k]
        idx = int(fila["indice"])
        ax.imshow(datos["x_test"][idx, :, :, 0], cmap="gray", vmin=0, vmax=1)
        ax.set_title(
            f"#{idx}\nreal: {fila['clase_real']}\npred: {fila['clase_predicha']} ({fila['confianza']:.2f})",
            fontsize=6.8,
        )
        ax.axis("off")
    fig.suptitle("Veinte errores con mayor confianza en la clase equivocada", fontsize=10)
    fig.tight_layout()
    _guardar(fig, "e4_galeria_errores.png")


def figura_categorias(conteo: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.bar(
        [ETIQUETAS_CATEGORIA[c] for c in conteo["categoria"]],
        conteo["n"],
        color="#5e81ac",
    )
    ax.set_ylabel("Número de casos")
    ax.set_title("Recuento de causas en los veinte errores más confiados")
    ax.set_ylim(0, max(conteo["n"]) + 1.2)
    for i, n in enumerate(conteo["n"]):
        ax.text(i, n + 0.08, str(n), ha="center", fontsize=8)
    fig.tight_layout()
    _guardar(fig, "e4_categorias.png")


def figura_curva_pr(curva: pd.DataFrame, puntos: pd.DataFrame, curva_test: pd.DataFrame | None = None) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.7))
    ax1.plot(curva["recall"], curva["precision"], color="#4c566a", lw=1.4, label="validación")
    if curva_test is not None:
        ax1.plot(
            curva_test["recall"],
            curva_test["precision"],
            color="#bf616a",
            lw=1.0,
            ls="--",
            label="test",
        )
    estilos = {
        "argmax_multiclase": ("#4c566a", "s", "argmax multiclase"),
        "max_f1": ("#bf616a", "o", "máximo F1"),
        "recall_0.90": ("#5e81ac", "^", "recall ≥ 0,90"),
        "precision_0.90": ("#a3be8c", "D", "precisión ≥ 0,90"),
    }
    for _, p in puntos.iterrows():
        color, marcador, etiqueta = estilos[p["punto"]]
        ax1.scatter(p["recall"], p["precision"], color=color, marker=marcador, s=38, zorder=3, label=etiqueta)
        ax1.annotate(
            f"{p['recall']:.2f}, {p['precision']:.2f}",
            (p["recall"], p["precision"]),
            textcoords="offset points",
            xytext=(5, 5),
            fontsize=6.5,
        )
    ax1.set_xlabel("Recall de camisa")
    ax1.set_ylabel("Precisión de camisa")
    ax1.set_xlim(0, 1.02)
    ax1.set_ylim(0, 1.02)
    ax1.set_title("Curva precisión–recall (camisa frente al resto)")
    ax1.legend(frameon=False, fontsize=6.5, loc="lower left")

    ax2.plot(curva["umbral"], curva["f1"], color="#bf616a", lw=1.4, label="validación")
    if curva_test is not None:
        ax2.plot(curva_test["umbral"], curva_test["f1"], color="#5e81ac", lw=1.0, ls="--", label="test")
    opt = puntos[puntos["punto"] == "max_f1"].iloc[0]
    ax2.axvline(opt["umbral"], color="#4c566a", ls=":", lw=1)
    ax2.scatter([opt["umbral"]], [opt["f1"]], color="#bf616a", s=35, zorder=3)
    ax2.legend(frameon=False, fontsize=7)
    ax2.set_xlabel("Umbral de decisión")
    ax2.set_ylabel("F1 de camisa")
    ax2.set_title("F1 frente al umbral")
    ax2.set_xlim(0.05, 0.95)
    ax2.set_ylim(0, 1.02)
    fig.tight_layout()
    _guardar(fig, "e5_curva_pr.png")


def figura_umbral_clases(curva: pd.DataFrame, puntos: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.plot(curva["umbral"], curva["precision"], label="Precisión", color="#5e81ac")
    ax.plot(curva["umbral"], curva["recall"], label="Recall", color="#bf616a")
    ax.plot(curva["umbral"], curva["f1"], label="F1", color="#a3be8c", ls="--")
    for _, p in puntos[puntos["punto"] != "argmax_multiclase"].iterrows():
        ax.axvline(p["umbral"], color="#777777", ls=":", lw=0.8)
    ax.set_xlabel("Umbral de decisión")
    ax.set_ylabel("Valor")
    ax.set_xlim(0.05, 0.95)
    ax.set_ylim(0, 1.02)
    ax.set_title("Precisión, recall y F1 de camisa en función del umbral")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    _guardar(fig, "e5_umbral_precision_recall.png")


# ---------------------------------------------------------------------------
# Ejecución
# ---------------------------------------------------------------------------


def ejecutar_entrenamientos(datos: dict, forzar: bool = False) -> list[dict]:
    ruta = OUTPUTS / "probabilidades.npz"
    resultados: list[dict] = []
    if ruta.exists() and not forzar:
        with np.load(ruta, allow_pickle=False) as f:
            meta = json.loads(str(f["meta"]))
            if (
                abs(meta.get("fraccion", -1) - datos["fraccion"]) < 1e-9
                and meta.get("semillas") == list(SEMILLAS)
                and meta.get("minoritarias") == MINORITARIAS
            ):
                print("Se reutilizan las probabilidades guardadas en", ruta)
                for config in CONFIGS:
                    for semilla in SEMILLAS:
                        clave = f"{config}_{semilla}"
                        m_test = metricas(datos["y_test"], f[f"probs_test_{clave}"])
                        m_val = metricas(datos["y_val"], f[f"probs_val_{clave}"])
                        hist = pd.read_csv(OUTPUTS / f"historial_{clave}.csv")
                        resultados.append(
                            {
                                "configuracion": config,
                                "semilla": semilla,
                                "epocas_entrenadas": len(hist),
                                "mejor_epoca": int(hist["val_loss"].idxmin() + 1),
                                "segundos": float(meta["segundos"].get(clave, np.nan)),
                                "probs_test": f[f"probs_test_{clave}"],
                                "probs_val": f[f"probs_val_{clave}"],
                                "historial": hist,
                                "metricas_test": m_test,
                                "metricas_val": m_val,
                                "modelo": str((MODELOS / f"{clave}.keras").relative_to(RAIZ)),
                            }
                        )
                return resultados

    historiales = []
    segundos = {}
    for config in CONFIGS:
        for semilla in SEMILLAS:
            print(f"\n=== {config} · semilla {semilla} ===")
            r = entrenar(config, semilla, datos)
            r["historial"].to_csv(OUTPUTS / f"historial_{config}_{semilla}.csv", index=False)
            historiales.append(r["historial"])
            segundos[f"{config}_{semilla}"] = r["segundos"]
            resultados.append(r)
            print(
                f"{config} {semilla}: acc {r['metricas_test']['accuracy']:.4f} · "
                f"F1 macro {r['metricas_test']['f1_macro']:.4f} · "
                f"{r['epocas_entrenadas']} épocas · {r['segundos']:.0f} s"
            )
    np.savez_compressed(
        ruta,
        **{f"probs_test_{r['configuracion']}_{r['semilla']}": r["probs_test"] for r in resultados},
        **{f"probs_val_{r['configuracion']}_{r['semilla']}": r["probs_val"] for r in resultados},
        meta=np.array(
            json.dumps(
                {
                    "fraccion": datos["fraccion"],
                    "semillas": list(SEMILLAS),
                    "minoritarias": MINORITARIAS,
                    "segundos": segundos,
                }
            )
        ),
    )
    pd.concat(historiales, ignore_index=True).to_csv(OUTPUTS / "historiales.csv", index=False)
    return resultados


def analizar(resultados: list[dict], datos: dict) -> dict:
    """Genera CSV, elige modelos y prepara los datos de los ejercicios 2 a 6."""
    metricas_base = tabla_metricas_base(resultados)
    metricas_base.to_csv(OUTPUTS / "metricas_base.csv", index=False)

    por_semilla = tabla_por_semilla(resultados)
    por_semilla.to_csv(OUTPUTS / "metricas_por_semilla.csv", index=False)

    por_clase = tabla_por_clase(resultados)
    por_clase.to_csv(OUTPUTS / "metricas_por_clase.csv", index=False)

    resumen = tabla_intervenciones(resultados)
    resumen.to_csv(OUTPUTS / "intervenciones.csv", index=False)
    filas_semilla = []
    for r in resultados:
        filas_semilla.append(
            {
                "intervencion": r["configuracion"],
                "semilla": r["semilla"],
                "accuracy": r["metricas_test"]["accuracy"],
                "f1_macro": r["metricas_test"]["f1_macro"],
                "f1_ponderado": r["metricas_test"]["f1_ponderado"],
                "f1_camisa": r["metricas_test"]["f1"][6],
                "f1_jersey": r["metricas_test"]["f1"][2],
                "f1_abrigo": r["metricas_test"]["f1"][4],
                "recall_min_medio": float(r["metricas_test"]["recall"][MINORITARIAS].mean()),
                "precision_min_media": float(r["metricas_test"]["precision"][MINORITARIAS].mean()),
            }
        )
    pd.DataFrame(filas_semilla).to_csv(
        OUTPUTS / "intervenciones_por_semilla.csv", index=False
    )

    historiales = pd.concat([r["historial"] for r in resultados], ignore_index=True)
    historiales.to_csv(OUTPUTS / "historiales.csv", index=False)

    # Base representativa: la de mayor F1 macro de validación.
    runs_base = [r for r in resultados if r["configuracion"] == "base"]
    base = max(runs_base, key=lambda r: r["metricas_val"]["f1_macro"])
    cm_base, norm_base = matriz(datos["y_test"], base["probs_test"])
    ranking = ranking_confusiones(norm_base, cm_base)
    ranking[["clase_real", "clase_predicha", "fraccion", "n_casos"]].to_csv(
        OUTPUTS / "confusiones.csv", index=False
    )
    pd.DataFrame(
        {
            "clase_real": [NOMBRES[i] for i in range(10) for _ in range(10)],
            "clase_predicha": [NOMBRES[j] for _ in range(10) for j in range(10)],
            "n_casos": cm_base.ravel(),
            "fraccion": norm_base.ravel(),
        }
    ).to_csv(OUTPUTS / "matriz_confusion_base.csv", index=False)

    simetria = analisis_simetria(ranking, norm_base)
    simetria.to_csv(OUTPUTS / "simetria_confusiones.csv", index=False)

    errores_min = analisis_errores_minoritarias(datos["y_test"], base["probs_test"])
    pd.DataFrame([errores_min]).to_csv(OUTPUTS / "errores_minoritarias.csv", index=False)

    cota = cota_mejora_f1(
        datos["y_test"],
        base["probs_test"],
        int(ranking.iloc[0]["indice_real"]),
        int(ranking.iloc[0]["indice_predicha"]),
    )
    pd.DataFrame([cota]).to_csv(OUTPUTS / "cota_mejora_f1.csv", index=False)

    # Mejor intervención por F1 macro medio.
    mejor_config = str(resumen.sort_values("f1_macro", ascending=False).iloc[0]["intervencion"])
    runs_mejor = [r for r in resultados if r["configuracion"] == mejor_config]
    mejor = max(runs_mejor, key=lambda r: r["metricas_val"]["f1_macro"])
    _, norm_mejor = matriz(datos["y_test"], mejor["probs_test"])

    # Errores del mejor modelo.
    probs = mejor["probs_test"]
    pred = probs.argmax(axis=1)
    confianza = probs.max(axis=1)
    fallos = np.where(pred != datos["y_test"])[0]
    peores = fallos[np.argsort(-confianza[fallos])][:20]
    errores = pd.DataFrame(
        {
            "indice": peores,
            "clase_real": [NOMBRES[c] for c in datos["y_test"][peores]],
            "clase_predicha": [NOMBRES[c] for c in pred[peores]],
            "confianza": confianza[peores],
        }
    )
    errores["categoria"] = [CATEGORIAS_ASIGNADAS.get(int(i), "pendiente") for i in peores]
    errores[["indice", "clase_real", "clase_predicha", "confianza", "categoria"]].to_csv(
        OUTPUTS / "errores.csv", index=False
    )
    conteo = (
        errores.groupby("categoria", as_index=False)
        .size()
        .rename(columns={"size": "n"})
        .sort_values("n", ascending=False)
    )
    conteo.to_csv(OUTPUTS / "errores_categorias.csv", index=False)

    mejor["df_errores"] = errores

    # Curva PR de camisa: el umbral se elige en validación y se evalúa en test.
    curva, curva_test, puntos, umbrales = evaluar_umbrales(
        datos["y_val"], mejor["probs_val"], datos["y_test"], probs, clase=6
    )
    curva.to_csv(OUTPUTS / "curva_pr.csv", index=False)
    curva_test.to_csv(OUTPUTS / "curva_pr_test.csv", index=False)
    puntos.to_csv(OUTPUTS / "puntos_umbral_validacion.csv", index=False)
    umbrales.to_csv(OUTPUTS / "umbral_decision.csv", index=False)

    # Registro de parámetros.
    registro = {
        "fraccion_minoritarias": datos["fraccion"],
        "clases_minoritarias": ", ".join(str(c) for c in MINORITARIAS),
        "semilla_datos": SEMILLA_DATOS,
        "semillas_entrenamiento": ", ".join(str(s) for s in SEMILLAS),
        "epocas_max": EPOCAS_MAX,
        "paciencia": PACIENCIA,
        "lote": LOTE,
        "arquitectura": "Conv24-BN-ReLU-Pool / Conv48-BN-ReLU-Pool / Dense96-BN-ReLU-Dropout0.3 / Dense10",
        "mejor_intervencion": mejor_config,
        "corrida_mejor": f"{mejor_config}_{mejor['semilla']}",
        "base_representativa": f"base_{base['semilla']}",
        "umbral_max_f1": float(puntos.loc[puntos["punto"] == "max_f1", "umbral"].iloc[0]),
        "aumento": "flip_horizontal, rotacion=0.03, traslacion=0.08, zoom=0.08, fill=constant",
    }
    pd.DataFrame([registro]).to_csv(OUTPUTS / "registro_parametros.csv", index=False)

    # Figuras.
    figura_desbalanceo()
    figura_f1_base(metricas_base)
    figura_matriz(norm_base, "Matriz de confusión normalizada de la base", "e2_matriz_confusion_base.png")
    figura_matriz_absoluta(cm_base, "Matriz de confusión absoluta de la base", "e2_matriz_confusion_absoluta.png")
    figura_ranking(ranking)
    figura_ejemplos_confusion(ranking, datos, base["probs_test"])
    figura_intervenciones(resumen, por_semilla)
    figura_delta_confusion(norm_base, norm_mejor, mejor_config)
    figura_curvas_entrenamiento(historiales)
    figura_galeria_errores(errores, datos, probs)
    if (conteo["categoria"] == "pendiente").any():
        print("Aviso: hay errores sin categoría asignada; la figura de categorías queda pendiente.")
    else:
        figura_categorias(conteo)
    figura_curva_pr(curva, puntos, curva_test)
    figura_umbral_clases(curva, puntos)

    return {
        "metricas_base": metricas_base,
        "por_semilla": por_semilla,
        "por_clase": por_clase,
        "resumen": resumen,
        "base": base,
        "normalizada_base": norm_base,
        "ranking": ranking,
        "simetria": simetria,
        "errores_minoritarias": errores_min,
        "cota": cota,
        "mejor_config": mejor_config,
        "mejor": mejor,
        "errores": errores,
        "conteo": conteo,
        "curva": curva,
        "curva_test": curva_test,
        "puntos": puntos,
        "umbrales": umbrales,
    }


def ejecutar_todo(fraccion: float = FRACCION, forzar: bool = False) -> dict:
    configurar_entorno()
    datos = preparar_datos(fraccion=fraccion, guardar=True)
    figura_muestras(datos)
    resultados = ejecutar_entrenamientos(datos, forzar=forzar)
    return analizar(resultados, datos)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--fraccion", type=float, default=FRACCION)
    parser.add_argument("--forzar", action="store_true")
    args = parser.parse_args()
    res = ejecutar_todo(fraccion=args.fraccion, forzar=args.forzar)
    print("\nResumen de intervenciones:")
    print(res["resumen"].to_string(index=False))
    print("\nMejor intervención:", res["mejor_config"])
