# U4. Clasificación con clases desbalanceadas

En esta práctica de Visión por Computador he trabajado con Fashion-MNIST para estudiar cómo afecta el desbalanceo de clases al entrenamiento de una CNN. Mi objetivo ha sido comprobar qué problemas aparecen al reducir los ejemplos de algunas categorías y comparar distintas formas de intentar mejorar sus resultados.

## Archivos principales

- `practica_u4.py`: contiene el código que he utilizado para realizar las pruebas. Incluye la carga de datos, el submuestreo, la arquitectura de la CNN, los entrenamientos y el cálculo de las métricas. También genera las matrices de confusión, analiza los errores, permite probar distintos umbrales y guarda las figuras.
- `desbalanceo_cnn.ipynb`: es el notebook en el que he ejecutado el código y presentado los resultados de cada ejercicio, junto con mis comentarios sobre las pruebas.
- `requirements.txt`: recoge las versiones de las librerías que he utilizado.

## Cómo ejecutar la práctica

Para ejecutar el experimento desde la carpeta principal del proyecto utilizo:

```bash
python codigo/practica_u4.py --fraccion 0.04
```

He preparado el script para que localice la carpeta del proyecto a partir de su propia ubicación, por lo que puedo ejecutarlo desde distintos directorios.

En el caso del notebook, busca la carpeta principal subiendo directorios hasta encontrar las carpetas `codigo/` y `outputs/`.

La primera vez que lo ejecuto, se descarga Fashion-MNIST si todavía no está disponible en `data/fashion_mnist.npz`.

He dejado el notebook preparado para ejecutarlo de principio a fin. En la primera celda se encuentra la variable `REENTRENAR`, con la que puedo decidir si quiero repetir los ocho entrenamientos o reutilizar las probabilidades que ya he guardado en `outputs/probabilidades.npz`.

## Configuración de las pruebas

Para realizar las comparaciones he mantenido el conjunto de test sin modificar, con 1.000 imágenes por clase. El submuestreo lo he aplicado únicamente a los conjuntos de entrenamiento y validación.

Las clases que he reducido son camisa (6), jersey (2) y abrigo (4).

La fracción que finalmente he utilizado es 0,04. Al principio hice una prueba con 0,08 y la semilla 20260101, pero después decidí reducirla al comprobar que la diferencia entre exactitud y F1 macro seguía siendo inferior a dos puntos. Esta primera prueba no forma parte de los resultados finales y no he conservado sus archivos en `outputs/`, aunque sí la tuve en cuenta para decidir la configuración definitiva.

Las semillas que he utilizado son:

- Entrenamiento: 20260101 y 20260102.
- Partición de los datos y submuestreo: 20260201.

He comparado cuatro configuraciones:

- **Base:** entrenamiento sin aplicar ninguna intervención adicional.
- **I1:** entrenamiento utilizando pesos de clase.
- **I2:** entrenamiento mediante sobremuestreo de las clases minoritarias.
- **I3:** parte del conjunto sobremuestreado de I2 y añade aumento de datos únicamente para las clases minoritarias.

En este último caso he combinado dos cambios, por lo que I3 me permite comprobar cómo funciona el aumento de datos sobre un conjunto que ya tiene sobremuestreo, pero no medir el efecto del aumento de forma independiente.

Para que la comparación sea lo más justa posible, he mantenido la misma arquitectura, el tamaño del lote, el máximo de épocas y la paciencia en las cuatro configuraciones.

## Resultados y archivos generados

He guardado los principales resultados en los siguientes archivos CSV:

- `metricas_base.csv`
- `confusiones.csv`
- `intervenciones.csv`
- `errores.csv`
- `curva_pr.csv`

También he incluido otros CSV y las figuras que he generado durante las pruebas en `outputs/figuras/`. En particular, he dejado `intervenciones_por_semilla.csv` para poder consultar por separado los resultados de las dos semillas de cada configuración.

## Modelos entrenados

He guardado los ocho modelos entrenados en `outputs/modelos/`, todos en formato `.keras`. Cada archivo ocupa aproximadamente 2,9 MB.

De todos ellos, he elegido `I1_pesos_20260101.keras` como modelo de referencia, ya que es el que ha obtenido el mejor resultado de I1 en validación.

## Memoria

He dejado la memoria de la práctica en `../memoria/memoria_u4.md`.

También he incluido las figuras utilizadas en `../memoria/figuras/`. Las he enlazado mediante rutas relativas para que sigan apareciendo correctamente cuando mueva la carpeta completa del proyecto.