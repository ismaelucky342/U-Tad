# Criterios declarados antes de medir

Escritos el 6 de diciembre de 2026, después de leer el enunciado y antes de entrenar el primer modelo. Fijan todo lo que no se elige a ojo. Si algo cambia al ver resultados, se anota en `_trabajo/BITACORA.md` y se justifica; no se modifica en silencio.

## 0. Convenciones

### Datos

- Fashion-MNIST de Keras. Se guarda una copia en `data/fashion_mnist.npz` para que la entrega no dependa de la red.
- Entrenamiento original: 60 000 imágenes, 6 000 por clase. Test: 10 000, 1 000 por clase.
- El test **no se toca**: se mantiene equilibrado. El submuestreo se aplica solo a entrenamiento y validación.
- Partición: 54 000 para entrenamiento y 6 000 para validación, estratificada por clase con `random_state=20260201`.
- Clases minoritarias: `6` camisa, `2` jersey, `4` abrigo. Fracción inicial: `0,08`. Si la brecha exactitud − F1 macro en la base es menor que 2,0 puntos, se repite el estudio completo con `0,04` y se declara el cambio. El test sigue equilibrado en ambos casos.
- **Cambio aplicado.** La base al 8 % dio exactitud 0,8551 y F1 macro 0,8475 en la primera semilla: 0,76 puntos de brecha, por debajo del umbral de 2,0. Se aplicó la regla y todo el estudio se repitió con `FRACCION = 0,04`. No se cambió nada más.
- El submuestreo conserva `int(round(n * fraccion))` ejemplos de cada minoritaria. Se usa un generador propio por conjunto: `SeedSequence([20260201, 0])` para entrenamiento y `[20260201, 1]` para validación. Así el resultado no depende del orden de llamadas.
- Semillas de entrenamiento: `20260101` y `20260102`, una principal y otra auxiliar, como en la práctica de la Unidad 2. Cada corrida fija `tf.keras.utils.set_random_seed(semilla)` antes de construir el modelo.

### Arquitectura y entrenamiento

Una sola arquitectura para las cuatro configuraciones:

1. `Conv2D(24, 3×3, same)` + `BatchNormalization` + `ReLU` + `MaxPooling2D`.
2. `Conv2D(48, 3×3, same)` + `BatchNormalization` + `ReLU` + `MaxPooling2D`.
3. `Flatten` + `Dense(96)` + `BatchNormalization` + `ReLU` + `Dropout(0,3)`.
4. `Dense(10, softmax)`.

- Optimizador Adam con tasa `1e-3`, pérdida `sparse_categorical_crossentropy`, lote de 256, máximo 30 épocas.
- Parada temprana sobre `val_loss` con `patience=5`, `min_delta=1e-4` y recuperación de los mejores pesos.
- Misma arquitectura, mismas semillas, mismo lote, mismo máximo de épocas y misma paciencia en las cuatro configuraciones. La comparación es válida aunque el número de ejemplos por época cambie en I2 e I3; se declara en las limitaciones.
- La validación se queda desbalanceada en las cuatro configuraciones. No se sobremuestrea ni se pondera: es el mismo conjunto para todas y la parada temprana ve la misma distribución. Esto introduce un sesgo conocido hacia las mayoritarias en la selección de época; se mide y se comenta.
- `BatchNormalization` y `Dropout` se comportan distinto en entrenamiento y evaluación; todas las métricas se calculan con el modelo en modo inferencia.

### Métricas

- Exactitud global sobre las 10 000 imágenes del test equilibrado.
- F1 macro: media aritmética del F1 de las diez clases, sin ponderar.
- F1 ponderado: media del F1 ponderada por el número de ejemplos reales de cada clase.
- F1, precisión y recall por clase con `sklearn.metrics.precision_recall_fscore_support(average=None, zero_division=0)`.
- La tabla principal de la base usa la media de las dos semillas. La desviación típica se guarda como evidencia.
- El análisis de la matriz de confusión usa la corrida base con mayor F1 macro de validación, para no elegirla mirando el test.
- La mejor intervención se elige por F1 macro medio en test (es lo que pide el ejercicio 3). Dentro de ella, la corrida concreta para los ejercicios 4 y 5 se elige por F1 macro de validación.
- Redondeo: cuatro decimales en los CSV; coma decimal en el texto; porcentajes con dos decimales.

### Matriz de confusión

- Matriz de conteos y matriz normalizada por filas. En la normalizada, cada fila suma 1; la celda `(i, j)` es la fracción de ejemplos reales de la clase `i` predichos como `j`.
- El ranking de confusiones usa las celdas fuera de la diagonal de la matriz normalizada, ordenadas de mayor a menor. Desempate: mayor número de casos absolutos y luego orden de clase.
- Simétrica: las dos direcciones del par aparecen con fracción ≥ 0,02 y el cociente entre la menor y la mayor es ≥ 0,50. Asimétrica: una dirección es al menos el doble que la otra.
- Fracción de errores que toca a una minoritaria: errores en los que la clase real **o** la predicha pertenece a `{2, 4, 6}`, dividido entre el total de errores.
- Cota de mejora del F1 macro al arreglar la primera confusión: se cuentan como aciertos los casos `(real=i, predicha=j)` de esa celda y se recalcula el F1 macro. Es una cota superior porque nomodela efectos secundarios.

### Intervenciones

- **I1. Pesos de clase.** `class_weight` balanceado: `n / (k * n_c)`, con `n` el total de entrenamiento, `k=10` y `n_c` el conteo de la clase. Se pasa a `fit`.
- **I2. Sobremuestreo.** Se replican aleatoriamente ejemplos de cada minoritaria, con reemplazo, hasta igualar el conteo de la mayoritaria en entrenamiento (`5 400`). El conjunto resultante tiene 50 400 imágenes. La validación no cambia.
- **I3. Aumento dirigido.** Se parte del mismo conjunto balanceado que I2 y se aplica aumento **solo** a las minoritarias, en cada época: giro horizontal (`p=0,5`), rotación `±10,8°` (`factor=0,03`), traslación `±8 %` y zoom `±8 %`. Relleno constante a 0. Se descartan giro vertical, cizalla, cambios de color y recortes aleatorios: el primero rompe la etiqueta en prendas con cuello o cremallera, los demás no aportan variedad útil a 28×28 o pueden eliminar la prenda. El giro horizontal se acepta porque en ropa no cambia la clase; en dígitos o texto no lo aceptaría.
- El aumento se implementa con `tf.keras.utils.PyDataset` y capas `RandomFlip`, `RandomRotation`, `RandomTranslation` y `RandomZoom`, aplicadas a la máscara de minoritarias de cada lote. La secuencia se baraja al final de cada época.
- Las tres intervenciones se entrenan por separado. No se combinan.

### Errores y umbral

- Galería: las 20 predicciones erróneas con mayor probabilidad asignada a la clase incorrecta, ordenadas de mayor a menor confianza.
- Categorías de causa, asignadas tras revisar las 20 imágenes: `ambiguedad_real`, `etiqueta_discutible`, `confusion_silueta`, `detalle_perdido`, `atipico`. Se guarda el criterio de cada asignación en `_trabajo/categorias_errores.md`.
- Curva precisión–recall de camisa (clase 6) frente al resto, umbral de 0,05 a 0,95 en pasos de 0,01. En cada punto se calculan TP, FP y FN sobre el test.
- Umbral de máximo F1: el de mayor F1 en la rejilla; desempate por mayor umbral (menos falsos positivos).
- Umbral para recall ≥ 0,90: el mayor umbral que cumple, para quedarse con la mayor precisión posible.
- Umbral para precisión ≥ 0,90: el menor umbral que cumple, para quedarse con el mayor recall posible.
- Punto de comparación «argmax»: predicción multiclase habitual, sin umbral binario. Se mide precisión y recall de la clase 6 en esas predicciones.

### Reproducibilidad y figuras

- Rutas relativas a la raíz de la entrega. El código funciona desde la raíz o desde `codigo/`.
- Ninguna celda instala paquetes. Versiones fijadas en `codigo/requirements.txt`.
- Todos los CSV y figuras se generan desde el código. No se editan a mano.
- Figuras PNG a 160 dpi, ejes rotulados con unidades, barras de color en mapas, escalas comunes cuando se comparan paneles y pie con los hiperparámetros y la cifra principal.
- Los modelos entrenados y las probabilidades del test se guardan en `outputs/modelos/` y `outputs/probabilidades.npz` para poder repetir el análisis sin reentrenar.
- Si dos ejecuciones limpias difieren en la última décima, se declara la variación y no se ajusta nada a mano.
