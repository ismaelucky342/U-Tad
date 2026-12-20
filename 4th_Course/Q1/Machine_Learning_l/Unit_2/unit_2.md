<!-- Apuntes de estudio sintetizados a partir del material SCORM exportado de Blackboard. -->

# Unidad 2. Fundamentos y herramientas para el análisis de datos

## 1. Entorno de trabajo y herramientas

La asignatura utiliza **Python** como lenguaje principal por su sintaxis clara, su comunidad activa y su ecosistema de bibliotecas para análisis de datos y aprendizaje automático. El temario también menciona R, Weka y otras alternativas.

### Entornos virtuales y paquetes

Un entorno virtual es una instalación aislada de Python con sus propias versiones de paquetes. Permite evitar conflictos entre proyectos, reproducir experimentos y compartir configuraciones.

Herramientas principales:

- **venv:** herramienta incluida en Python para crear entornos aislados.
- **pip:** gestor de paquetes que instala bibliotecas desde PyPI.
- **Anaconda/conda:** distribución y gestor de entornos orientados a ciencia de datos. Es la opción que utiliza el temario para facilitar la configuración y el uso de Jupyter.

Ejemplo con `venv`:

```bash
python -m venv mi_entorno
source mi_entorno/bin/activate  # Linux/macOS
mi_entorno\Scripts\activate   # Windows
```

Ejemplo con conda:

```bash
conda create --name analisis_datos python=3.11
conda activate analisis_datos
conda install numpy
```

### Dónde y cómo ejecutar el código

Se puede trabajar localmente con conjuntos pequeños y medianos, o recurrir a servidores, máquinas virtuales y servicios en la nube cuando la carga de cálculo sea elevada. El temario cita Google Colab, AWS y Microsoft Azure, así como el uso de CPU y GPU para acelerar tareas de mayor coste.

- **Scripts `.py`:** se ejecutan de principio a fin y resultan apropiados para automatización, procesos estructurados y producción.
- **Jupyter Notebooks `.ipynb`:** combinan celdas de código, texto Markdown, fórmulas y visualizaciones. Facilitan la experimentación y la explicación paso a paso.

### Bibliotecas esenciales

| Biblioteca | Función principal |
|---|---|
| **NumPy** | Arrays, matrices y operaciones numéricas vectorizadas |
| **Pandas** | Manipulación de datos tabulares mediante DataFrames; carga, filtrado, agrupación y limpieza |
| **Matplotlib** | Creación y personalización de gráficos |
| **Seaborn** | Visualización estadística simplificada, construida sobre Matplotlib |
| **scikit-learn** | Herramientas para preprocesamiento, entrenamiento y evaluación de modelos |

## 2. Tipos de datos y variables

Antes de analizar un conjunto de datos hay que conocer qué representa cada columna y qué operaciones tienen sentido para ella.

- **Numéricos:** cantidades discretas o continuas, como edad, temperatura o ingresos.
- **Categóricos nominales:** categorías sin orden inherente, como ciudad o tipo de producto.
- **Categóricos ordinales:** categorías con un orden, como nivel de estudios.
- **Texto:** comentarios, mensajes o documentos; requieren transformaciones a representaciones numéricas.
- **Imágenes:** matrices de píxeles que necesitan procesamiento específico.
- **Series temporales:** observaciones ordenadas en el tiempo, donde pueden existir tendencias, estacionalidad y autocorrelación.
- **Datos multivariantes o combinados:** conjuntos que mezclan diferentes tipos de información.

La naturaleza de las variables condiciona las estadísticas que podemos calcular, la visualización y el preprocesamiento necesario.

## 3. Estadística descriptiva

La estadística descriptiva resume el comportamiento de los datos antes de aplicar modelos.

### Tendencia central

- **Media:** suma de los valores dividida entre el número de observaciones. Es sensible a valores extremos.
- **Mediana:** valor central cuando los datos están ordenados. Es más robusta frente a valores atípicos y distribuciones sesgadas.
- **Moda:** valor o categoría que aparece con mayor frecuencia.

### Dispersión

- **Rango:** diferencia entre el máximo y el mínimo.
- **Varianza:** mide la dispersión de los valores respecto a la media.
- **Desviación estándar:** raíz cuadrada de la varianza; se expresa en las unidades originales.
- **Coeficiente de variación:** relaciona la desviación estándar con la media y permite comparar la variabilidad relativa de variables con escalas distintas.

También interesa estudiar la forma de la distribución, por ejemplo, su simetría o asimetría y la concentración de los valores.

### Distribuciones de probabilidad

Una distribución describe cómo se comportan los valores posibles de una variable. La **distribución normal** es una de las más conocidas: tiene forma de campana y se caracteriza por su media y desviación estándar. Comprender la distribución ayuda a detectar valores inusuales y a decidir qué técnicas estadísticas o de preprocesamiento utilizar.

## 4. Análisis exploratorio de datos (EDA)

El análisis exploratorio busca conocer la estructura del conjunto, detectar errores, descubrir patrones y formular hipótesis antes de entrenar modelos.

### Análisis univariante

Estudia una variable de forma aislada: distribución, tendencia central, dispersión y valores atípicos. Para una variable de edad, por ejemplo, pueden calcularse media, mediana y desviación estándar, y utilizar un histograma.

### Análisis bivariante

Estudia la relación entre dos variables:

- Dos numéricas: correlación y gráfico de dispersión.
- Una numérica y una categórica: comparación de distribuciones mediante boxplots o diagramas de violín.
- Dos categóricas: tablas de contingencia o gráficos de barras.

### Análisis multivariante

Estudia varias variables de forma conjunta. Permite encontrar interacciones, redundancias y patrones que no aparecen al analizar columnas por separado.

### Correlación

La correlación lineal varía entre −1 y 1:

- Cerca de **1:** relación lineal positiva.
- Cerca de **−1:** relación lineal negativa.
- Cerca de **0:** no se observa una relación lineal clara.

Una correlación alta puede indicar que dos variables contienen información redundante. Sin embargo, **correlación no implica causalidad**: dos variables pueden estar relacionadas sin que una provoque la otra.

## 5. Preprocesamiento de datos

El preprocesamiento convierte los datos originales en un formato adecuado para el análisis y el entrenamiento. Incluye limpieza, transformación y preparación. Un conjunto real puede contener errores, valores ausentes, ruido, escalas incompatibles y variables no numéricas.

### Carga de datos

Los datos pueden proceder de archivos CSV, Excel, JSON, XML, bases de datos o servicios externos. Pandas facilita la lectura de estos formatos y su conversión a un DataFrame.

```python
import pandas as pd

df = pd.read_csv("datos.csv")
print(df.head())
```

### Valores faltantes

Antes de tratarlos hay que identificarlos y comprender por qué faltan. Las estrategias presentadas son:

1. **Eliminar filas o columnas** cuando la pérdida de información sea asumible.
2. **Imputar valores**, por ejemplo con la media en variables numéricas.
3. **Crear una columna indicadora** que registre si el valor original estaba ausente.

La elección depende de la cantidad de valores ausentes, de la variable y del contexto.

### Valores atípicos (*outliers*)

Son observaciones muy alejadas del comportamiento general. Pueden representar errores, casos especiales o variabilidad real. El temario muestra el uso del rango intercuartílico (**IQR**):

- `IQR = Q3 - Q1`.
- Límite inferior: `Q1 - 1.5 × IQR`.
- Límite superior: `Q3 + 1.5 × IQR`.

Los valores fuera de esos límites se marcan para inspección. No deben eliminarse automáticamente sin valorar su significado.

### Escalado y normalización

Algunos algoritmos son sensibles a la escala de las variables, especialmente los basados en distancias o determinados métodos de optimización. Si una variable tiene valores mucho mayores que otra, puede dominar el cálculo.

- **Estandarización:** transforma los valores para centrar la variable y expresarla en unidades de desviación estándar.
- **Normalización Min-Max:** lleva los valores a un rango definido, habitualmente entre 0 y 1.

El escalado se aplica después del tratamiento de valores faltantes y antes de entrenar el modelo.

### Codificación de variables categóricas

La mayoría de algoritmos necesita entradas numéricas.

- **One-hot encoding:** crea una columna por categoría y marca con 1 la categoría presente y con 0 las demás. Es adecuado para variables nominales, pero aumenta el número de columnas.
- **Label encoding:** asigna un número entero a cada categoría. Es especialmente apropiado para variables ordinales. En variables nominales puede introducir un orden artificial que no existe.

### Selección de atributos

Consiste en conservar las variables que aportan información relevante y eliminar las redundantes o poco útiles. Puede mejorar la eficiencia, la interpretabilidad y la generalización.

Una primera aproximación consiste en analizar correlaciones para identificar variables muy relacionadas. También pueden utilizarse pruebas estadísticas, árboles de decisión o modelos regularizados.

## 6. División del conjunto de datos

La separación de los datos permite entrenar el modelo y evaluar de forma objetiva su capacidad de generalización.

| Subconjunto | Uso |
|---|---|
| **Train** | Ajustar los parámetros del modelo |
| **Validation** | Comparar modelos y ajustar hiperparámetros durante el desarrollo |
| **Test** | Evaluación final con datos no vistos |

Un reparto didáctico frecuente es 80 % para entrenamiento y 20 % para test. También puede reservarse un 20 % para validación y otro 20 % para test, dejando el 60 % restante para entrenamiento.

- **Hold-out:** realiza una partición fija.
- **K-Fold Cross-Validation:** divide los datos en `k` partes. Entrena `k` veces, dejando una partición distinta para evaluar en cada iteración.

El conjunto de test no debe utilizarse para decidir repetidamente qué hiperparámetros probar: su función es ofrecer una evaluación final.

## 7. Visualización de datos

Las visualizaciones permiten interpretar distribuciones, comparar grupos, descubrir relaciones y detectar errores de codificación o escalas.

| Gráfico | Uso principal |
|---|---|
| Histograma | Distribución de una variable numérica |
| Boxplot | Resumen de distribución y posibles outliers; comparación entre grupos |
| Violin plot | Forma de la distribución y densidad por grupo |
| Barras | Frecuencias de categorías |
| Dispersión | Relación entre dos variables numéricas |
| Heatmap | Matriz de correlación o relaciones entre varias variables |

Matplotlib permite personalizar las figuras; Seaborn facilita gráficos estadísticos a partir de DataFrames.

## 8. Álgebra lineal: vectores y matrices

### Vectores

Un vector es una colección ordenada de números. En ciencia de datos, una observación se representa normalmente mediante un **vector de características**. Por ejemplo:

`v = [edad, salario, nivel_educativo]`

Los vectores permiten representar observaciones, calcular distancias, medir similitudes y realizar proyecciones.

Operaciones básicas:

- Suma y resta componente a componente.
- Multiplicación por un escalar.
- Producto punto, que combina dos vectores y devuelve un número. Se utiliza para combinar entradas y pesos en modelos.

```python
import numpy as np
v1 = np.array([1, 2, 3])
v2 = np.array([4, 5, 6])
suma = v1 + v2
producto = np.dot(v1, v2)
```

### Matrices

Una matriz es una estructura bidimensional. En un conjunto tabular de datos:

- Cada fila representa una observación.
- Cada columna representa una variable o característica.

Un conjunto de 100 observaciones con 5 atributos se representa mediante una matriz de tamaño `100 × 5`.

Operaciones importantes:

- **Multiplicación:** permite combinar datos y aplicar transformaciones lineales.
- **Transposición:** intercambia filas y columnas (`A.T`).
- **Inversa:** si existe, cumple `A · A⁻¹ = I`; solo existe para matrices cuadradas no singulares.
- **Pseudo-inversa:** alternativa cuando no existe una inversa directa; aparece, por ejemplo, en regresión lineal.
- **Identidad:** actúa como el elemento neutro de la multiplicación matricial.

No existe una división matricial general. Además, la multiplicación de matrices no es conmutativa: normalmente `A · B ≠ B · A`.

El álgebra lineal aparece en regresión lineal, PCA, SVM y otras técnicas que representan o transforman datos mediante vectores y matrices.

## 9. Ideas clave para repasar

- Python, NumPy, Pandas y Matplotlib/Seaborn forman la base de trabajo del temario.
- Primero hay que entender el tipo de dato y su distribución; después se decide cómo transformarlo.
- Media y desviación estándar son sensibles a extremos; mediana es más robusta.
- Un EDA puede ser univariante, bivariante o multivariante.
- La correlación describe asociación lineal, no causalidad.
- Los valores faltantes, outliers, escalas y categorías requieren tratamientos diferentes.
- Train, validation y test tienen funciones distintas; K-Fold permite evaluar sobre varias particiones.
- Un vector representa una observación; una matriz representa el conjunto de datos.

---

*Documento sintetizado a partir del contenido extraído de Blackboard para la asignatura Aprendizaje Automático. Se han eliminado navegación, repeticiones y elementos de interfaz. Los apuntes mantienen el enfoque y la terminología del material original; cuando el extracto no desarrollaba una cuestión, no se ha completado con contenido externo.*
