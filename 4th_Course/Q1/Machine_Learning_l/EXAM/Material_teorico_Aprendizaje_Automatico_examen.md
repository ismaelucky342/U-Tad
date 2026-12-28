# Aprendizaje Automático
## Material teórico y formulario de ejercicios para preparar el examen

**Guía integrada de las unidades 1–6 y del documento de ejercicios resueltos y variantes**  
**Enfoque:** comprender los conceptos, reconocer qué fórmula corresponde, resolver operaciones a mano e interpretar el resultado.

---

## Cómo utilizar este documento

Esta guía no es una transcripción de las unidades. Reorganiza sus contenidos según el tipo de razonamiento que necesitas en el examen: identificar el problema, elegir la fórmula, sustituir los datos, calcular y explicar qué significa el resultado.

### Prioridad de estudio

La hoja de preparación del examen plantea tres grandes bloques: **regresión y preparación de datos**, **clasificación y evaluación** y **aprendizaje no supervisado**. Los ejemplos y variantes incluyen cálculos de predicción, residuos, métricas de regresión, escalado, matrices de confusión, umbrales, reglas de asociación, K-means, inercia, elección de `k` y PCA.

| Prioridad | Qué debes dominar |
|---|---|
| **Muy alta: cálculo** | Predicción y residuo; MAE, RMSE y R²; Min-Max; matriz de confusión; accuracy, precision, recall y F1; efecto del umbral; soporte, confianza y lift; distancias, centroides e inercia de K-means; silueta y varianza explicada de PCA. |
| **Alta: interpretación** | Coeficientes de regresión; extrapolación; sobreajuste y subajuste; fuga de información; clases desbalanceadas; elección de métricas según el coste de los errores; interpretación de lift; escalado antes de calcular distancias. |
| **Complementaria: conceptos de las seis unidades** | Tipos de aprendizaje, EDA, estadística descriptiva, regresión múltiple, multicolinealidad, regresión logística, KNN, árboles, Random Forest, SVM, clustering jerárquico, DBSCAN, reducción de dimensionalidad, Apriori, FP-Growth y Naive Bayes. |

**Importante:** que una fórmula aparezca en esta guía no significa que la hoja de examen la haya incluido expresamente en sus ejercicios de muestra. Las fórmulas principales se extraen de las unidades y de los ejercicios; cuando el material explica un concepto pero no desarrolla su expresión matemática, se añade la fórmula estándar como apoyo y se indica en el apartado correspondiente.

### Método para resolver cualquier ejercicio numérico

1. **Identifica qué te piden:** predicción, error, métrica, distancia, probabilidad o interpretación.
2. **Anota los datos y las unidades:** separa valores reales, predichos, totales y subconjuntos.
3. **Escribe la fórmula antes de sustituir:** así se ve el procedimiento y reduces errores.
4. **Sustituye los valores con cuidado:** conserva fracciones durante el cálculo y redondea al final.
5. **Comprueba que el resultado tiene sentido:** una proporción debe estar entre 0 y 1; una distancia no puede ser negativa; un error medio no puede ser negativo.
6. **Interpreta en el contexto:** explica qué significa el número y qué decisión apoyarías con él.

En las preguntas de interpretación, una respuesta completa suele tener dos partes: **qué indica el resultado** y **qué consecuencia tiene para el problema**.

---

# UNIDAD 1. FUNDAMENTOS DEL APRENDIZAJE AUTOMÁTICO

## 1. Qué es Machine Learning

El **aprendizaje automático** (*Machine Learning*, ML) es una rama de la inteligencia artificial en la que un sistema aprende patrones a partir de datos para realizar una tarea, sin que una persona tenga que escribir manualmente todas las reglas específicas.

La finalidad es aprender una relación que funcione no solo con los ejemplos conocidos, sino también con observaciones nuevas. A esto se le llama **generalización**.

### Definición de Mitchell: T, E y P

Un programa aprende cuando mejora su rendimiento en una tarea gracias a la experiencia:

- **T (Task):** tarea que debe resolver.
- **E (Experience):** experiencia o conjunto de ejemplos del que aprende.
- **P (Performance):** medida utilizada para valorar el rendimiento.

Ejemplo: para detectar spam, la tarea es clasificar correos; la experiencia son correos etiquetados; y el rendimiento puede medirse mediante precision, recall o accuracy.

### Programación tradicional frente a ML

| Programación tradicional | Aprendizaje automático |
|---|---|
| Una persona define las reglas y el programa recibe datos. | El algoritmo recibe datos y ejemplos y ajusta un modelo. |
| Las reglas se escriben explícitamente. | Los patrones se infieren a partir de la experiencia. |

**Algoritmo y modelo no son lo mismo:** el algoritmo es el procedimiento de aprendizaje; el modelo es el resultado entrenado, con parámetros ajustados, que después produce predicciones.

### Referencias históricas del temario

- **Ada Lovelace (1843):** reflexionó sobre los límites de las máquinas analíticas.
- **Alan Turing (1936):** formuló el concepto de máquina universal.
- **Arthur Samuel (1952):** desarrolló un programa de damas que mejoraba jugando.
- **Arthur Samuel (1959):** describió el aprendizaje automático como aprendizaje sin programar explícitamente cada situación.
- **Tom M. Mitchell (1997):** formuló la definición basada en tarea, experiencia y rendimiento.

## 2. Tipos de aprendizaje

| Tipo | ¿Hay etiquetas? | Objetivo | Ejemplo |
|---|---|---|---|
| **Supervisado** | Sí | Aprender de entradas con una salida conocida. | Predicción de precios o detección de spam. |
| **No supervisado** | No | Descubrir estructura, similitudes o patrones. | Agrupar clientes o encontrar productos asociados. |
| **Semi-supervisado** | Algunas | Combinar unos pocos ejemplos etiquetados con muchos no etiquetados. | Clasificar imágenes cuando etiquetarlas es costoso. |
| **Por refuerzo** | No mediante etiquetas convencionales | Aprender acciones a partir de recompensas y penalizaciones. | Un agente que aprende a jugar. |

Dentro del aprendizaje supervisado hay dos tareas fundamentales:

- **Regresión:** predice un valor numérico continuo, por ejemplo, un precio.
- **Clasificación:** predice una categoría, por ejemplo, spam/no spam.

Dentro del no supervisado destacan:

- **Clustering:** agrupa observaciones parecidas.
- **Reducción de dimensionalidad:** representa los datos con menos variables conservando información relevante.
- **Reglas de asociación:** identifica elementos que aparecen juntos con frecuencia.

En aprendizaje semi-supervisado, el temario menciona propagación de etiquetas, autoencoders o modelos generativos y modelos híbridos. Reduce la necesidad de etiquetar todos los datos, pero las pocas etiquetas disponibles deben ser representativas.

En aprendizaje por refuerzo, los términos básicos son **agente** (quien aprende), **entorno** (donde actúa), **estado** (situación), **acción** (decisión) y **recompensa** (retroalimentación).

## 3. Elementos y flujo de un proyecto

Los tres componentes principales de una solución son:

1. **Datos:** observaciones disponibles.
2. **Ingeniería de atributos (*feature engineering*):** selección, construcción y transformación de características.
3. **Modelo:** representación matemática que aprende relaciones y genera predicciones.

Flujo de trabajo habitual:

1. Definir el problema y el criterio de éxito.
2. Recopilar los datos.
3. Limpiar y preprocesar: tratar ausencias, errores, categorías y escalas.
4. Explorar y visualizar los datos.
5. Elegir y entrenar un algoritmo.
6. Validar y evaluar con métricas adecuadas.
7. Ajustar y comparar alternativas.
8. Desplegar y vigilar el modelo.

## 4. Train, validation y test

| Conjunto | Función |
|---|---|
| **Train** | Ajustar los parámetros del modelo. |
| **Validation** | Comparar modelos y ajustar hiperparámetros durante el desarrollo. |
| **Test** | Realizar la evaluación final con datos que no se han usado para decidir el modelo. |

- **Hold-out:** se realiza una separación fija, por ejemplo 80 % train y 20 % test.
- **K-Fold Cross-Validation:** se divide el conjunto en `k` partes; se entrena `k` veces y cada parte se utiliza una vez como validación.
- **Bootstrapping:** método de remuestreo que genera muestras repetidas a partir de los datos disponibles.

**No utilices el test para ajustar el modelo repetidamente.** Si se consulta durante el desarrollo para elegir decisiones, deja de ser una evaluación final independiente.

## 5. Sobreajuste y subajuste

| Situación | Entrenamiento | Test | Interpretación |
|---|---|---|---|
| **Subajuste (*underfitting*)** | Error alto | Error alto | El modelo es demasiado simple o no aprende suficientemente la relación. |
| **Buen ajuste** | Error bajo | Error bajo y parecido | Aprende la relación y generaliza razonablemente. |
| **Sobreajuste (*overfitting*)** | Error muy bajo | Error alto | Aprende demasiado los detalles y el ruido del entrenamiento y falla con datos nuevos. |

Ejemplo de la hoja de examen:

| Grado del modelo | RMSE train | RMSE test |
|---:|---:|---:|
| 1 | 8,4 | 8,7 |
| 3 | 4,1 | 4,5 |
| 12 | 1,2 | 11,6 |

El grado 1 presenta **subajuste** porque sus errores son altos en ambos conjuntos. El grado 12 presenta **sobreajuste** porque mejora mucho en entrenamiento, pero empeora en test. Elegiría el grado 3 porque tiene el menor RMSE de test.

## 6. Cómo elegir una métrica

La métrica depende de la tarea y del coste de los errores:

- En regresión se utilizan MAE, MSE, RMSE y R².
- En clasificación se utilizan accuracy, precision, recall, F1, matriz de confusión y, según el caso, ROC/AUC o Kappa.
- En clustering se valoran cohesión y separación, mediante métricas como silueta, Davies–Bouldin y Calinski–Harabasz.

Un accuracy alto no garantiza que un clasificador detecte bien la clase minoritaria. Un error de entrenamiento bajo tampoco garantiza generalización.

---

# UNIDAD 2. ANÁLISIS DE DATOS Y PREPROCESAMIENTO

### Herramientas que debes reconocer

| Herramienta | Uso principal |
|---|---|
| **NumPy** | Arrays, matrices y operaciones numéricas. |
| **Pandas** | Tablas/DataFrames, carga, filtrado y limpieza. |
| **Matplotlib** | Gráficos y visualizaciones. |
| **Seaborn** | Visualización estadística simplificada. |
| **scikit-learn** | Preprocesamiento, entrenamiento y evaluación de modelos. |

Un script `.py` se ejecuta de principio a fin; un notebook `.ipynb` combina celdas de código, texto, fórmulas y gráficos para experimentar y documentar. El temario también menciona entornos virtuales (`venv`), `pip` y `conda` para aislar dependencias y paquetes.

## 1. Tipos de variables

| Tipo | Característica | Ejemplo |
|---|---|---|
| Numérica discreta | Valores contables. | Número de hijos o compras. |
| Numérica continua | Puede tomar valores dentro de un intervalo. | Altura, temperatura o precio. |
| Categórica nominal | Categorías sin orden natural. | Ciudad, marca o color. |
| Categórica ordinal | Categorías con orden. | Nivel bajo, medio y alto. |
| Texto | Secuencias de palabras o caracteres. | Opiniones o correos. |
| Imagen | Matriz de píxeles. | Fotografía. |
| Serie temporal | Datos ordenados en el tiempo. | Ventas mensuales. |

La naturaleza de la variable determina qué estadísticas, gráficos y transformaciones tienen sentido.

## 2. Estadística descriptiva

La estadística descriptiva resume la distribución de los datos.

### Medidas de tendencia central

**Media aritmética**

\[
\bar{x}=\frac{1}{n}\sum_{i=1}^{n}x_i
\]

Se suman todos los valores y se divide entre el número de observaciones. Es sensible a valores extremos.

**Mediana**

Es el valor central después de ordenar los datos. Si hay un número par de observaciones, se calcula la media de los dos valores centrales. Es más robusta frente a valores atípicos.

**Moda**

Es el valor o categoría que aparece con mayor frecuencia.

### Medidas de dispersión

**Rango**

\[
Rango=x_{max}-x_{min}
\]

**Varianza poblacional**

\[
\sigma^2=\frac{1}{N}\sum_{i=1}^{N}(x_i-\mu)^2
\]

**Varianza muestral**

\[
s^2=\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar{x})^2
\]

La diferencia está en el denominador: `N` para toda la población y `n−1` para una muestra.

**Desviación estándar**

\[
\sigma=\sqrt{\sigma^2}\qquad\text{o}\qquad s=\sqrt{s^2}
\]

Es la raíz de la varianza y se expresa en las unidades originales.

**Coeficiente de variación**

\[
CV=\frac{s}{|\bar{x}|}\times100\%
\]

Relaciona la dispersión con la media y sirve para comparar variabilidad relativa entre variables con escalas distintas. Pierde utilidad cuando la media es cero o está muy próxima a cero.

### ¿Qué medida utilizar?

- Distribución aproximadamente simétrica y sin extremos importantes: media y desviación estándar.
- Distribución sesgada o con valores extremos: mediana y rango intercuartílico.
- Variable categórica: moda y frecuencias.

## 3. Cuartiles e identificación de outliers

Los cuartiles dividen los datos ordenados en cuatro partes:

- `Q1`: percentil 25.
- `Q2`: mediana o percentil 50.
- `Q3`: percentil 75.

**Rango intercuartílico (IQR)**

\[
IQR=Q3-Q1
\]

Límites habituales para señalar valores atípicos:

\[
Límite\ inferior=Q1-1,5\cdot IQR
\]

\[
Límite\ superior=Q3+1,5\cdot IQR
\]

Un dato por debajo del límite inferior o por encima del superior se considera candidato a *outlier*. **No se elimina automáticamente:** puede ser un error, un caso excepcional real o información relevante.

## 4. Análisis exploratorio de datos (EDA)

El EDA sirve para comprender los datos antes de entrenar. Permite detectar errores, distribuciones extrañas, relaciones, redundancias y valores atípicos.

| Tipo | Qué estudia | Herramientas habituales |
|---|---|---|
| Univariante | Una variable. | Media, mediana, histograma y boxplot. |
| Bivariante | Relación entre dos variables. | Dispersión, correlación, boxplot o tabla de contingencia. |
| Multivariante | Varias variables simultáneamente. | Matriz de correlación, gráficos multivariantes y reducción dimensional. |

### Correlación

La correlación lineal de Pearson `r` está entre −1 y 1:

- `r` próximo a `+1`: relación lineal positiva.
- `r` próximo a `−1`: relación lineal negativa.
- `r` próximo a `0`: no se observa una relación lineal clara.

Fórmula de Pearson, como referencia matemática:

\[
r_{xy}=\frac{\sum_i(x_i-\bar{x})(y_i-\bar{y})}{\sqrt{\sum_i(x_i-\bar{x})^2\sum_i(y_i-\bar{y})^2}}
\]

Una correlación elevada entre dos predictores puede indicar redundancia o multicolinealidad. **Correlación no implica causalidad.**

## 5. Tratamiento de datos

### Valores faltantes

Primero hay que identificar por qué faltan y cuánto falta. Las estrategias son:

- Eliminar filas o columnas cuando la pérdida sea asumible.
- Imputar un valor, por ejemplo media o mediana para una variable numérica, según la distribución.
- Crear una variable indicadora que registre que el valor original faltaba.

La imputación debe aprenderse solo con el conjunto de entrenamiento y después aplicarse a validación/test.

### Codificación de variables categóricas

- **One-hot encoding:** genera una columna por categoría y marca con 1 la categoría presente y con 0 el resto. Adecuado para variables nominales; puede aumentar el número de columnas.
- **Label encoding:** asigna un número a cada categoría. Puede ser adecuado para categorías ordinales. En una variable nominal puede introducir un orden artificial.

### Estandarización Z-score

\[
z=\frac{x-\mu}{\sigma}
\]

Resta la media y divide por la desviación estándar. La variable resultante queda centrada en 0 y expresada en unidades de desviación estándar (en el conjunto con el que se calculan esos parámetros).

### Normalización Min-Max

\[
x'=\frac{x-x_{min}}{x_{max}-x_{min}}
\]

Lleva los valores al intervalo `[0,1]`, siempre que mínimo y máximo sean los valores usados para ajustar la transformación.

**Ejemplo del examen:** los kilómetros de entrenamiento van de 0 a 200 000. Para 50 000 km:

\[
x'=\frac{50\,000-0}{200\,000-0}=0,25
\]

El valor normalizado es `0,25`.

### ¿Por qué escalar?

Si una variable tiene valores mucho mayores que otra, puede dominar las distancias. Esto afecta especialmente a KNN y K-means, y también puede afectar a SVM y a métodos de optimización. Por eso se escalan las variables antes de aplicar algoritmos sensibles a la escala.

## 6. Fuga de información (*data leakage*)

Se produce cuando información que no debería estar disponible durante el entrenamiento influye en el proceso. Un ejemplo es calcular el mínimo y el máximo de Min-Max con todos los datos antes de separar entrenamiento y test.

**Procedimiento correcto:**

1. Separar train, validation y test.
2. Calcular media, desviación, mínimo, máximo o valores de imputación **solo con train**.
3. Aplicar exactamente esa transformación a validation y test.

Así el test representa datos realmente no vistos. La misma precaución se aplica a imputación, selección de variables y PCA: se ajustan con train y se transforman después los otros conjuntos.

## 7. División del conjunto de datos

- **Hold-out:** una partición fija, por ejemplo 80 % train y 20 % test.
- **Train:** aprende parámetros.
- **Validation:** compara configuraciones e hiperparámetros.
- **Test:** evaluación final.
- **K-Fold:** se parte el conjunto en `k` bloques y se rota el bloque de validación. Cada observación participa en validación una vez.

## 8. Visualización que debes reconocer

| Gráfico | Para qué sirve |
|---|---|
| Histograma | Distribución de una variable numérica. |
| Boxplot | Mediana, cuartiles y posibles valores atípicos. |
| Violin plot | Distribución y densidad por grupo. |
| Barras | Frecuencias de categorías. |
| Dispersión | Relación entre dos variables numéricas. |
| Heatmap | Matriz de correlación u otras relaciones. |

## 9. Vectores, matrices y distancias

Una observación se puede representar como un vector de características. Un conjunto de `n` observaciones y `p` variables se representa mediante una matriz `n × p`.

**Producto punto**

\[
\mathbf{a}\cdot\mathbf{b}=\sum_{j=1}^{p}a_jb_j
\]

Se utiliza en combinaciones lineales y modelos como regresión o SVM.

**Distancia euclídea**

\[
d_E(A,B)=\sqrt{\sum_{j=1}^{p}(a_j-b_j)^2}
\]

**Distancia Manhattan**

\[
d_M(A,B)=\sum_{j=1}^{p}|a_j-b_j|
\]

**Similitud coseno**

\[
cos(\theta)=\frac{\mathbf{a}\cdot\mathbf{b}}{\|\mathbf{a}\|\,\|\mathbf{b}\|}
\]

La distancia euclídea mide separación geométrica; Manhattan suma diferencias absolutas; la similitud coseno compara orientación de vectores. La elección depende del tipo de datos.

En matrices también conviene reconocer:

- **Transpuesta:** intercambia filas y columnas, `Aᵀ`.
- **Inversa:** si existe, cumple `A · A⁻¹ = I`; solo existe para matrices cuadradas no singulares.
- **Pseudo-inversa:** alternativa cuando no existe una inversa directa; aparece en la solución de problemas de regresión.
- **Identidad:** matriz que actúa como elemento neutro de la multiplicación.

La multiplicación matricial no suele ser conmutativa (`AB ≠ BA`) y no existe una división matricial general.

---

# UNIDAD 3. MODELOS DE REGRESIÓN

## 1. Qué es una regresión

La regresión es aprendizaje supervisado cuando la salida que se quiere predecir es un **valor numérico continuo**. El modelo aprende una función que relaciona atributos `X` con una variable objetivo `y`.

- `X`: atributos o variables predictoras.
- `y`: valor real u objetivo.
- `ŷ`: valor predicho por el modelo.
- `e`: residuo o error de una observación.

## 2. Regresión lineal simple

Utiliza una variable independiente `x` para estimar una variable dependiente `y`.

\[
\hat{y}=ax+b
\]

- `a`: pendiente.
- `b`: intercepto u ordenada en el origen.

**Interpretación:** por cada unidad que aumenta `x`, la predicción de `y` cambia `a` unidades. Si `a` es negativa, la predicción disminuye; si es positiva, aumenta. `b` es la predicción cuando `x=0`, aunque ese valor puede no tener sentido dentro del contexto.

Ejemplo: `ŷ = −4,6x + 34`. Si `x=3,2`:

\[
\hat{y}=-4,6\cdot3,2+34=19,28
\]

Al aumentar una unidad `x`, `ŷ` disminuye 4,6 unidades.

### Cálculo de la predicción

Si el modelo ya está dado, basta con sustituir los valores. Por ejemplo:

\[
Precio=12\,000-900\cdot años-0,03\cdot km
\]

Para 4 años y 50 000 km:

\[
\hat{y}=12\,000-900\cdot4-0,03\cdot50\,000=6\,900\ €
\]

**Interpretación de coeficientes:** manteniendo los kilómetros constantes, cada año adicional reduce el precio predicho en 900 €. Manteniendo los años constantes, cada 1 000 km adicionales reducen la predicción en 30 € (o cada 10 000 km, en 300 €).

## 3. Residuo: signo e interpretación

\[
e_i=y_i-\hat{y}_i
\]

- `e > 0`: el valor real es mayor que la predicción. El modelo **infraestima**.
- `e < 0`: el valor real es menor que la predicción. El modelo **sobreestima**.
- `e = 0`: predicción exacta.

Ejemplo anterior: precio real 7 400 € y predicción 6 900 €:

\[
e=7\,400-6\,900=+500\ €
\]

El residuo es positivo: el coche se vendió por 500 € más de lo que estimó el modelo.

**No confundas residuo con error absoluto:** el residuo conserva el signo; el error absoluto es `|e|`.

## 4. Extrapolación y límites del modelo

La extrapolación consiste en utilizar el modelo fuera del rango de valores con el que se entrenó. Aunque la ecuación permita calcular un número, eso no garantiza que la predicción sea válida.

Ejemplo: si los datos de entrenamiento incluyen pisos de 35 a 120 m², utilizar el modelo para predecir un chalé de 400 m² es extrapolar. La relación aprendida puede no mantenerse fuera del rango observado.

En el ejemplo de los coches, la ecuación llega a producir precios negativos para coches muy antiguos. Eso indica que no debe utilizarse sin más en ese rango.

## 5. Regresión lineal múltiple

Utiliza dos o más variables predictoras:

\[
\hat{y}=a_1x_1+a_2x_2+\cdots+a_px_p+b
\]

Cada coeficiente `aⱼ` expresa cuánto cambia la predicción cuando aumenta una unidad `xⱼ`, **manteniendo constantes los demás predictores**.

Ejemplo:

\[
Alquiler=200+9\cdot m^2+80\cdot habitaciones-5\cdot antigüedad
\]

Para 70 m², 2 habitaciones y 20 años:

\[
\hat{y}=200+9\cdot70+80\cdot2-5\cdot20=890\ €
\]

Si el alquiler real es 950 €:

\[
e=950-890=+60\ €
\]

El modelo infraestima el alquiler en 60 €.

### Forma matricial

\[
\mathbf{y}=X\mathbf{a}+\varepsilon
\]

La solución de mínimos cuadrados se puede expresar, cuando existe la inversa, como:

\[
\hat{\mathbf{a}}=(X^TX)^{-1}X^T\mathbf{y}
\]

Esta expresión es principalmente conceptual para entender cómo se calculan conjuntamente los coeficientes; en los ejercicios de ejemplo el modelo ya está proporcionado y no necesitas resolver matrices a mano.

## 6. Ajuste: mínimos cuadrados y pérdidas

El ajuste busca parámetros que reduzcan la diferencia entre valores reales y predichos.

**Suma de cuadrados de los residuos (SSE)**

\[
SSE=\sum_{i=1}^{n}(y_i-\hat{y}_i)^2
\]

**Mínimos cuadrados ordinarios (OLS)**

\[
\min_{a,b}\sum_{i=1}^{n}(y_i-(ax_i+b))^2
\]

OLS elige los coeficientes que minimizan la suma de los cuadrados de los residuos.

**Fórmulas cerradas de la regresión simple** (útiles si el ejercicio pide obtener la recta a partir de una tabla de puntos):

\[
a=\frac{\sum_i(x_i-\bar{x})(y_i-\bar{y})}{\sum_i(x_i-\bar{x})^2}
\]

\[
b=\bar{y}-a\bar{x}
\]

Primero calculas las medias `x̄` e `ȳ`, después la pendiente `a` y finalmente el intercepto `b`. Si el ejercicio ya proporciona la ecuación, no necesitas calcularlos.

- **Pérdida L1:** utiliza valores absolutos. Penaliza proporcionalmente al error y es menos sensible a extremos.
- **Pérdida L2:** eleva los errores al cuadrado. Da mucho más peso a los errores grandes.

## 7. Métricas de regresión: fórmulas imprescindibles

Sea `n` el número de observaciones, `yᵢ` el valor real, `ŷᵢ` el predicho y `ȳ` la media de los valores reales.

### MAE — Mean Absolute Error

\[
MAE=\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat{y}_i|
\]

Es el promedio de los errores absolutos. Se expresa en las unidades originales y es menos sensible a errores extremos.

### MSE — Mean Squared Error

\[
MSE=\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2
\]

Promedia los errores al cuadrado. Penaliza fuertemente las desviaciones grandes y queda expresado en unidades al cuadrado.

### RMSE — Root Mean Squared Error

\[
RMSE=\sqrt{MSE}=\sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}
\]

Es la raíz del MSE. Mantiene la penalización de errores grandes y vuelve a las unidades originales.

**Relación MAE/RMSE:** RMSE suele ser mayor o igual que MAE porque eleva los errores al cuadrado antes de promediarlos. Si preocupa especialmente un error grande, RMSE lo penaliza más.

### R² — Coeficiente de determinación

\[
R^2=1-\frac{SSE}{SST}
\]

Donde:

\[
SSE=\sum_i(y_i-\hat{y}_i)^2
\]

\[
SST=\sum_i(y_i-\bar{y})^2
\]

`SST` representa la variabilidad total de los valores reales respecto a su media.

Interpretación:

- `R² = 1`: predicción perfecta en esos datos.
- `R² = 0`: el modelo no mejora respecto a predecir siempre la media.
- `R² < 0`: el modelo es peor que utilizar la media como predicción.
- Un valor intermedio, por ejemplo 0,47, indica que el modelo explica aproximadamente el 47 % de la variabilidad observada.

**No interpretes R² como porcentaje de predicciones correctas.** Es una medida de variabilidad explicada, no de aciertos.

### R² ajustado

\[
R^2_{aj}=1-(1-R^2)\frac{n-1}{n-k-1}
\]

- `n`: número de observaciones.
- `k`: número de variables predictoras.

Penaliza la incorporación de predictores que no mejoran suficientemente el modelo. Es útil para comparar modelos con distinto número de variables.

## 8. Ejercicio completo de MAE, RMSE y R²

Datos del ejercicio de práctica (en miles de euros):

| Caso | Real | Predicho | Residuo `real − predicho` | Error absoluto | Error cuadrado |
|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 11 | −1 | 1 | 1 |
| 2 | 12 | 12 | 0 | 0 | 0 |
| 3 | 15 | 13 | +2 | 2 | 4 |
| 4 | 20 | 25 | −5 | 5 | 25 |
| **Suma** |  |  |  | **8** | **30** |

**Paso 1. MAE**

\[
MAE=\frac{1+0+2+5}{4}=2
\]

**Paso 2. MSE y RMSE**

\[
MSE=\frac{1+0+4+25}{4}=7,5
\]

\[
RMSE=\sqrt{7,5}\approx2,74
\]

**Paso 3. R²**

Primero, media real:

\[
\bar{y}=\frac{10+12+15+20}{4}=14,25
\]

Después:

\[
SST=(10-14,25)^2+(12-14,25)^2+(15-14,25)^2+(20-14,25)^2=56,75
\]

\[
R^2=1-\frac{30}{56,75}\approx0,47
\]

El MAE es 2 miles de euros; el RMSE es aproximadamente 2,74 miles de euros y penaliza especialmente el error de 5. El modelo explica alrededor del 47 % de la variabilidad de estos datos.

## 9. Supuestos de la regresión lineal

| Supuesto | Qué significa | Cómo detectar posibles problemas |
|---|---|---|
| Linealidad | La relación puede aproximarse mediante una combinación lineal. | Gráfico de dispersión y residuos frente a predicciones o predictores. |
| Independencia de errores | Los errores no dependen sistemáticamente unos de otros. | Residuos frente al tiempo; Durbin–Watson en datos adecuados. |
| Homocedasticidad | La varianza de los residuos es aproximadamente constante. | Residuos frente a valores ajustados; buscar patrones de abanico. |
| Normalidad de residuos | Los residuos siguen aproximadamente una distribución normal. | Histograma o gráfico de residuos; pruebas como Shapiro–Wilk. |

Una relación curva, errores relacionados en el tiempo o una dispersión que crece con la predicción pueden cuestionar los supuestos.

## 10. Multicolinealidad y VIF

La multicolinealidad aparece cuando dos o más variables predictoras están fuertemente relacionadas. Puede provocar coeficientes inestables, errores estándar más grandes y dificultad para interpretar el efecto individual de cada variable.

**Factor de inflación de la varianza (VIF)**

\[
VIF_j=\frac{1}{1-R_j^2}
\]

`R²ⱼ` se obtiene al explicar el predictor `j` a partir de los demás predictores.

| VIF | Lectura orientativa del temario |
|---:|---|
| 1 | Sin colinealidad. |
| 1–5 | Colinealidad moderada. |
| Mayor que 5 | Posible problema. |
| Mayor que 10 | Problema grave. |

Posibles soluciones: eliminar una variable redundante, combinar variables o utilizar regularización, como Ridge o Lasso.

### Selección de variables

- Correlación: permite detectar relaciones entre variables.
- Significancia estadística: revisar valores p en un modelo preliminar.
- Forward selection: añadir variables progresivamente.
- Backward elimination: eliminar variables progresivamente.
- Regularización: Ridge y Lasso penalizan coeficientes; Lasso puede llevar algunos a cero.

---

# UNIDAD 4. MODELOS DE CLASIFICACIÓN

## 1. Qué es clasificar

La clasificación es aprendizaje supervisado: se aprende a asignar una **categoría** a cada observación.

- **Binaria:** dos clases mutuamente excluyentes.
- **Multiclase:** más de dos clases, pero cada observación pertenece a una sola.
- **Multietiqueta:** una observación puede tener varias etiquetas simultáneamente.

En binaria se suele llamar positiva a la clase que interesa detectar, no necesariamente a una clase buena.

## 2. Matriz de confusión

Es la tabla que compara el valor real con la predicción. En esta guía se utiliza la orientación **filas = clase real, columnas = clase predicha**.

|  | Predicho positivo | Predicho negativo |
|---|---:|---:|
| **Real positivo** | TP / VP | FN |
| **Real negativo** | FP | TN / VN |

Los cuatro casos son:

- **TP o VP (verdadero positivo):** era positivo y se predijo positivo.
- **TN o VN (verdadero negativo):** era negativo y se predijo negativo.
- **FP (falso positivo):** era negativo y se predijo positivo. Es una falsa alarma.
- **FN (falso negativo):** era positivo y se predijo negativo. Se deja escapar un positivo real.

**Regla para construir la matriz:** empieza por los positivos y negativos reales. Después reparte cuántos detecta el modelo y cuántos se le escapan; por último, coloca las falsas alarmas y los verdaderos negativos.

## 3. Métricas de clasificación: fórmulas imprescindibles

### Accuracy

\[
Accuracy=\frac{TP+TN}{TP+TN+FP+FN}
\]

De todas las observaciones, qué proporción está correctamente clasificada.

### Precision

\[
Precision=\frac{TP}{TP+FP}
\]

De todos los casos que el modelo ha marcado como positivos, qué proporción lo era realmente. Es importante cuando preocupa generar falsas alarmas. Si `TP + FP = 0` (el modelo no predice ningún positivo), la precision no está definida.

### Recall o sensibilidad

\[
Recall=\frac{TP}{TP+FN}
\]

De todos los positivos reales, qué proporción detecta el modelo. Es importante cuando preocupa dejar positivos sin detectar.

### F1-score

\[
F1=2\cdot\frac{Precision\cdot Recall}{Precision+Recall}
\]

Forma equivalente, útil para calcular directamente desde la matriz:

\[
F1=\frac{2TP}{2TP+FP+FN}
\]

Es la media armónica de precision y recall. Solo será alto si ambas métricas son razonablemente altas.

### Otras medidas que conviene reconocer

**Especificidad:** proporción de negativos reales correctamente detectados.

\[
Especificidad=\frac{TN}{TN+FP}
\]

**Tasa de falsos positivos (FPR):** proporción de negativos reales clasificados erróneamente como positivos.

\[
FPR=\frac{FP}{FP+TN}=1-Especificidad
\]

La curva ROC representa la relación entre TPR/recall y FPR para distintos umbrales. **AUC** resume el área bajo esa curva: cuanto mayor, mejor capacidad de ordenar positivos por encima de negativos, en términos generales.

**Kappa de Cohen** mide el acuerdo entre predicciones y realidad descontando el acuerdo esperado por azar. En las unidades aparece como métrica adicional; la hoja de ejercicios no plantea un cálculo de Kappa.

## 4. Cómo elegir entre precision y recall

La elección depende de la consecuencia del error:

| Contexto | Error especialmente costoso | Métrica que interesa priorizar |
|---|---|---|
| Cribado médico | FN: no detectar una persona enferma. | Recall alto. |
| Filtro de correo importante | FP: enviar a spam un correo legítimo. | Precision alta. |
| Detección de fraude | Depende del coste de investigar falsas alarmas frente a dejar pasar fraudes. | Analizar ambas y el coste real. |
| Abandono de clientes | Si llamar es barato y perder el cliente es caro. | Recall alto. |

No digas que un error es siempre peor que el otro. Explica primero la consecuencia en el contexto del problema.

## 5. Ejercicio completo: cribado médico

Hay 1 000 pacientes, 100 enfermos. El modelo detecta 90 enfermos y marca como enfermos a 90 personas sanas.

- `TP = 90`.
- `FN = 100 − 90 = 10`.
- `FP = 90`.
- `TN = 900 − 90 = 810`.

|  | Predicho enfermo | Predicho sano | Total real |
|---|---:|---:|---:|
| Real enfermo | TP = 90 | FN = 10 | 100 |
| Real sano | FP = 90 | TN = 810 | 900 |

\[
Accuracy=\frac{90+810}{1000}=0,90
\]

\[
Precision=\frac{90}{90+90}=0,50
\]

\[
Recall=\frac{90}{90+10}=0,90
\]

\[
F1=2\cdot\frac{0,50\cdot0,90}{0,50+0,90}\approx0,643
\]

En un cribado médico suele ser más grave el falso negativo, porque una persona enferma podría quedar sin detectar. Se priorizaría recall, aceptando que aumenten las falsas alarmas y que se necesiten pruebas confirmatorias.

## 6. Clases desbalanceadas: por qué accuracy puede engañar

Supón que hay 10 000 transacciones y solo 50 son fraudulentas. Un clasificador que diga siempre «legítima» acierta 9 950 casos:

\[
Accuracy=\frac{9950}{10000}=0,995=99,5\%
\]

Pero no detecta ningún fraude:

\[
Recall=\frac{0}{50}=0
\]

El accuracy parece excelente, pero el modelo no cumple la tarea de encontrar fraudes. Por eso hay que mirar la matriz de confusión, recall, precision y F1.

En el modelo alternativo del ejercicio:

- `TP = 35`, `FN = 15`, `FP = 65`, `TN = 9 885`.
- `Accuracy = (35 + 9 885) / 10 000 = 99,2 %`.
- `Recall = 35 / 50 = 0,70`.
- `Precision = 35 / (35 + 65) = 0,35`.
- `F1 = 2 × (0,35 × 0,70) / (0,35 + 0,70) ≈ 0,467`.

Aunque su accuracy es algo menor, este modelo sí detecta el 70 % de los fraudes. El primer modelo no detecta ninguno.

## 7. Umbral de decisión

Muchos clasificadores calculan una probabilidad o puntuación. El umbral convierte esa puntuación en clase:

\[
\text{Predicción positiva si }P(positivo\mid X)\geq umbral
\]

- **Bajar el umbral:** más observaciones se predicen positivas; normalmente sube recall y también pueden subir los FP, por lo que precision puede bajar.
- **Subir el umbral:** menos observaciones se predicen positivas; normalmente baja recall y puede subir precision.

### Ejemplo de umbral del examen

Probabilidades y valores reales:

| Cliente | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Probabilidad | 0,95 | 0,90 | 0,80 | 0,75 | 0,65 | 0,55 | 0,45 | 0,30 | 0,20 | 0,10 |
| Real | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |

Con umbral `0,5`, se predicen positivos los clientes 1–6: `TP=4`, `FP=2`, `FN=1`.

\[
Precision=\frac{4}{4+2}=0,667\qquad Recall=\frac{4}{4+1}=0,80
\]

Con umbral `0,7`, se predicen positivos los clientes 1–4: `TP=3`, `FP=1`, `FN=2`.

\[
Precision=\frac{3}{3+1}=0,75\qquad Recall=\frac{3}{3+2}=0,60
\]

Si llamar a un cliente cuesta poco y perderlo cuesta mucho, elegiría el umbral 0,5: detecta más clientes que podrían abandonar, aunque genere más llamadas innecesarias.

## 8. Promedios en multiclase y multietiqueta

- **Macro:** calcula la métrica por clase y hace la media dando el mismo peso a cada clase.
- **Micro:** suma los TP, FP y FN de todas las clases y calcula la métrica global.
- **Weighted:** promedia por clase ponderando por el número de ejemplos de cada clase.

Macro hace visible el rendimiento en clases pequeñas; weighted da más peso a las clases con más ejemplos; micro agrega las decisiones de todas las clases.

## 9. Regresión logística

Aunque su nombre contenga «regresión», la regresión logística se utiliza para **clasificación**. Combina linealmente los atributos y transforma el resultado en una probabilidad mediante la función sigmoide.

Primero:

\[
z=\mathbf{w}\cdot\mathbf{x}+b
\]

Después:

\[
\sigma(z)=\frac{1}{1+e^{-z}}
\]

La sigmoide devuelve un valor entre 0 y 1. Se compara con el umbral para decidir la clase. Cambiar el umbral modifica el equilibrio entre falsos positivos y falsos negativos.

## 10. K-Nearest Neighbors (KNN)

KNN clasifica una observación nueva mirando sus `k` vecinos más cercanos y asignando la clase más frecuente entre ellos.

Pasos:

1. Elegir `k`.
2. Calcular la distancia entre el nuevo punto y los datos de entrenamiento.
3. Ordenar las distancias y escoger los `k` menores.
4. Votar la clase mayoritaria.

Distancias:

**Euclídea**

\[
d_E(x,y)=\sqrt{\sum_j(x_j-y_j)^2}
\]

**Manhattan**

\[
d_M(x,y)=\sum_j|x_j-y_j|
\]

**Minkowski**

\[
d_p(x,y)=\left(\sum_j|x_j-y_j|^p\right)^{1/p}
\]

KNN es sensible al escalado. Un `k` pequeño puede ser sensible a observaciones concretas; un `k` grande suaviza la decisión, pero puede mezclar regiones con clases diferentes.

## 11. Árboles de decisión

Un árbol divide los datos mediante preguntas sucesivas sobre sus características:

- **Raíz:** contiene todos los ejemplos.
- **Nodos internos:** plantean una prueba.
- **Ramas:** representan los resultados.
- **Hojas:** contienen la predicción final.

El algoritmo busca divisiones que hagan los grupos más homogéneos respecto a la clase.

### Entropía

Mide la incertidumbre o impureza de un nodo:

\[
H(S)=-\sum_{i=1}^{C}p_i\log_2(p_i)
\]

`pᵢ` es la proporción de elementos de la clase `i`. La entropía es 0 cuando el nodo contiene una única clase.

### Ganancia de información

\[
IG=H(padre)-\sum_{j=1}^{m}\frac{|S_j|}{|S|}H(S_j)
\]

Se resta la impureza ponderada de los hijos a la impureza del nodo padre. Una ganancia mayor indica que la división reduce más la incertidumbre.

### Índice Gini

\[
Gini=1-\sum_{i=1}^{C}p_i^2
\]

Un valor bajo indica mayor pureza. El árbol busca una división que reduzca la impureza.

**Algoritmos citados:** ID3 utiliza ganancia de información basada en entropía; CART realiza divisiones binarias y utiliza Gini como criterio habitual en clasificación. El temario también cita C4.5 y CHAID. Los árboles son interpretables, pero pueden sobreajustar si crecen demasiado.

## 12. Random Forest

Random Forest combina muchos árboles de decisión:

1. Crea muestras mediante *bootstrap sampling*.
2. Entrena un árbol con cada muestra.
3. En cada división utiliza un subconjunto aleatorio de variables.
4. Combina las predicciones mediante votación mayoritaria en clasificación.

La diversidad entre árboles hace que el resultado sea más estable que depender de un único árbol y ayuda a reducir el sobreajuste.

## 13. Máquinas de Vectores Soporte (SVM)

SVM busca un hiperplano que separe las clases maximizando el margen.

**Hiperplano**

\[
\mathbf{w}\cdot\mathbf{x}+b=0
\]

Los **vectores soporte** son los puntos más cercanos a la frontera y determinan directamente su posición.

**Pérdida hinge**

\[
L=\max(0,1-y_i(\mathbf{w}\cdot\mathbf{x}_i+b))
\]

El margen duro exige separación sin errores. El margen blando permite ciertas violaciones para tratar datos con ruido o no separables perfectamente.

- `C` alto: penaliza mucho los errores; puede producir una frontera más ajustada y un margen más estrecho.
- `C` bajo: tolera más errores y favorece un margen más amplio.
- **Kernel lineal:** frontera aproximadamente lineal.
- **Kernel polinómico:** permite fronteras polinómicas.
- **Kernel RBF:** permite fronteras flexibles; `gamma` controla el alcance de la influencia de los puntos.

SVM también requiere atención al escalado de características.

---

# UNIDAD 5. APRENDIZAJE NO SUPERVISADO Y CLUSTERING

## 1. Qué es el aprendizaje no supervisado

Trabaja con datos sin etiquetas. No existe una respuesta correcta conocida para cada observación; el objetivo es descubrir estructura interna.

Busca, por ejemplo, agrupar observaciones, identificar patrones, explorar similitudes o detectar posibles anomalías.

### Conceptos básicos

- **Instancia:** observación individual.
- **Atributo:** característica de la observación.
- **Espacio de características:** espacio multidimensional en el que se sitúan los puntos.
- **Distancia/similitud:** medida que permite decidir qué observaciones son parecidas.
- **Cohesión:** similitud dentro de un grupo.
- **Separación:** diferencia entre grupos.

## 2. Tipos de clustering

| Familia | Idea | Algoritmos/ejemplos |
|---|---|---|
| Basado en centroides | Un centro representa cada grupo. | K-means. |
| Basado en medoides | Un punto real representa el grupo. | K-medoids; más robusto frente a valores extremos. |
| Basado en densidad | Regiones densas separadas por zonas menos densas. | DBSCAN, OPTICS. |
| Jerárquico/conectividad | Fusiona o divide grupos progresivamente. | Clustering jerárquico. |
| Basado en distribuciones | Modela los datos como mezcla de distribuciones. | Gaussian Mixture Models (GMM). |
| Difuso | Cada punto puede pertenecer en distinto grado a varios grupos. | Fuzzy C-means. |

**DBSCAN** no necesita fijar previamente `k`, puede detectar grupos de forma irregular e identificar ruido. Depende de parámetros de densidad: un radio de vecindad (`ε`) y el número mínimo de puntos para considerar una región densa. **OPTICS** amplía este enfoque para tratar densidades variables.

## 3. K-means: procedimiento completo

K-means divide los datos en `k` grupos y asigna cada observación al centroide más próximo.

1. Elegir `k`.
2. Inicializar `k` centroides, aleatoriamente o mediante K-means++.
3. Asignar cada punto al centroide más cercano.
4. Recalcular cada centroide como la media de los puntos asignados.
5. Repetir asignación y actualización hasta que las asignaciones o centros dejen de cambiar significativamente.

### Distancia euclídea

Para dos puntos en dos dimensiones:

\[
d((x_1,y_1),(x_2,y_2))=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}
\]

En `p` dimensiones:

\[
d(x,c)=\sqrt{\sum_{j=1}^{p}(x_j-c_j)^2}
\]

Para asignar un punto se calculan las distancias a los centroides y se elige la menor.

### Actualización del centroide

El nuevo centroide es la media componente a componente de los puntos del clúster `C`:

\[
\mu_C=\left(\frac{1}{|C|}\sum_{i\in C}x_{i1},\ldots,\frac{1}{|C|}\sum_{i\in C}x_{ip}\right)
\]

En dos dimensiones, se hace la media de las coordenadas `x` y, por separado, de las coordenadas `y`.

### Inercia

\[
Inercia=\sum_{k=1}^{K}\sum_{x_i\in C_k}||x_i-\mu_k||^2
\]

Es la suma de las distancias **al cuadrado** entre cada punto y el centroide de su grupo. Menor inercia significa grupos más compactos, pero no basta para decidir `k`: la inercia siempre disminuye al aumentar el número de grupos.

## 4. Ejercicio completo de K-means a mano

Puntos: `P(1,1)`, `Q(2,1)`, `R(4,3)`, `S(5,4)`. Se pide `k=2`, con centroides iniciales `C1=(1,1)` y `C2=(5,4)`.

### Paso 1. Asignar los puntos

- `P(1,1)`: está en `C1`, distancia 0.
- `Q(2,1)`: distancia a `C1 = 1`; a `C2 = √18 ≈ 4,24`. Va a `C1`.
- `R(4,3)`: distancia a `C1 = √13 ≈ 3,61`; a `C2 = √2 ≈ 1,41`. Va a `C2`.
- `S(5,4)`: está en `C2`, distancia 0.

Por tanto:

- Grupo 1: `P` y `Q`.
- Grupo 2: `R` y `S`.

### Paso 2. Recalcular centroides

\[
C1'=\left(\frac{1+2}{2},\frac{1+1}{2}\right)=(1,5;1)
\]

\[
C2'=\left(\frac{4+5}{2},\frac{3+4}{2}\right)=(4,5;3,5)
\]

### Paso 3. Comprobar la asignación siguiente

Las asignaciones no cambian: los puntos `P,Q` siguen más cerca de `C1'` y `R,S` de `C2'`. El algoritmo ha convergido para esta partición.

### Paso 4. Calcular la inercia

Se suman las distancias euclídeas **al cuadrado** desde cada punto a su nuevo centroide:

- `P` a `(1,5;1)`: `0,5² = 0,25`.
- `Q` a `(1,5;1)`: `0,5² = 0,25`.
- `R` a `(4,5;3,5)`: `0,5² + 0,5² = 0,50`.
- `S` a `(4,5;3,5)`: `0,5² + 0,5² = 0,50`.

\[
Inercia=0,25+0,25+0,50+0,50=1,5
\]

**Error habitual:** sumar distancias sin elevarlas al cuadrado. La inercia utiliza distancias cuadráticas.

## 5. Escalado antes de clustering

Si una variable representa edad (por ejemplo, de 18 a 80) y otra ingresos (por ejemplo, de 1 000 a 100 000), los ingresos pueden dominar la distancia. Antes de K-means conviene escalar las variables.

Las opciones estudiadas incluyen Z-score y Min-Max. La elección depende de la distribución y del método; lo esencial es que las variables no dominen la distancia solo por utilizar unidades numéricas mayores.

## 6. Elegir el número de grupos: método del codo

Se calcula la inercia para diferentes `k` y se representa frente al número de grupos.

- Al aumentar `k`, la inercia disminuye.
- Se busca el punto donde la reducción deja de ser tan pronunciada: el **codo**.
- No se escoge automáticamente la `k` con menor inercia, porque el mínimo suele favorecer más grupos.

## 7. Coeficiente de silueta

La silueta compara lo bien que encaja un punto en su clúster frente al clúster alternativo más cercano.

\[
s(i)=\frac{b(i)-a(i)}{\max(a(i),b(i))}
\]

- `a(i)`: distancia media del punto a los demás puntos de su propio clúster.
- `b(i)`: menor distancia media del punto a los puntos de otro clúster (el clúster vecino más próximo).

Interpretación:

- Cerca de `+1`: punto bien asignado, más cerca de su propio grupo.
- Cerca de `0`: punto entre grupos o asignación ambigua.
- Negativa: podría estar mejor asignado a otro grupo.

Para escoger `k`, interesa un valor medio de silueta alto, junto con una inercia razonable y grupos interpretables.

### Ejemplo de selección de k

| k | 2 | 3 | 4 | 5 | 6 |
|---:|---:|---:|---:|---:|---:|
| Inercia | 900 | 420 | 360 | 320 | 295 |
| Silueta | 0,48 | 0,66 | 0,52 | 0,45 | 0,39 |

Elegiría `k=3`: la silueta es máxima (0,66) y la inercia presenta un descenso fuerte hasta 3 grupos y mejoras menores después. No elegiría `k=6` solo por tener la inercia más baja.

## 8. Clustering jerárquico

Construye una estructura de grupos en forma de árbol, normalmente representada mediante un **dendrograma**.

- **Aglomerativo:** comienza con cada observación como un grupo y fusiona progresivamente los grupos más próximos.
- **Divisivo:** comienza con todos los datos en un único grupo y lo divide progresivamente.

En el dendrograma, las hojas representan observaciones y la altura de una unión representa la distancia a la que se fusionan los grupos. Un corte horizontal permite obtener un número concreto de clústeres.

## 9. Evaluación interna de clustering

Como no hay etiquetas verdaderas, se utilizan métricas internas y análisis cualitativo:

| Métrica | Qué valora | Qué se busca |
|---|---|---|
| Silueta | Cohesión y separación. | Mayor, idealmente cerca de 1. |
| Davies–Bouldin | Similitud entre clústeres y sus vecinos. | Menor. |
| Calinski–Harabasz | Dispersión entre grupos respecto a la dispersión interna. | Mayor, en términos generales. |

La evaluación cuantitativa debe acompañarse de gráficos y de una interpretación: que los grupos sean compactos no significa automáticamente que sean útiles para el problema.

---

# UNIDAD 6. REDUCCIÓN DE DIMENSIONALIDAD, ASOCIACIÓN Y NAIVE BAYES

## 1. Reducción de dimensionalidad

Cada característica añade una dimensión al espacio en el que se representan los datos. Con muchas variables puede aumentar la redundancia, el ruido, el coste computacional y la dificultad de visualización.

La reducción de dimensionalidad intenta representar los datos con menos dimensiones conservando la información importante.

Puede ayudar a:

- Reducir ruido y redundancia.
- Disminuir el coste computacional.
- Facilitar la visualización.
- Simplificar modelos y, en algunos casos, reducir el riesgo de sobreajuste.

## 2. Selección frente a extracción de características

| Selección (*Feature Selection*) | Extracción (*Feature Extraction*) |
|---|---|
| Conserva algunas variables originales y elimina otras. | Construye variables nuevas a partir de las originales. |
| Las variables conservadas mantienen su significado. | Las nuevas componentes pueden ser difíciles de interpretar por separado. |
| Ejemplos: filtros estadísticos, wrappers, métodos integrados. | Ejemplo: PCA. |

Métodos de selección:

- **Filtro:** utiliza estadísticas como correlación, varianza, chi-cuadrado o ganancia de información.
- **Envolvente (*Wrapper*):** prueba subconjuntos de variables evaluando un modelo; puede ser costoso.
- **Integrado (*Embedded*):** la selección ocurre durante el entrenamiento, por ejemplo Lasso o árboles.

## 3. PCA: Análisis de Componentes Principales

PCA es una técnica lineal de **extracción de características**. Construye nuevas direcciones o componentes que concentran la mayor parte posible de la varianza.

- La primera componente explica la mayor varianza posible.
- Las siguientes explican la mayor cantidad restante, respetando la ortogonalidad entre componentes.
- Las componentes son combinaciones lineales de las variables originales.
- Se conservan las primeras componentes para reducir dimensiones.

Transformación lineal general:

\[
Y=XW
\]

`X` son los datos originales y `W` contiene los pesos que definen las nuevas componentes.

### Flujo de trabajo correcto

1. Preparar las variables y tratar valores ausentes.
2. Separar train, validation y test.
3. Ajustar el escalado con train.
4. Ajustar PCA con train ya escalado.
5. Escoger el número de componentes.
6. Transformar validation y test con los mismos ajustes.

Cuando las variables tienen escalas diferentes, suele ser importante estandarizarlas antes de PCA, para evitar que las de mayor magnitud dominen la varianza.

## 4. Varianza explicada y acumulada

Cada componente tiene una varianza explicada. La varianza acumulada permite saber cuánta información (medida como varianza) retienen las primeras componentes.

\[
VE_k=\frac{\sum_{i=1}^{k}\lambda_i}{\sum_{i=1}^{m}\lambda_i}
\]

- `λᵢ`: varianza explicada por la componente `i` (valor propio asociado).
- `k`: número de componentes conservadas.
- `m`: número total de componentes originales.

En una tabla que ya da proporciones de varianza, basta con sumarlas desde la primera hasta alcanzar el porcentaje solicitado.

**Ejemplo del examen:**

| Componente | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Varianza explicada | 0,55 | 0,25 | 0,10 | 0,06 | 0,04 |
| Acumulada | 0,55 | 0,80 | 0,90 | 0,96 | 1,00 |

Para conservar el 90 % se necesitan **3 componentes** (`0,55 + 0,25 + 0,10 = 0,90`). Se elige el menor número de componentes que alcance el umbral.

El material propone conservar aproximadamente entre el 80 % y el 95 % según el objetivo; superar el 90 % suele retener gran parte de la información.

## 5. Otras técnicas y métricas de reducción

- **t-SNE y UMAP:** métodos no lineales que buscan preservar relaciones de proximidad o estructura local; se usan a menudo para visualizar datos complejos.
- **Error de reconstrucción:** compara datos originales y reconstruidos.

\[
E=||X-\hat{X}||^2
\]

Un error menor indica que la reconstrucción conserva mejor la información original.

- **Trustworthiness:** valora si los vecinos próximos en el espacio reducido también eran vecinos en el espacio original. Varía de 0 a 1; 1 es ideal.
- **Continuity:** valora si los puntos próximos en el espacio original permanecen próximos después de reducir dimensiones.

Una proyección en dos dimensiones facilita la visualización, pero puede perder información. Ver grupos en el gráfico no demuestra por sí solo que existan grupos reales.

## 6. Reglas de asociación

Las reglas de asociación descubren elementos que aparecen juntos en un conjunto de transacciones. No predicen una clase: describen patrones de coocurrencia.

La regla se escribe:

\[
X\Rightarrow Y
\]

- `X`: antecedente (ítem o conjunto de ítems).
- `Y`: consecuente (ítem o conjunto asociado).

Ejemplo: `{Portátil} ⇒ {Ratón}` significa que se estudia con qué frecuencia las compras que incluyen portátil también incluyen ratón.

### Soporte (*support*)

Es la proporción de todas las transacciones que contienen conjuntamente `X` e `Y`.

\[
Support(X\Rightarrow Y)=P(X\cup Y)=\frac{n(\text{transacciones con X e Y})}{N}
\]

### Confianza (*confidence*)

De las transacciones que contienen `X`, qué proporción contiene también `Y`.

\[
Confidence(X\Rightarrow Y)=\frac{Support(X\cup Y)}{Support(X)}=P(Y\mid X)
\]

### Lift

Compara la confianza de la regla con la frecuencia general del consecuente.

\[
Lift(X\Rightarrow Y)=\frac{Confidence(X\Rightarrow Y)}{Support(Y)}
\]

Interpretación:

- `Lift > 1`: asociación positiva; `Y` aparece con `X` más de lo que cabría esperar por su frecuencia general.
- `Lift = 1`: no hay asociación respecto a la independencia.
- `Lift < 1`: asociación negativa; `Y` aparece con `X` menos de lo esperado.

**El lift no demuestra causalidad.** Una asociación no significa que comprar X provoque comprar Y.

## 7. Cómo calcular una regla de asociación

Ejemplo del examen:

- 100 compras en total.
- 20 incluyen portátil.
- 40 incluyen ratón.
- 16 incluyen ambos.

Regla: `{Portátil} ⇒ {Ratón}`.

**Soporte**

\[
Support=\frac{16}{100}=0,16
\]

El 16 % de todas las compras contiene ambos productos.

**Confianza**

\[
Confidence=\frac{16}{20}=0,80
\]

El 80 % de las compras con portátil también incluye ratón.

**Lift**

\[
Lift=\frac{0,80}{40/100}=\frac{0,80}{0,40}=2
\]

El lift es 2: el ratón aparece en compras con portátil el doble de lo que aparece en el conjunto general de compras. Hay asociación positiva, no causalidad.

Una acción comercial posible sería recomendar un ratón al comprar un portátil o probar un pack y comprobar posteriormente si aumentan las ventas.

### Ejemplo de lift menor que 1

De 200 tickets, 60 incluyen café, 50 incluyen té y 10 incluyen ambos:

\[
Support=\frac{10}{200}=0,05
\]

\[
Confidence=\frac{10}{60}\approx0,167
\]

\[
Support(Té)=\frac{50}{200}=0,25
\]

\[
Lift=\frac{0,167}{0,25}\approx0,67
\]

Como el lift es menor que 1, café y té aparecen juntos menos de lo esperado según la frecuencia general del té. No priorizaría una promoción conjunta basándome solo en esta regla.

## 8. Métricas de asociación complementarias

El material también menciona estas medidas. Sus expresiones estándar sirven como ampliación, pero no son las tres métricas principales de los ejercicios resueltos:

**Leverage**

\[
Leverage(X\Rightarrow Y)=Support(X\cap Y)-Support(X)Support(Y)
\]

Compara la frecuencia observada de la coocurrencia con la esperada bajo independencia.

**Conviction**

\[
Conviction(X\Rightarrow Y)=\frac{1-Support(Y)}{1-Confidence(X\Rightarrow Y)}
\]

Mide dependencia direccional; cuando la confianza es 1, la expresión tiende a infinito.

**Cosine** y **Kulczynski** son medidas simétricas que consideran la asociación desde ambas direcciones. Para el tipo de cálculo de los ejercicios resueltos, las tres métricas esenciales siguen siendo **soporte, confianza y lift**.

## 9. Apriori y FP-Growth

### Apriori

Apriori busca conjuntos frecuentes y utiliza la propiedad apriorística:

> Si un conjunto de ítems es frecuente, todos sus subconjuntos también deben ser frecuentes. Si un conjunto no alcanza el soporte mínimo, ninguno de sus superconjuntos podrá alcanzarlo.

Pasos:

1. Calcular soporte de los ítems individuales.
2. Eliminar los que no alcanzan soporte mínimo.
3. Combinar los conjuntos frecuentes para generar candidatos más grandes.
4. Calcular sus soportes y volver a filtrar.
5. Repetir hasta que no haya nuevos conjuntos frecuentes.
6. Generar reglas y filtrarlas por confianza, lift u otras métricas.

Su limitación es que puede generar muchos candidatos y necesitar muchas evaluaciones.

### FP-Growth

FP-Growth comprime las transacciones en un **FP-tree** y extrae patrones frecuentes de forma recursiva. Evita generar explícitamente todos los candidatos de Apriori y puede ser más eficiente en conjuntos grandes.

**Diferencia esencial:** Apriori genera candidatos iterativamente; FP-Growth utiliza una estructura de árbol comprimida.

## 10. Naive Bayes

Naive Bayes es un clasificador probabilístico supervisado basado en el teorema de Bayes. Calcula la probabilidad de una clase dadas las características.

\[
P(y\mid X)=\frac{P(X\mid y)P(y)}{P(X)}
\]

- `P(y|X)`: probabilidad posterior de la clase dadas las características.
- `P(y)`: probabilidad previa o *prior* de la clase.
- `P(X|y)`: verosimilitud de observar esas características si la clase es `y`.
- `P(X)`: evidencia.

### Hipótesis ingenua de independencia

Supone que las características son condicionalmente independientes dada la clase:

\[
P(X\mid y)\approx\prod_{j=1}^{p}P(x_j\mid y)
\]

Se calcula una probabilidad (o una cantidad proporcional a ella) para cada clase y se elige la de mayor valor.

### Variantes

| Variante | Tipo de variables | Ejemplo de uso |
|---|---|---|
| Gaussian Naive Bayes | Continuas | Variables numéricas modeladas con distribución normal por clase. |
| Multinomial Naive Bayes | Conteos/frecuencias | Frecuencia de palabras en documentos. |
| Bernoulli Naive Bayes | Binarias | Presencia o ausencia de una palabra o característica. |

### Suavizado de Laplace

Evita que una probabilidad estimada igual a cero anule todo el producto cuando una característica no aparece en los ejemplos de una clase. Se añaden pequeños conteos, habitualmente `+1`.

**Fórmula de apoyo para el caso discreto:**

\[
P(x=v\mid y=c)=\frac{N_{c,v}+\alpha}{N_c+\alpha K}
\]

- `N(c,v)`: número de veces que aparece el valor `v` en la clase `c`.
- `N(c)`: total de observaciones o conteos de la clase, según el modelo.
- `K`: número de valores posibles.
- `α`: parámetro de suavizado; `α=1` corresponde al suavizado de Laplace.

La hipótesis de independencia puede no cumplirse en datos reales. Gaussian, Multinomial y Bernoulli se eligen según el tipo de variable.

---

# FORMULARIO RÁPIDO PARA EL EXAMEN

## A. Regresión y preprocesamiento

| Qué necesitas | Fórmula |
|---|---|
| Predicción lineal simple | `ŷ = ax + b` |
| Predicción lineal múltiple | `ŷ = a₁x₁ + … + aₚxₚ + b` |
| Residuo | `e = y − ŷ` |
| Error absoluto | `|y − ŷ|` |
| MAE | `Σ|yᵢ − ŷᵢ| / n` |
| MSE | `Σ(yᵢ − ŷᵢ)² / n` |
| RMSE | `√MSE` |
| R² | `1 − SSE/SST` |
| R² ajustado | `1 − (1−R²)(n−1)/(n−k−1)` |
| Min-Max | `(x − mínimo)/(máximo − mínimo)` |
| Z-score | `(x − media)/desviación estándar` |
| IQR | `Q3 − Q1` |
| Límites de outliers | `Q1 − 1,5·IQR`; `Q3 + 1,5·IQR` |
| VIF | `1/(1 − R²ⱼ)` |

## B. Clasificación

| Qué necesitas | Fórmula |
|---|---|
| Accuracy | `(TP + TN)/(TP + TN + FP + FN)` |
| Precision | `TP/(TP + FP)` |
| Recall | `TP/(TP + FN)` |
| F1 | `2·Precision·Recall/(Precision + Recall)` |
| F1 directo | `2TP/(2TP + FP + FN)` |
| Especificidad | `TN/(TN + FP)` |
| Tasa de falsos positivos | `FP/(FP + TN)` |
| Sigmoide | `1/(1 + e⁻ᶻ)` |
| Regresión logística lineal | `z = w·x + b` |
| Entropía | `−Σ pᵢ log₂(pᵢ)` |
| Gini | `1 − Σpᵢ²` |
| Ganancia información | `H(padre) − impureza ponderada de hijos` |
| Hinge loss | `max(0, 1 − yᵢ(w·xᵢ+b))` |

## C. Distancias, clustering y reducción

| Qué necesitas | Fórmula |
|---|---|
| Euclídea | `√Σ(xⱼ − yⱼ)²` |
| Manhattan | `Σ|xⱼ − yⱼ|` |
| Coseno | `(x·y)/(||x||·||y||)` |
| Centroide | Media de las coordenadas de los puntos del grupo |
| Inercia K-means | `Σ grupos Σ puntos ||xᵢ − μₖ||²` |
| Silueta | `(b(i) − a(i))/max(a(i), b(i))` |
| Varianza explicada acumulada | `Σ primeras k λᵢ / Σ todas λᵢ` |
| Error reconstrucción | `||X − X̂||²` |

## D. Reglas de asociación y probabilidad

| Qué necesitas | Fórmula |
|---|---|
| Soporte | `n(X e Y)/N` |
| Confianza | `Support(X e Y)/Support(X)` |
| Lift | `Confidence(X→Y)/Support(Y)` |
| Bayes | `P(y|X)=P(X|y)P(y)/P(X)` |
| Naive Bayes | `P(X|y) ≈ Π P(xⱼ|y)` |

---

# ERRORES FRECUENTES Y CÓMO EVITARLOS

1. **Cambiar el signo del residuo:** utiliza siempre `real − predicho`. Positivo significa infraestimación; negativo, sobreestimación.
2. **Confundir MAE y RMSE:** MAE promedia errores absolutos; RMSE eleva al cuadrado, promedia y hace la raíz.
3. **Olvidar la raíz del RMSE:** sin la raíz estás calculando MSE.
4. **Interpretar R² como accuracy:** R² mide variabilidad explicada en regresión.
5. **Confundir precision y recall:** precision parte de los positivos predichos; recall parte de los positivos reales.
6. **Intercambiar FP y FN:** FP es una falsa alarma; FN es un positivo real que no se detecta.
7. **Usar solo accuracy con clases desbalanceadas:** comprueba cuántos positivos detecta el modelo.
8. **No revisar el umbral:** bajar el umbral suele aumentar recall; subirlo suele favorecer precision.
9. **Escalar con todo el conjunto antes de dividir:** genera fuga de información. Ajusta la transformación solo con train.
10. **Calcular soporte usando solo el antecedente:** el soporte de una regla cuenta las transacciones con `X` e `Y` juntos.
11. **Confundir confianza con lift:** confianza es la proporción de `Y` entre los casos con `X`; lift compara esa confianza con la frecuencia global de `Y`.
12. **Interpretar lift como causalidad:** solo indica asociación estadística.
13. **Calcular centroides sin separar coordenadas:** promedia por separado todas las `x` y todas las `y`.
14. **Calcular inercia sin elevar distancias al cuadrado:** la inercia usa distancias cuadráticas.
15. **Elegir siempre el k con menor inercia:** la inercia disminuye al aumentar `k`; busca el codo y considera silueta.
16. **Sumar mal la varianza explicada de PCA:** acumula desde la primera componente y detente en el menor número que alcance el porcentaje requerido.
17. **Extrapolar sin justificar:** una predicción fuera del rango de entrenamiento puede no ser fiable aunque la ecuación dé un valor.
18. **Dar solo el número:** acompaña el resultado con una interpretación contextual.

---

# PLANTILLAS DE RESPUESTA PARA JUSTIFICAR

Puedes adaptar estas estructuras a las preguntas del examen:

**Predicción y residuo**  
«Sustituyo los valores en la ecuación y obtengo una predicción de ___. El residuo es `real − predicho = ___`; al ser [positivo/negativo], el modelo [infraestima/sobreestima] el valor real».

**Elección de modelo de regresión**  
«Elijo el modelo ___ porque presenta el menor RMSE de test. El modelo ___ muestra [subajuste/sobreajuste] porque ___».

**Elegir una métrica de clasificación**  
«El error más grave es ___ porque en este contexto ___. Por eso priorizaría ___, aunque pueda aumentar ___».

**Clases desbalanceadas**  
«Accuracy no basta porque la clase mayoritaria domina el total de observaciones. El modelo puede acertar casi todos los negativos y no detectar ningún positivo; por eso reviso recall, precision y la matriz de confusión».

**Umbral**  
«Al bajar el umbral se clasifican más casos como positivos y se gana sensibilidad/recall, aunque pueden aumentar las falsas alarmas. Como el coste de ___ es mayor que el de ___, elegiría ___».

**Lift**  
«El lift es ___. Como es [mayor/igual/menor] que 1, existe una asociación [positiva/nula/negativa] entre los elementos. Esto no demuestra causalidad».

**K-means**  
«Asigno cada punto al centroide de menor distancia. Después calculo la media de las coordenadas de cada grupo para actualizar los centroides; repito hasta que las asignaciones dejan de cambiar».

**Elección de k**  
«Elijo `k=___` porque la curva de inercia muestra el codo en ese punto y la silueta es ___. No utilizo únicamente la inercia mínima, porque siempre tiende a disminuir al aumentar `k`».

**PCA**  
«Sumo las varianzas explicadas de las primeras componentes. Se necesitan ___ componentes porque son las mínimas que alcanzan el ___ % acumulado».

---

# QUÉ REPASAR EN LA ÚLTIMA VUELTA

- [ ] Distinguir regresión, clasificación y no supervisado.
- [ ] Interpretar coeficientes de regresión y calcular predicciones.
- [ ] Calcular residuos y explicar su signo.
- [ ] Resolver MAE, MSE, RMSE y R² desde una tabla.
- [ ] Detectar extrapolación, sobreajuste, subajuste y data leakage.
- [ ] Aplicar Min-Max y reconocer Z-score e IQR.
- [ ] Construir una matriz de confusión desde un enunciado.
- [ ] Calcular accuracy, precision, recall y F1.
- [ ] Explicar el efecto de subir o bajar un umbral.
- [ ] Explicar por qué accuracy puede engañar con clases desbalanceadas.
- [ ] Calcular soporte, confianza y lift e interpretar los tres.
- [ ] Hacer una iteración manual de K-means.
- [ ] Recalcular centroides y calcular inercia.
- [ ] Elegir `k` con codo y silueta.
- [ ] Acumular varianza explicada de PCA.
- [ ] Comparar conceptualmente los algoritmos y técnicas de las seis unidades.

---

## Fuentes y alcance

Material elaborado a partir de las seis unidades de Aprendizaje Automático facilitadas en `unit_.zip` y del documento **«Examen resuelto y variantes»**. Se mantiene la terminología y el enfoque del temario. Las fórmulas estándar añadidas para desarrollar conceptos que las unidades describían sin desplegar matemáticamente (por ejemplo, entropía, Gini, Pearson o silueta) se incluyen como apoyo de estudio y no como afirmación de que aparezcan literalmente en los ejemplos de examen.

La hoja de preparación indica que el examen es presencial, sin apuntes ni dispositivos, con calculadora no programable permitida; pide mostrar el procedimiento y justificar las respuestas. Por ello, esta guía prioriza los cálculos manuales y la interpretación, y deja los fragmentos de código de las unidades en segundo plano.
