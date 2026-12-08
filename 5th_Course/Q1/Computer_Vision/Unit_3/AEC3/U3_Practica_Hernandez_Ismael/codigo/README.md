# U3 · Ablación controlada de un perceptrón multicapa

Práctica de Visión por Computador (Unidad 3 · Práctica 3) sobre Fashion-MNIST. El objetivo es medir el efecto de nueve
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
tardó aproximadamente 33.2 minutos. En GPU puede ser bastante más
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

- Semillas de base y ablación: (101, 202, 303). Semillas de capacidad: (101, 202).
  Semillas de validación cruzada: (401, 402, 403, 404, 405).
- La validación (6.000 imágenes, 600 por clase) se extrae una sola vez con semilla
  20260101; su hash SHA-256 está en `outputs/entorno.txt` y en todas las filas de
  `experimentos.csv`.
- El subconjunto de validación cruzada (12.000 imágenes, 1.200 por clase) se extrae del pool de
  entrenamiento de 54.000 con semilla 20260202, nunca de test.
- `StratifiedKFold` usa 5 particiones, `shuffle=True` y semilla 20260202; las dos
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
