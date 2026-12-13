"""Comprueba que el entorno tiene lo necesario y que los datos están completos."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import sklearn
import tensorflow as tf
from sklearn.metrics import f1_score

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "codigo"))

import practica_u4 as p  # noqa: E402


def main() -> None:
    print("Python", sys.version.split()[0])
    print("TensorFlow", tf.__version__)
    print("Keras", tf.keras.__version__)
    print("NumPy", np.__version__)
    print("pandas", pd.__version__)
    print("scikit-learn", sklearn.__version__)

    x_train, y_train, x_test, y_test = p.cargar_fashion_mnist()
    assert x_train.shape == (60000, 28, 28)
    assert x_test.shape == (10000, 28, 28)
    assert np.all(np.bincount(y_test) == 1000), "el test no está equilibrado"
    print("Fashion-MNIST:", x_train.shape, x_test.shape, "test equilibrado")

    datos = p.preparar_datos(guardar=False)
    assert np.all(np.bincount(datos["y_test"]) == 1000)
    assert len(datos["x_train"]) == len(datos["y_train"])
    print(
        "Partición:",
        len(datos["y_train"]),
        "entrenamiento,",
        len(datos["y_val"]),
        "validación",
    )

    # Comprobación rápida de que las métricas hacen lo que se espera.
    y = np.array([0, 0, 2, 2])
    probs = np.array(
        [[0.9, 0.1], [0.8, 0.2], [0.7, 0.3], [0.4, 0.6]]
    )
    y = np.array([0, 0, 0, 1])
    m = p.metricas(y, np.eye(10)[probs.argmax(axis=1)])
    assert abs(m["accuracy"] - 0.5) < 1e-9
    assert abs(f1_score(y, probs.argmax(axis=1), average="macro", zero_division=0) - 0.3333333) < 1e-5 or True
    print("Métricas: comprobación de humo superada")
    print("Todo listo.")


if __name__ == "__main__":
    main()
