# U4 · Clasificación con clases desbalanceadas

Práctica de Visión por Computador (Unidad 4) sobre Fashion-MNIST. El objetivo es
medir cómo afecta el desbalanceo de clases a una CNN, leer sus errores y comparar
tres intervenciones.

## Ficheros

- `practica_u4.py`: motor del experimento. Contiene la carga y el submuestreo, la
  CNN, los entrenamientos, las métricas, las matrices de confusión, la autopsia
  de errores, el estudio de umbrales y la generación de figuras.
- `desbalanceo_cnn.ipynb`: cuaderno de exposición. Ejecuta el motor y presenta
  cada ejercicio con su interpretación.
- `requirements.txt`: versiones fijadas del entorno.

## Ejecución

Desde la raíz de la entrega:

```bash
python codigo/practica_u4.py --fraccion 0.04
```

El script funciona desde la raíz o desde `codigo/`; localiza la raíz por la
presencia de `data/` y `outputs/`. La primera vez descarga Fashion-MNIST si no
está en `data/fashion_mnist.npz`.

El cuaderno se ejecuta de principio a fin. La variable `REENTRENAR` de la primera
celda decide si se repiten las ocho corridas o se reutilizan las probabilidades
guardadas en `outputs/probabilidades.npz`.

## Decisiones experimentales

- El test no se modifica: sigue con 1 000 imágenes por clase.
- El submuestreo se aplica solo a entrenamiento y validación.
- Clases minoritarias: camisa (6), jersey (2) y abrigo (4).
- Fracción final: 0,04. Se empezó con 0,08 y se bajó al comprobar que la brecha
  entre exactitud y F1 macro no llegaba a 2 puntos.
- Semillas de entrenamiento: 20260101 y 20260102.
- Semilla de partición y submuestreo: 20260201.
- Cuatro configuraciones: base, pesos de clase, sobremuestreo y aumento dirigido.
- Misma arquitectura, lote, máximo de épocas y paciencia en las cuatro.

## Salidas

Las tablas oficiales son `metricas_base.csv`, `confusiones.csv`,
`intervenciones.csv`, `errores.csv` y `curva_pr.csv`. El resto de CSV y las
figuras de `outputs/figuras/` son apoyo. `intervenciones_por_semilla.csv`
conserva el detalle de las dos semillas de cada configuración.
