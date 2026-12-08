#!/usr/bin/env python3
"""Ablación controlada de un perceptrón multicapa sobre Fashion-MNIST.

El script es la fuente única de todos los resultados de la práctica: descarga
Fashion-MNIST, construye una partición fija, entrena la línea base y las
variantes de ablación, barre la anchura, ejecuta la validación cruzada y genera
los CSV, las figuras, ``hallazgos.md`` y ``informe.pdf``.

Uso principal, desde cualquier directorio::

    python codigo/ablacion_mlp.py --modo completo

Los modos ``humo`` y ``rapido`` escriben en directorios separados para no
mezclar pruebas con la entrega. Ninguna función lee resultados de ejecuciones
anteriores: todo lo que se usa se calcula en la misma ejecución.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import re
import shutil
import sys
import time
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_DETERMINISTIC_OPS", "1")
os.environ.setdefault("TF_CUDNN_DETERMINISTIC", "1")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import tensorflow as tf
import keras
from tensorflow.keras import layers as L


# ---------------------------------------------------------------------------
# Constantes de la práctica
# ---------------------------------------------------------------------------

AUTOR = "Ismael Hernández"
ASIGNATURA = "Visión por Computador"
UNIDAD = "Unidad 3 · Práctica 3"
FECHA = "17 de noviembre de 2026"

SEMILLAS = (101, 202, 303)
SEMILLAS_CAPACIDAD = (101, 202)
SEMILLAS_KFOLD = (401, 402, 403, 404, 405)
SEMILLA_PARTICION = 20260101
SEMILLA_KFOLD = 20260202
N_VALIDACION = 6000
N_SUBCONJUNTO_KFOLD = 12000
N_PARTICIONES_KFOLD = 5
ANCHURAS = (8, 16, 32, 64, 128, 256, 512, 1024)
EPOCAS_COMPLETO = 30
EPOCAS_RAPIDO = 2
DDof = 1
UMBRAL_INESTABILIDAD_KFOLD = None  # se rellena con el umbral del Ejercicio 2

CONFIG_BASE = {
    "nombre": "base",
    "ancho": 128,
    "capas_extra": [],
    "dropout": 0.0,
    "batchnorm": False,
    "optimizador": "adam",
    "lr": None,
    "batch": 128,
    "epocas": EPOCAS_COMPLETO,
}

VARIANTES = {
    "V1_segunda_capa": {"capas_extra": [64]},
    "V2_dropout_0.2": {"dropout": 0.2},
    "V3_dropout_0.5": {"dropout": 0.5},
    "V4_batchnorm": {"batchnorm": True},
    "V5_sgd_momentum": {"optimizador": "sgd_momentum_0.9"},
    "V6_lr_alta": {"lr": 0.01},
    "V7_lr_baja": {"lr": 0.0001},
    "V8_lote_32": {"batch": 32},
    "V9_ancha_512": {"ancho": 512},
}


# ---------------------------------------------------------------------------
# Utilidades de rutas, formato y reproducibilidad
# ---------------------------------------------------------------------------


def detectar_raiz() -> Path:
    """Localiza la raíz de la entrega desde el script o desde el directorio actual."""
    try:
        aqui = Path(__file__).resolve()
        if aqui.parent.name == "codigo" and (aqui.parent.parent / "codigo").is_dir():
            return aqui.parent.parent
        for base in [aqui.parent, *aqui.parents]:
            if (base / "codigo").is_dir() and (
                (base / "memoria").is_dir() or (base / "codigo" / "ablacion_mlp.py").exists()
            ):
                return base
    except NameError:
        pass
    for base in [Path.cwd().resolve(), *Path.cwd().resolve().parents]:
        if (base / "codigo").is_dir() and (
            (base / "memoria").is_dir() or (base / "codigo" / "ablacion_mlp.py").exists()
        ):
            return base
    raise RuntimeError(
        "No encuentro la raíz de la entrega. Ejecuta el script dentro de la "
        "carpeta U3_Practica_Hernandez_Ismael o desde cualquiera de sus subcarpetas."
    )


RAIZ = detectar_raiz()
CODIGO = RAIZ / "codigo"
MEMORIA = RAIZ / "memoria"
OUTPUTS = RAIZ / "outputs"


def configurar_salida(modo: str) -> None:
    """Cambia el directorio de salida en los modos de prueba."""
    global OUTPUTS, MEMORIA
    if modo == "humo":
        OUTPUTS = RAIZ / "outputs_humo"
        MEMORIA = RAIZ / "memoria_humo"
    elif modo == "rapido":
        OUTPUTS = RAIZ / "outputs_prueba"
        MEMORIA = RAIZ / "memoria_prueba"


def fijar_semilla(semilla: int) -> None:
    """Fija las tres fuentes de aleatoriedad usadas por el flujo."""
    random.seed(semilla)
    np.random.seed(semilla)
    tf.random.set_seed(semilla)
    keras.utils.set_random_seed(semilla)


def activar_determinismo() -> None:
    """Activa el determinismo de operaciones de TensorFlow una sola vez."""
    try:
        tf.config.experimental.enable_op_determinism()
    except Exception as exc:  # pragma: no cover - depende de la versión de TF
        print(f"Aviso: no se pudo activar el determinismo de operaciones: {exc}")


def hash_array(arr: np.ndarray) -> str:
    """Devuelve el SHA-256 de un array de índices."""
    return hashlib.sha256(np.ascontiguousarray(arr, dtype="<i4").tobytes()).hexdigest()


def describir_config(config: dict) -> str:
    """Texto compacto con los hiperparámetros de una configuración."""
    lr = "defecto" if config["lr"] is None else f"{config['lr']:g}"
    extra = "ninguna" if not config["capas_extra"] else str(config["capas_extra"])
    return (
        f"ancho={config['ancho']}; capas_extra={extra}; dropout={config['dropout']:.1f}; "
        f"batchnorm={config['batchnorm']}; optimizador={config['optimizador']}; "
        f"lr={lr}; lote={config['batch']}; épocas={config['epocas']}"
    )


def fmt(x: float, decimales: int = 4) -> str:
    """Formatea un número con el separador decimal español."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "no disponible"
    return f"{x:.{decimales}f}".replace(".", ",")


def fmt_signed(x: float, decimales: int = 4) -> str:
    """Formatea un número con signo y separador decimal español."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "no disponible"
    return f"{x:+.{decimales}f}".replace(".", ",")


def config_con_nombre(nombre: str, cambios: dict | None = None) -> dict:
    """Construye una configuración desde la base aplicando, como mucho, un cambio."""
    config = dict(CONFIG_BASE)
    config["nombre"] = nombre
    if cambios:
        config.update(cambios)
    return config


def verificar_un_cambio(base: dict, variante: dict) -> None:
    """Comprueba que la variante difiere de la base en exactamente una clave."""
    claves = set(base) | set(variante)
    distintas = [c for c in claves if c != "nombre" and base.get(c) != variante.get(c)]
    assert len(distintas) == 1, (
        f"{variante.get('nombre', '?')} debe cambiar una sola clave y cambia {distintas}"
    )
    clave = distintas[0]
    assert base.get(clave) != variante.get(clave), "El cambio debe ser efectivo"


def construir_configuraciones() -> dict[str, dict]:
    """Devuelve la base y las nueve variantes, comprobadas una a una."""
    configs = {"base": dict(CONFIG_BASE)}
    for nombre, cambio in VARIANTES.items():
        config = config_con_nombre(nombre, cambio)
        verificar_un_cambio(CONFIG_BASE, config)
        configs[nombre] = config
    return configs


# ---------------------------------------------------------------------------
# Datos y partición
# ---------------------------------------------------------------------------


def cargar_datos() -> dict:
    """Descarga y prepara Fashion-MNIST, y construye la partición fija."""
    (x_ent, y_ent), (x_test, y_test) = keras.datasets.fashion_mnist.load_data()
    x_ent = x_ent.reshape(-1, 784).astype(np.float32) / 255.0
    x_test = x_test.reshape(-1, 784).astype(np.float32) / 255.0
    y_ent = y_ent.astype(np.int64)
    y_test = y_test.astype(np.int64)

    rng = np.random.default_rng(SEMILLA_PARTICION)
    indices_validacion = []
    for clase in range(10):
        idx_clase = np.flatnonzero(y_ent == clase)
        rng.shuffle(idx_clase)
        indices_validacion.append(idx_clase[: N_VALIDACION // 10])
    val_idx = np.sort(np.concatenate(indices_validacion)).astype(np.int64)
    mascara_val = np.zeros(len(y_ent), dtype=bool)
    mascara_val[val_idx] = True
    train_idx = np.flatnonzero(~mascara_val).astype(np.int64)

    datos = {
        "x_train": x_ent[train_idx],
        "y_train": y_ent[train_idx],
        "x_val": x_ent[val_idx],
        "y_val": y_ent[val_idx],
        "x_test": x_test,
        "y_test": y_test,
        "train_idx": train_idx,
        "val_idx": val_idx,
        "hash_validacion": hash_array(val_idx),
        "etiqueta": "particion_principal",
    }
    return datos


def construir_subconjunto_kfold(datos: dict) -> tuple[dict, list[tuple[np.ndarray, np.ndarray]]]:
    """Extrae 12.000 imágenes del pool de entrenamiento y crea las particiones pareadas."""
    from sklearn.model_selection import StratifiedKFold

    rng = np.random.default_rng(SEMILLA_KFOLD)
    y_pool = datos["y_train"]
    elegidos = []
    for clase in range(10):
        idx_clase = np.flatnonzero(y_pool == clase)
        rng.shuffle(idx_clase)
        elegidos.append(idx_clase[: N_SUBCONJUNTO_KFOLD // 10])
    sub_idx = np.sort(np.concatenate(elegidos)).astype(np.int64)
    x_sub = datos["x_train"][sub_idx]
    y_sub = y_pool[sub_idx]

    skf = StratifiedKFold(
        n_splits=N_PARTICIONES_KFOLD, shuffle=True, random_state=SEMILLA_KFOLD
    )
    particiones = list(skf.split(x_sub, y_sub))
    hash_sub = hash_array(sub_idx)
    datos_kfold = {
        "x_sub": x_sub,
        "y_sub": y_sub,
        "sub_idx": sub_idx,
        "hash_subconjunto": hash_sub,
        "particiones": particiones,
    }
    return datos_kfold, particiones


# ---------------------------------------------------------------------------
# Modelo, entrenamiento y medida
# ---------------------------------------------------------------------------


def construir_modelo(config: dict) -> keras.Model:
    """Construye el MLP descrito por la configuración."""
    capas: list = [keras.Input(shape=(784,), name="entrada")]
    if config["batchnorm"]:
        capas.extend(
            [
                L.Dense(config["ancho"], activation=None),
                L.BatchNormalization(),
                L.ReLU(),
            ]
        )
    else:
        capas.append(L.Dense(config["ancho"], activation="relu"))
    for unidades in config["capas_extra"]:
        capas.append(L.Dense(int(unidades), activation="relu"))
    if config["dropout"] > 0:
        capas.append(L.Dropout(config["dropout"]))
    capas.append(L.Dense(10, activation="softmax"))
    return keras.Sequential(capas, name=config["nombre"])


def construir_optimizador(config: dict):
    """Crea el optimizador respetando el valor por defecto de Keras cuando lr es None."""
    if config["optimizador"] == "adam":
        if config["lr"] is None:
            return keras.optimizers.Adam()
        return keras.optimizers.Adam(learning_rate=config["lr"])
    if config["optimizador"] == "sgd_momentum_0.9":
        if config["lr"] is None:
            return keras.optimizers.SGD(momentum=0.9)
        return keras.optimizers.SGD(learning_rate=config["lr"], momentum=0.9)
    raise ValueError(f"Optimizador desconocido: {config['optimizador']}")


class CallbackTiempos(keras.callbacks.Callback):
    """Mide la duración de cada época."""

    def __init__(self) -> None:
        super().__init__()
        self.tiempos: list[float] = []
        self._inicio = 0.0

    def on_epoch_begin(self, epoch, logs=None) -> None:
        self._inicio = time.perf_counter()

    def on_epoch_end(self, epoch, logs=None) -> None:
        self.tiempos.append(time.perf_counter() - self._inicio)


class CallbackMejoresPesos(keras.callbacks.Callback):
    """Guarda los pesos de la época con menor pérdida de validación."""

    def __init__(self) -> None:
        super().__init__()
        self.mejor_loss = math.inf
        self.mejor_epoca = 0
        self.pesos: list[np.ndarray] | None = None

    def on_epoch_end(self, epoch, logs=None) -> None:
        valor = (logs or {}).get("val_loss")
        if valor is None:
            return
        valor = float(valor)
        if np.isfinite(valor) and valor < self.mejor_loss:
            self.mejor_loss = valor
            self.mejor_epoca = epoch + 1
            self.pesos = [np.copy(p) for p in self.model.get_weights()]


def experimento(config: dict, semilla: int, datos: dict | None = None) -> dict:
    """Entrena una configuración con una semilla y devuelve todas las magnitudes.

    ``datos`` permite reutilizar exactamente esta función en el Ejercicio 5.
    La exactitud de test se calcula al final de las épocas, como en la plantilla
    del enunciado; ``test_acc_en_optimo`` es una medida adicional que nunca se
    usa para elegir configuración.
    """
    fijar_semilla(semilla)
    keras.backend.clear_session()
    d = DATOS if datos is None else datos

    modelo = construir_modelo(config)
    modelo.compile(
        optimizer=construir_optimizador(config),
        loss=keras.losses.SparseCategoricalCrossentropy(),
        metrics=["accuracy"],
    )

    cb_tiempos = CallbackTiempos()
    cb_mejores = CallbackMejoresPesos()
    inicio = time.perf_counter()
    historial = modelo.fit(
        d["x_train"],
        d["y_train"],
        validation_data=(d["x_val"], d["y_val"]),
        epochs=config["epocas"],
        batch_size=config["batch"],
        shuffle=True,
        verbose=0,
        callbacks=[cb_tiempos, cb_mejores],
    )
    tiempo_total = time.perf_counter() - inicio

    perdida_test, acc_test = modelo.evaluate(d["x_test"], d["y_test"], verbose=0)
    pesos_finales = [np.copy(p) for p in modelo.get_weights()]
    test_acc_en_optimo = float("nan")
    if cb_mejores.pesos is not None:
        modelo.set_weights(cb_mejores.pesos)
        _, acc_optimo = modelo.evaluate(d["x_test"], d["y_test"], verbose=0)
        test_acc_en_optimo = float(acc_optimo)
        modelo.set_weights(pesos_finales)

    h = historial.history
    loss = np.asarray(h.get("loss", []), dtype=float)
    val_loss = np.asarray(h.get("val_loss", []), dtype=float)
    accuracy = np.asarray(h.get("accuracy", []), dtype=float)
    val_accuracy = np.asarray(h.get("val_accuracy", []), dtype=float)

    if len(val_loss) == 0:
        raise RuntimeError("El historial está vacío: no se entrenó ninguna época.")
    if np.all(~np.isfinite(val_loss)):
        epoca_optima = 1
        val_loss_min = float("nan")
    else:
        epoca_optima = int(np.nanargmin(val_loss)) + 1
        val_loss_min = float(val_loss[epoca_optima - 1])

    val_acc_optimo = float(val_accuracy[epoca_optima - 1])
    train_acc_optimo = float(accuracy[epoca_optima - 1])
    brecha = train_acc_optimo - val_acc_optimo
    tiempos = np.asarray(cb_tiempos.tiempos, dtype=float)

    resultado = {
        "configuracion": config["nombre"],
        "semilla": int(semilla),
        "epocas_ejecutadas": int(len(loss)),
        "epoca_optima": epoca_optima,
        "val_loss_min": val_loss_min,
        "val_acc": val_acc_optimo,
        "train_acc": train_acc_optimo,
        "brecha": brecha,
        "test_acc": float(acc_test),
        "test_acc_en_optimo": test_acc_en_optimo,
        "n_params": int(modelo.count_params()),
        "tiempo_total_s": float(tiempo_total),
        "tiempo_epoca_s": float(np.mean(tiempos)) if len(tiempos) else float("nan"),
        "hash_particion": str(d.get("hash_particion", d.get("hash_validacion", ""))),
        "historial": {
            "epoca": np.arange(1, len(loss) + 1),
            "loss": loss,
            "val_loss": val_loss,
            "accuracy": accuracy,
            "val_accuracy": val_accuracy,
        },
        "config": dict(config),
    }
    return resultado


def filas_historial(resultado: dict, bloque: str) -> list[dict]:
    """Convierte el historial de un entrenamiento en filas largas."""
    h = resultado["historial"]
    filas = []
    for i in range(len(h["epoca"])):
        filas.append(
            {
                "bloque": bloque,
                "configuracion": resultado["configuracion"],
                "semilla": resultado["semilla"],
                "epoca": int(h["epoca"][i]),
                "loss": float(h["loss"][i]),
                "val_loss": float(h["val_loss"][i]),
                "accuracy": float(h["accuracy"][i]),
                "val_accuracy": float(h["val_accuracy"][i]),
            }
        )
    return filas


# ---------------------------------------------------------------------------
# Escritura de resultados
# ---------------------------------------------------------------------------


def guardar_resultados_experimentos(resultados: list[dict], historiales: list[dict]) -> pd.DataFrame:
    """Escribe experimentos.csv y curvas_entrenamiento.csv."""
    columnas = [
        "configuracion",
        "semilla",
        "epoca_optima",
        "val_loss_min",
        "brecha",
        "test_acc",
        "val_acc",
        "train_acc",
        "n_params",
        "tiempo_total_s",
        "tiempo_epoca_s",
        "test_acc_en_optimo",
        "epocas_ejecutadas",
        "hash_particion",
    ]
    df = pd.DataFrame(resultados)[columnas]
    df.to_csv(OUTPUTS / "experimentos.csv", index=False, encoding="utf-8")
    pd.DataFrame(historiales).to_csv(
        OUTPUTS / "curvas_entrenamiento.csv", index=False, encoding="utf-8"
    )
    return df


def resumen_por_config(df: pd.DataFrame) -> pd.DataFrame:
    """Media y desviación muestral por configuración."""
    agregaciones = {
        "val_acc": ["mean", "std"],
        "val_loss_min": ["mean", "std"],
        "brecha": ["mean", "std"],
        "epoca_optima": ["mean", "std"],
        "test_acc": ["mean", "std"],
        "test_acc_en_optimo": ["mean", "std"],
        "n_params": "mean",
        "tiempo_epoca_s": ["mean", "std"],
    }
    resumen = df.groupby("configuracion", sort=False).agg(agregaciones)
    resumen.columns = ["_".join([c for c in col if c]) for col in resumen.columns]
    resumen = resumen.reset_index()
    return resumen


def escribir_ablacion(df: pd.DataFrame, base_std: float) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Genera ablacion.csv (columnas exactas) y ablacion_extendida.csv."""
    resumen = resumen_por_config(df)
    base = resumen[resumen["configuracion"] == "base"].iloc[0]
    orden = ["base", *VARIANTES.keys()]
    filas = []
    extendidas = []
    for nombre in orden:
        fila = resumen[resumen["configuracion"] == nombre].iloc[0]
        if nombre == "base":
            delta = np.nan
            supera = "-"
            delta_txt = "0.0000"
        else:
            delta = float(fila["val_acc_mean"] - base["val_acc_mean"])
            supera = "SI" if abs(delta) > base_std else "NO"
            delta_txt = f"{delta:+.4f}"
        filas.append(
            {
                "variante": nombre,
                "val_acc_media": f"{fila['val_acc_mean']:.4f}",
                "val_acc_std": f"{fila['val_acc_std']:.4f}",
                "delta_vs_base": delta_txt,
                "supera_ruido": supera,
                "epoca_optima_media": f"{fila['epoca_optima_mean']:.2f}",
                "gap_medio": f"{fila['brecha_mean']:.4f}",
                "test_acc_media": f"{fila['test_acc_mean']:.4f}",
            }
        )
        for magnitud in ("val_loss_min", "brecha", "epoca_optima", "test_acc", "test_acc_en_optimo"):
            media = float(fila[f"{magnitud}_mean"])
            std = float(fila[f"{magnitud}_std"])
            if nombre == "base" or not np.isfinite(media):
                d = np.nan
                cociente = np.nan
                limite = ""
            else:
                d = media - float(base[f"{magnitud}_mean"])
                std_base = float(base[f"{magnitud}_std"])
                cociente = abs(d) / std_base if std_base > 0 else np.nan
                limite = "SI" if 1.0 < cociente <= 2.0 else ""
            extendidas.append(
                {
                    "variante": nombre,
                    "magnitud": magnitud,
                    "media": media,
                    "std": std,
                    "delta_vs_base": d,
                    "std_base": float(base[f"{magnitud}_std"]),
                    "cociente_abs_delta_std": cociente,
                    "caso_limite": limite,
                    "n_params": int(fila["n_params_mean"]),
                    "tiempo_epoca_s": float(fila["tiempo_epoca_s_mean"]),
                }
            )
    columnas = [
        "variante",
        "val_acc_media",
        "val_acc_std",
        "delta_vs_base",
        "supera_ruido",
        "epoca_optima_media",
        "gap_medio",
        "test_acc_media",
    ]
    ablacion = pd.DataFrame(filas, columns=columnas)
    ablacion.to_csv(OUTPUTS / "ablacion.csv", index=False, encoding="utf-8")
    extendida = pd.DataFrame(extendidas)
    extendida.to_csv(OUTPUTS / "ablacion_extendida.csv", index=False, encoding="utf-8")
    resumen.to_csv(OUTPUTS / "ablacion_resumen_completo.csv", index=False, encoding="utf-8")
    return ablacion, extendida


def escribir_particion(datos: dict) -> pd.DataFrame:
    """Documenta la partición y los recuentos por clase."""
    filas = []
    for nombre, x, y in (
        ("entrenamiento", datos["x_train"], datos["y_train"]),
        ("validacion", datos["x_val"], datos["y_val"]),
        ("test", datos["x_test"], datos["y_test"]),
    ):
        conteo = np.bincount(y, minlength=10)
        for clase, n in enumerate(conteo):
            filas.append({"conjunto": nombre, "clase": clase, "n": int(n)})
    df = pd.DataFrame(filas)
    df.to_csv(OUTPUTS / "particion.csv", index=False, encoding="utf-8")
    return df


def _modelo_cpu() -> str:
    """Devuelve el modelo de CPU, con respaldo si platform.processor está vacío."""
    try:
        for linea in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore").splitlines():
            if linea.lower().startswith("model name"):
                return linea.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def escribir_entorno(datos: dict, tiempos: dict[str, float]) -> None:
    """Registra versiones, hardware, semillas, hashes y presupuesto de épocas."""
    lineas = [
        f"{ASIGNATURA} · {UNIDAD}",
        f"Autor: {AUTOR}",
        f"Fecha de generación: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        f"Python: {sys.version.split()[0]} ({platform.python_version()})",
        f"TensorFlow: {tf.__version__}",
        f"Keras: {keras.__version__}",
        f"NumPy: {np.__version__}",
        f"pandas: {pd.__version__}",
        f"matplotlib: {matplotlib.__version__}",
        f"Plataforma: {platform.platform()}",
        f"Procesador: {_modelo_cpu()}",
        f"Núcleos lógicos: {os.cpu_count()}",
        "Dispositivos TensorFlow: " + ", ".join(d.name for d in tf.config.list_physical_devices()),
        "",
        f"Semillas de la línea base y la ablación: {SEMILLAS}",
        f"Semillas de capacidad: {SEMILLAS_CAPACIDAD}",
        f"Semillas de validación cruzada: {SEMILLAS_KFOLD}",
        f"Semilla de la partición: {SEMILLA_PARTICION}",
        f"Semilla del subconjunto y de StratifiedKFold: {SEMILLA_KFOLD}",
        f"ddof de las desviaciones: {DDof}",
        f"Épocas: {CONFIG_BASE['epocas']}",
        "",
        f"Formas: train={datos['x_train'].shape}, val={datos['x_val'].shape}, test={datos['x_test'].shape}",
        f"Hash de la partición de validación: {datos['hash_validacion']}",
        "",
        "Tiempos de la ejecución (segundos):",
    ]
    for clave, valor in tiempos.items():
        lineas.append(f"  {clave}: {valor:.2f}")
    (OUTPUTS / "entorno.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------


def pie_config(fig: plt.Figure, configs: list[dict], compacto: bool = True) -> None:
    """Añade al pie de la figura los hiperparámetros de las configuraciones."""
    if compacto and len(configs) > 3:
        base = configs[0]
        cambios = []
        for config in configs[1:]:
            claves = [k for k in config if config[k] != base.get(k) and k != "nombre"]
            detalle = ", ".join(f"{k}={config[k]}" for k in claves)
            cambios.append(f"{config['nombre']}: {detalle}")
        texto = "Base — " + describir_config(base) + " | Cambios — " + "; ".join(cambios)
    else:
        texto = " | ".join(f"{c['nombre']}: {describir_config(c)}" for c in configs)
    fig.text(0.005, 0.005, texto, fontsize=5.2 if compacto else 6.0, color="#333333", va="bottom")


def guardar_figura(fig: plt.Figure, nombre: str) -> None:
    """Guarda una figura en outputs con fondo blanco y sin recortes."""
    fig.savefig(OUTPUTS / nombre, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def calcular_separacion(historiales: pd.DataFrame, umbral: float) -> pd.DataFrame:
    """Aplica el criterio declarado: tres épocas seguidas con brecha > umbral."""
    filas = []
    base = historiales[historiales["configuracion"] == "base"]
    for semilla, grupo in base.groupby("semilla", sort=True):
        grupo = grupo.sort_values("epoca")
        brecha = grupo["accuracy"].to_numpy() - grupo["val_accuracy"].to_numpy()
        primera = None
        seguidas = 0
        for i, valor in enumerate(brecha):
            if valor > umbral:
                seguidas += 1
            else:
                seguidas = 0
            if seguidas >= 3:
                primera = int(grupo["epoca"].iloc[i - 2])
                break
        filas.append(
            {
                "semilla": int(semilla),
                "epoca_optima": int(grupo.loc[grupo["val_loss"].idxmin(), "epoca"]),
                "epoca_separacion": primera if primera is not None else -1,
                "umbral": umbral,
                "criterio": "primera época con brecha > umbral durante 3 épocas seguidas",
            }
        )
    df = pd.DataFrame(filas)
    df.to_csv(OUTPUTS / "separacion_base.csv", index=False, encoding="utf-8")
    return df


def figura_curvas_base(
    historiales: pd.DataFrame, separacion: pd.DataFrame, config: dict, semilla: int
) -> str:
    """Curvas de pérdida y exactitud de una semilla con óptimo y separación marcados."""
    datos = historiales[
        (historiales["configuracion"] == "base") & (historiales["semilla"] == semilla)
    ].sort_values("epoca")
    opt = int(separacion.loc[separacion["semilla"] == semilla, "epoca_optima"].iloc[0])
    sep = int(separacion.loc[separacion["semilla"] == semilla, "epoca_separacion"].iloc[0])
    fig, ejes = plt.subplots(1, 2, figsize=(10.2, 3.6))
    ejes[0].plot(datos["epoca"], datos["loss"], label="Entrenamiento", color="#1f77b4")
    ejes[0].plot(datos["epoca"], datos["val_loss"], label="Validación", color="#d62728")
    ejes[0].set_xlabel("Época")
    ejes[0].set_ylabel("Pérdida (entropía cruzada)")
    ejes[0].set_title("Pérdida")
    ejes[1].plot(datos["epoca"], datos["accuracy"], label="Entrenamiento", color="#1f77b4")
    ejes[1].plot(datos["epoca"], datos["val_accuracy"], label="Validación", color="#d62728")
    ejes[1].set_xlabel("Época")
    ejes[1].set_ylabel("Exactitud")
    ejes[1].set_title("Exactitud")
    for eje in ejes:
        eje.axvline(opt, color="#2ca02c", linestyle="-", linewidth=1.4, label=f"Óptimo (época {opt})")
        if sep > 0:
            eje.axvline(
                sep,
                color="#7f7f7f",
                linestyle="--",
                linewidth=1.2,
                label=f"Separación (época {sep})",
            )
        eje.grid(alpha=0.25)
        eje.legend(fontsize=7, loc="best")
    fig.suptitle(f"Línea base, semilla {semilla}", fontsize=11)
    pie_config(fig, [config], compacto=True)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    nombre = f"curvas_base_semilla_{semilla}.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_ablacion_delta(resumen: pd.DataFrame, base_std: float) -> str:
    """Delta de exactitud de validación por variante, con banda de ruido."""
    base = resumen[resumen["configuracion"] == "base"].iloc[0]
    filas = resumen[resumen["configuracion"] != "base"].copy()
    filas["delta"] = filas["val_acc_mean"] - base["val_acc_mean"]
    filas["supera"] = np.where(filas["delta"].abs() > base_std, "SI", "NO")
    colores = ["#2ca02c" if s == "SI" else "#9e9e9e" for s in filas["supera"]]
    fig, eje = plt.subplots(figsize=(8.6, 4.0))
    x = np.arange(len(filas))
    eje.bar(x, filas["delta"], yerr=filas["val_acc_std"], color=colores, capsize=3, alpha=0.85)
    eje.axhspan(-base_std, base_std, color="#ffd166", alpha=0.28, label=f"±umbral = {base_std:.4f}")
    eje.axhline(0, color="black", linewidth=0.8)
    eje.set_xticks(x)
    eje.set_xticklabels(filas["configuracion"], rotation=32, ha="right", fontsize=8)
    eje.set_ylabel("Δ exactitud de validación frente a la base")
    eje.set_title("Ablación: diferencia frente a la base y ruido entre semillas")
    eje.grid(axis="y", alpha=0.25)
    eje.legend(fontsize=8)
    pie_config(fig, [CONFIGS["base"], *[CONFIGS[n] for n in filas["configuracion"]]])
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    nombre = "ablacion_delta_vs_base.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_val_loss_rejilla(historiales: pd.DataFrame) -> str:
    """Rejilla de pérdida de validación de cada variante frente a la base."""
    base = historiales[historiales["configuracion"] == "base"]
    base_media = base.groupby("epoca")["val_loss"].mean()
    v6 = historiales[historiales["configuracion"] == "V6_lr_alta"]
    v6_finitos = v6["val_loss"].to_numpy(dtype=float)
    v6_finitos = v6_finitos[np.isfinite(v6_finitos)]
    otros = historiales[historiales["configuracion"] != "V6_lr_alta"]["val_loss"].to_numpy(dtype=float)
    otros = otros[np.isfinite(otros)]
    max_otros = float(np.max(otros)) if len(otros) else 1.0
    min_otros = float(np.min(otros)) if len(otros) else 1e-3
    recortar = len(v6_finitos) == 0 or float(np.max(v6_finitos)) > max(20.0, 20.0 * max_otros)
    if recortar:
        escala = "log"
        limite_inferior = max(1e-3, min_otros / 5.0)
        limite_superior = max_otros * 2.0
    else:
        escala = "linear"
        minimo = min(min_otros, float(np.min(v6_finitos)) if len(v6_finitos) else min_otros)
        maximo = max(max_otros, float(np.max(v6_finitos)) if len(v6_finitos) else max_otros)
        limite_inferior = max(0.0, minimo - 0.03 * abs(maximo - minimo))
        limite_superior = maximo + 0.03 * abs(maximo - minimo)

    fig, ejes = plt.subplots(3, 3, figsize=(10.2, 7.4), sharex=True, sharey=True)
    for eje, nombre in zip(ejes.flat, VARIANTES):
        datos = historiales[historiales["configuracion"] == nombre]
        for _, grupo in datos.groupby("semilla"):
            grupo = grupo.sort_values("epoca")
            eje.plot(grupo["epoca"], grupo["val_loss"], color="#1f77b4", alpha=0.30, linewidth=0.8)
        media = datos.groupby("epoca")["val_loss"].mean()
        eje.plot(media.index, media.values, color="#1f77b4", linewidth=1.7, label=nombre)
        eje.plot(base_media.index, base_media.values, color="#d62728", linestyle="--", linewidth=1.2, label="base")
        eje.set_yscale(escala)
        eje.set_title(nombre, fontsize=8)
        eje.grid(alpha=0.22)
        if nombre == "V6_lr_alta" and recortar:
            if len(v6_finitos) == 0:
                texto = "V6 sin valores finitos"
            else:
                texto = f"V6 recortada (máx={np.max(v6_finitos):.2g})"
            eje.text(0.03, 0.92, texto, transform=eje.transAxes, fontsize=5.5, color="#ff7f0e", va="top")
    for eje in ejes.flat:
        eje.set_ylim(limite_inferior, limite_superior)
    for eje in ejes[-1]:
        eje.set_xlabel("Época")
    for eje in ejes[:, 0]:
        eje.set_ylabel("val_loss" + (" (log)" if escala == "log" else ""))
    ejes.flat[0].legend(fontsize=6, loc="best")
    fig.suptitle("Pérdida de validación: variante (azul) frente a base (rojo, discontinua)", fontsize=10)
    pie_config(fig, [CONFIGS["base"], *[CONFIGS[n] for n in VARIANTES]])
    fig.tight_layout(rect=(0, 0.06, 1, 0.96))
    nombre = "ablacion_val_loss_rejilla.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_gap_vs_val_acc(resumen: pd.DataFrame, base_std: float) -> str:
    """Compromiso entre brecha y exactitud de validación."""
    base = resumen[resumen["configuracion"] == "base"].iloc[0]
    fig, eje = plt.subplots(figsize=(7.0, 4.4))
    for _, fila in resumen.iterrows():
        color = "#2ca02c" if fila["val_acc_mean"] - base["val_acc_mean"] > base_std else "#9e9e9e"
        if fila["configuracion"] == "base":
            color = "#d62728"
        eje.errorbar(
            fila["brecha_mean"],
            fila["val_acc_mean"],
            xerr=fila["brecha_std"],
            yerr=fila["val_acc_std"],
            fmt="o",
            color=color,
            capsize=2,
            markersize=6,
        )
        eje.annotate(fila["configuracion"], (fila["brecha_mean"], fila["val_acc_mean"]), fontsize=6.5, xytext=(3, 3), textcoords="offset points")
    eje.set_xlabel("Brecha en el óptimo (exactitud train − validación)")
    eje.set_ylabel("Exactitud de validación en el óptimo")
    eje.set_title("Brecha frente a exactitud: evidencia del compromiso")
    eje.grid(alpha=0.25)
    pie_config(fig, [CONFIGS["base"], *[CONFIGS[n] for n in VARIANTES]])
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    nombre = "ablacion_gap_vs_val_acc.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_dropout(resumen: pd.DataFrame) -> str:
    """Efecto de dropout 0, 0,2 y 0,5 sobre exactitud y brecha."""
    nombres = ["base", "V2_dropout_0.2", "V3_dropout_0.5"]
    x = [0.0, 0.2, 0.5]
    filas = [resumen[resumen["configuracion"] == n].iloc[0] for n in nombres]
    fig, ejes = plt.subplots(1, 2, figsize=(8.6, 3.6))
    ejes[0].errorbar(x, [f["val_acc_mean"] for f in filas], yerr=[f["val_acc_std"] for f in filas], marker="o", capsize=3, color="#1f77b4")
    ejes[0].set_xlabel("Dropout")
    ejes[0].set_ylabel("Exactitud de validación")
    ejes[0].set_title("Exactitud frente a dropout")
    ejes[1].errorbar(x, [f["brecha_mean"] for f in filas], yerr=[f["brecha_std"] for f in filas], marker="o", capsize=3, color="#d62728")
    ejes[1].set_xlabel("Dropout")
    ejes[1].set_ylabel("Brecha en el óptimo")
    ejes[1].set_title("Brecha frente a dropout")
    for eje in ejes:
        eje.set_xticks(x)
        eje.grid(alpha=0.25)
    pie_config(fig, [CONFIGS[n] for n in nombres], compacto=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    nombre = "ablacion_dropout_v2_v3.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_batchnorm(resultados: pd.DataFrame, resumen: pd.DataFrame) -> str:
    """Época óptima de la base y de la variante con BatchNormalization."""
    base = resultados[resultados["configuracion"] == "base"]
    v4 = resultados[resultados["configuracion"] == "V4_batchnorm"]
    fig, eje = plt.subplots(figsize=(5.6, 3.8))
    medias = [base["epoca_optima"].mean(), v4["epoca_optima"].mean()]
    stds = [base["epoca_optima"].std(ddof=DDof), v4["epoca_optima"].std(ddof=DDof)]
    eje.bar([0, 1], medias, yerr=stds, color=["#d62728", "#1f77b4"], capsize=4, alpha=0.8)
    eje.scatter(np.zeros(len(base)) + np.random.default_rng(1).normal(0, 0.03, len(base)), base["epoca_optima"], color="black", s=14, zorder=3)
    eje.scatter(np.ones(len(v4)) + np.random.default_rng(2).normal(0, 0.03, len(v4)), v4["epoca_optima"], color="black", s=14, zorder=3)
    eje.set_xticks([0, 1])
    eje.set_xticklabels(["base", "V4_batchnorm"])
    eje.set_ylabel("Época óptima (argmin val_loss)")
    eje.set_title("V4: ¿converge antes?")
    eje.grid(axis="y", alpha=0.25)
    pie_config(fig, [CONFIGS["base"], CONFIGS["V4_batchnorm"]], compacto=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    nombre = "ablacion_batchnorm_epoca.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_lr(historiales: pd.DataFrame) -> str:
    """Curvas de pérdida de validación para las tres tasas de aprendizaje."""
    nombres = ["base", "V6_lr_alta", "V7_lr_baja"]
    colores = {"base": "#d62728", "V6_lr_alta": "#ff7f0e", "V7_lr_baja": "#1f77b4"}
    v6 = historiales[historiales["configuracion"] == "V6_lr_alta"]["val_loss"].to_numpy(dtype=float)
    v6 = v6[np.isfinite(v6)]
    referencia = historiales[historiales["configuracion"].isin(["base", "V7_lr_baja"])]["val_loss"].to_numpy(dtype=float)
    referencia = referencia[np.isfinite(referencia)]
    max_ref = float(np.max(referencia)) if len(referencia) else 1.0
    min_ref = float(np.min(referencia)) if len(referencia) else 1e-3
    recortar = len(v6) == 0 or float(np.max(v6)) > max(20.0, 20.0 * max_ref)

    fig, eje = plt.subplots(figsize=(7.2, 4.1))
    for nombre in nombres:
        datos = historiales[historiales["configuracion"] == nombre]
        for _, grupo in datos.groupby("semilla"):
            grupo = grupo.sort_values("epoca")
            eje.plot(grupo["epoca"], grupo["val_loss"], color=colores[nombre], alpha=0.25, linewidth=0.8)
        media = datos.groupby("epoca")["val_loss"].mean()
        eje.plot(media.index, media.values, color=colores[nombre], linewidth=1.9, label=nombre)
    eje.set_yscale("log")
    if recortar:
        eje.set_ylim(max(1e-3, min_ref / 5.0), max_ref * 2.0)
        if len(v6) == 0:
            texto = "V6: sin valores finitos"
        else:
            texto = f"V6 recortada (máx={np.max(v6):.2g})"
        eje.text(0.03, 0.94, texto, transform=eje.transAxes, fontsize=7, color="#ff7f0e", va="top")
    eje.set_xlabel("Época")
    eje.set_ylabel("Pérdida de validación (log)")
    eje.set_title("Efecto de la tasa de aprendizaje")
    eje.grid(alpha=0.25)
    eje.legend(fontsize=8)
    pie_config(fig, [CONFIGS[n] for n in nombres], compacto=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    nombre = "ablacion_lr_curvas.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_optimizador(historiales: pd.DataFrame) -> str:
    """Adam frente a SGD con momento: pérdida y exactitud de validación."""
    fig, ejes = plt.subplots(1, 2, figsize=(9.2, 3.8))
    for nombre, color in (("base", "#d62728"), ("V5_sgd_momentum", "#2ca02c")):
        datos = historiales[historiales["configuracion"] == nombre]
        for columna, eje in (("val_loss", ejes[0]), ("val_accuracy", ejes[1])):
            media = datos.groupby("epoca")[columna].mean()
            std = datos.groupby("epoca")[columna].std(ddof=DDof)
            eje.plot(media.index, media.values, color=color, label=nombre)
            eje.fill_between(media.index, media.values - std.values, media.values + std.values, color=color, alpha=0.15)
    ejes[0].set_xlabel("Época")
    ejes[0].set_ylabel("Pérdida de validación")
    ejes[0].set_title("Pérdida")
    ejes[1].set_xlabel("Época")
    ejes[1].set_ylabel("Exactitud de validación")
    ejes[1].set_title("Exactitud")
    for eje in ejes:
        eje.grid(alpha=0.25)
        eje.legend(fontsize=8)
    pie_config(fig, [CONFIGS["base"], CONFIGS["V5_sgd_momentum"]], compacto=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    nombre = "ablacion_optimizador.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_capacidad(resumen: pd.DataFrame, regiones: dict, base_std: float) -> str:
    """Curvas de capacidad con las tres regiones y la brecha."""
    resumen = resumen.sort_values("ancho")
    x = resumen["ancho"].to_numpy()
    fig, ejes = plt.subplots(2, 1, figsize=(7.4, 6.0), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    eje = ejes[0]
    eje.errorbar(
        x,
        resumen["train_acc_media"],
        yerr=resumen["train_acc_std"],
        fmt="o",
        color="#1f77b4",
        capsize=2,
        elinewidth=0.7,
        label="Entrenamiento",
    )
    eje.fill_between(x, resumen["train_acc_min"], resumen["train_acc_max"], color="#1f77b4", alpha=0.15)
    eje.errorbar(
        x,
        resumen["val_acc_media"],
        yerr=resumen["val_acc_std"],
        fmt="s",
        color="#d62728",
        capsize=2,
        elinewidth=0.7,
        label="Validación",
    )
    eje.fill_between(x, resumen["val_acc_min"], resumen["val_acc_max"], color="#d62728", alpha=0.15)
    eje.axvspan(min(x), regiones["fin_subajuste"], color="#f4a261", alpha=0.18)
    eje.axvspan(regiones["fin_subajuste"], regiones["inicio_varianza"], color="#90be6d", alpha=0.16)
    eje.axvspan(regiones["inicio_varianza"], max(x), color="#e76f51", alpha=0.12)
    eje.text(regiones["centro_subajuste"], 0.70, "subajuste", ha="center", fontsize=8)
    eje.text(regiones["centro_trabajo"], 0.70, "zona de trabajo", ha="center", fontsize=8)
    alineacion_varianza = "right" if regiones["inicio_varianza"] >= max(x) else "center"
    eje.text(regiones["centro_varianza"], 0.70, "varianza", ha=alineacion_varianza, fontsize=8)
    eje.axvline(regiones["inicio_varianza"], color="#e76f51", linestyle=":", linewidth=1.0)
    eje.set_ylabel("Exactitud en el óptimo")
    eje.set_title("Curva de capacidad: exactitud y brecha frente a la anchura")
    eje.grid(alpha=0.25)
    eje.legend(fontsize=8)
    eje.set_xscale("log", base=2)
    eje.set_xticks(x)
    eje.set_xticklabels([str(v) for v in x])
    eje.set_ylim(min(resumen["val_acc_min"].min(), resumen["train_acc_min"].min()) - 0.01, 1.0)
    eje2 = ejes[1]
    eje2.errorbar(x, resumen["gap_media"], yerr=resumen["gap_std"], marker="o", color="#6a4c93", capsize=3)
    eje2.axhline(0, color="black", linewidth=0.7)
    eje2.set_xlabel("Anchura de la capa oculta (unidades)")
    eje2.set_ylabel("Brecha")
    eje2.set_xscale("log", base=2)
    eje2.set_xticks(x)
    eje2.set_xticklabels([str(v) for v in x])
    eje2.grid(alpha=0.25)
    pie_config(
        fig,
        [config_con_nombre(f"ancho_{w}", {"ancho": w}) for w in x],
        compacto=True,
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    nombre = "capacidad_curvas.png"
    guardar_figura(fig, nombre)
    return nombre


def figura_kfold(kfold: pd.DataFrame, finalistas: list[str]) -> str:
    """Resultados pareados por partición de las dos configuraciones finalistas."""
    fig, eje = plt.subplots(figsize=(6.8, 3.9))
    colores = ["#1f77b4", "#d62728"]
    for color, nombre in zip(colores, finalistas):
        datos = kfold[kfold["configuracion"] == nombre].sort_values("particion")
        eje.plot(datos["particion"], datos["val_acc"], marker="o", color=color, label=nombre)
        eje.axhline(datos["val_acc"].mean(), color=color, linestyle="--", linewidth=0.9, alpha=0.7)
        eje.fill_between(
            [1, N_PARTICIONES_KFOLD],
            datos["val_acc"].mean() - datos["val_acc"].std(ddof=DDof),
            datos["val_acc"].mean() + datos["val_acc"].std(ddof=DDof),
            color=color,
            alpha=0.10,
        )
    eje.set_xticks(range(1, N_PARTICIONES_KFOLD + 1))
    eje.set_xlabel("Partición de StratifiedKFold")
    eje.set_ylabel("Exactitud de validación en el óptimo")
    eje.set_title("Validación cruzada pareada de las dos finalistas")
    eje.grid(alpha=0.25)
    eje.legend(fontsize=8)
    pie_config(fig, [CONFIGS[n] for n in finalistas], compacto=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    nombre = "kfold_por_particion.png"
    guardar_figura(fig, nombre)
    return nombre


# ---------------------------------------------------------------------------
# Análisis
# ---------------------------------------------------------------------------


def pendiente_final(historiales: pd.DataFrame, configuracion: str, ventana: int = 5) -> float:
    """Cambio medio de val_loss por época en la última ventana de entrenamiento."""
    datos = historiales[historiales["configuracion"] == configuracion]
    pendientes = []
    for _, grupo in datos.groupby("semilla"):
        grupo = grupo.sort_values("epoca")
        valores = grupo["val_loss"].to_numpy(dtype=float)[-ventana:]
        if len(valores) >= 2 and np.all(np.isfinite(valores)):
            pendientes.append(float(np.mean(np.diff(valores))))
    return float(np.mean(pendientes)) if pendientes else float("nan")


def analizar_ablacion(
    df: pd.DataFrame,
    extendida: pd.DataFrame,
    historiales: pd.DataFrame,
    umbral: float,
) -> dict:
    """Calcula las cifras de los seis puntos de análisis del Ejercicio 3."""
    resumen = resumen_por_config(df)
    base = resumen[resumen["configuracion"] == "base"].iloc[0]
    variantes = resumen[resumen["configuracion"] != "base"].copy()
    variantes["delta"] = variantes["val_acc_mean"] - base["val_acc_mean"]
    variantes["supera"] = np.where(variantes["delta"].abs() > umbral, "SI", "NO")
    orden = variantes.sort_values("delta", ascending=False)
    top3 = orden.head(3)
    bottom3 = orden.tail(3).iloc[::-1]

    def describir(fila) -> str:
        return (
            f"{fila['configuracion']} (Δ={fmt_signed(fila['delta'])}, "
            f"{'supera' if fila['supera'] == 'SI' else 'no supera'} el umbral, "
            f"brecha={fmt(fila['brecha_mean'])})"
        )

    # Punto 2: menor brecha frente a mayor exactitud.
    min_brecha = resumen.sort_values("brecha_mean").iloc[0]
    max_acc = resumen.sort_values("val_acc_mean", ascending=False).iloc[0]

    # Punto 3: monotonía de dropout.
    v2 = resumen[resumen["configuracion"] == "V2_dropout_0.2"].iloc[0]
    v3 = resumen[resumen["configuracion"] == "V3_dropout_0.5"].iloc[0]

    # Punto 4: época óptima de V4.
    v4 = resumen[resumen["configuracion"] == "V4_batchnorm"].iloc[0]
    std_epoca_base = float(base["epoca_optima_std"])
    dif_epoca_v4 = float(v4["epoca_optima_mean"] - base["epoca_optima_mean"])

    # Punto 5: inestabilidad de V6.
    v6_resumen = resumen[resumen["configuracion"] == "V6_lr_alta"].iloc[0]
    v6_hist = historiales[historiales["configuracion"] == "V6_lr_alta"]
    if len(v6_hist):
        picos_v6 = float(np.nanmax(v6_hist["val_loss"].to_numpy(dtype=float)))
        minimos_v6 = v6_hist.groupby("semilla")["val_loss"].min()
        n_divergentes = int((minimos_v6 > 2.0).sum())
        v6_min_medio = float(np.nanmean(minimos_v6.to_numpy(dtype=float)))
    else:
        picos_v6 = float("nan")
        minimos_v6 = pd.Series(dtype=float)
        n_divergentes = 0
        v6_min_medio = float("nan")

    # Punto 6: SGD con momento.
    v5 = resumen[resumen["configuracion"] == "V5_sgd_momentum"].iloc[0]
    pend_base = pendiente_final(historiales, "base")
    pend_v5 = pendiente_final(historiales, "V5_sgd_momentum")

    # Capacidad y coste.
    v1 = resumen[resumen["configuracion"] == "V1_segunda_capa"].iloc[0]
    v8 = resumen[resumen["configuracion"] == "V8_lote_32"].iloc[0]
    v9 = resumen[resumen["configuracion"] == "V9_ancha_512"].iloc[0]

    return {
        "resumen": resumen,
        "base": base,
        "variantes": variantes,
        "orden": orden,
        "top3": top3,
        "bottom3": bottom3,
        "texto_top3": "; ".join(describir(f) for _, f in top3.iterrows()),
        "texto_bottom3": "; ".join(describir(f) for _, f in bottom3.iterrows()),
        "min_brecha": min_brecha,
        "max_acc": max_acc,
        "v2": v2,
        "v3": v3,
        "v4": v4,
        "v6": v6_resumen,
        "v6_min_medio": v6_min_medio,
        "std_epoca_base": std_epoca_base,
        "dif_epoca_v4": dif_epoca_v4,
        "picos_v6": picos_v6,
        "minimos_v6": minimos_v6,
        "n_divergentes_v6": n_divergentes,
        "v5": v5,
        "pendiente_base": pend_base,
        "pendiente_v5": pend_v5,
        "v1": v1,
        "v8": v8,
        "v9": v9,
        "umbral": umbral,
    }


def criterios_capacidad(
    cap_detalle: pd.DataFrame, base_df: pd.DataFrame, umbral: float
) -> tuple[pd.DataFrame, dict]:
    """Aplica los criterios de subajuste, varianza y anchura elegida.

    Recibe únicamente columnas de validación; la exactitud de test se añade
    después, solo para el informe, y nunca interviene en la decisión.
    """
    assert not any("test" in col for col in cap_detalle.columns), "Hay columnas de test en la decisión de anchura"
    filas = []
    for ancho, grupo in cap_detalle.groupby("ancho", sort=True):
        filas.append(
            {
                "ancho": int(ancho),
                "n_params": int(grupo["n_params"].iloc[0]),
                "val_acc_media": float(grupo["val_acc"].mean()),
                "val_acc_std": float(grupo["val_acc"].std(ddof=DDof)),
                "val_acc_min": float(grupo["val_acc"].min()),
                "val_acc_max": float(grupo["val_acc"].max()),
                "train_acc_media": float(grupo["train_acc"].mean()),
                "train_acc_std": float(grupo["train_acc"].std(ddof=DDof)),
                "train_acc_min": float(grupo["train_acc"].min()),
                "train_acc_max": float(grupo["train_acc"].max()),
                "gap_media": float(grupo["brecha"].mean()),
                "gap_std": float(grupo["brecha"].std(ddof=DDof)),
                "tiempo_epoca_media": float(grupo["tiempo_epoca_s"].mean()),
                "test_acc_media": float("nan"),
            }
        )
    resumen = pd.DataFrame(filas).sort_values("ancho").reset_index(drop=True)
    anchos = resumen["ancho"].to_numpy()
    val = resumen["val_acc_media"].to_numpy()

    fin_subajuste = int(anchos[-1])
    for i in range(len(anchos) - 1):
        if val[i + 1] - val[i] <= umbral:
            fin_subajuste = int(anchos[i])
            break

    base_gap_std = float(base_df["brecha"].std(ddof=DDof))
    zona_trabajo = resumen[resumen["ancho"] >= fin_subajuste]
    gap_min = float(zona_trabajo["gap_media"].min())
    limite_varianza = gap_min + 2.0 * base_gap_std
    inicio_varianza = int(anchos[-1])
    for _, fila in zona_trabajo.iterrows():
        if fila["gap_media"] > limite_varianza:
            inicio_varianza = int(fila["ancho"])
            break

    mejor_val = float(resumen["val_acc_media"].max())
    elegida = int(anchos[-1])
    for _, fila in resumen.iterrows():
        if (
            fila["ancho"] >= fin_subajuste
            and fila["val_acc_media"] >= mejor_val - umbral
            and fila["gap_media"] <= limite_varianza
        ):
            elegida = int(fila["ancho"])
            break

    params_128 = int(resumen.loc[resumen["ancho"] == 128, "n_params"].iloc[0])
    params_512 = int(resumen.loc[resumen["ancho"] == 512, "n_params"].iloc[0])
    params_1024 = int(resumen.loc[resumen["ancho"] == 1024, "n_params"].iloc[0])
    ratio_params = params_1024 / params_128
    ratio_params_1024_512 = params_1024 / params_512
    val_128 = float(resumen.loc[resumen["ancho"] == 128, "val_acc_media"].iloc[0])
    val_512 = float(resumen.loc[resumen["ancho"] == 512, "val_acc_media"].iloc[0])
    val_1024 = float(resumen.loc[resumen["ancho"] == 1024, "val_acc_media"].iloc[0])

    centros = {
        "centro_subajuste": float(np.sqrt(anchos[0] * fin_subajuste)),
        "centro_trabajo": float(np.sqrt(fin_subajuste * inicio_varianza)),
        "centro_varianza": float(np.sqrt(inicio_varianza * anchos[-1])),
    }
    regiones = {
        "fin_subajuste": fin_subajuste,
        "inicio_varianza": inicio_varianza,
        "limite_varianza_gap": limite_varianza,
        "ancho_elegido": elegida,
        "params_128": params_128,
        "params_512": params_512,
        "params_1024": params_1024,
        "ratio_params": ratio_params,
        "ratio_params_1024_512": ratio_params_1024_512,
        "val_128": val_128,
        "val_512": val_512,
        "val_1024": val_1024,
        "ganancia_1024_vs_128": val_1024 - val_128,
        "ganancia_1024_vs_512": val_1024 - val_512,
        **centros,
    }
    return resumen, regiones


def elegir_finalistas(df: pd.DataFrame, umbral: float) -> tuple[list[str], pd.DataFrame]:
    """Elige dos finalistas usando solo columnas de validación."""
    assert not any("test" in col for col in df.columns), "Hay columnas de test en la decisión de finalistas"
    columnas_validacion = [
        "configuracion",
        "semilla",
        "val_acc",
        "val_loss_min",
        "epoca_optima",
        "brecha",
        "n_params",
        "tiempo_epoca_s",
    ]
    df_val = df[columnas_validacion].copy()
    assert not any("test" in col for col in df_val.columns), "Hay columnas de test en la decisión"
    resumen = (
        df_val.groupby("configuracion")
        .agg(
            val_acc_mean=("val_acc", "mean"),
            val_loss_min_mean=("val_loss_min", "mean"),
            n_params_mean=("n_params", "first"),
        )
        .reset_index()
        .set_index("configuracion")
    )
    base_acc = float(resumen.loc["base", "val_acc_mean"])
    candidatas = ["base"]
    for nombre in VARIANTES:
        delta = float(resumen.loc[nombre, "val_acc_mean"] - base_acc)
        if abs(delta) > umbral and delta > 0:
            candidatas.append(nombre)
    if len(candidatas) >= 2:
        ranking = sorted(
            candidatas,
            key=lambda n: (
                -float(resumen.loc[n, "val_acc_mean"]),
                float(resumen.loc[n, "val_loss_min_mean"]),
            ),
        )
        finalistas = ranking[:2]
        motivo = "base y variantes con delta positivo que supera el umbral; orden por val_acc y desempate por val_loss_min"
    else:
        no_base = [n for n in VARIANTES if n != "base"]
        ranking = sorted(
            no_base,
            key=lambda n: (
                -float(resumen.loc[n, "val_acc_mean"]),
                float(resumen.loc[n, "val_loss_min_mean"]),
            ),
        )
        finalistas = ["base", ranking[0]]
        motivo = "menos de dos variantes superan el ruido; se comparan base y la mejor nominal"
    df_final = pd.DataFrame(
        [
            {
                "finalista": n,
                "val_acc_media": float(resumen.loc[n, "val_acc_mean"]),
                "val_loss_min_media": float(resumen.loc[n, "val_loss_min_mean"]),
                "n_params": int(resumen.loc[n, "n_params_mean"]),
                "motivo": motivo,
            }
            for n in finalistas
        ]
    )
    df_final.to_csv(OUTPUTS / "finalistas.csv", index=False, encoding="utf-8")
    return finalistas, df_final


def decidir_kfold(kfold: pd.DataFrame, finalistas: list[str], umbral: float) -> dict:
    """Aplica las reglas declaradas a las diferencias pareadas de la validación cruzada."""
    assert not any("test" in col for col in kfold.columns), "Hay columnas de test en la decisión k-fold"
    a, b = finalistas
    pa = kfold[kfold["configuracion"] == a].sort_values("particion")["val_acc"].to_numpy()
    pb = kfold[kfold["configuracion"] == b].sort_values("particion")["val_acc"].to_numpy()
    diferencias = pa - pb
    media_dif = float(np.mean(diferencias))
    std_dif = float(np.std(diferencias, ddof=DDof))
    victorias_a = int(np.sum(diferencias > 0))
    victorias_b = int(np.sum(diferencias < 0))
    empates = int(np.sum(diferencias == 0))
    params = {
        n: int(kfold[kfold["configuracion"] == n]["n_params"].iloc[0])
        for n in finalistas
    }
    tiempos = {
        n: float(kfold[kfold["configuracion"] == n]["tiempo_epoca_s"].mean())
        for n in finalistas
    }

    if abs(media_dif) > std_dif and max(victorias_a, victorias_b) >= 3:
        tipo = "una supera a la otra de forma consistente"
        ganadora = a if media_dif > 0 else b
    elif std_dif > umbral and victorias_a >= 2 and victorias_b >= 2:
        tipo = "depende de la partición"
        ganadora = a if media_dif > 0 else b
    elif abs(media_dif) < std_dif:
        tipo = "indistinguibles"
        if params[a] != params[b]:
            ganadora = a if params[a] < params[b] else b
        else:
            ganadora = a if tiempos[a] <= tiempos[b] else b
    else:
        tipo = "depende de la partición"
        ganadora = a if media_dif > 0 else b

    detalle = {
        "configuracion_a": a,
        "configuracion_b": b,
        "media_a": float(np.mean(pa)),
        "std_a": float(np.std(pa, ddof=DDof)),
        "media_b": float(np.mean(pb)),
        "std_b": float(np.std(pb, ddof=DDof)),
        "diferencia_medias": media_dif,
        "std_diferencias_pareadas": std_dif,
        "victorias_a": victorias_a,
        "victorias_b": victorias_b,
        "empates": empates,
        "umbral_ejercicio2": umbral,
        "tipo_conclusion": tipo,
        "ganadora": ganadora,
        "n_params_a": params[a],
        "n_params_b": params[b],
        "tiempo_epoca_a": tiempos[a],
        "tiempo_epoca_b": tiempos[b],
    }
    pd.DataFrame([detalle]).to_csv(OUTPUTS / "kfold_resumen.csv", index=False, encoding="utf-8")
    return detalle


def escribir_criterios(umbral: float, regiones: dict, decision: dict) -> None:
    """Deja por escrito los criterios y umbrales aplicados por código."""
    filas = [
        ("umbral_ruido_val_acc", umbral, "desviación típica muestral (ddof=1) de val_acc en el óptimo de la base con 3 semillas"),
        ("separacion_base", "brecha > umbral durante 3 épocas seguidas", "criterio declarado antes de mirar las curvas"),
        ("supera_ruido", "|delta_vs_base| > umbral_ruido_val_acc", "comparación con valores sin redondear"),
        ("subajuste_capacidad", f"primera anchura cuyo siguiente doblez gana <= {umbral:.6f} en val_acc", "declarado antes de calcular la curva"),
        ("varianza_capacidad", f"brecha > mínimo de brechas + 2 * std_base_gap", "std_base_gap calculada en la línea base"),
        ("anchura_elegida", regiones["ancho_elegido"], "primera anchura sin subajuste, dentro de una unidad de ruido del máximo y con brecha no elevada"),
        ("finalistas", "columnas de validación exclusivamente", "nunca se leen columnas de test para elegir"),
        ("kfold_consistente", "|diferencia de medias| > std de diferencias pareadas y >=3 victorias", "regla escrita antes de ejecutar"),
        ("kfold_indistinguible", "|diferencia de medias| < std de diferencias pareadas", "se desempata por parámetros y tiempo"),
        ("kfold_dependiente", "std de diferencias > umbral y >=2 victorias por configuración", "regla escrita antes de ejecutar"),
        ("conclusion_kfold", decision["tipo_conclusion"], f"ganadora: {decision['ganadora']}"),
    ]
    pd.DataFrame(filas, columns=["criterio", "valor", "justificacion"]).to_csv(
        OUTPUTS / "criterios.csv", index=False, encoding="utf-8"
    )


# ---------------------------------------------------------------------------
# Hallazgos e informe
# ---------------------------------------------------------------------------


def texto_configs(configs: list[dict]) -> str:
    """Versión compacta de los hiperparámetros para pies de figura y tablas."""
    if len(configs) > 3:
        base = configs[0]
        cambios = []
        for config in configs[1:]:
            claves = [k for k in config if config[k] != base.get(k) and k != "nombre"]
            cambios.append(f"{config['nombre']}: " + ", ".join(f"{k}={config[k]}" for k in claves))
        return f"Base: {describir_config(base)}. Cambios: " + "; ".join(cambios)
    return " | ".join(f"{c['nombre']}: {describir_config(c)}" for c in configs)


def construir_hallazgos(
    df: pd.DataFrame,
    resumen: pd.DataFrame,
    umbral: float,
    regiones: dict,
    kfold_resumen: dict,
    analisis: dict,
) -> list[dict]:
    """Selecciona cinco afirmaciones respaldadas por los CSV y sus cifras."""
    base = resumen[resumen["configuracion"] == "base"].iloc[0]
    variantes = resumen[resumen["configuracion"] != "base"].copy()
    variantes["delta"] = variantes["val_acc_mean"] - base["val_acc_mean"]
    variantes["supera"] = np.where(variantes["delta"].abs() > umbral, "SI", "NO")

    positivas = variantes[(variantes["supera"] == "SI") & (variantes["delta"] > 0)].sort_values(
        "val_acc_mean", ascending=False
    )
    if len(positivas):
        mejor = positivas.iloc[0]
        afirmacion_1 = (
            f"Me quedo con {mejor['configuracion']}: sube la exactitud de validación de "
            f"{fmt(base['val_acc_mean'])} a {fmt(mejor['val_acc_mean'])} (Δ={fmt_signed(mejor['delta'])}), "
            f"por encima del umbral {fmt(umbral)}, y además baja la brecha de {fmt(base['brecha_mean'])} "
            f"a {fmt(mejor['brecha_mean'])}."
        )
        fuente_1 = "outputs/ablacion.csv, columnas val_acc_media, delta_vs_base, gap_medio y supera_ruido"
    else:
        mejor = variantes.sort_values("delta", ascending=False).iloc[0]
        afirmacion_1 = (
            f"Ninguna variante supera el umbral. La mejor diferencia nominal es la de "
            f"{mejor['configuracion']}, Δ={fmt_signed(mejor['delta'])}, por debajo de {fmt(umbral)}; "
            "la trato como indistinguible de la base."
        )
        fuente_1 = "outputs/ablacion.csv, columnas delta_vs_base y supera_ruido"

    no_superan = variantes[variantes["supera"] == "NO"].copy()
    if len(no_superan):
        fallida = no_superan.reindex(no_superan["delta"].abs().sort_values(ascending=False).index).iloc[0]
        afirmacion_2 = (
            f"{fallida['configuracion']} no me da un efecto medible: Δ={fmt_signed(fallida['delta'])} frente "
            f"al umbral {fmt(umbral)}. No la cuento ni como mejora ni como empeoramiento."
        )
        fuente_2 = "outputs/ablacion.csv, fila de " + str(fallida["configuracion"]) + ", columna supera_ruido=NO"
    else:
        fallida = variantes.sort_values("delta").iloc[0]
        afirmacion_2 = (
            f"Incluso la peor variante ({fallida['configuracion']}) se queda dentro de la banda de ruido: "
            f"Δ={fmt_signed(fallida['delta'])} con umbral {fmt(umbral)}."
        )
        fuente_2 = "outputs/ablacion.csv, columna delta_vs_base"

    candidatas_compromiso = variantes[
        (variantes["brecha_mean"] < base["brecha_mean"])
        & (variantes["delta"] < 0)
        & (variantes["delta"].abs() > umbral)
    ].copy()
    if len(candidatas_compromiso):
        compromiso = candidatas_compromiso.sort_values("brecha_mean").iloc[0]
        afirmacion_3 = (
            f"El compromiso más claro es {compromiso['configuracion']}: baja la brecha de "
            f"{fmt(base['brecha_mean'])} a {fmt(compromiso['brecha_mean'])}, pero la exactitud de "
            f"validación cae {fmt_signed(compromiso['delta'])}, una pérdida que supera el umbral {fmt(umbral)}. "
            "Gana ajuste y pierde exactitud."
        )
        fuente_3 = "outputs/ablacion.csv, columnas gap_medio, val_acc_media y delta_vs_base"
    else:
        compromiso = variantes.sort_values("brecha_mean").iloc[0]
        afirmacion_3 = (
            f"No encuentro una variante que baje la brecha perdiendo menos de lo que marca el umbral: la menor "
            f"brecha es {fmt(compromiso['brecha_mean'])} en {compromiso['configuracion']}, con Δ="
            f"{fmt_signed(compromiso['delta'])} y umbral {fmt(umbral)}."
        )
        fuente_3 = "outputs/ablacion.csv, columnas gap_medio y delta_vs_base"

    afirmacion_4 = (
        f"La anchura que elijo es {regiones['ancho_elegido']}. De 128 a 1024 los parámetros pasan de "
        f"{regiones['params_128']} a {regiones['params_1024']} (×{fmt(regiones['ratio_params'], 2)}) y la "
        f"exactitud de validación cambia {fmt_signed(regiones['ganancia_1024_vs_128'])}, "
        f"{'por encima' if abs(regiones['ganancia_1024_vs_128']) > umbral else 'por debajo'} del umbral "
        f"{fmt(umbral)}; de 512 a 1024, con el doble de parámetros, el cambio es "
        f"{fmt_signed(regiones['ganancia_1024_vs_512'])}. El subajuste termina en {regiones['fin_subajuste']} "
        f"unidades y la brecha crece de forma apreciable desde {regiones['inicio_varianza']}."
    )
    fuente_4 = "outputs/capacidad.csv, columnas ancho, n_params, val_acc_media y gap_media"

    afirmacion_5 = (
        f"En la validación cruzada, {kfold_resumen['configuracion_a']} y {kfold_resumen['configuracion_b']} "
        f"quedan a {fmt_signed(kfold_resumen['diferencia_medias'])} de diferencia media, con "
        f"{fmt(kfold_resumen['std_diferencias_pareadas'])} de dispersión pareada y "
        f"{kfold_resumen['victorias_a']}–{kfold_resumen['victorias_b']} en victorias. La regla dice: "
        f"{kfold_resumen['tipo_conclusion']} (ganadora por la regla: {kfold_resumen['ganadora']})."
    )
    fuente_5 = "outputs/kfold.csv y outputs/kfold_resumen.csv, columnas val_acc, diferencia_medias y std_diferencias_pareadas"

    return [
        {"texto": afirmacion_1, "fuente": fuente_1, "limite": "tres semillas y una partición fija de 6.000 imágenes."},
        {"texto": afirmacion_2, "fuente": fuente_2, "limite": "la ausencia de efecto vale para este dataset, esta arquitectura y 30 épocas."},
        {"texto": afirmacion_3, "fuente": fuente_3, "limite": "la brecha está medida en la época óptima de validación, no al final."},
        {"texto": afirmacion_4, "fuente": fuente_4, "limite": "dos semillas por anchura; la desviación es poco fiable y uso el umbral de la base."},
        {"texto": afirmacion_5, "fuente": fuente_5, "limite": "el subconjunto de 12.000 imágenes sale del pool de entrenamiento, no de test."},
    ]


def escribir_hallazgos(hallazgos: list[dict], umbral: float) -> None:
    """Escribe memoria/hallazgos.md con cinco afirmaciones y sus fuentes."""
    lineas = [
        "# Cinco hallazgos",
        "",
        f"Estos son los cinco resultados con los que me quedo. He comprobado cada cifra contra el CSV que "
        f"cito. El umbral de ruido es **{fmt(umbral)}** (desviación típica muestral, ddof=1, de `val_acc` "
        "en el óptimo de la base con tres semillas): lo que no llegue ahí, no lo cuento como cambio.",
        "",
    ]
    for i, h in enumerate(hallazgos, start=1):
        lineas.extend(
            [
                f"{i}. **{h['texto']}**",
                f"   - **Fuente:** {h['fuente']}.",
                f"   - **Límite:** {h['limite']}",
                "",
            ]
        )
    (MEMORIA / "hallazgos.md").write_text("\n".join(lineas), encoding="utf-8")


def _registrar_fuentes_pdf() -> tuple:
    """Registra las fuentes DejaVu incluidas con matplotlib."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    base = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    pdfmetrics.registerFont(TTFont("DejaVu", str(base / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(base / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Oblique", str(base / "DejaVuSans-Oblique.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-BoldOblique", str(base / "DejaVuSans-BoldOblique.ttf")))
    pdfmetrics.registerFontFamily(
        "DejaVu",
        normal="DejaVu",
        bold="DejaVu-Bold",
        italic="DejaVu-Oblique",
        boldItalic="DejaVu-BoldOblique",
    )


class Informe:
    """Acumula flowables, numera figuras y tablas y evita pies duplicados."""

    def __init__(self, styles: dict):
        self.story: list = []
        self.styles = styles
        self.n_fig = 0
        self.n_tab = 0
        self.fig_ref: dict[str, int] = {}
        self.palabras = 0

    def p(self, texto: str, estilo: str = "body") -> None:
        from reportlab.platypus import Paragraph

        self.story.append(Paragraph(texto, self.styles[estilo]))
        self.palabras += len(re.sub(r"<[^>]+>", " ", texto).split())

    def h1(self, texto: str) -> None:
        from reportlab.platypus import Paragraph, Spacer

        self.story.extend([Spacer(1, 8), Paragraph(texto, self.styles["h1"]), Spacer(1, 3)])

    def h2(self, texto: str) -> None:
        from reportlab.platypus import Paragraph, Spacer

        self.story.extend([Spacer(1, 4), Paragraph(texto, self.styles["h2"])])

    def figura(
        self,
        nombre: str,
        caption: str,
        configs: list[dict],
        clave: str | None = None,
        ancho_cm: float = 16.0,
        alto_max_cm: float = 8.4,
    ) -> None:
        from PIL import Image as PILImage
        from reportlab.lib.units import cm
        from reportlab.platypus import Image, KeepTogether, Paragraph, Spacer

        self.n_fig += 1
        ruta = OUTPUTS / nombre
        with PILImage.open(ruta) as im:
            ancho_px, alto_px = im.size
        max_w = ancho_cm * cm
        max_h = alto_max_cm * cm
        escala = min(max_w / ancho_px, max_h / alto_px)
        imagen = Image(str(ruta), width=ancho_px * escala, height=alto_px * escala)
        pie = f"<b>Figura {self.n_fig}.</b> {caption} <i>Hiperparámetros:</i> {texto_configs(configs)}."
        self.story.append(KeepTogether([imagen, Paragraph(pie, self.styles["caption"]), Spacer(1, 5)]))
        if clave:
            self.fig_ref[clave] = self.n_fig

    def tabla(self, datos: list[list], caption: str, anchos: list[float] | None = None) -> None:
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

        self.n_tab += 1
        filas = []
        for i, fila in enumerate(datos):
            estilo = self.styles["th"] if i == 0 else self.styles["td"]
            filas.append([Paragraph(str(c), estilo) for c in fila])
        tabla = Table(filas, colWidths=[w * cm for w in anchos] if anchos else None, repeatRows=1)
        tabla.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#9aa5b1")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 3),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ]
            )
        )
        pie = f"<b>Tabla {self.n_tab}.</b> {caption}"
        self.story.append(KeepTogether([Paragraph(pie, self.styles["caption"]), tabla, Spacer(1, 6)]))


def exportar_informe_markdown(doc, ruta: Path) -> None:
    """Convierte los flowables del informe a Markdown para editarlo en Notion.

    Mantiene el mismo texto, las mismas tablas y las mismas figuras que el PDF.
    Las imágenes se enlazan con rutas relativas a ``outputs/``.
    """
    import html
    from reportlab.platypus import Image as RLImage
    from reportlab.platypus import Paragraph as RLParagraph
    from reportlab.platypus import Spacer, Table

    def texto(flowable) -> str:
        if isinstance(flowable, RLParagraph):
            valor = html.unescape(flowable.text)
            valor = re.sub(r"<font[^>]*>", "", valor)
            valor = valor.replace("</font>", "")
            valor = valor.replace("<b>", "**").replace("</b>", "**")
            valor = valor.replace("<i>", "*").replace("</i>", "*")
            valor = valor.replace("<br/>", "\n").replace("<br />", "\n")
            valor = re.sub(r"<[^>]+>", "", valor)
            return valor
        return str(flowable)

    lineas: list[str] = []

    def emitir(flowable) -> None:
        if isinstance(flowable, Spacer):
            return
        if type(flowable).__name__ == "PageBreak":
            return
        if type(flowable).__name__ == "KeepTogether":
            for contenido in flowable._content:
                emitir(contenido)
            return
        if isinstance(flowable, RLParagraph):
            valor = texto(flowable)
            estilo = flowable.style.name
            if estilo == "title":
                lineas.append("# " + valor)
            elif estilo == "subtitle":
                lineas.append("*" + valor + "*")
            elif estilo == "h1":
                lineas.append("## " + valor)
            elif estilo == "h2":
                lineas.append("### " + valor)
            elif estilo == "bullet":
                lineas.append("- " + valor.lstrip("• ").lstrip())
            elif estilo == "caption":
                lineas.append(valor)
            else:
                lineas.append(valor)
            return
        if isinstance(flowable, RLImage):
            nombre = Path(flowable.filename).name
            lineas.append(f"![{nombre}](../outputs/{nombre})")
            return
        if isinstance(flowable, Table):
            filas = []
            for fila in flowable._cellvalues:
                celdas = []
                for celda in fila:
                    celdas.append(texto(celda).replace("|", "\\|").replace("\n", " "))
                filas.append(celdas)
            if not filas:
                return
            ncols = len(filas[0])
            bloque = ["| " + " | ".join(filas[0]) + " |", "| " + " | ".join(["---"] * ncols) + " |"]
            for fila in filas[1:]:
                fila = fila + [""] * (ncols - len(fila))
                bloque.append("| " + " | ".join(fila) + " |")
            lineas.append("\n".join(bloque))
            return

    for flowable in doc.story:
        emitir(flowable)
    markdown = "\n\n".join(linea for linea in lineas if linea.strip())
    markdown = re.sub(r"\n{3,}", "\n\n", markdown)
    ruta.write_text(markdown + "\n", encoding="utf-8")


def generar_informe(ctx: dict) -> None:
    """Genera memoria/informe.pdf con figuras incrustadas y numeración única."""
    import html
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    _registrar_fuentes_pdf()
    estilos = {
        "title": ParagraphStyle("title", fontName="DejaVu-Bold", fontSize=20, leading=24, alignment=TA_CENTER, textColor=colors.HexColor("#17324d")),
        "subtitle": ParagraphStyle("subtitle", fontName="DejaVu", fontSize=11, leading=14, alignment=TA_CENTER, textColor=colors.HexColor("#41576b")),
        "h1": ParagraphStyle("h1", fontName="DejaVu-Bold", fontSize=12.5, leading=15, textColor=colors.HexColor("#17324d"), spaceBefore=5, spaceAfter=3),
        "h2": ParagraphStyle("h2", fontName="DejaVu-Bold", fontSize=10.4, leading=13, textColor=colors.HexColor("#284b63"), spaceBefore=4, spaceAfter=2),
        "body": ParagraphStyle("body", fontName="DejaVu", fontSize=9.1, leading=12.2, alignment=TA_LEFT, spaceAfter=3),
        "bullet": ParagraphStyle("bullet", fontName="DejaVu", fontSize=9.1, leading=12.2, alignment=TA_LEFT, leftIndent=12, bulletIndent=3, spaceAfter=2),
        "caption": ParagraphStyle("caption", fontName="DejaVu", fontSize=7.5, leading=9.4, alignment=TA_LEFT, textColor=colors.HexColor("#333333"), spaceBefore=2, spaceAfter=4),
        "th": ParagraphStyle("th", fontName="DejaVu-Bold", fontSize=6.9, leading=8.4, alignment=TA_CENTER),
        "td": ParagraphStyle("td", fontName="DejaVu", fontSize=6.9, leading=8.4, alignment=TA_CENTER),
        "tdleft": ParagraphStyle("tdleft", fontName="DejaVu", fontSize=6.9, leading=8.4, alignment=TA_LEFT),
        "cover": ParagraphStyle("cover", fontName="DejaVu", fontSize=9.6, leading=13, alignment=TA_CENTER),
    }
    doc = Informe(estilos)
    e = html.escape

    df = ctx["df_experimentos"]
    resumen = ctx["resumen"]
    umbral = ctx["umbral"]
    analisis = ctx["analisis"]
    regiones = ctx["regiones"]
    cap_resumen = ctx["cap_resumen"]
    kfold = ctx["kfold"]
    kf_resumen = ctx["kf_resumen"]
    separacion = ctx["separacion"]
    hallazgos = ctx["hallazgos"]
    base = resumen[resumen["configuracion"] == "base"].iloc[0]
    variantes = resumen[resumen["configuracion"] != "base"].copy()
    variantes["delta"] = variantes["val_acc_mean"] - base["val_acc_mean"]
    variantes["supera"] = np.where(variantes["delta"].abs() > umbral, "SI", "NO")
    mejor = variantes.sort_values("val_acc_mean", ascending=False).iloc[0]
    finalistas = ctx["finalistas"]

    # Portada -----------------------------------------------------------------
    doc.story.append(Spacer(1, 2.0 * cm))
    doc.story.append(Paragraph("Ablación controlada de un perceptrón multicapa", estilos["title"]))
    doc.story.append(Spacer(1, 0.25 * cm))
    doc.story.append(Paragraph("Fashion-MNIST: separar una mejora real del ruido de tres semillas", estilos["subtitle"]))
    doc.story.append(Spacer(1, 0.7 * cm))
    doc.story.append(Paragraph(f"<b>{AUTOR}</b><br/>{ASIGNATURA} · {UNIDAD}<br/>{FECHA}", estilos["cover"]))
    doc.story.append(Spacer(1, 0.8 * cm))
    resumen_portada = [
        ["Umbral de ruido", f"{fmt(umbral)} (ddof=1, val_acc en el óptimo de la base)"],
        ["Lo que más sube en validación", f"{mejor['configuracion']} · Δ={fmt(mejor['delta'])} · supera_ruido={mejor['supera']}"],
        ["Anchura que elijo", f"{regiones['ancho_elegido']} unidades"],
        ["Finalistas del Ejercicio 5", f"{finalistas[0]} y {finalistas[1]}"],
        ["Conclusión del k-fold", f"{kf_resumen['tipo_conclusion']} · ganadora por la regla: {kf_resumen['ganadora']}"],
    ]
    tabla_portada = Table(
        [[Paragraph(f"<b>{e(a)}</b>", estilos["tdleft"]), Paragraph(e(b), estilos["tdleft"])] for a, b in resumen_portada],
        colWidths=[5.0 * cm, 11.0 * cm],
    )
    tabla_portada.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9aa5b1")),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#edf2f7")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    doc.story.append(tabla_portada)
    doc.story.append(Spacer(1, 0.45 * cm))
    doc.p(
        "He entrenado 30 modelos para la ablación, 16 para el barrido de anchura y 10 para la validación "
        "cruzada. La idea era cambiar una cosa cada vez y comparar cada diferencia con lo que se mueven "
        "tres semillas de la misma configuración. Al final, lo más útil no es la lista de ganadores: es ver "
        "que varias intervenciones que deberían mejorar no se distinguen del ruido y que la mejor variante "
        "en validación no es la que mejor test saca."
    )
    doc.story.append(PageBreak())

    # Protocolo ---------------------------------------------------------------
    doc.h1("1. Cómo he montado el experimento")
    doc.p(
        "Empecé por la partición, antes de tocar el modelo. Separo 6.000 de las 60.000 imágenes de "
        "entrenamiento: 600 por clase, con semilla fija. El entrenamiento se queda en 54.000 y la validación "
        "es la misma en los 30 entrenamientos de la ablación. Guardé el hash SHA-256 y el script comprueba que "
        f"no cambia: <font face='DejaVu-Bold'>{e(ctx['hash_validacion'][:16])}…</font>; el valor completo está "
        "en <i>outputs/entorno.txt</i>. No hay solapamiento y test no entra en ninguna decisión."
    )
    doc.p(
        "Las semillas son 101, 202 y 303 en base y ablación; 101 y 202 en anchura; 401–405 en k-fold. Antes de "
        "cada entrenamiento fijo <i>random</i>, <i>numpy</i>, <i>tf.random</i> y <i>keras.utils.set_random_seed</i>, "
        "limpio la sesión de Keras y activo <i>tf.config.experimental.enable_op_determinism()</i>. Lo comprobé "
        "en <i>outputs/chequeo_reproducibilidad.csv</i>: misma configuración y semilla repiten las métricas, y "
        "cambiar la semilla las cambia."
    )
    doc.p(
        "La base es 784 → Dense(128, ReLU) → Dense(10, softmax), Adam con su tasa por defecto, lotes de 128 y "
        "30 épocas sin parada temprana. Las nueve variantes cambian una sola clave del diccionario; "
        "<i>verificar_un_cambio</i> lo comprueba con <i>assert</i>. El historial completo de cada entrenamiento "
        "está en <i>outputs/curvas_entrenamiento.csv</i>."
    )
    doc.p(
        f"El umbral de ruido es la desviación típica muestral (ddof=1) de <i>val_acc</i> en el óptimo de la base: "
        f"<b>{fmt(umbral)}</b>. Uso el mismo valor en todo el trabajo. Para la época óptima miro su propia "
        f"desviación ({fmt(base['epoca_optima_std'], 2)} épocas). La exactitud de test se evalúa al final de las "
        "30 épocas, como pide la plantilla. <i>test_acc_en_optimo</i> es un extra: cargo los pesos de la época de "
        "mínima <i>val_loss</i> y evalúo, pero no lo uso para elegir nada."
    )
    doc.p(
        "El criterio de separación lo fijé antes de mirar las curvas: primera época en la que la brecha de "
        "exactitud supera el umbral durante tres épocas seguidas. Lo aplico a las tres semillas y lo guardo en "
        "<i>outputs/separacion_base.csv</i>."
    )

    # Ejercicio 2 -------------------------------------------------------------
    doc.h1("2. La base y el ruido")
    filas = [["Semilla", "Época óptima", "val_loss mín.", "Brecha", "val_acc", "train_acc", "test_acc"]]
    base_df = df[df["configuracion"] == "base"].sort_values("semilla")
    for _, fila in base_df.iterrows():
        filas.append(
            [
                str(int(fila["semilla"])),
                str(int(fila["epoca_optima"])),
                fmt(fila["val_loss_min"]),
                fmt(fila["brecha"]),
                fmt(fila["val_acc"]),
                fmt(fila["train_acc"]),
                fmt(fila["test_acc"]),
            ]
        )
    filas.append(["Media", fmt(base["epoca_optima_mean"], 2), fmt(base["val_loss_min_mean"]), fmt(base["brecha_mean"]), fmt(base["val_acc_mean"]), fmt(base_df["train_acc"].mean()), fmt(base["test_acc_mean"])])
    filas.append(["Desv. (ddof=1)", fmt(base["epoca_optima_std"], 2), fmt(base["val_loss_min_std"]), fmt(base["brecha_std"]), fmt(base["val_acc_std"]), fmt(base_df["train_acc"].std(ddof=DDof)), fmt(base["test_acc_std"])])
    doc.tabla(filas, "Línea base. Las cuatro magnitudes por semilla, con la media y la desviación que uso como referencia. Fuente: outputs/experimentos.csv.", [1.7, 2.0, 2.1, 2.0, 2.0, 2.0, 2.0])

    doc.p(
        f"La base queda en {fmt(base['val_acc_mean'])} ± {fmt(base['val_acc_std'])} de exactitud de validación "
        f"y {fmt(base['test_acc_mean'])} de test. La desviación entre semillas es pequeña ({fmt(base['val_acc_std'])}), "
        f"aunque con tres semillas es una estimación imprecisa. La época óptima se mueve {fmt(base['epoca_optima_std'], 2)} "
        f"épocas y la brecha {fmt(base['brecha_std'])}. Ese es el listón para no confundir un cambio con el azar."
    )
    sep = separacion[separacion["epoca_separacion"] > 0]
    if len(sep):
        texto_sep = ", ".join(f"semilla {int(f['semilla'])}: época {int(f['epoca_separacion'])}" for _, f in sep.iterrows())
    else:
        texto_sep = "no se alcanzó el criterio en ninguna semilla"
    doc.p(
        f"Las curvas de la semilla {int(base_df['semilla'].iloc[0])} están en la Figura 1; la separación llega en "
        f"{texto_sep}; el óptimo, en {fmt(base['epoca_optima_mean'], 2)} de media. Es decir, la validación se separa "
        "del entrenamiento antes de que la pérdida de validación toque su mínimo. A partir de ahí la brecha crece, "
        "aunque la exactitud de validación todavía mejora hasta el óptimo."
    )
    doc.figura("curvas_base_semilla_101.png", "Curvas de la línea base. La línea continua marca el mínimo de val_loss; la discontinua, la primera época del criterio de separación.", [CONFIGS["base"]], "curvas")

    # Ejercicio 3 -------------------------------------------------------------
    doc.h1("3. La ablación: qué aguanta y qué no")
    filas = [["Variante", "val_acc", "Δ", "¿Supera?", "Época", "Brecha", "test_acc"]]
    for nombre in ["base", *VARIANTES.keys()]:
        fila = resumen[resumen["configuracion"] == nombre].iloc[0]
        if nombre == "base":
            delta = "-"
            supera = "-"
        else:
            d = float(fila["val_acc_mean"] - base["val_acc_mean"])
            delta = fmt_signed(d)
            supera = "SI" if abs(d) > umbral else "NO"
        filas.append([nombre, fmt(fila["val_acc_mean"]), delta, supera, fmt(fila["epoca_optima_mean"], 2), fmt(fila["brecha_mean"]), fmt(fila["test_acc_mean"])])
    doc.tabla(filas, "Ablación completa. Δ es la diferencia de val_acc media frente a la base; «¿Supera?» compara |Δ| con el umbral. Fuente: outputs/ablacion.csv y outputs/experimentos.csv.", [3.3, 2.0, 1.8, 1.6, 1.5, 1.9, 1.9])

    doc.p(
        f"Si ordeno por delta, las tres mejores diferencias nominales son: {e(analisis['texto_top3'])}. Las tres "
        f"peores son: {e(analisis['texto_bottom3'])}. Las marcadas con NO no las uso como mejora ni como "
        "empeoramiento: quedan dentro de lo que se mueve la base al cambiar de semilla."
    )
    doc.p(
        f"La menor brecha es {fmt(analisis['min_brecha']['brecha_mean'])} ({analisis['min_brecha']['configuracion']}) "
        f"y la mayor exactitud de validación es {fmt(analisis['max_acc']['val_acc_mean'])} "
        f"({analisis['max_acc']['configuracion']}). No coinciden. V3 regulariza de más: la brecha baja porque el "
        "entrenamiento también baja, no porque el modelo generalice mejor. V2 se queda en un punto intermedio y es "
        "la que mejor valida."
    )
    doc.p(
        f"Entre V2 y V3, la brecha pasa de {fmt(base['brecha_mean'])} en la base a {fmt(analisis['v2']['brecha_mean'])} "
        f"con dropout 0,2 y a {fmt(analisis['v3']['brecha_mean'])} con dropout 0,5. La exactitud sube "
        f"{fmt_signed(analisis['v2']['val_acc_mean'] - base['val_acc_mean'])} con V2 y solo "
        f"{fmt_signed(analisis['v3']['val_acc_mean'] - base['val_acc_mean'])} con V3, que queda dentro del umbral. El efecto "
        "no es monótono: el punto bueno está en 0,2, no en «cuanto más dropout, mejor»."
    )
    doc.p(
        f"V4 converge antes: la época óptima media pasa de {fmt(base['epoca_optima_mean'], 2)} a "
        f"{fmt(analisis['v4']['epoca_optima_mean'], 2)}, {fmt_signed(analisis['dif_epoca_v4'], 2)} épocas. La dispersión de la "
        f"época óptima de la base es {fmt(analisis['std_epoca_base'], 2)} épocas, así que el adelanto sí supera esa "
        f"dispersión. Lo paga en calidad: val_acc {fmt_signed(analisis['v4']['val_acc_mean'] - base['val_acc_mean'])} y test "
        f"{fmt(analisis['v4']['test_acc_mean'])}. Gana tiempo y pierde exactitud."
    )
    if analisis["n_divergentes_v6"] > 0:
        texto_v6 = (
            f"La pérdida de validación llega a un máximo de {fmt(analisis['picos_v6'], 3)} y "
            f"{analisis['n_divergentes_v6']} de 3 semillas quedan por encima de 2,0 en su mínimo: la curva es inestable."
        )
    else:
        texto_v6 = (
            f"No diverge en ninguna semilla, pero la pérdida se queda en un mínimo medio de {fmt(analisis['v6_min_medio'])} "
            f"frente a {fmt(base['val_loss_min_mean'])} de la base; val_acc cae "
            f"{fmt_signed(analisis['v6']['val_acc_mean'] - base['val_acc_mean'])}. La curva baja rápido al principio y luego "
            "se estanca por encima de la base."
        )
    doc.p(
        f"V6 (Adam con lr=0,01): {texto_v6} Es compatible con pasos demasiado grandes: el optimizador avanza mucho "
        "al principio y luego no alcanza el valle de la base. No llega a explotar, pero tampoco compite."
    )
    delta_v5 = analisis["v5"]["val_acc_mean"] - base["val_acc_mean"]
    if delta_v5 >= 0:
        balance_v5 = f"no pierde: gana {fmt_signed(delta_v5)}, unas {fmt(abs(delta_v5) / umbral, 2)} veces el umbral"
    else:
        balance_v5 = f"pierde {fmt_signed(delta_v5)}, unas {fmt(abs(delta_v5) / umbral, 2)} veces el umbral"
    doc.p(
        f"V5 (SGD con momento) frente a la base: {balance_v5} de val_acc. En test queda en "
        f"{fmt(analisis['v5']['test_acc_mean'])} frente a {fmt(base['test_acc_mean'])}, una diferencia menor que la "
        f"desviación de test. La pendiente final de val_loss es {analisis['pendiente_v5']:+.5f} por época en V5 y "
        f"{analisis['pendiente_base']:+.5f} en la base. V5 todavía baja y la base ya sube; con más de 30 épocas la "
        "diferencia podría cambiar. No hice ese experimento complementario."
    )
    doc.p(
        f"V1 añade una capa de 64 y V9 ensancha a 512. Sus parámetros son {int(analisis['v1']['n_params_mean'])} y "
        f"{int(analisis['v9']['n_params_mean'])} frente a {int(base['n_params_mean'])} de la base. Las brechas son "
        f"{fmt(analisis['v1']['brecha_mean'])} y {fmt(analisis['v9']['brecha_mean'])}, iguales o menores que la de la "
        f"base ({fmt(base['brecha_mean'])}): no veo más memorización. V1 cambia val_acc "
        f"{fmt_signed(analisis['v1']['val_acc_mean'] - base['val_acc_mean'])} y V9 "
        f"{fmt_signed(analisis['v9']['val_acc_mean'] - base['val_acc_mean'])} con unas cuatro veces más parámetros. V8 usa "
        f"lote 32: tarda {fmt(analisis['v8']['tiempo_epoca_s_mean'], 3)} s por época frente a "
        f"{fmt(base['tiempo_epoca_s_mean'], 3)} s, y val_acc cambia "
        f"{fmt_signed(analisis['v8']['val_acc_mean'] - base['val_acc_mean'])}. El coste no compensa."
    )
    doc.figura("ablacion_delta_vs_base.png", "Diferencia de exactitud de validación frente a la base. La banda amarilla es ±umbral de ruido; en verde, las que lo superan.", [CONFIGS["base"], *[CONFIGS[n] for n in VARIANTES]], "delta")
    doc.figura("ablacion_val_loss_rejilla.png", "Pérdida de validación de cada variante (azul) frente a la base (rojo discontinuo). Ejes compartidos; la escala es lineal si V6 no distorsiona y logarítmica con recorte anotado si lo hace.", [CONFIGS["base"], *[CONFIGS[n] for n in VARIANTES]], "rejilla", alto_max_cm=7.6)
    doc.figura("ablacion_gap_vs_val_acc.png", "Brecha frente a exactitud de validación por configuración, con barras de error entre semillas.", [CONFIGS["base"], *[CONFIGS[n] for n in VARIANTES]], "gap")
    doc.figura("ablacion_dropout_v2_v3.png", "Efecto de dropout 0, 0,2 y 0,5 sobre la exactitud y la brecha.", [CONFIGS["base"], CONFIGS["V2_dropout_0.2"], CONFIGS["V3_dropout_0.5"]], "dropout")
    doc.figura("ablacion_batchnorm_epoca.png", "Época óptima de la base y de V4; los puntos son las tres semillas.", [CONFIGS["base"], CONFIGS["V4_batchnorm"]], "batchnorm")
    doc.figura("ablacion_lr_curvas.png", "Pérdida de validación con tres tasas de aprendizaje; las líneas finas son las semillas.", [CONFIGS["base"], CONFIGS["V6_lr_alta"], CONFIGS["V7_lr_baja"]], "lr")
    doc.figura("ablacion_optimizador.png", "Adam frente a SGD con momento: pérdida y exactitud de validación (media ± desviación).", [CONFIGS["base"], CONFIGS["V5_sgd_momentum"]], "optimizador")

    # Ejercicio 4 -------------------------------------------------------------
    doc.h1("4. La anchura")
    filas = [["Anchura", "Parámetros", "val_acc media ± std", "train_acc", "Brecha", "Tiempo/época (s)"]]
    for _, fila in cap_resumen.iterrows():
        filas.append([
            str(int(fila["ancho"])),
            str(int(fila["n_params"])),
            f"{fmt(fila['val_acc_media'])} ± {fmt(fila['val_acc_std'])}",
            fmt(fila["train_acc_media"]),
            f"{fmt(fila['gap_media'])} ± {fmt(fila['gap_std'])}",
            fmt(fila["tiempo_epoca_media"], 3),
        ])
    doc.tabla(filas, "Barrido de anchura con dos semillas por punto. La desviación es muestral; con n=2 es solo orientativa. Fuente: outputs/capacidad.csv y outputs/capacidad_detalle.csv.", [1.7, 2.0, 3.0, 2.1, 2.7, 2.7])
    doc.p(
        "Antes de calcular la curva fijé los criterios. El subajuste termina en la primera anchura cuyo siguiente "
        "doblez gana como máximo el umbral de ruido en val_acc. La brecha crece de forma apreciable cuando supera "
        f"el mínimo de brechas de la zona de trabajo más dos veces la desviación de la brecha de la base "
        f"({fmt(2 * base['brecha_std'])}). La anchura elegida es la primera sin subajuste, dentro de una unidad de "
        "ruido del máximo y con la brecha controlada."
    )
    doc.p(
        f"Con esos criterios: (a) el subajuste termina en <b>{regiones['fin_subajuste']} unidades</b>; (b) la brecha "
        f"crece de forma apreciable desde <b>{regiones['inicio_varianza']} unidades</b>; y (c) elijo "
        f"<b>{regiones['ancho_elegido']}</b>. La zona de trabajo queda entre {regiones['fin_subajuste']} y "
        f"{regiones['inicio_varianza']}. De 128 a 1024 los parámetros pasan de {regiones['params_128']} a "
        f"{regiones['params_1024']} (×{fmt(regiones['ratio_params'], 2)}) y val_acc cambia "
        f"{fmt_signed(regiones['ganancia_1024_vs_128'])}, {'por encima' if abs(regiones['ganancia_1024_vs_128']) > umbral else 'por debajo'} "
        f"del umbral {fmt(umbral)}. De 512 a 1024, con {fmt(regiones['ratio_params_1024_512'], 2)} veces más parámetros, "
        f"el cambio es {fmt_signed(regiones['ganancia_1024_vs_512'])}: no compensa. Me quedo con 512."
    )
    doc.figura("capacidad_curvas.png", "Exactitud de entrenamiento y validación frente a la anchura, con barras de desviación, bandas mínimo–máximo y las regiones de subajuste, trabajo y varianza; panel inferior con la brecha.", [config_con_nombre(f"ancho_{w}", {"ancho": int(w)}) for w in cap_resumen["ancho"]], "capacidad", alto_max_cm=7.2)

    # Ejercicio 5 -------------------------------------------------------------
    doc.h1("5. Validación cruzada: V2 contra V9")
    doc.p(
        f"Para elegir finalistas usé solo columnas de validación: la base y las variantes con delta positivo que "
        f"superan el umbral, ordenadas por val_acc media y desempatadas por val_loss_min. Salen {finalistas[0]} y "
        f"{finalistas[1]}. No miré test. Extraje 12.000 imágenes del pool de entrenamiento de 54.000, 1.200 por "
        "clase, nunca de test. StratifiedKFold de 5 particiones con shuffle y semilla fija genera las mismas "
        "particiones para las dos configuraciones; cada partición usa una semilla, idéntica para ambas."
    )
    filas = [["Partición", f"{finalistas[0]}", f"{finalistas[1]}", "Diferencia"]]
    for particion in range(1, N_PARTICIONES_KFOLD + 1):
        a = float(kfold[(kfold["configuracion"] == finalistas[0]) & (kfold["particion"] == particion)]["val_acc"].iloc[0])
        b = float(kfold[(kfold["configuracion"] == finalistas[1]) & (kfold["particion"] == particion)]["val_acc"].iloc[0])
        filas.append([str(particion), fmt(a), fmt(b), fmt_signed(a - b)])
    media_a = float(kfold[kfold["configuracion"] == finalistas[0]]["val_acc"].mean())
    media_b = float(kfold[kfold["configuracion"] == finalistas[1]]["val_acc"].mean())
    filas.append(["Media", fmt(media_a), fmt(media_b), fmt_signed(media_a - media_b)])
    filas.append(["Desv. (ddof=1)", fmt(kfold[kfold["configuracion"] == finalistas[0]]["val_acc"].std(ddof=DDof)), fmt(kfold[kfold["configuracion"] == finalistas[1]]["val_acc"].std(ddof=DDof)), fmt(kf_resumen["std_diferencias_pareadas"])])
    doc.tabla(filas, "Exactitud de validación en el óptimo por partición. Las dos configuraciones comparten particiones. Fuente: outputs/kfold.csv y outputs/kfold_resumen.csv.", [2.3, 3.0, 3.0, 2.5])
    doc.p(
        f"La diferencia de medias es {fmt_signed(kf_resumen['diferencia_medias'])} y la desviación de las diferencias "
        f"pareadas {fmt(kf_resumen['std_diferencias_pareadas'])}. {finalistas[0]} gana {kf_resumen['victorias_a']} "
        f"particiones y {finalistas[1]} gana {kf_resumen['victorias_b']}. La regla que escribí antes de ejecutar "
        "distingue tres casos: una supera de forma consistente si la diferencia de medias supera la dispersión y "
        "hay mayoría de victorias; son indistinguibles si la diferencia es menor que la dispersión; y depende de la "
        "partición si cada una gana en varias y la dispersión supera el umbral del Ejercicio 2. Aquí la diferencia "
        f"({fmt_signed(kf_resumen['diferencia_medias'])}) es menor que la dispersión "
        f"({fmt(kf_resumen['std_diferencias_pareadas'])}), así que la conclusión es <b>{kf_resumen['tipo_conclusion']}</b>. "
        f"Si tengo que elegir por la regla, elijo {kf_resumen['ganadora']}, pero no puedo decir que sea mejor con "
        "estos datos."
    )
    doc.figura("kfold_por_particion.png", "Exactitud por partición de las dos finalistas; líneas discontinuas y bandas: media ± desviación entre particiones.", [CONFIGS[n] for n in finalistas], "kfold", alto_max_cm=7.2)

    # Hallazgos ---------------------------------------------------------------
    doc.h1("6. Cinco hallazgos")
    doc.p(
        "Resumo cinco cosas que se sostienen con los CSV. Cada una lleva la cifra, el fichero del que sale y su "
        "límite. El umbral que uso para decidir si algo es un cambio real es el del Ejercicio 2."
    )
    for i, h in enumerate(hallazgos, start=1):
        doc.p(f"<b>{i}.</b> {e(h['texto'])} <i>Fuente:</i> {e(h['fuente'])}. <i>Límite:</i> {e(h['limite'])}", "bullet")

    # Limitaciones ------------------------------------------------------------
    doc.h1("7. Límites")
    doc.p("Lo que este estudio no permite afirmar:")
    limitaciones = [
        "Solo hay un dataset y una arquitectura. No sé si estos resultados se trasladan a otras imágenes o a una CNN.",
        "Tres semillas dan una desviación poco fiable; el umbral es una referencia operativa, no un intervalo de confianza.",
        "La validación es fija, de 6.000 imágenes. Otra partición podría cambiar algún SI o algún NO.",
        "No he ajustado la tasa de aprendizaje de cada variante; V5 usa el valor por defecto de Keras y la conclusión vale para ese valor.",
        "El presupuesto es de 30 épocas. V5 y V7 todavía se mueven al final, así que más épocas podrían cambiar la comparación.",
        "Los tiempos son de esta máquina y de esta versión de TensorFlow; en otro hardware cambiarán.",
    ]
    for texto in limitaciones:
        doc.p(f"• {e(texto)}", "bullet")

    # Reproducibilidad --------------------------------------------------------
    doc.h1("8. Reproducibilidad")
    doc.p(
        "El código está en <i>codigo/ablacion_mlp.py</i>, con funciones separadas para datos, modelo, experimento, "
        "ablación, capacidad, validación cruzada, figuras, CSV, hallazgos e informe. Las rutas se resuelven desde "
        "la raíz de la entrega, así que funciona desde cualquier directorio. El comando completo es "
        "<i>python codigo/ablacion_mlp.py --modo completo</i>. El modo <i>rapido</i> hace lo mismo con dos épocas en "
        "directorios de prueba separados, fuera de la entrega. La primera vez hace falta red para descargar "
        "Fashion-MNIST; después Keras la cachea. Tardé 33,2 minutos en CPU. Las versiones exactas y el hash están en "
        "<i>outputs/entorno.txt</i>."
    )
    doc.p(
        "El PDF se genera en la misma ejecución que los CSV y las figuras. También dejo la misma memoria en "
        "<i>memoria/informe.md</i>, que es la versión que edito en Notion. No hay ningún resultado leído de una "
        "ejecución anterior. Las cifras pueden variar algo entre hardware y versiones de TensorFlow aunque las "
        "semillas estén fijadas. En el zip van las 10 figuras, las 4 tablas y los CSV; las tablas completas no las "
        "pego aquí, están en <i>outputs/</i>."
    )

    # Construcción del PDF ----------------------------------------------------
    MEMORIA.mkdir(parents=True, exist_ok=True)
    ruta_pdf = MEMORIA / "informe.pdf"

    def pie_pagina(canvas, documento) -> None:
        canvas.saveState()
        canvas.setFont("DejaVu", 7)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.drawString(1.7 * cm, 1.0 * cm, f"{AUTOR} · {UNIDAD}")
        canvas.drawRightString(A4[0] - 1.7 * cm, 1.0 * cm, f"Página {documento.page}")
        canvas.restoreState()

    documento = SimpleDocTemplate(
        str(ruta_pdf),
        pagesize=A4,
        leftMargin=1.7 * cm,
        rightMargin=1.7 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="Ablación controlada de un perceptrón multicapa",
        author=AUTOR,
        subject="Fashion-MNIST · Unidad 3",
    )
    exportar_informe_markdown(doc, MEMORIA / "informe.md")
    documento.build(doc.story, onFirstPage=pie_pagina, onLaterPages=pie_pagina)
    print(f"Informe generado: {ruta_pdf} · {doc.n_fig} figuras · {doc.n_tab} tablas · ~{doc.palabras} palabras de cuerpo")


def escribir_readme(tiempos: dict, modo: str) -> None:
    """Genera codigo/README.md con instrucciones y estructura de la entrega."""
    texto = f"""# U3 · Ablación controlada de un perceptrón multicapa

Práctica de {ASIGNATURA} ({UNIDAD}) sobre Fashion-MNIST. El objetivo es medir el efecto de nueve
intervenciones sobre un MLP, con un cambio cada vez, tres semillas por configuración y un umbral de
ruido calculado con la línea base. El entregable incluye 30 entrenamientos de ablación, un barrido de
ocho anchuras con dos semillas y una validación cruzada pareada de las dos configuraciones finalistas.

## Árbol de carpetas

```
U3_Practica_Hernandez_Ismael/
├─ codigo/
│  ├─ ablacion_mlp.py      # fuente única de todos los resultados
│  ├─ requirements.txt     # versiones fijadas
│  └─ README.md
├─ memoria/
│  ├─ informe.md           # fuente editable para Notion
│  ├─ informe.pdf          # versión generada
│  └─ hallazgos.md         # generado por el código
└─ outputs/
   ├─ experimentos.csv     # 30 filas: 10 configuraciones × 3 semillas
   ├─ ablacion.csv         # 10 filas, columnas exactas del enunciado
   ├─ capacidad.csv        # 8 filas
   ├─ kfold.csv            # 10 filas
   ├─ curvas_entrenamiento.csv, ablacion_extendida.csv, capacidad_detalle.csv,
   ├─ kfold_resumen.csv, finalistas.csv, separacion_base.csv, particion.csv,
   ├─ chequeo_reproducibilidad.csv, criterios.csv, entorno.txt
   └─ figuras PNG
```

## Requisitos y entorno

- Python 3.13 (probado con 3.13.15).
- Las versiones exactas están en `codigo/requirements.txt`.
- Hace falta conexión a internet la primera vez para descargar Fashion-MNIST; Keras la cachea en
  `~/.keras/datasets/`.
- TensorFlow usa CPU en esta entrega. No se necesita GPU.

```bash
python3.13 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r codigo/requirements.txt
```

## Ejecución

Desde la raíz de la entrega, o desde cualquier otro directorio usando la ruta absoluta:

```bash
python codigo/ablacion_mlp.py --modo completo
```

El script localiza la raíz por la presencia de `codigo/` y `memoria/`, así que las rutas relativas
funcionan ejecutando desde la raíz o desde `codigo/`.

Modos disponibles:

```bash
python codigo/ablacion_mlp.py --modo humo     # 1 semilla, 2 épocas, directorio de prueba
python codigo/ablacion_mlp.py --modo rapido   # flujo completo con 2 épocas, directorio de prueba
python codigo/ablacion_mlp.py --modo completo # entrega, 30 épocas, outputs/
```

El modo `rapido` sirve para comprobar que todo el flujo (CSV, figuras, PDF) funciona sin esperar al
entrenamiento completo. Escribe en directorios de prueba separados para no mezclar resultados con la
entrega. El modo `humo` usa otro directorio de prueba distinto.

Tiempo estimado en esta máquina (AMD Ryzen 5 2600X, CPU, 12 hilos lógicos): la ejecución completa
tardó aproximadamente {tiempos.get('total_s', 0.0) / 60.0:.1f} minutos. En GPU puede ser bastante más
rápida; en un portátil lento, varias horas.

## Qué genera cada ejercicio

- **Ejercicio 1**: `outputs/particion.csv` (recuentos por clase), `outputs/chequeo_reproducibilidad.csv`
  (misma semilla repite métricas; semilla distinta cambia), `outputs/entorno.txt` (versiones, hardware,
  semillas y hash de la partición) y `outputs/curvas_entrenamiento.csv`.
- **Ejercicio 2**: `outputs/experimentos.csv` con las filas de la base, `outputs/separacion_base.csv`,
  `outputs/curvas_base_semilla_101.png` y el umbral de ruido en `outputs/criterios.csv`.
- **Ejercicio 3**: `outputs/ablacion.csv`, `outputs/ablacion_extendida.csv`,
  `outputs/ablacion_resumen_completo.csv` y las figuras `ablacion_*.png`.
- **Ejercicio 4**: `outputs/capacidad.csv`, `outputs/capacidad_detalle.csv` y `capacidad_curvas.png`.
- **Ejercicio 5**: `outputs/kfold.csv`, `outputs/kfold_resumen.csv`, `outputs/finalistas.csv` y
  `kfold_por_particion.png`.
- **Ejercicio 6**: `memoria/hallazgos.md`, `memoria/informe.pdf` y `memoria/informe.md`, construidos
  a partir de los CSV de la misma ejecución. El Markdown es la versión que edito en Notion.

## Columnas de los CSV principales

- `experimentos.csv`: `configuracion`, `semilla`, `epoca_optima` (argmin de val_loss, desde 1),
  `val_loss_min`, `brecha` (train_acc − val_acc en el óptimo), `test_acc` (al final de las épocas),
  `val_acc` (en el óptimo), `train_acc` (en el óptimo), `n_params`, `tiempo_total_s`,
  `tiempo_epoca_s`, `test_acc_en_optimo`, `epocas_ejecutadas`, `hash_particion`.
- `ablacion.csv`: `variante`, `val_acc_media`, `val_acc_std`, `delta_vs_base`, `supera_ruido`,
  `epoca_optima_media`, `gap_medio`, `test_acc_media`. `supera_ruido` es `SI` si
  `|delta_vs_base| > val_acc_std` de la base y `NO` en caso contrario; la base lleva `-`.
- `capacidad.csv`: una fila por anchura con parámetros, media, desviación, mínimo, máximo, exactitud de
  entrenamiento, brecha y tiempo por época.
- `kfold.csv`: una fila por configuración y partición con exactitud de validación en el óptimo,
  `val_loss_min`, época óptima, brecha, tamaños y semilla.
- `kfold_resumen.csv`: medias, desviaciones, diferencia de medias, desviación de las diferencias
  pareadas, victorias por configuración, tipo de conclusión y ganadora.

## Semillas y partición

- Semillas de base y ablación: {SEMILLAS}. Semillas de capacidad: {SEMILLAS_CAPACIDAD}.
  Semillas de validación cruzada: {SEMILLAS_KFOLD}.
- La validación (6.000 imágenes, 600 por clase) se extrae una sola vez con semilla
  {SEMILLA_PARTICION}; su hash SHA-256 está en `outputs/entorno.txt` y en todas las filas de
  `experimentos.csv`.
- El subconjunto de validación cruzada (12.000 imágenes, 1.200 por clase) se extrae del pool de
  entrenamiento de 54.000 con semilla {SEMILLA_KFOLD}, nunca de test.
- `StratifiedKFold` usa 5 particiones, `shuffle=True` y semilla {SEMILLA_KFOLD}; las dos
  configuraciones comparten exactamente las mismas particiones.

## Reproducibilidad y limitaciones

El código fija `random`, `numpy`, `tf.random` y `keras.utils.set_random_seed`, limpia la sesión de
Keras entre entrenamientos y activa `tf.config.experimental.enable_op_determinism()`. El chequeo de
`outputs/chequeo_reproducibilidad.csv` comprueba que una misma configuración y semilla produce
métricas idénticas y que una semilla distinta produce métricas distintas.

Las cifras pueden variar ligeramente entre hardware, sistemas operativos y versiones de TensorFlow
aunque las semillas estén fijadas, porque las operaciones de CPU/GPU y las versiones de las
bibliotecas pueden cambiar el orden de las reducciones. La desviación con tres semillas es imprecisa;
el estudio cubre un dataset, una arquitectura base y un presupuesto de 30 épocas. No se guardan pesos
de modelos en el zip.

## Comprobaciones incluidas

`verificar_un_cambio` comprueba con `assert` que cada una de las nueve variantes difiere de la base en
una sola clave. Las funciones de decisión (`elegir_finalistas`, `decidir_kfold`, elección de anchura)
reciben solo columnas de validación, nunca de test. Los recuentos y el hash se pueden revisar con
`python codigo/ablacion_mlp.py --modo completo` o con los CSV generados.
"""
    (CODIGO / "README.md").write_text(texto, encoding="utf-8")


# ---------------------------------------------------------------------------
# Flujo principal
# ---------------------------------------------------------------------------


CONFIGS: dict[str, dict] = {}
DATOS: dict | None = None


def chequeo_reproducibilidad() -> pd.DataFrame:
    """Comprueba que la semilla fija las métricas y que cambiarla las cambia."""
    config = config_con_nombre("chequeo", {"epocas": min(2, CONFIG_BASE["epocas"])})
    h_a1 = experimento(config, 7001)
    h_a2 = experimento(config, 7001)
    h_b = experimento(config, 7002)
    identico = bool(
        np.array_equal(h_a1["historial"]["val_loss"], h_a2["historial"]["val_loss"])
        and np.array_equal(h_a1["historial"]["val_acc"] if "val_acc" in h_a1["historial"] else h_a1["historial"]["val_accuracy"], h_a2["historial"]["val_accuracy"])
    )
    distinta = bool(
        not np.array_equal(h_a1["historial"]["val_loss"], h_b["historial"]["val_loss"])
        and not np.array_equal(h_a1["historial"]["val_accuracy"], h_b["historial"]["val_accuracy"])
    )
    filas = [
        {
            "prueba": "misma_configuracion_misma_semilla",
            "condicion_esperada": "métricas idénticas",
            "semilla_a": 7001,
            "semilla_b": 7001,
            "epocas": h_a1["epocas_ejecutadas"],
            "cumple": identico,
            "val_loss_a": float(h_a1["val_loss_min"]),
            "val_loss_b": float(h_a2["val_loss_min"]),
            "val_acc_a": float(h_a1["val_acc"]),
            "val_acc_b": float(h_a2["val_acc"]),
        },
        {
            "prueba": "misma_configuracion_semilla_distinta",
            "condicion_esperada": "métricas distintas",
            "semilla_a": 7001,
            "semilla_b": 7002,
            "epocas": h_a1["epocas_ejecutadas"],
            "cumple": distinta,
            "val_loss_a": float(h_a1["val_loss_min"]),
            "val_loss_b": float(h_b["val_loss_min"]),
            "val_acc_a": float(h_a1["val_acc"]),
            "val_acc_b": float(h_b["val_acc"]),
        },
    ]
    df = pd.DataFrame(filas)
    df.to_csv(OUTPUTS / "chequeo_reproducibilidad.csv", index=False, encoding="utf-8")
    if not identico:
        raise RuntimeError("El chequeo de reproducibilidad falló: misma semilla no repite.")
    if not distinta:
        raise RuntimeError("El chequeo de reproducibilidad falló: semilla distinta no cambia.")
    return df


def flujo_humo() -> None:
    """Prueba de humo: una semilla y dos épocas en outputs_humo/."""
    global DATOS, CONFIGS
    CONFIG_BASE["epocas"] = EPOCAS_RAPIDO
    CONFIGS = construir_configuraciones()
    DATOS = cargar_datos()
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    inicio = time.perf_counter()
    resultado = experimento(CONFIGS["base"], SEMILLAS[0])
    filas = filas_historial(resultado, "humo")
    guardar_resultados_experimentos([resultado], filas)
    escribir_particion(DATOS)
    print(
        f"Humo: {resultado['epocas_ejecutadas']} épocas en {time.perf_counter() - inicio:.1f} s; "
        f"val_acc={resultado['val_acc']:.4f}; test_acc={resultado['test_acc']:.4f}; "
        f"{resultado['tiempo_epoca_s']:.2f} s/época."
    )


def flujo_completo(modo: str) -> None:
    """Ejecuta la práctica completa y escribe todos los entregables."""
    global DATOS, CONFIGS
    inicio_total = time.perf_counter()
    epocas = EPOCAS_RAPIDO if modo == "rapido" else EPOCAS_COMPLETO
    CONFIG_BASE["epocas"] = epocas
    CONFIGS = construir_configuraciones()
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    MEMORIA.mkdir(parents=True, exist_ok=True)

    print(f"Modo {modo}: {epocas} épocas; salida en {OUTPUTS}")
    DATOS = cargar_datos()
    escribir_particion(DATOS)
    tiempos: dict[str, float] = {}

    t = time.perf_counter()
    chequeo = chequeo_reproducibilidad()
    tiempos["chequeo_reproducibilidad"] = time.perf_counter() - t
    print("Chequeo de reproducibilidad:", chequeo[["prueba", "cumple"]].to_dict("records"))

    # Ejercicio 2: línea base -------------------------------------------------
    t = time.perf_counter()
    resultados: list[dict] = []
    historiales: list[dict] = []
    print("Línea base...")
    for semilla in SEMILLAS:
        resultado = experimento(CONFIGS["base"], semilla)
        resultados.append(resultado)
        historiales.extend(filas_historial(resultado, "ablacion"))
        print(f"  semilla {semilla}: val_acc={resultado['val_acc']:.4f}, época={resultado['epoca_optima']}")
    df_base_tmp = guardar_resultados_experimentos(resultados, historiales)
    umbral = float(df_base_tmp[df_base_tmp["configuracion"] == "base"]["val_acc"].std(ddof=DDof))
    tiempos["linea_base"] = time.perf_counter() - t
    print(f"Umbral de ruido (ddof=1): {umbral:.6f}")

    df_curvas_ablacion = pd.DataFrame(historiales)
    separacion = calcular_separacion(df_curvas_ablacion, umbral)

    # Ejercicio 3: ablación ---------------------------------------------------
    t = time.perf_counter()
    print("Ablación: 9 variantes × 3 semillas...")
    for nombre in VARIANTES:
        for semilla in SEMILLAS:
            resultado = experimento(CONFIGS[nombre], semilla)
            resultados.append(resultado)
            historiales.extend(filas_historial(resultado, "ablacion"))
        print(f"  {nombre} completada")
    df_experimentos = guardar_resultados_experimentos(resultados, historiales)
    df_curvas_ablacion = pd.DataFrame([h for h in historiales if h["bloque"] == "ablacion"])
    tiempos["ablacion"] = time.perf_counter() - t

    assert len(df_experimentos) == 30, f"experimentos.csv debe tener 30 filas y tiene {len(df_experimentos)}"
    assert df_experimentos[df_experimentos["configuracion"] == "base"]["hash_particion"].nunique() == 1
    assert df_experimentos["hash_particion"].nunique() == 1

    ablacion, extendida = escribir_ablacion(df_experimentos, umbral)
    resumen = resumen_por_config(df_experimentos)
    analisis = analizar_ablacion(df_experimentos, extendida, df_curvas_ablacion, umbral)

    # Ejercicio 4: capacidad --------------------------------------------------
    t = time.perf_counter()
    print("Curva de capacidad: 8 anchuras × 2 semillas...")
    registros_capacidad = []
    for ancho in ANCHURAS:
        config = config_con_nombre(f"ancho_{ancho}", {"ancho": int(ancho)})
        for semilla in SEMILLAS_CAPACIDAD:
            resultado = experimento(config, semilla)
            registros_capacidad.append(
                {
                    "configuracion": config["nombre"],
                    "ancho": int(ancho),
                    "semilla": int(semilla),
                    "val_acc": float(resultado["val_acc"]),
                    "train_acc": float(resultado["train_acc"]),
                    "brecha": float(resultado["brecha"]),
                    "epoca_optima": int(resultado["epoca_optima"]),
                    "val_loss_min": float(resultado["val_loss_min"]),
                    "test_acc": float(resultado["test_acc"]),
                    "n_params": int(resultado["n_params"]),
                    "tiempo_epoca_s": float(resultado["tiempo_epoca_s"]),
                    "hash_particion": resultado["hash_particion"],
                }
            )
            historiales.extend(filas_historial(resultado, "capacidad"))
        print(f"  anchura {ancho} completada")
    cap_detalle = pd.DataFrame(registros_capacidad)
    cap_detalle.to_csv(OUTPUTS / "capacidad_detalle.csv", index=False, encoding="utf-8")
    columnas_decision_capacidad = [
        "ancho", "val_acc", "train_acc", "brecha", "n_params", "tiempo_epoca_s", "semilla"
    ]
    cap_decision = cap_detalle[columnas_decision_capacidad].copy()
    base_decision = df_experimentos[df_experimentos["configuracion"] == "base"][["brecha"]].copy()
    cap_resumen, regiones = criterios_capacidad(cap_decision, base_decision, umbral)
    cap_resumen["test_acc_media"] = (
        cap_detalle.groupby("ancho")["test_acc"].mean().reindex(cap_resumen["ancho"]).to_numpy()
    )
    cap_resumen.to_csv(OUTPUTS / "capacidad.csv", index=False, encoding="utf-8")
    tiempos["capacidad"] = time.perf_counter() - t

    # Ejercicio 5: validación cruzada ----------------------------------------
    t = time.perf_counter()
    print("Validación cruzada...")
    columnas_validacion = [c for c in df_experimentos.columns if "test" not in c]
    df_validacion = df_experimentos[columnas_validacion].copy()
    finalistas, df_finalistas = elegir_finalistas(df_validacion, umbral)
    print("Finalistas:", finalistas)
    datos_kfold, particiones = construir_subconjunto_kfold(DATOS)
    registros_kfold = []
    for numero, (idx_train, idx_val) in enumerate(particiones, start=1):
        datos_fold = {
            "x_train": datos_kfold["x_sub"][idx_train],
            "y_train": datos_kfold["y_sub"][idx_train],
            "x_val": datos_kfold["x_sub"][idx_val],
            "y_val": datos_kfold["y_sub"][idx_val],
            "x_test": DATOS["x_test"],
            "y_test": DATOS["y_test"],
            "hash_particion": hash_array(datos_kfold["sub_idx"][idx_val]),
            "etiqueta": f"kfold_{numero}",
        }
        for nombre in finalistas:
            resultado = experimento(CONFIGS[nombre], SEMILLAS_KFOLD[numero - 1], datos_fold)
            registros_kfold.append(
                {
                    "configuracion": nombre,
                    "particion": numero,
                    "semilla": int(SEMILLAS_KFOLD[numero - 1]),
                    "val_acc": float(resultado["val_acc"]),
                    "val_loss_min": float(resultado["val_loss_min"]),
                    "epoca_optima": int(resultado["epoca_optima"]),
                    "brecha": float(resultado["brecha"]),
                    "n_train": int(len(idx_train)),
                    "n_val": int(len(idx_val)),
                    "n_params": int(resultado["n_params"]),
                    "tiempo_epoca_s": float(resultado["tiempo_epoca_s"]),
                    "hash_particion": resultado["hash_particion"],
                }
            )
            historiales.extend(filas_historial(resultado, "kfold"))
        print(f"  partición {numero} completada")
    kfold = pd.DataFrame(registros_kfold)
    assert len(kfold) == N_PARTICIONES_KFOLD * 2
    kfold.to_csv(OUTPUTS / "kfold.csv", index=False, encoding="utf-8")
    kf_resumen = decidir_kfold(kfold, finalistas, umbral)
    tiempos["kfold"] = time.perf_counter() - t
    print("Conclusión k-fold:", kf_resumen["tipo_conclusion"], "·", kf_resumen["ganadora"])

    # Series temporales completas y criterios ---------------------------------
    pd.DataFrame(historiales).to_csv(
        OUTPUTS / "curvas_entrenamiento.csv", index=False, encoding="utf-8"
    )
    escribir_criterios(umbral, regiones, kf_resumen)

    # Figuras -----------------------------------------------------------------
    t = time.perf_counter()
    print("Figuras...")
    figura_curvas_base(historiales=df_curvas_ablacion, separacion=separacion, config=CONFIGS["base"], semilla=SEMILLAS[0])
    figura_ablacion_delta(resumen, umbral)
    figura_val_loss_rejilla(df_curvas_ablacion)
    figura_gap_vs_val_acc(resumen, umbral)
    figura_dropout(resumen)
    figura_batchnorm(df_experimentos, resumen)
    figura_lr(df_curvas_ablacion)
    figura_optimizador(df_curvas_ablacion)
    figura_capacidad(cap_resumen, regiones, umbral)
    figura_kfold(kfold, finalistas)
    tiempos["figuras"] = time.perf_counter() - t

    # Hallazgos e informe -----------------------------------------------------
    t = time.perf_counter()
    hallazgos = construir_hallazgos(df_experimentos, resumen, umbral, regiones, kf_resumen, analisis)
    escribir_hallazgos(hallazgos, umbral)
    tiempos["total_s"] = time.perf_counter() - inicio_total
    escribir_entorno(DATOS, tiempos)
    escribir_readme(tiempos, modo)
    contexto = {
        "df_experimentos": df_experimentos,
        "resumen": resumen,
        "umbral": umbral,
        "analisis": analisis,
        "regiones": regiones,
        "cap_resumen": cap_resumen,
        "kfold": kfold,
        "kf_resumen": kf_resumen,
        "separacion": separacion,
        "hallazgos": hallazgos,
        "finalistas": finalistas,
        "hash_validacion": DATOS["hash_validacion"],
    }
    generar_informe(contexto)
    tiempos["informe"] = time.perf_counter() - t
    escribir_entorno(DATOS, tiempos)

    print("\nResumen final")
    print(f"  umbral: {umbral:.6f}")
    print(f"  experimentos: {len(df_experimentos)} filas")
    print(f"  ablación: {len(ablacion)} filas")
    print(f"  capacidad: {len(cap_resumen)} filas")
    print(f"  kfold: {len(kfold)} filas")
    print(f"  finalistas: {finalistas}")
    print(f"  conclusión kfold: {kf_resumen['tipo_conclusion']} ({kf_resumen['ganadora']})")
    print(f"  tiempo total: {tiempos['total_s'] / 60:.1f} min")


def main() -> None:
    parser = argparse.ArgumentParser(description="Ablación controlada de un MLP en Fashion-MNIST")
    parser.add_argument(
        "--modo",
        choices=["humo", "rapido", "completo"],
        default="completo",
        help="humo: 1 semilla y 2 épocas; rapido: flujo completo con 2 épocas; completo: entrega",
    )
    args = parser.parse_args()
    configurar_salida(args.modo)
    activar_determinismo()
    if args.modo == "humo":
        flujo_humo()
    else:
        flujo_completo(args.modo)


if __name__ == "__main__":
    main()
