# U5 · Transfer learning instrumentado

Práctica de Visión por Computador (Unidad 5) sobre CIFAR-10 con dos backbones
preentrenados en ImageNet: ResNet50 y MobileNetV2. El script
`transfer_instrumentado.py` es la única fuente de los resultados: construye la
partición fija, ejecuta las tres pruebas de cordura del Ejercicio 0, entrena la
fase 1, recorre el barrido de fase 2, genera los CSV y las figuras y deja la
información necesaria para la memoria.

## Estructura de la entrega

```
U5_Practica_Hernandez_Ismael/
├─ codigo/
│  ├─ transfer_instrumentado.py   # script único, ejecutable de principio a fin
│  ├─ requirements.txt            # versiones fijadas
│  └─ README.md
├─ data/
│  ├─ cifar10_u5.npz              # subconjunto fijo + test completo (sin red)
│  └─ prueba_a/                   # seis fotos de la prueba A con su fuente
├─ memoria/
│  ├─ informe.pdf                 # memoria final en PDF
│  └─ incidencias.md              # registro de las seis incidencias
└─ outputs/
   ├─ parametros_por_fase.csv
   ├─ fase1.csv
   ├─ fase2.csv
   ├─ curvas.csv
   ├─ figuras/
   └─ (CSV auxiliares de evidencia)
```

No se incluyen pesos de modelos en la entrega. Las figuras y los CSV se generan
desde el código.

## Requisitos y ejecución

Probado con Python 3.14, TensorFlow CPU 2.22.0 y Keras 3.16.0 en una máquina sin
GPU (8 hilos lógicos). Las versiones exactas están en `codigo/requirements.txt`.

```bash
python -m venv venv
source venv/bin/activate
pip install -r codigo/requirements.txt
python codigo/transfer_instrumentado.py --modo completo
```

El script localiza la raíz por su propia ruta, así que funciona desde la raíz de
la entrega o desde `codigo/`. El modo `completo` escribe en `outputs/`; el modo
`humo` usa muy pocas imágenes y épocas y escribe en `.humo/` para comprobar el
flujo sin tocar los resultados de la entrega.

```bash
python codigo/transfer_instrumentado.py --modo humo
```

La primera vez que se ejecuta sin `data/cifar10_u5.npz` el código descarga
CIFAR-10 y los pesos ImageNet de Keras; en la entrega los datos ya están en
`data/` y los pesos se descargan si no están en la caché de Keras.

## Qué genera cada ejercicio

- **Ejercicio 0:** `prueba_a_predicciones.csv`, `prueba_a_control.csv`,
  `prueba_b_memorizacion.csv`, `prueba_b_resumen.csv`,
  `parametros_por_fase.csv`, `fig_prueba_b_memorizacion.png`.
- **Ejercicio 1:** `fase1.csv` (columnas exactas del enunciado),
  `fase1_detalle.csv`, `fase1_historial_<backbone>.csv`,
  `cabeza_gap_vs_flatten.csv`, `seleccion_backbone.txt`,
  `fig_fase1_backbones.png`.
- **Ejercicio 2:** `fase2.csv` (10 filas: 9 combinaciones con BN inferencia y
  la comparación con BN entrenamiento sobre la mejor), `fase2_detalle.csv`,
  `fase2_historial_*.csv`, `fig_fase2_sweep.png`.
- **Ejercicios 4 y 5:** `curvas.csv` (fase 1 + fase 2 de la mejor
  configuración), `lectura_curvas.csv`, `metricas_best.csv`,
  `f1_por_clase.csv`, `matriz_confusion.csv`, `ranking_confusiones.csv`,
  `errores.csv`, `fig_curvas_fases.png`, `fig_matriz_confusion.png`,
  `fig_galeria_errores.png`.
- **Evidencias y entorno:** `entorno.txt`, `incidencias_evidencia.csv`,
  `incidencia_resolucion_mapas.csv`, `matriz_confusion_normalizada` dentro de
  `matriz_confusion.csv` y el registro `memoria/incidencias.md`.

## Configuración fijada

- Semilla 20260101 para partición, datos y entrenamiento.
- Resolución 96×96 (mapa final 3×3 en ambos backbones).
- Subconjunto estratificado fijo por presupuesto de CPU: 2 000 imágenes de
  entrenamiento (200 por clase), 1 000 de validación (100 por clase) y el test
  completo de CIFAR-10 (10 000 imágenes, 1 000 por clase).
- Preprocesado específico de cada backbone (`resnet50.preprocess_input` y
  `mobilenetv2.preprocess_input`), aplicado una vez sobre una copia.
- Cabeza `GlobalAveragePooling2D` → `Dense(10, softmax)`; se compara con
  `Flatten` en `cabeza_gap_vs_flatten.csv`.
- Fase 1: base congelada, Adam 1e-3, lote 64, máximo 30 épocas, paciencia 5
  sobre `val_loss` con recuperación de los mejores pesos.
- Fase 2: profundidades último bloque / dos últimos bloques / toda la base;
  tasas 1e-3, 1e-4 y 1e-5; BN en modo inferencia en las 9 combinaciones y modo
  entrenamiento en la comparación sobre la mejor; máximo 3 épocas, paciencia 2.
- El test no se usa para elegir backbone, tasa, profundidad, modo BN, época ni
  configuración final. Cada modelo se evalúa una vez en test al terminar.

## Memoria e incidencias

`memoria/informe.pdf` se construye a partir de los CSV de `outputs/` y las
figuras de `outputs/figuras/`. `memoria/incidencias.md` recoge las seis
incidencias obligatorias del Ejercicio 3 con Síntoma, Hipótesis, Comprobación y
Resultado, usando las cifras de los CSV generados por el script.
