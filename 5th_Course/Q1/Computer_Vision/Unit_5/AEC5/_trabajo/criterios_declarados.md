# Criterios declarados antes de medir

Escritos el 17 de diciembre de 2026, después de leer el enunciado de la Unidad 5 y
antes de generar los resultados definitivos de `outputs/`. Fijan todo lo que no se
elige a ojo. Si algo cambia al ver resultados, se anota en `_trabajo/BITACORA.md` y se
justifica; no se modifica en silencio.

## 1. Datos y presupuesto de cómputo

- **Conjunto:** CIFAR-10 (50 000 imágenes de entrenamiento y 10 000 de test, 32×32×3,
  diez clases equilibradas). Se carga con `tf.keras.datasets.cifar10` y se guarda una
  copia en la caché local si no existe.
- **Subconjunto de trabajo por presupuesto de CPU.** La máquina no tiene GPU y un
  época de ajuste fino completo de ResNet50 a 96×96 tarda alrededor de 2 h sobre las
  45 000 imágenes. Para poder recorrer la rejilla completa con el mismo presupuesto se
  usa un subconjunto estratificado fijo del *train* de CIFAR-10:
  - **2 000 imágenes de entrenamiento** (200 por clase).
  - **1 000 imágenes de validación** (100 por clase), disjuntas de las anteriores.
  - **10 000 imágenes de test** (1 000 por clase), el test completo de CIFAR-10, sin
    submuestrear y sin tocar hasta la evaluación final de cada modelo.
  La selección se hace por clase con semilla `20260101`: de las 5 000 imágenes de cada
  clase en el train original se eligen 300 (las 200 primeras para entrenamiento y las
  100 siguientes para validación). Es la misma partición para los dos backbones, para
  todos los experimentos y para todas las semillas.
- Esta decisión se documenta como limitación de presupuesto, no como una propiedad del
  método. Todas las comparaciones son en igualdad de condiciones sobre esta misma
  partición.

## 2. Resolución y preprocesado

- **Resolución:** 96×96, con `tf.image.resize` bilineal (`antialias=False` en la
  versión de TensorFlow usada; se documenta). A 32×32, ResNet50 y MobileNetV2 reducen
  el mapa de características final a 1×1; a 96×96 el mapa final es 3×3 en ambos, lo
  que conserva información espacial y mantiene el coste menor que a 128×128 (4×4).
- **Preprocesado:** el específico de cada backbone:
  - ResNet50: `tensorflow.keras.applications.resnet50.preprocess_input` (modo Caffe,
    RGB→BGR y resta de medias ImageNet sobre valores 0–255).
  - MobileNetV2: `tensorflow.keras.applications.mobilenet_v2.preprocess_input`
    (escala a `[-1, 1]`).
  Se aplica **una sola vez**, sobre una copia del lote (`lote.copy()`), y exactamente
  la misma función en entrenamiento, validación y test. No se aplica una normalización
  genérica `/255` en ningún modelo.

## 3. Arquitectura y entrenamiento

- **Backbones:** ResNet50 y MobileNetV2 con pesos ImageNet, `include_top=False`,
  entrada `(96, 96, 3)` y sin la capa de agrupación del constructor de Keras.
- **Cabeza común:** `GlobalAveragePooling2D` → `Dense(10, activation="softmax")`. No se
  añade capa densa intermedia ni dropout para que la comparación de backbones cambie
  solo el extractor. Se calcula también el número de parámetros de la alternativa
  `Flatten` → `Dense(10)` para documentar por qué se elige GAP.
- **Semilla principal:** `20260101`. Se fijan `random`, `numpy`, `tensorflow` y
  `keras.utils.set_random_seed` antes de construir y entrenar cada modelo. Se fija
  `tf.config.threading.set_intra_op_parallelism_threads(8)` e inter-op 2, y se registra
  el entorno.
- **Optimizador:** Adam. Pérdida: `sparse_categorical_crossentropy`.
- **Lote:** 64 en fase 1 y en fase 2 (el mismo para todas las configuraciones).
- **Parada temprana:** monitor `val_loss`, `min_delta=1e-4`, `restore_best_weights=True`.
  - Fase 1: máximo 30 épocas, paciencia 5.
  - Fase 2: máximo 3 épocas, paciencia 2.
  La época óptima es `argmin(val_loss)` del historial (1-indexada). En todas las tablas
  se reporta `val_acc` en esa época, además de `val_loss` y `val_f1_macro` en los CSV
  auxiliares.
- **Fase 1 (extractor congelado).** La base se congela (`trainable=False` en todas sus
  capas) y se entrena solo la cabeza. Para ahorrar tiempo sin cambiar el resultado
  matemático, se calculan una vez las características de la base congelada (GAP) para
  train, validación y test, y se entrena la cabeza sobre ellas. El tiempo por época que
  aparece en `fase1.csv` es el **tiempo equivalente de extremo a extremo**: la pasada
  del backbone sobre el train (medida durante la extracción) más el tiempo medio de
  una época de cabeza. Se guarda también el tiempo real de extracción y el tiempo real
  de entrenamiento de la cabeza en `fase1_detalle.csv`.
- **Selección de backbone para la fase 2.** Se elige por validación: mayor `val_acc` en
  la época óptima de la fase 1; desempate por menor `val_loss_min` y, si sigue
  empatado, menor tiempo equivalente por época. El test no participa en la elección.

## 4. Fase 2: ajuste fino

- Se parte **siempre** de los mismos pesos: base con pesos ImageNet (igual que en fase
  1, donde no se modificó) y cabeza con los pesos guardados al final de la fase 1 del
  backbone elegido. Antes de entrenar cada fila se calcula un hash SHA-256 de todos los
  pesos iniciales y se comprueba que coincide en las diez filas.
- **Profundidades** (definidas por nombre de capa en el código):
  - `ultimo_bloque`: último bloque residual (MobileNetV2: `block_16_*` y capas
    superiores `Conv_1`/`Conv_1_bn`/`out_relu`; ResNet50: `conv5_block3_*`).
  - `dos_ultimos_bloques`: los dos últimos bloques residuales (MobileNetV2:
    `block_15_*` y `block_16_*` y superiores; ResNet50: `conv5_block2_*` y
    `conv5_block3_*`).
  - `toda_la_base`: todas las capas del backbone.
  Las capas anteriores al corte se congelan (`trainable=False`).
- **Tasas de aprendizaje:** `1e-3`, `1e-4`, `1e-5`.
- **Modo de normalización por lotes (BN):**
  - `inferencia`: las capas `BatchNormalization` del bloque descongelado se congelan
    (`trainable=False`) y se llaman con `training=False`; usan sus medias y varianzas
    móviles de ImageNet y no las actualizan. Las capas congeladas anteriores ya están
    en inferencia.
  - `entrenamiento`: las capas `BatchNormalization` del bloque descongelado son
    entrenables y se llaman con `training=True` durante el ajuste; actualizan sus
    estadísticas móviles y sus parámetros affine. En evaluación (`training=False`)
    usan siempre las medias móviles.
- **Rejilla:** las 9 combinaciones de 3 profundidades × 3 tasas con BN `inferencia`;
  después se repite la mejor combinación (por `val_acc`, desempate `val_loss_min`,
  después menor número de parámetros entrenables y menor tiempo) con BN
  `entrenamiento`. Total: 10 filas en `fase2.csv`.
- **Implementación de las profundidades parciales.** El modelo completo se construye en
  cada fila y se congelan (`trainable=False`) las capas anteriores al corte. El tiempo
  medido es el tiempo real de entrenamiento de cada fila, sin cachés de activaciones
  entre filas. Las capas congeladas no reciben gradiente; el resto sí.
- **Selección de la mejor configuración de fase 2:** mayor `val_acc` en la época óptima;
  desempate por menor `val_loss_min`, luego menor número de parámetros entrenables y
  menor tiempo de entrenamiento. El test no se usa para elegir.
- **Uso del test:** cada fila de `fase2.csv` incluye `test_acc` porque es una columna
  exigida por el enunciado; el test se evalúa una sola vez por modelo entrenado, al
  terminar, y nunca para elegir época, backbone, tasa, profundidad, modo BN ni la
  configuración final. El modelo de los ejercicios 4 y 5 es la mejor configuración de
  fase 2 elegida con validación.

## 5. Métricas y análisis

- Métricas: exactitud global, F1 macro y F1 por clase con
  `sklearn.metrics.precision_recall_fscore_support(average=None, zero_division=0)`.
- Matriz de confusión absoluta y normalizada por filas (cada fila suma 1; la celda
  `(i, j)` es la fracción de ejemplos reales de la clase `i` predichos como `j`).
- **Lectura de curvas (siete cifras):**
  1. época óptima y `val_loss` de fase 1;
  2. época óptima y `val_loss` de fase 2;
  3. salto de `val_loss` en la primera época tras el descongelado, medido como
     `val_loss(fase2, época 1) − val_loss(fase1, última época)` (se reporta también
     frente a `val_loss_min` de fase 1);
  4. épocas que tarda la fase 2 en superar el mejor resultado de la fase 1: se usa
     `val_loss < val_loss_min` de fase 1 (mismo criterio de elección de época) y se
     reporta además el primer epoch con `val_acc > val_acc` óptima de fase 1; si no lo
     supera se indica «nunca»;
  5. brecha `train_acc − val_acc` al final de la última época entrenada de cada fase
     (se reporta también en la época óptima);
  6. mejora total de exactitud de test de fase 1 a fase 2;
  7. coste en tiempo de fase 2 respecto a fase 1 (cociente de tiempos totales medidos
     de entrenamiento) y valoración de si la mejora de test compensa ese coste.
- **Galería de errores:** 12 predicciones erróneas del modelo elegido en test,
  ordenadas por confianza de la clase predicha de mayor a menor (las más confiadas).
  Cada panel muestra imagen, clase real, clase predicha y confianza con tres decimales
  (no se redondea a `1.00`). La causa de cada error se asigna tras revisar las 12
  imágenes y se guarda en `outputs/errores.csv` y en el código para que se regenere.
- **Propuesta final:** exactamente una intervención concreta, justificada con una
  cifra obtenida en la práctica.

## 6. Prueba de cordura B (memorización)

- 200 imágenes del subconjunto de entrenamiento (20 por clase) en 96×96, modelo
  completo con el backbone elegido y cabeza GAP→Dense(10), sin regularización ni
  aumento de datos, Adam con tasa `1e-3`, lote 32, hasta 40 épocas o hasta alcanzar
  exactitud de entrenamiento ≥ 0,995. Se reporta la exactitud máxima alcanzada y la
  primera época en que se alcanza.

## 7. Reproducibilidad y figuras

- Rutas relativas a la raíz de la entrega; el script localiza la raíz por `codigo/` y
  `outputs/`, y funciona desde la raíz o desde `codigo/`.
- Ninguna celda instala paquetes. Versiones fijadas en `codigo/requirements.txt` y
  entorno registrado en `outputs/entorno.txt`.
- Todos los CSV y figuras se generan desde el código entregado. Las cifras de la
  memoria se interpolan desde esos CSV. No se entregan pesos de modelos en el zip.
- Figuras PNG a 160 dpi, ejes rotulados con unidades, pies con backbone, resolución,
  tasa, bloques descongelados, modo BN y semilla cuando aplica; tipografía mínima de
  8 pt en los pies y sin paneles vacíos.
