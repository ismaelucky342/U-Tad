"""Práctica U5: transfer learning instrumentado sobre CIFAR-10.

El módulo es la fuente única de todos los resultados de la práctica: prepara la
partición fija de CIFAR-10, ejecuta las tres pruebas de cordura del Ejercicio 0,
entrena la fase 1 con ResNet50 y MobileNetV2, recorre el barrido de ajuste fino de
la fase 2, genera los CSV y las figuras y deja los datos necesarios para la
memoria. No lee resultados previos de ``outputs/``: todo lo que se usa se calcula
en la misma ejecución.

Uso principal, desde cualquier directorio::

    python codigo/transfer_instrumentado.py --modo completo

Para una comprobación rápida del flujo (pocas imágenes y épocas, sin tocar los
resultados de la entrega)::

    python codigo/transfer_instrumentado.py --modo humo

El modo humo escribe en ``.humo/`` y el modo completo en ``outputs/``. El script
localiza la raíz de la entrega a partir de su propia ubicación.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("OMP_NUM_THREADS", "8")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)

import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2, ResNet50
from tensorflow.keras.applications.mobilenet_v2 import (
    decode_predictions as decode_mv2,
    preprocess_input as pp_mobilenetv2,
)
from tensorflow.keras.applications.resnet50 import (
    decode_predictions as decode_resnet,
    preprocess_input as pp_resnet50,
)

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "data"
CACHE = RAIZ / ".cache_u5"
SALIDA = RAIZ / "outputs"
FIGURAS = SALIDA / "figuras"
MEMORIA = RAIZ / "memoria"

SEED = 20260101
RESOLUCION = 96
N_ENTRENAMIENTO = 2000
N_VALIDACION = 1000
N_TEST = 10000
LOTE = 64
EPOCAS_F1 = 30
PACIENCIA_F1 = 5
EPOCAS_F2 = 3
PACIENCIA_F2 = 2
TASAS = (1e-3, 1e-4, 1e-5)
PROFUNDIDADES = ("ultimo_bloque", "dos_ultimos_bloques", "toda_la_base")
BACKBONES = ("resnet50", "mobilenetv2")
NOMBRES_BACKBONE = {"resnet50": "ResNet50", "mobilenetv2": "MobileNetV2"}
CLASES = [
    "avión",
    "automóvil",
    "pájaro",
    "gato",
    "ciervo",
    "perro",
    "rana",
    "caballo",
    "barco",
    "camión",
]
NOMBRES_PROFUNDIDAD = {
    "ultimo_bloque": "Último bloque",
    "dos_ultimos_bloques": "Dos últimos bloques",
    "toda_la_base": "Toda la base",
}
# Imágenes de la prueba A: nombre, clase esperada aproximada y fuente.
IMAGENES_PRUEBA_A = [
    ("elefante.jpg", "elefante", "Keras applications test image (Google Cloud Storage)"),
    ("taza_cafe.jpg", "taza", "Wikimedia Commons: A coffee cup hand painted"),
    ("barco.jpg", "barco velero", "Wikimedia Commons: Hunter 260 sailboat Sea Esta 1246"),
    ("persona_lena.jpg", "persona", "OpenCV samples/data: lena.jpg"),
    ("babuino.jpg", "babuino", "OpenCV samples/data: baboon.jpg"),
    ("frutas.jpg", "frutas", "OpenCV samples/data: fruits.jpg"),
]
# Se rellena tras revisar la galería de 12 errores del mejor modelo. La clave es
# el índice de test de CIFAR-10 (0-9999).
CAUSAS_ASIGNADAS: dict[int, str] = {}
EXPLICACIONES_CAUSAS: dict[int, str] = {}
ETIQUETAS_CAUSA = {
    "ambiguedad_real": "Ambigüedad real",
    "confusion_fina": "Confusión de detalle fino",
    "confusion_contexto": "Confusión de contexto",
    "etiqueta_dudosa": "Etiqueta dudosa",
    "pendiente_revision": "Pendiente de revisión",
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
        "legend.fontsize": 8,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
    }
)


# ---------------------------------------------------------------------------
# Utilidades generales
# ---------------------------------------------------------------------------


def configurar_entorno(modo: str) -> None:
    global SALIDA, FIGURAS, MEMORIA
    if modo == "humo":
        SALIDA = RAIZ / ".humo" / "outputs"
        FIGURAS = SALIDA / "figuras"
        MEMORIA = RAIZ / ".humo" / "memoria"
    else:
        SALIDA = RAIZ / "outputs"
        FIGURAS = SALIDA / "figuras"
        MEMORIA = RAIZ / "memoria"
    for carpeta in (SALIDA, FIGURAS, MEMORIA, DATOS, CACHE):
        carpeta.mkdir(parents=True, exist_ok=True)
    tf.config.threading.set_intra_op_parallelism_threads(8)
    tf.config.threading.set_inter_op_parallelism_threads(2)


def fijar_semillas(semilla: int = SEED) -> None:
    tf.keras.utils.set_random_seed(semilla)


def sha256_fichero(ruta: Path) -> str:
    h = hashlib.sha256()
    with ruta.open("rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def hash_pesos(modelo: tf.keras.Model) -> str:
    h = hashlib.sha256()
    for w in modelo.weights:
        h.update(np.asarray(w.numpy(), dtype=np.float32).tobytes())
    return h.hexdigest()


def metricas_clasificacion(y_true: np.ndarray, probs: np.ndarray) -> dict:
    pred = probs.argmax(axis=1)
    p, r, f1, soporte = precision_recall_fscore_support(
        y_true, pred, labels=range(10), average=None, zero_division=0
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
        "pred": pred,
    }


def resumen_parametros(modelo: tf.keras.Model, etiqueta: str = "") -> dict:
    """Cuenta parámetros entrenables y congelados, como pide el Ejercicio 0."""
    entrenables = int(sum(np.prod(v.shape) for v in modelo.trainable_weights))
    congelados = int(sum(np.prod(v.shape) for v in modelo.non_trainable_weights))
    total = entrenables + congelados
    porcentaje = 100.0 * entrenables / total if total else 0.0
    print(
        f"[{etiqueta}] entrenables={entrenables:,} "
        f"congelados={congelados:,} ({porcentaje:.1f} % entrenable)",
        flush=True,
    )
    return {
        "entrenables": entrenables,
        "congelados": congelados,
        "porcentaje_entrenable": porcentaje,
    }


# ---------------------------------------------------------------------------
# Datos y preprocesado
# ---------------------------------------------------------------------------


def _muestra_estratificada(
    x: np.ndarray, y: np.ndarray, por_clase: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    indices = []
    for clase in range(10):
        idx = np.where(y == clase)[0]
        rng.shuffle(idx)
        indices.append(idx[:por_clase])
    sel = np.concatenate(indices)
    return x[sel], y[sel]


def cargar_datos() -> dict:
    """Carga la partición fija de CIFAR-10 desde data/ o la construye."""
    es_humo = N_ENTRENAMIENTO < 1000
    ruta = DATOS / ("cifar10_u5_humo.npz" if es_humo else "cifar10_u5.npz")
    if ruta.exists():
        with np.load(ruta) as f:
            return {
                k: f[k]
                for k in (
                    "x_train",
                    "y_train",
                    "x_val",
                    "y_val",
                    "x_test",
                    "y_test",
                )
            }
    (x_orig, y_orig), (x_test, y_test) = tf.keras.datasets.cifar10.load_data()
    y_orig = y_orig.ravel().astype("int64")
    y_test = y_test.ravel().astype("int64")
    rng = np.random.default_rng(SEED)
    n_tr = N_ENTRENAMIENTO // 10
    n_va = N_VALIDACION // 10
    idx_tr, idx_va = [], []
    for clase in range(10):
        idx_c = np.where(y_orig == clase)[0]
        rng.shuffle(idx_c)
        idx_tr.append(idx_c[:n_tr])
        idx_va.append(idx_c[n_tr : n_tr + n_va])
    idx_tr = np.concatenate(idx_tr)
    idx_va = np.concatenate(idx_va)
    # El test se mantiene equilibrado: 1 000 por clase para el modo completo.
    n_te = N_TEST // 10
    if n_te * 10 == N_TEST:
        x_test_sel, y_test_sel = [], []
        rng_te = np.random.default_rng(SEED + 1)
        for clase in range(10):
            idx_c = np.where(y_test == clase)[0]
            rng_te.shuffle(idx_c)
            x_test_sel.append(x_test[idx_c[:n_te]])
            y_test_sel.append(y_test[idx_c[:n_te]])
        x_test = np.concatenate(x_test_sel)
        y_test = np.concatenate(y_test_sel)
    datos = {
        "x_train": x_orig[idx_tr],
        "y_train": y_orig[idx_tr],
        "x_val": x_orig[idx_va],
        "y_val": y_orig[idx_va],
        "x_test": x_test[:N_TEST],
        "y_test": y_test[:N_TEST],
    }
    for k in ("x_train", "x_val", "x_test"):
        datos[k] = datos[k].astype("uint8")
    for k in ("y_train", "y_val", "y_test"):
        datos[k] = datos[k].astype("int64")
    np.savez_compressed(ruta, **datos)
    return datos


def preprocesar_np(imagenes: np.ndarray, backbone: str) -> np.ndarray:
    """Preprocesado propio del backbone sobre una copia del lote."""
    x = np.asarray(imagenes, dtype=np.float32).copy()
    if backbone == "resnet50":
        return pp_resnet50(x)
    return pp_mobilenetv2(x)


def preprocesar_tf(x: tf.Tensor, backbone: str) -> tf.Tensor:
    """Mismo preprocesado que preprocesar_np, en operaciones de TensorFlow."""
    x = tf.image.resize(x, (RESOLUCION, RESOLUCION), method="bilinear")
    x = tf.cast(x, tf.float32)
    if backbone == "resnet50":
        x = tf.stack([x[..., 2], x[..., 1], x[..., 0]], axis=-1)
        return x - tf.constant([103.939, 116.779, 123.68], dtype=tf.float32)
    return x / 127.5 - 1.0


def redimensionar_np(imagenes: np.ndarray) -> np.ndarray:
    return (
        tf.image.resize(tf.convert_to_tensor(imagenes), (RESOLUCION, RESOLUCION))
        .numpy()
        .astype("float32")
    )


def dataset_imagenes(
    x: np.ndarray,
    y: np.ndarray,
    backbone: str,
    lote: int = LOTE,
    barajar: bool = False,
    semilla: int = SEED,
) -> tf.data.Dataset:
    ds = tf.data.Dataset.from_tensor_slices((x, y))
    if barajar:
        ds = ds.shuffle(len(y), seed=semilla, reshuffle_each_iteration=True)

    def _map(xb, yb):
        return preprocesar_tf(xb, backbone), yb

    ds = ds.map(_map, num_parallel_calls=tf.data.AUTOTUNE)
    return ds.batch(lote).prefetch(tf.data.AUTOTUNE)


# ---------------------------------------------------------------------------
# Modelos y fase 2
# ---------------------------------------------------------------------------


def crear_base(
    backbone: str, pesos: str | None = "imagenet", pooling: str | None = "avg"
) -> tf.keras.Model:
    if backbone == "resnet50":
        return ResNet50(
            include_top=False,
            weights=pesos,
            input_shape=(RESOLUCION, RESOLUCION, 3),
            pooling=pooling,
        )
    return MobileNetV2(
        include_top=False,
        weights=pesos,
        input_shape=(RESOLUCION, RESOLUCION, 3),
        pooling=pooling,
    )


def indice_corte(base: tf.keras.Model, backbone: str, profundidad: str) -> int:
    if profundidad == "toda_la_base":
        return 0
    nombres = [c.name for c in base.layers]
    if backbone == "resnet50":
        pref = "conv5_block3_" if profundidad == "ultimo_bloque" else "conv5_block2_"
    else:
        pref = "block_16_" if profundidad == "ultimo_bloque" else "block_15_"
    for i, nombre in enumerate(nombres):
        if nombre.startswith(pref):
            return i
    raise ValueError(f"No se encontró el corte {pref} en {backbone}")


@tf.keras.utils.register_keras_serializable(package="aec5")
class BackboneBN(tf.keras.layers.Layer):
    """Llama al backbone con training=False (BN inferencia) o training=(modo)."""

    def __init__(self, base_model, bn_entrenamiento=False, **kwargs):
        super().__init__(**kwargs)
        self.base_model = base_model
        self.bn_entrenamiento = bool(bn_entrenamiento)

    def call(self, inputs, training=None):
        usar_entrenamiento = bool(training) and self.bn_entrenamiento
        return self.base_model(inputs, training=usar_entrenamiento)

    def get_config(self):
        cfg = super().get_config()
        cfg.update({"bn_entrenamiento": self.bn_entrenamiento})
        return cfg


def construir_modelo_fase1(backbone: str, pesos_base: str = "imagenet") -> tf.keras.Model:
    """Modelo estándar con la base congelada y cabeza GAP→Dense(10)."""
    base = crear_base(backbone, pesos=pesos_base, pooling=None)
    base.trainable = False
    for capa in base.layers:
        if not isinstance(capa, tf.keras.layers.InputLayer):
            capa.trainable = False
    inp = tf.keras.Input(shape=(RESOLUCION, RESOLUCION, 3), name="entrada")
    x = base(inp, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="gap")(x)
    out = tf.keras.layers.Dense(10, activation="softmax", name="cabeza")(x)
    return tf.keras.Model(inp, out)


def construir_modelo_fase2(
    backbone: str,
    profundidad: str,
    lr: float,
    bn_modo: str,
    pesos_cabeza: list[np.ndarray],
    pesos_base: str = "imagenet",
    compilar: bool = True,
) -> tuple[tf.keras.Model, dict]:
    """Modelo de ajuste fino con las capas anteriores al corte congeladas."""
    base = crear_base(backbone, pesos=pesos_base, pooling=None)
    cut = indice_corte(base, backbone, profundidad)
    for i, capa in enumerate(base.layers):
        if not isinstance(capa, tf.keras.layers.InputLayer):
            capa.trainable = bool(i >= cut)
            if (
                bn_modo == "inferencia"
                and i >= cut
                and isinstance(capa, tf.keras.layers.BatchNormalization)
            ):
                capa.trainable = False
    wrapper = BackboneBN(
        base,
        bn_entrenamiento=(bn_modo == "entrenamiento"),
        name="backbone_bn",
    )
    inp = tf.keras.Input(shape=(RESOLUCION, RESOLUCION, 3), name="entrada")
    x = wrapper(inp)
    x = tf.keras.layers.GlobalAveragePooling2D(name="gap")(x)
    out = tf.keras.layers.Dense(10, activation="softmax", name="cabeza")(x)
    modelo = tf.keras.Model(inp, out)
    modelo.get_layer("cabeza").set_weights(pesos_cabeza)
    if compilar:
        modelo.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=lr),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )
    info = {
        "cut": cut,
        "capa_inicio_descongelada": base.layers[cut].name if cut < len(base.layers) else "ninguna",
    }
    return modelo, info


def parametros_cabeza_alternativa(backbone_elegido: str | None = None) -> pd.DataFrame:
    """Parámetros de la cabeza con GAP frente a Flatten a 96×96."""
    filas = []
    for bb in BACKBONES:
        base = crear_base(bb, pesos=None, pooling=None)
        feature_shape = base.output_shape[1:]  # (3, 3, canales)
        canales = int(np.prod(feature_shape))
        canales_ultima = int(feature_shape[-1])
        filas.append(
            {
                "backbone": NOMBRES_BACKBONE[bb],
                "resolucion": RESOLUCION,
                "cabeza": "gap_dense10",
                "forma_caracteristica": "x".join(map(str, feature_shape)),
                "params_entrenables": int(canales_ultima * 10 + 10),
            }
        )
        filas.append(
            {
                "backbone": NOMBRES_BACKBONE[bb],
                "resolucion": RESOLUCION,
                "cabeza": "flatten_dense10",
                "forma_caracteristica": "x".join(map(str, feature_shape)),
                "params_entrenables": int(canales * 10 + 10),
            }
        )
        tf.keras.backend.clear_session()
        gc.collect()
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Ejercicio 0: prueba A, B y C
# ---------------------------------------------------------------------------


def cargar_foto_prueba(ruta: Path, lado: int = 224) -> np.ndarray:
    img = Image.open(ruta).convert("RGB").resize((lado, lado), Image.BILINEAR)
    return np.asarray(img, dtype=np.float32)


def prueba_a() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Carga los backbones con cabeza ImageNet y clasifica seis fotos."""
    filas, filas_control = [], []
    rutas = [DATOS / "prueba_a" / nombre for nombre, _, _ in IMAGENES_PRUEBA_A]
    for ruta, (_, esperado, fuente) in zip(rutas, IMAGENES_PRUEBA_A):
        if not ruta.exists():
            raise FileNotFoundError(f"Falta la imagen de prueba A: {ruta}")
    fotos = np.stack([cargar_foto_prueba(r) for r in rutas], axis=0)
    for bb in BACKBONES:
        ctor = ResNet50 if bb == "resnet50" else MobileNetV2
        decode = decode_resnet if bb == "resnet50" else decode_mv2
        pp = pp_resnet50 if bb == "resnet50" else pp_mobilenetv2
        modelo = ctor(weights="imagenet", include_top=True, classes=1000)
        # Correcto: preprocesado específico una sola vez sobre una copia.
        lote = pp(fotos.copy())
        preds = modelo.predict(lote, batch_size=len(fotos), verbose=0)
        for (ruta, (_, esperado, fuente)), fila_pred in zip(
            zip(rutas, IMAGENES_PRUEBA_A), decode(preds, top=3)
        ):
            top = list(fila_pred)
            filas.append(
                {
                    "imagen": ruta.name,
                    "esperado": esperado,
                    "fuente": fuente,
                    "backbone": NOMBRES_BACKBONE[bb],
                    "top1": top[0][1],
                    "prob1": float(top[0][2]),
                    "top2": top[1][1],
                    "prob2": float(top[1][2]),
                    "top3": top[2][1],
                    "prob3": float(top[2][2]),
                }
            )
        # Control 1: preprocesado genérico /255 en vez del específico.
        lote_generico = fotos.copy() / 255.0
        preds_gen = modelo.predict(lote_generico, batch_size=len(fotos), verbose=0)
        # Control 2: doble preprocesado (reutilizando el array ya modificado).
        lote_doble = fotos.copy()
        lote_doble = pp(lote_doble)
        mutado = lote_doble.copy()
        lote_doble = pp(lote_doble)
        preds_doble = modelo.predict(lote_doble, batch_size=len(fotos), verbose=0)
        for i, ruta in enumerate(rutas):
            top_gen = decode(preds_gen[i : i + 1], top=1)[0][0]
            top_doble = decode(preds_doble[i : i + 1], top=1)[0][0]
            filas_control.append(
                {
                    "imagen": ruta.name,
                    "backbone": NOMBRES_BACKBONE[bb],
                    "top1_correcto": filas[-len(rutas) + i]["top1"],
                    "prob1_correcto": filas[-len(rutas) + i]["prob1"],
                    "top1_generico": top_gen[1],
                    "prob1_generico": float(top_gen[2]),
                    "top1_doble": top_doble[1],
                    "prob1_doble": float(top_doble[2]),
                }
            )
        tf.keras.backend.clear_session()
        gc.collect()
    return pd.DataFrame(filas), pd.DataFrame(filas_control)


class PararAlMemorizar(tf.keras.callbacks.Callback):
    def __init__(self, objetivo: float = 0.995):
        super().__init__()
        self.objetivo = objetivo
        self.primera_epoca = None

    def on_epoch_end(self, epoch, logs=None):
        logs = logs or {}
        acc = float(logs.get("accuracy", logs.get("acc", 0.0)))
        if acc >= self.objetivo and self.primera_epoca is None:
            self.primera_epoca = epoch + 1
            self.model.stop_training = True


def prueba_b(datos: dict, backbone: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Sobreajusta 200 imágenes con el modelo completo, sin regularización."""
    rng = np.random.default_rng(SEED + 7)
    disponibles = len(datos["y_train"]) // 10
    por_clase = min(20, disponibles)
    x200, y200 = _muestra_estratificada(
        datos["x_train"], datos["y_train"], por_clase, rng
    )
    fijar_semillas(SEED)
    base = crear_base(backbone, pesos="imagenet", pooling=None)
    inp = tf.keras.Input(shape=(RESOLUCION, RESOLUCION, 3))
    x = base(inp, training=True)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    out = tf.keras.layers.Dense(10, activation="softmax")(x)
    modelo = tf.keras.Model(inp, out)
    modelo.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    ds = dataset_imagenes(
        x200, y200, backbone, lote=32, barajar=False, semilla=SEED
    )
    parada = PararAlMemorizar(0.995)
    hist = modelo.fit(ds, epochs=40, callbacks=[parada], verbose=0, shuffle=False)
    hist_df = pd.DataFrame(
        {
            "epoca": np.arange(1, len(hist.history["loss"]) + 1),
            "loss": hist.history["loss"],
            "accuracy": hist.history["accuracy"],
        }
    )
    resumen = pd.DataFrame(
        [
            {
                "backbone": NOMBRES_BACKBONE[backbone],
                "n_imagenes": len(y200),
                "lote": 32,
                "learning_rate": 1e-3,
                "epocas_ejecutadas": len(hist_df),
                "primera_epoca_ge_0995": parada.primera_epoca,
                "exactitud_final": float(hist_df["accuracy"].iloc[-1]),
                "exactitud_maxima": float(hist_df["accuracy"].max()),
                "regularizacion": "ninguna",
                "aumento_datos": "ninguno",
            }
        ]
    )
    tf.keras.backend.clear_session()
    gc.collect()
    return hist_df, resumen


def parametros_por_fase(backbone_elegido: str) -> pd.DataFrame:
    """Ejercicio 0-C: parámetros entrenables y congelados por fase."""
    filas = []
    for bb in BACKBONES:
        modelo = construir_modelo_fase1(bb)
        r = resumen_parametros(modelo, f"fase1-{bb}")
        filas.append(
            {
                "backbone": NOMBRES_BACKBONE[bb],
                "fase": "fase1",
                "profundidad": "base_congelada",
                "bn_modo": "inferencia",
                "entrenables": r["entrenables"],
                "congelados": r["congelados"],
                "porcentaje_entrenable": round(r["porcentaje_entrenable"], 4),
            }
        )
        tf.keras.backend.clear_session()
        gc.collect()
    # Pesos de cabeza cualesquiera para contar parámetros de fase 2.
    for bb in [backbone_elegido]:
        dimension = 2048 if bb == "resnet50" else 1280
        cabeza_dummy = [np.zeros((dimension, 10), np.float32), np.zeros((10,), np.float32)]
        for prof in PROFUNDIDADES:
            for bn_modo in ("inferencia", "entrenamiento"):
                modelo, _ = construir_modelo_fase2(
                    bb, prof, 1e-4, bn_modo, cabeza_dummy, compilar=False
                )
                r = resumen_parametros(modelo, f"fase2-{bb}-{prof}-{bn_modo}")
                filas.append(
                    {
                        "backbone": NOMBRES_BACKBONE[bb],
                        "fase": "fase2",
                        "profundidad": prof,
                        "bn_modo": bn_modo,
                        "entrenables": r["entrenables"],
                        "congelados": r["congelados"],
                        "porcentaje_entrenable": round(r["porcentaje_entrenable"], 4),
                    }
                )
                tf.keras.backend.clear_session()
                gc.collect()
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# Fase 1
# ---------------------------------------------------------------------------


def extraer_features(
    modelo: tf.keras.Model, x: np.ndarray, backbone: str, lote: int = 32
) -> tuple[np.ndarray, float]:
    t0 = time.time()
    salida = []
    for i in range(0, len(x), lote):
        xb = redimensionar_np(x[i : i + lote])
        xb = preprocesar_np(xb, backbone)
        salida.append(modelo.predict(xb, batch_size=lote, verbose=0))
    return np.concatenate(salida, axis=0), time.time() - t0


def entrenar_fase1(backbone: str, datos: dict) -> tuple[dict, pd.DataFrame, list[np.ndarray]]:
    fijar_semillas(SEED)
    base = crear_base(backbone, pesos="imagenet", pooling="avg")
    f_train, t_ext_train = extraer_features(base, datos["x_train"], backbone)
    f_val, t_ext_val = extraer_features(base, datos["x_val"], backbone)
    f_test, t_ext_test = extraer_features(base, datos["x_test"], backbone)
    # Cabeza: misma semilla antes de construirla.
    fijar_semillas(SEED)
    cabeza = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=(f_train.shape[1],)),
            tf.keras.layers.Dense(10, activation="softmax"),
        ]
    )
    cabeza.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    parada = tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=PACIENCIA_F1,
        min_delta=1e-4,
        restore_best_weights=True,
        verbose=0,
    )
    t0 = time.time()
    hist = cabeza.fit(
        f_train,
        datos["y_train"],
        validation_data=(f_val, datos["y_val"]),
        epochs=EPOCAS_F1,
        batch_size=LOTE,
        callbacks=[parada],
        verbose=0,
    )
    t_cabeza = time.time() - t0
    hist_df = pd.DataFrame(
        {
            "fase": "fase1",
            "epoca": np.arange(1, len(hist.history["loss"]) + 1),
            "loss": hist.history["loss"],
            "accuracy": hist.history["accuracy"],
            "val_loss": hist.history["val_loss"],
            "val_accuracy": hist.history["val_accuracy"],
        }
    )
    idx_opt = int(np.argmin(hist_df["val_loss"].to_numpy()))
    epoca_opt = int(hist_df.loc[idx_opt, "epoca"])
    val_loss_min = float(hist_df.loc[idx_opt, "val_loss"])
    probs_val = cabeza.predict(f_val, batch_size=256, verbose=0)
    probs_test = cabeza.predict(f_test, batch_size=256, verbose=0)
    m_val = metricas_clasificacion(datos["y_val"], probs_val)
    m_test = metricas_clasificacion(datos["y_test"], probs_test)
    params = int(cabeza.count_params())
    seg_epoca_cabeza = t_cabeza / max(1, len(hist_df))
    seg_epoca_equivalente = t_ext_train + seg_epoca_cabeza
    detalle = {
        "backbone": backbone,
        "resolucion": RESOLUCION,
        "params_entrenables": params,
        "epoca_optima": epoca_opt,
        "val_loss_min": val_loss_min,
        "val_acc": m_val["accuracy"],
        "test_acc": m_test["accuracy"],
        "val_f1_macro": m_val["f1_macro"],
        "test_f1_macro": m_test["f1_macro"],
        "seg_por_epoca": seg_epoca_equivalente,
        "tiempo_extraccion_train_s": t_ext_train,
        "tiempo_extraccion_val_s": t_ext_val,
        "tiempo_extraccion_test_s": t_ext_test,
        "tiempo_cabeza_s": t_cabeza,
        "seg_por_epoca_cabeza_s": seg_epoca_cabeza,
        "epocas_entrenadas": int(len(hist_df)),
        "lote": LOTE,
        "semilla": SEED,
        "head_weight_files": "",
    }
    # Guardar pesos de la cabeza y probabilidades de test/val en caché.
    np.savez_compressed(
        CACHE / f"cabeza_{backbone}.npz",
        *cabeza.get_weights(),
    )
    np.savez_compressed(
        CACHE / f"fase1_{backbone}_probs.npz",
        probs_val=probs_val,
        probs_test=probs_test,
    )
    hist_df.to_csv(SALIDA / f"fase1_historial_{backbone}.csv", index=False)
    pesos = [w.copy() for w in cabeza.get_weights()]
    tf.keras.backend.clear_session()
    gc.collect()
    return detalle, hist_df, pesos


# ---------------------------------------------------------------------------
# Fase 2
# ---------------------------------------------------------------------------


def entrenar_fase2(
    backbone: str,
    profundidad: str,
    lr: float,
    bn_modo: str,
    datos: dict,
    pesos_cabeza: list[np.ndarray],
    fase1_test_acc: float,
    verbose: int = 0,
) -> tuple[dict, pd.DataFrame, np.ndarray, np.ndarray]:
    fijar_semillas(SEED)
    modelo, info = construir_modelo_fase2(
        backbone, profundidad, lr, bn_modo, pesos_cabeza
    )
    params = int(sum(np.prod(v.shape) for v in modelo.trainable_weights))
    hash_inicial = hash_pesos(modelo)
    ds_train = dataset_imagenes(
        datos["x_train"],
        datos["y_train"],
        backbone,
        lote=LOTE,
        barajar=True,
        semilla=SEED,
    )
    ds_val = dataset_imagenes(
        datos["x_val"], datos["y_val"], backbone, lote=LOTE, barajar=False
    )
    ds_test = dataset_imagenes(
        datos["x_test"], datos["y_test"], backbone, lote=32, barajar=False
    )
    parada = tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=PACIENCIA_F2,
        min_delta=1e-4,
        restore_best_weights=True,
        verbose=0,
    )
    t0 = time.time()
    hist = modelo.fit(
        ds_train,
        validation_data=ds_val,
        epochs=EPOCAS_F2,
        callbacks=[parada],
        verbose=verbose,
        shuffle=False,
    )
    t_train = time.time() - t0
    hist_df = pd.DataFrame(
        {
            "fase": "fase2",
            "epoca": np.arange(1, len(hist.history["loss"]) + 1),
            "loss": hist.history["loss"],
            "accuracy": hist.history["accuracy"],
            "val_loss": hist.history["val_loss"],
            "val_accuracy": hist.history["val_accuracy"],
        }
    )
    idx_opt = int(np.argmin(hist_df["val_loss"].to_numpy()))
    epoca_opt = int(hist_df.loc[idx_opt, "epoca"])
    val_loss_min = float(hist_df.loc[idx_opt, "val_loss"])
    val_acc_hist = float(hist_df.loc[idx_opt, "val_accuracy"])
    probs_val = modelo.predict(ds_val, verbose=0)
    m_val = metricas_clasificacion(datos["y_val"], probs_val)
    t0 = time.time()
    probs_test = modelo.predict(ds_test, verbose=0)
    t_test = time.time() - t0
    m_test = metricas_clasificacion(datos["y_test"], probs_test)
    detalle = {
        "backbone": backbone,
        "bloques_descongelados": profundidad,
        "learning_rate": lr,
        "bn_modo": bn_modo,
        "params_entrenables": params,
        "epoca_optima": epoca_opt,
        "val_loss_min": val_loss_min,
        "val_acc": m_val["accuracy"],
        "val_acc_historial": val_acc_hist,
        "test_acc": m_test["accuracy"],
        "delta_vs_fase1": m_test["accuracy"] - fase1_test_acc,
        "val_f1_macro": m_val["f1_macro"],
        "test_f1_macro": m_test["f1_macro"],
        "epocas_entrenadas": int(len(hist_df)),
        "tiempo_entrenamiento_s": t_train,
        "seg_por_epoca_s": t_train / max(1, len(hist_df)),
        "tiempo_test_s": t_test,
        "hash_pesos_iniciales": hash_inicial,
        "cut": info["cut"],
        "capa_inicio_descongelada": info["capa_inicio_descongelada"],
        "semilla": SEED,
        "lote": LOTE,
    }
    tf.keras.backend.clear_session()
    gc.collect()
    return detalle, hist_df, probs_val, probs_test


# ---------------------------------------------------------------------------
# Figuras y análisis
# ---------------------------------------------------------------------------


def figura_prueba_b(hist: pd.DataFrame, backbone: str) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(hist["epoca"], hist["accuracy"], marker="o", ms=3, label="Exactitud de entrenamiento")
    ax.axhline(0.995, color="tab:red", ls="--", lw=1, label="Objetivo 0,995")
    ax.set_xlabel("Época")
    ax.set_ylabel("Exactitud")
    ax.set_ylim(0, 1.02)
    ax.set_title(
        f"Prueba B · Memorización de 200 imágenes · {NOMBRES_BACKBONE[backbone]} · "
        f"{RESOLUCION}×{RESOLUCION} · Adam 1e-3 · lote 32"
    )
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig_prueba_b_memorizacion.png")
    plt.close(fig)


def figura_fase1(historiales: dict[str, pd.DataFrame], fase1_df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
    for bb in BACKBONES:
        h = historiales[bb]
        axes[0].plot(h["epoca"], h["val_loss"], label=NOMBRES_BACKBONE[bb])
        axes[1].plot(h["epoca"], h["val_accuracy"], label=NOMBRES_BACKBONE[bb])
    axes[0].set_title("Pérdida de validación · fase 1")
    axes[0].set_xlabel("Época")
    axes[0].set_ylabel("Pérdida (entropía cruzada)")
    axes[1].set_title("Exactitud de validación · fase 1")
    axes[1].set_xlabel("Época")
    axes[1].set_ylabel("Exactitud")
    axes[1].set_ylim(0, 1)
    for ax in axes:
        ax.legend()
    fig.suptitle(
        f"Fase 1 · base congelada · {RESOLUCION}×{RESOLUCION} · semilla {SEED} · lote {LOTE}",
        fontsize=9.5,
    )
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig_fase1_backbones.png")
    plt.close(fig)


def figura_fase2(fase2_df: pd.DataFrame) -> None:
    inf = fase2_df[fase2_df["bn_modo"] == "inferencia"].copy()
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.2))
    for ax, metrica, titulo in [
        (axes[0], "val_acc", "Exactitud de validación"),
        (axes[1], "test_acc", "Exactitud de test (solo lectura)"),
    ]:
        pivot = inf.pivot(
            index="bloques_descongelados", columns="learning_rate", values=metrica
        )
        pivot = pivot.reindex([p for p in PROFUNDIDADES if p in pivot.index])
        sns.heatmap(
            pivot,
            annot=True,
            fmt=".3f",
            cmap="viridis",
            vmin=max(0.0, float(inf[metrica].min()) - 0.02),
            vmax=min(1.0, float(inf[metrica].max()) + 0.02),
            ax=ax,
            cbar_kws={"label": titulo.lower()},
        )
        ax.set_title(f"{titulo} · BN inferencia")
        ax.set_xlabel("Tasa de aprendizaje")
        ax.set_ylabel("Bloques descongelados")
        ax.set_yticklabels(
            [NOMBRES_PROFUNDIDAD.get(t.get_text(), t.get_text()) for t in ax.get_yticklabels()],
            rotation=0,
        )
    fig.suptitle(
        f"Fase 2 · barrido 3 profundidades × 3 tasas · {RESOLUCION}×{RESOLUCION} · "
        f"lote {LOTE} · semilla {SEED}",
        fontsize=9.5,
    )
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig_fase2_sweep.png")
    plt.close(fig)


def figura_curvas(curvas: pd.DataFrame, lectura: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.2))
    fin_f1 = int((curvas["fase"] == "fase1").sum())
    for ax, y1, y2, titulo, ylabel in [
        (axes[0], "loss", "val_loss", "Pérdida", "Pérdida (entropía cruzada)"),
        (axes[1], "accuracy", "val_accuracy", "Exactitud", "Exactitud"),
    ]:
        ax.plot(curvas["epoca"], curvas[y1], label="Entrenamiento", color="tab:blue")
        ax.plot(curvas["epoca"], curvas[y2], label="Validación", color="tab:orange")
        ax.axvline(fin_f1 + 0.5, color="black", ls="--", lw=1.2, label="Descongelado")
        ax.scatter(
            [lectura["epoca_optima_f1"]],
            [lectura["valor_optimo_f1"] if y1 == "loss" else lectura["val_acc_optima_f1"]],
            marker="*",
            s=110,
            color="tab:green",
            zorder=5,
            label="Óptimo fase 1",
        )
        ax.scatter(
            [fin_f1 + lectura["epoca_optima_f2"]],
            [lectura["valor_optimo_f2"] if y1 == "loss" else lectura["val_acc_optima_f2"]],
            marker="*",
            s=140,
            color="tab:red",
            zorder=5,
            label="Óptimo fase 2",
        )
        ax.set_xlabel("Época acumulada")
        ax.set_ylabel(ylabel)
        ax.set_title(titulo)
        ax.legend(loc="best", fontsize=7.5)
    fig.suptitle(
        f"Curvas de la mejor configuración · {NOMBRES_BACKBONE[lectura['backbone']]} · "
        f"{RESOLUCION}×{RESOLUCION} · LR {lectura['learning_rate']:g} · "
        f"{NOMBRES_PROFUNDIDAD[lectura['bloques_descongelados']]} · BN {lectura['bn_modo']}",
        fontsize=9.2,
    )
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig_curvas_fases.png")
    plt.close(fig)


def figura_matriz(matriz_norm: np.ndarray) -> None:
    fig, ax = plt.subplots(figsize=(8.2, 6.8))
    sns.heatmap(
        matriz_norm,
        annot=True,
        fmt=".2f",
        cmap="Blues",
        vmin=0,
        vmax=1,
        xticklabels=CLASES,
        yticklabels=CLASES,
        cbar_kws={"label": "Fracción de la clase real"},
        ax=ax,
        annot_kws={"fontsize": 7.5},
    )
    ax.set_xlabel("Clase predicha")
    ax.set_ylabel("Clase real")
    ax.set_title("Matriz de confusión normalizada por filas · mejor configuración")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig_matriz_confusion.png")
    plt.close(fig)


def figura_galeria(
    x_test: np.ndarray,
    y_test: np.ndarray,
    probs_test: np.ndarray,
    errores: pd.DataFrame,
) -> None:
    n = len(errores)
    cols = 4
    filas = int(np.ceil(n / cols))
    fig, axes = plt.subplots(filas, cols, figsize=(12.2, 2.9 * filas))
    axes = np.atleast_1d(axes).ravel()
    for ax in axes:
        ax.axis("off")
    for ax, (_, fila) in zip(axes, errores.iterrows()):
        idx = int(fila["indice_test"])
        ax.imshow(x_test[idx].astype("uint8"), interpolation="nearest")
        ax.set_title(
            f"Real: {fila['clase_real']} | Pred: {fila['clase_predicha']}\n"
            f"Confianza: {fila['confianza']:.3f} | {ETIQUETAS_CAUSA.get(fila['causa'], fila['causa'])}",
            fontsize=8.3,
            pad=4,
        )
        ax.axis("off")
    fig.suptitle(
        "Doce errores más confiados del mejor modelo en test · "
        f"{RESOLUCION}×{RESOLUCION} · probabilidad de la clase predicha",
        fontsize=9.5,
    )
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig_galeria_errores.png")
    plt.close(fig)


def analizar_errores(
    y_test: np.ndarray,
    probs_test: np.ndarray,
    x_test: np.ndarray,
    n_galeria: int = 12,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    m = metricas_clasificacion(y_test, probs_test)
    pred = m["pred"]
    cm = confusion_matrix(y_test, pred, labels=range(10))
    with np.errstate(divide="ignore", invalid="ignore"):
        cm_norm = np.where(cm.sum(axis=1, keepdims=True) > 0, cm / cm.sum(axis=1, keepdims=True), 0.0)
    # Errores más confiados (mayor probabilidad de la clase predicha).
    conf_pred = probs_test[np.arange(len(pred)), pred]
    idx_err = np.where(pred != y_test)[0]
    orden = idx_err[np.argsort(-conf_pred[idx_err], kind="stable")][:n_galeria]
    filas_err = []
    for idx in orden:
        causa = CAUSAS_ASIGNADAS.get(int(idx), "pendiente_revision")
        filas_err.append(
            {
                "indice_test": int(idx),
                "clase_real": CLASES[int(y_test[idx])],
                "clase_predicha": CLASES[int(pred[idx])],
                "clase_real_idx": int(y_test[idx]),
                "clase_predicha_idx": int(pred[idx]),
                "confianza": float(conf_pred[idx]),
                "causa": causa,
                "explicacion": EXPLICACIONES_CAUSAS.get(int(idx), ""),
            }
        )
    errores = pd.DataFrame(filas_err)
    # Matriz en formato largo y ranking de confusiones.
    filas_matriz = []
    for i in range(10):
        for j in range(10):
            filas_matriz.append(
                {
                    "clase_real": CLASES[i],
                    "clase_predicha": CLASES[j],
                    "indice_real": i,
                    "indice_predicha": j,
                    "casos": int(cm[i, j]),
                    "fraccion": float(cm_norm[i, j]),
                }
            )
    matriz_larga = pd.DataFrame(filas_matriz)
    ranking = (
        matriz_larga[matriz_larga["indice_real"] != matriz_larga["indice_predicha"]]
        .sort_values(
            ["fraccion", "casos", "indice_real", "indice_predicha"],
            ascending=[False, False, True, True],
        )
        .head(10)
        .reset_index(drop=True)
    )
    return m, matriz_larga, errores, {"cm": cm, "cm_norm": cm_norm}, ranking


def lectura_de_curvas(
    curvas: pd.DataFrame, fase1_opt: int, fase2_opt: int, fase1_test_acc: float,
    fase2_test_acc: float, tiempo_f1: float, tiempo_f2: float,
    val_acc_f1_opt: float, val_acc_f2_opt: float,
) -> dict:
    f1 = curvas[curvas["fase"] == "fase1"].reset_index(drop=True)
    f2 = curvas[curvas["fase"] == "fase2"].reset_index(drop=True)
    e1 = len(f1)
    val_loss_f1_min = float(f1.loc[fase1_opt - 1, "val_loss"])
    val_loss_f2_min = float(f2.loc[fase2_opt - 1, "val_loss"])
    salto_vs_ultima = float(f2.loc[0, "val_loss"] - f1.loc[e1 - 1, "val_loss"])
    salto_vs_minimo = float(f2.loc[0, "val_loss"] - val_loss_f1_min)
    supera_loss = [int(i + 1) for i in range(len(f2)) if float(f2.loc[i, "val_loss"]) < val_loss_f1_min]
    supera_acc = [int(i + 1) for i in range(len(f2)) if float(f2.loc[i, "val_accuracy"]) > val_acc_f1_opt]
    brecha_f1 = float(f1.loc[e1 - 1, "accuracy"] - f1.loc[e1 - 1, "val_accuracy"])
    brecha_f2 = float(f2.loc[len(f2) - 1, "accuracy"] - f2.loc[len(f2) - 1, "val_accuracy"])
    ratio_tiempo = tiempo_f2 / tiempo_f1 if tiempo_f1 > 0 else float("nan")
    return {
        "epoca_optima_f1": int(fase1_opt),
        "valor_optimo_f1": val_loss_f1_min,
        "val_acc_optima_f1": float(val_acc_f1_opt),
        "epoca_optima_f2": int(fase2_opt),
        "valor_optimo_f2": val_loss_f2_min,
        "val_acc_optima_f2": float(val_acc_f2_opt),
        "salto_val_loss_primera_epoca_vs_ultima_f1": salto_vs_ultima,
        "salto_val_loss_primera_epoca_vs_min_f1": salto_vs_minimo,
        "epocas_f2_para_superar_val_loss_f1": supera_loss[0] if supera_loss else float("nan"),
        "epocas_f2_para_superar_val_acc_f1": supera_acc[0] if supera_acc else float("nan"),
        "brecha_train_val_final_f1": brecha_f1,
        "brecha_train_val_final_f2": brecha_f2,
        "mejora_test_f1_a_f2": float(fase2_test_acc - fase1_test_acc),
        "test_acc_f1": float(fase1_test_acc),
        "test_acc_f2": float(fase2_test_acc),
        "tiempo_fase1_s": float(tiempo_f1),
        "tiempo_fase2_s": float(tiempo_f2),
        "ratio_tiempo_f2_f1": ratio_tiempo,
        "mejora_test_por_epoca_f2": float(
            (fase2_test_acc - fase1_test_acc) / max(1, len(f2))
        ),
    }


def guardar_entorno(extra: dict | None = None) -> None:
    lineas = [
        f"Fecha de ejecución: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Python: {sys.version.split()[0]}",
        f"TensorFlow: {tf.__version__}",
        f"Keras: {tf.keras.__version__}",
        f"NumPy: {np.__version__}",
        f"pandas: {pd.__version__}",
        f"scikit-learn: {__import__('sklearn').__version__}",
        f"matplotlib: {matplotlib.__version__}",
        f"seaborn: {sns.__version__}",
        f"CPU: {platform.processor()}",
        f"Núcleos lógicos: {os.cpu_count()}",
        "GPU: ninguna (TensorFlow CPU)",
        f"Semilla: {SEED}",
        f"Resolución: {RESOLUCION}x{RESOLUCION}",
        f"Subconjunto: train={N_ENTRENAMIENTO}, val={N_VALIDACION}, test={N_TEST}",
        f"Lote: {LOTE}",
        f"Épocas máximas fase 1: {EPOCAS_F1} (paciencia {PACIENCIA_F1})",
        f"Épocas máximas fase 2: {EPOCAS_F2} (paciencia {PACIENCIA_F2})",
        f"Tasas fase 2: {list(TASAS)}",
        f"Profundidades: {list(PROFUNDIDADES)}",
    ]
    if extra:
        for k, v in extra.items():
            lineas.append(f"{k}: {v}")
    (SALIDA / "entorno.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------


def ejecutar(modo: str) -> None:
    global N_ENTRENAMIENTO, N_VALIDACION, N_TEST, EPOCAS_F1, PACIENCIA_F1, EPOCAS_F2, PACIENCIA_F2, TASAS
    if modo == "humo":
        N_ENTRENAMIENTO = 100
        N_VALIDACION = 50
        N_TEST = 200
        EPOCAS_F1 = 2
        PACIENCIA_F1 = 1
        EPOCAS_F2 = 1
        PACIENCIA_F2 = 1
        TASAS = (1e-3, 1e-4)
    configurar_entorno(modo)
    guardar_entorno({"modo": modo})
    print("== Cargando datos ==", flush=True)
    datos = cargar_datos()
    for nombre, x, y in [
        ("train", datos["x_train"], datos["y_train"]),
        ("val", datos["x_val"], datos["y_val"]),
        ("test", datos["x_test"], datos["y_test"]),
    ]:
        print(nombre, x.shape, np.bincount(y, minlength=10).tolist(), flush=True)
    # Comprobación de preprocesado tf frente a numpy.
    muestra = datos["x_train"][:8]
    difs = {}
    for bb in BACKBONES:
        x_np = preprocesar_np(redimensionar_np(muestra), bb)
        x_tf = preprocesar_tf(tf.convert_to_tensor(muestra), bb).numpy()
        difs[bb] = float(np.max(np.abs(x_np - x_tf)))
    print("Diferencia max preprocesado tf/np:", difs, flush=True)
    evidencia = [
        {
            "incidencia": "6_normalizacion",
            "prueba": f"max_abs_diff_tf_vs_np_{bb}",
            "resultado": difs[bb],
            "detalle": "mismo preprocesado en train/val/test; se aplica una función única",
        }
        for bb in BACKBONES
    ]
    # Prueba A.
    print("== Ejercicio 0: Prueba A ==", flush=True)
    pa, pa_ctrl = prueba_a()
    pa.to_csv(SALIDA / "prueba_a_predicciones.csv", index=False)
    pa_ctrl.to_csv(SALIDA / "prueba_a_control.csv", index=False)
    for bb_nombre in pa["backbone"].unique():
        print(bb_nombre, "Prueba A guardada", flush=True)
    evidencia.append(
        {
            "incidencia": "1_preprocesado_generico",
            "prueba": "prueba_a_control",
            "resultado": "ver prueba_a_control.csv",
            "detalle": "comparación top-1 con preprocesado correcto frente a /255",
        }
    )
    evidencia.append(
        {
            "incidencia": "2_doble_preprocesado",
            "prueba": "prueba_a_control",
            "resultado": "ver prueba_a_control.csv",
            "detalle": "preprocesado aplicado dos veces sobre el mismo array mutado",
        }
    )
    # Prueba B: se ejecuta con MobileNetV2 como control rápido; si luego se elige
    # ResNet50 se repite con el elegido.
    print("== Ejercicio 0: Prueba B ==", flush=True)
    pb_hist, pb_res = prueba_b(datos, "mobilenetv2")
    pb_hist.to_csv(SALIDA / "prueba_b_memorizacion.csv", index=False)
    pb_res.to_csv(SALIDA / "prueba_b_resumen.csv", index=False)
    figura_prueba_b(pb_hist, "mobilenetv2")
    # Ejercicio 1.
    print("== Ejercicio 1: fase 1 ==", flush=True)
    fase1_detalles, historiales_f1, pesos_cabeza = [], {}, {}
    for bb in BACKBONES:
        det, hist, pesos = entrenar_fase1(bb, datos)
        fase1_detalles.append(det)
        historiales_f1[bb] = hist
        pesos_cabeza[bb] = pesos
        print("fase1", bb, det, flush=True)
    f1_det = pd.DataFrame(fase1_detalles)
    f1_det.to_csv(SALIDA / "fase1_detalle.csv", index=False)
    orden = f1_det.sort_values(
        ["val_acc", "val_loss_min", "seg_por_epoca"],
        ascending=[False, True, True],
    ).reset_index(drop=True)
    backbone_elegido = str(orden.loc[0, "backbone"])
    (SALIDA / "seleccion_backbone.txt").write_text(
        "Selección por validación: mayor val_acc, desempate menor val_loss_min y "
        f"menor tiempo por época.\nElegido: {NOMBRES_BACKBONE[backbone_elegido]}\n",
        encoding="utf-8",
    )
    print("Backbone elegido:", backbone_elegido, flush=True)
    f1_tabla = f1_det[
        [
            "backbone",
            "resolucion",
            "params_entrenables",
            "epoca_optima",
            "val_loss_min",
            "val_acc",
            "test_acc",
            "seg_por_epoca",
        ]
    ].copy()
    f1_tabla["backbone"] = f1_tabla["backbone"].map(NOMBRES_BACKBONE)
    f1_tabla.to_csv(SALIDA / "fase1.csv", index=False)
    parametros_cabeza_alternativa(backbone_elegido).to_csv(
        SALIDA / "cabeza_gap_vs_flatten.csv", index=False
    )
    figura_fase1(historiales_f1, f1_tabla)
    # Si el backbone elegido no es MobileNetV2, repetir Prueba B con el elegido.
    if backbone_elegido != "mobilenetv2":
        pb_hist2, pb_res2 = prueba_b(datos, backbone_elegido)
        pb_hist2.to_csv(SALIDA / "prueba_b_memorizacion.csv", index=False)
        pb_res2.to_csv(SALIDA / "prueba_b_resumen.csv", index=False)
        figura_prueba_b(pb_hist2, backbone_elegido)
    evidencia.append(
        {
            "incidencia": "3_resolucion",
            "prueba": "mapa_caracteristicas_32_vs_96",
            "resultado": "ver memoria/incidencias_evidencia.csv",
            "detalle": "se comprueba la forma del mapa final a 32 y a 96",
        }
    )
    # Prueba C: parámetros por fase.
    print("== Ejercicio 0: Prueba C ==", flush=True)
    params_df = parametros_por_fase(backbone_elegido)
    params_df.to_csv(SALIDA / "parametros_por_fase.csv", index=False)
    # Comprobar que los entrenables cambian entre fase 1 y fase 2.
    for bb_nombre in NOMBRES_BACKBONE.values():
        p1 = params_df[
            (params_df["backbone"] == bb_nombre) & (params_df["fase"] == "fase1")
        ]["entrenables"].iloc[0]
        if bb_nombre == NOMBRES_BACKBONE[backbone_elegido]:
            p2 = params_df[
                (params_df["backbone"] == bb_nombre)
                & (params_df["fase"] == "fase2")
                & (params_df["profundidad"] == "ultimo_bloque")
                & (params_df["bn_modo"] == "inferencia")
            ]["entrenables"].iloc[0]
            assert p2 > p1, "el descongelado no cambia los parámetros entrenables"
    evidencia.append(
        {
            "incidencia": "5_capas_congeladas",
            "prueba": "parametros_por_fase.csv",
            "resultado": "los entrenables cambian de fase 1 a fase 2",
            "detalle": "se cuenta con trainable_weights y non_trainable_weights",
        }
    )
    # Ejercicio 2.
    print("== Ejercicio 2: fase 2 ==", flush=True)
    detalle_f2 = []
    historiales_f2 = {}
    cache_probs_val, cache_probs_test = {}, {}
    f1_back = f1_det[f1_det["backbone"] == backbone_elegido].iloc[0]
    fase1_test_acc = float(f1_back["test_acc"])
    fase1_val_acc_opt = float(f1_back["val_acc"])
    fase1_val_loss_min = float(f1_back["val_loss_min"])
    pares = [(prof, lr, "inferencia") for prof in PROFUNDIDADES for lr in TASAS]
    for i, (prof, lr, bn_modo) in enumerate(pares):
        print(f"fase2 {i+1}/{len(pares)+1}: {prof} lr={lr} bn={bn_modo}", flush=True)
        det, hist, pv, pt = entrenar_fase2(
            backbone_elegido, prof, lr, bn_modo, datos,
            pesos_cabeza[backbone_elegido], fase1_test_acc, verbose=0,
        )
        det["orden"] = i
        detalle_f2.append(det)
        clave = f"{prof}|{lr:g}|{bn_modo}"
        historiales_f2[clave] = hist
        cache_probs_val[clave] = pv
        cache_probs_test[clave] = pt
        hist.to_csv(SALIDA / f"fase2_historial_{prof}_{lr:g}_{bn_modo}.csv", index=False)
        print("  ->", {k: det[k] for k in ("val_acc", "val_loss_min", "test_acc", "epoca_optima", "tiempo_entrenamiento_s")}, flush=True)
    # Mejor combinación de las 9 con BN inferencia para la décima fila.
    df9 = pd.DataFrame(detalle_f2)
    df9["_idx"] = range(len(df9))
    mejor9 = df9.sort_values(
        ["val_acc", "val_loss_min", "params_entrenables", "tiempo_entrenamiento_s"],
        ascending=[False, True, True, True],
    ).iloc[0]
    prof_best9 = str(mejor9["bloques_descongelados"])
    lr_best9 = float(mejor9["learning_rate"])
    print(f"mejor combinación 9: {prof_best9} lr={lr_best9}", flush=True)
    det10, hist10, pv10, pt10 = entrenar_fase2(
        backbone_elegido, prof_best9, lr_best9, "entrenamiento", datos,
        pesos_cabeza[backbone_elegido], fase1_test_acc, verbose=0,
    )
    det10["orden"] = len(detalle_f2)
    detalle_f2.append(det10)
    clave10 = f"{prof_best9}|{lr_best9:g}|entrenamiento"
    historiales_f2[clave10] = hist10
    cache_probs_val[clave10] = pv10
    cache_probs_test[clave10] = pt10
    hist10.to_csv(SALIDA / f"fase2_historial_{prof_best9}_{lr_best9:g}_entrenamiento.csv", index=False)
    print("  ->", {k: det10[k] for k in ("val_acc", "val_loss_min", "test_acc", "epoca_optima", "tiempo_entrenamiento_s")}, flush=True)
    f2_det = pd.DataFrame(detalle_f2)
    # Verificar que todas las filas parten del mismo hash de pesos.
    assert f2_det["hash_pesos_iniciales"].nunique() == 1, "los pesos iniciales no coinciden"
    f2_det.to_csv(SALIDA / "fase2_detalle.csv", index=False)
    f2_tabla = f2_det[
        [
            "bloques_descongelados",
            "learning_rate",
            "bn_modo",
            "params_entrenables",
            "epoca_optima",
            "val_acc",
            "test_acc",
            "delta_vs_fase1",
        ]
    ].copy()
    f2_tabla["backbone_elegido"] = NOMBRES_BACKBONE[backbone_elegido]
    # Se guardan las columnas exactas en fase2.csv sin la columna auxiliar.
    f2_tabla.drop(columns=["backbone_elegido"]).to_csv(SALIDA / "fase2.csv", index=False)
    figura_fase2(f2_tabla)
    # Verificación de parámetros de fase 2 frente a la tabla de parámetros.
    for _, fila in f2_det.iterrows():
        sub = params_df[
            (params_df["profundidad"] == fila["bloques_descongelados"])
            & (params_df["bn_modo"] == fila["bn_modo"])
        ]
        if len(sub):
            assert int(sub["entrenables"].iloc[0]) == int(fila["params_entrenables"]), (
                "los parámetros entrenables de la fila no coinciden con parametros_por_fase.csv"
            )
    # Mejor configuración de fase 2 por validación.
    mejor_idx = f2_det.sort_values(
        ["val_acc", "val_loss_min", "params_entrenables", "tiempo_entrenamiento_s"],
        ascending=[False, True, True, True],
    ).index[0]
    fila_mejor = f2_det.loc[mejor_idx]
    clave_mejor = f"{fila_mejor['bloques_descongelados']}|{fila_mejor['learning_rate']:g}|{fila_mejor['bn_modo']}"
    print("Mejor configuración fase 2:", clave_mejor, flush=True)
    # Curvas de la mejor configuración (fase 1 del backbone elegido + fase 2).
    hist_f1_back = historiales_f1[backbone_elegido].copy().reset_index(drop=True)
    hist_f2_best = historiales_f2[clave_mejor].copy().reset_index(drop=True)
    e1 = len(hist_f1_back)
    curvas = pd.concat(
        [
            pd.DataFrame(
                {
                    "fase": "fase1",
                    "epoca": np.arange(1, e1 + 1),
                    "fase_epoca": np.arange(1, e1 + 1),
                    "loss": hist_f1_back["loss"],
                    "accuracy": hist_f1_back["accuracy"],
                    "val_loss": hist_f1_back["val_loss"],
                    "val_accuracy": hist_f1_back["val_accuracy"],
                }
            ),
            pd.DataFrame(
                {
                    "fase": "fase2",
                    "epoca": np.arange(e1 + 1, e1 + len(hist_f2_best) + 1),
                    "fase_epoca": np.arange(1, len(hist_f2_best) + 1),
                    "loss": hist_f2_best["loss"],
                    "accuracy": hist_f2_best["accuracy"],
                    "val_loss": hist_f2_best["val_loss"],
                    "val_accuracy": hist_f2_best["val_accuracy"],
                }
            ),
        ],
        ignore_index=True,
    )
    curvas.to_csv(SALIDA / "curvas.csv", index=False)
    # Guardar payload de la mejor configuración para regenerar análisis sin entrenar.
    probs_best_test = cache_probs_test[clave_mejor]
    probs_best_val = cache_probs_val[clave_mejor]
    np.savez_compressed(
        CACHE / "best_payload.npz",
        probs_test=probs_best_test,
        probs_val=probs_best_val,
        y_test=datos["y_test"],
        y_val=datos["y_val"],
        x_test_idx=np.arange(len(datos["y_test"])),
    )
    with (CACHE / "best_info.json").open("w", encoding="utf-8") as f:
        json.dump(
            {
                "backbone": backbone_elegido,
                "bloques_descongelados": str(fila_mejor["bloques_descongelados"]),
                "learning_rate": float(fila_mejor["learning_rate"]),
                "bn_modo": str(fila_mejor["bn_modo"]),
                "epoca_optima_f1": int(f1_back["epoca_optima"]),
                "val_acc_f1": float(f1_back["val_acc"]),
                "val_loss_f1": float(f1_back["val_loss_min"]),
                "test_acc_f1": float(f1_back["test_acc"]),
                "tiempo_f1_s": float(
                    f1_back["tiempo_extraccion_train_s"] + f1_back["tiempo_cabeza_s"]
                ),
                "tiempo_f2_s": float(fila_mejor["tiempo_entrenamiento_s"]),
                "epoca_optima_f2": int(fila_mejor["epoca_optima"]),
                "val_acc_f2": float(fila_mejor["val_acc"]),
                "val_loss_f2": float(fila_mejor["val_loss_min"]),
                "test_acc_f2": float(fila_mejor["test_acc"]),
            },
            f,
            indent=2,
        )
    # Análisis del mejor modelo: métricas, matriz, ranking, galería y lectura.
    m_best, matriz_larga, errores, cm_dict, ranking = analizar_errores(
        datos["y_test"], probs_best_test, datos["x_test"], n_galeria=12
    )
    # Métricas y F1 por clase.
    with (SALIDA / "metricas_best.csv").open("w", encoding="utf-8", newline="") as f:
        pd.DataFrame(
            [
                {"metrica": "exactitud", "valor": m_best["accuracy"]},
                {"metrica": "f1_macro", "valor": m_best["f1_macro"]},
                {"metrica": "f1_ponderado", "valor": m_best["f1_ponderado"]},
            ]
        ).to_csv(f, index=False)
    pd.DataFrame(
        {
            "clase": CLASES,
            "precision": m_best["precision"],
            "recall": m_best["recall"],
            "f1": m_best["f1"],
            "soporte": m_best["soporte"],
        }
    ).to_csv(SALIDA / "f1_por_clase.csv", index=False)
    matriz_larga.to_csv(SALIDA / "matriz_confusion.csv", index=False)
    ranking.to_csv(SALIDA / "ranking_confusiones.csv", index=False)
    errores.to_csv(SALIDA / "errores.csv", index=False)
    figura_matriz(cm_dict["cm_norm"])
    figura_galeria(datos["x_test"], datos["y_test"], probs_best_test, errores)
    lectura = lectura_de_curvas(
        curvas,
        fase1_opt=int(f1_back["epoca_optima"]),
        fase2_opt=int(fila_mejor["epoca_optima"]),
        fase1_test_acc=float(f1_back["test_acc"]),
        fase2_test_acc=float(fila_mejor["test_acc"]),
        tiempo_f1=float(f1_back["tiempo_extraccion_train_s"] + f1_back["tiempo_cabeza_s"]),
        tiempo_f2=float(fila_mejor["tiempo_entrenamiento_s"]),
        val_acc_f1_opt=float(f1_back["val_acc"]),
        val_acc_f2_opt=float(fila_mejor["val_acc"]),
    )
    lectura["backbone"] = backbone_elegido
    lectura["bloques_descongelados"] = str(fila_mejor["bloques_descongelados"])
    lectura["learning_rate"] = float(fila_mejor["learning_rate"])
    lectura["bn_modo"] = str(fila_mejor["bn_modo"])
    figura_curvas(curvas, lectura)
    pd.DataFrame(
        [{"cifra": k, "valor": v} for k, v in lectura.items() if not isinstance(v, str)]
    ).to_csv(SALIDA / "lectura_curvas.csv", index=False)
    # Evidencia de resolución (incidencia 3) a 32 y 96.
    filas_res = []
    for bb in BACKBONES:
        for res in (32, RESOLUCION):
            ctor = ResNet50 if bb == "resnet50" else MobileNetV2
            m = ctor(include_top=False, weights=None, input_shape=(res, res, 3))
            filas_res.append(
                {
                    "backbone": NOMBRES_BACKBONE[bb],
                    "resolucion": res,
                    "forma_mapa_final": "x".join(map(str, m.output_shape[1:])),
                }
            )
            tf.keras.backend.clear_session()
            gc.collect()
    pd.DataFrame(filas_res).to_csv(
        SALIDA / "incidencia_resolucion_mapas.csv", index=False
    )
    # Evidencia de LR y capas (incidencia 4 y 5).
    filas_inc = []
    for _, fila in f2_det.iterrows():
        filas_inc.append(
            {
                "incidencia": "4_learning_rate",
                "prueba": f"{fila['bloques_descongelados']}|lr={fila['learning_rate']:g}|{fila['bn_modo']}",
                "resultado": f"val_acc={fila['val_acc']:.4f}; val_loss_min={fila['val_loss_min']:.4f}; test_acc={fila['test_acc']:.4f}",
                "detalle": "barrido de tasa y de profundidad sobre los mismos pesos iniciales",
            }
        )
    filas_inc.extend(evidencia)
    pd.DataFrame(filas_inc).to_csv(SALIDA / "incidencias_evidencia.csv", index=False)
    print("Ejecución terminada. Resultados en", SALIDA, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="AEC5 · Transfer learning instrumentado")
    parser.add_argument(
        "--modo", choices=["completo", "humo"], default="completo",
        help="completo: entrega; humo: prueba rápida en .humo/",
    )
    args = parser.parse_args()
    ejecutar(args.modo)


if __name__ == "__main__":
    main()
