<!-- Apuntes de estudio sintetizados a partir del material SCORM exportado de Blackboard. -->

# Unidad 6. Reducción de dimensionalidad y reglas de asociación — Aprendizaje no supervisado II

## 1. Objetivo de la unidad

Esta unidad continúa el estudio del aprendizaje no supervisado. Después del clustering, se abordan dos familias de técnicas complementarias:

- **Reducción de dimensionalidad:** simplifica la representación de los datos conservando la información relevante.
- **Reglas de asociación:** descubre relaciones frecuentes y patrones de coocurrencia.

También se introduce **Naive Bayes**, un clasificador probabilístico basado en el Teorema de Bayes. Aunque pertenece a la clasificación supervisada, se incluye como puente hacia los modelos probabilísticos.

## 2. Alta dimensionalidad

Cada observación puede representarse como un punto en un espacio multidimensional, donde cada variable define una dimensión. Cuando hay muchas características, el espacio se vuelve más complejo y disperso; puede aumentar la redundancia, el ruido y el coste computacional, y resulta difícil visualizar los datos.

La reducción de dimensionalidad transforma o resume los datos en un espacio con menos dimensiones, intentando conservar la información esencial. Puede ayudar a:

- Reducir ruido y redundancia.
- Disminuir el coste computacional.
- Facilitar la visualización e interpretación.
- Reducir la complejidad y, en algunos casos, el riesgo de sobreajuste.

La reducción debe equilibrar simplicidad y representatividad: reducir variables sin perder la estructura importante.

## 3. Fundamentos de reducción de dimensionalidad

Las técnicas buscan identificar qué información es relevante y qué variables aportan contenido repetido o poco útil. El temario destaca tres ideas:

- **Varianza:** mide cuánto se dispersan los valores alrededor de su media. Una varianza muy baja puede indicar que una variable discrimina poco entre observaciones.
- **Correlación:** variables muy correlacionadas pueden contener información redundante.
- **Independencia estadística:** ayuda a comprender qué información aporta cada característica respecto a las demás.

### Transformaciones lineales y no lineales

Una transformación lineal combina las variables originales mediante pesos. El temario la expresa como:

\[
Y=XW
\]

`X` representa los datos originales y `W` la matriz de pesos que define las nuevas componentes.

Las transformaciones no lineales permiten capturar estructuras más complejas, como relaciones que no pueden representarse mediante combinaciones lineales.

El material menciona como técnicas lineales PCA y como técnicas no lineales t-SNE y UMAP. Estas últimas buscan preservar relaciones de proximidad o estructura local al proyectar los datos.

## 4. Selección y extracción de características

Existen dos enfoques principales.

### Selección de características (*Feature Selection*)

Conserva un subconjunto de las variables originales y elimina las redundantes o irrelevantes. Las variables mantienen su significado, lo que facilita la interpretación.

Tipos de métodos:

- **Filtro (*Filter*):** evalúa variables mediante estadísticas como correlación, varianza, chi-cuadrado o ganancia de información. Suele ser rápido, pero puede no detectar interacciones complejas.
- **Envolvente (*Wrapper*):** prueba distintas combinaciones utilizando un modelo predictivo como criterio. Puede ofrecer buenos resultados, pero implica más coste computacional. Ejemplos: selección hacia adelante y eliminación hacia atrás.
- **Integrado (*Embedded*):** la selección se realiza dentro del propio entrenamiento. El temario cita Lasso (L1), árboles de decisión y Random Forest.

### Extracción de características (*Feature Extraction*)

Transforma las variables originales en un conjunto nuevo de características combinadas o derivadas. Las dimensiones resultantes ya no tienen por qué corresponder directamente a variables originales.

Ejemplo: PCA crea componentes principales como combinaciones lineales de las variables iniciales.

La extracción también aparece en visión por computador, donde se resumen imágenes mediante características visuales, y en procesamiento del lenguaje natural, donde se utilizan representaciones como TF-IDF o *word embeddings*.

## 5. Análisis de Componentes Principales (PCA)

PCA (*Principal Component Analysis*) es una técnica lineal de extracción de características. Busca nuevas direcciones —componentes principales— que concentren la mayor parte de la varianza de los datos.

Ideas fundamentales:

1. Se parte de variables originales que pueden estar correlacionadas.
2. Se analizan las relaciones y la variabilidad de los datos.
3. Se encuentran nuevas direcciones o componentes que resumen la información.
4. Las componentes se ordenan según la cantidad de varianza que explican.
5. Se conservan las primeras componentes para representar los datos con menos dimensiones.

Las componentes principales son combinaciones lineales de las variables originales y forman nuevos ejes de representación. El primer componente explica la mayor varianza posible; los siguientes explican la mayor cantidad restante, respetando la ortogonalidad entre componentes.

### Flujo de trabajo PCA

1. Preparar los datos y seleccionar las variables numéricas.
2. Estandarizar las variables cuando sus escalas sean diferentes.
3. Ajustar PCA sobre los datos de entrenamiento.
4. Elegir el número de componentes según la varianza explicada que se quiera conservar.
5. Transformar los datos al nuevo espacio.
6. Visualizar en dos componentes o utilizar las componentes como entrada de otro modelo.

El temario muestra un ejemplo en Python que reduce tres variables (altura, peso y edad) a dos componentes, representa la proyección y utiliza las componentes en un modelo posterior.

```python
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_train)

pca = PCA(n_components=2)
X_train_pca = pca.fit_transform(X_scaled)
```



## 6. Visualización y evaluación de la reducción

Reducir a dos dimensiones permite representar observaciones en un gráfico y explorar agrupaciones, separaciones o anomalías. No obstante, la proyección puede perder parte de la información original.

La evaluación debe valorar:

- Cuánta varianza se conserva, especialmente en PCA.
- Si la estructura o las relaciones relevantes se mantienen.
- Si la proyección es interpretable y útil para el objetivo.
- Si el modelo posterior mantiene un rendimiento adecuado cuando se utilizan las variables reducidas.

### Métricas de evaluación

**Varianza explicada acumulada (PCA):** cada componente tiene un valor propio `λᵢ`, que indica la varianza explicada en esa dirección. La proporción explicada por los `k` primeros componentes es:

\[
VE_k=\frac{\sum_{i=1}^{k}\lambda_i}{\sum_{i=1}^{m}\lambda_i}
\]

`m` es el número de dimensiones originales. El temario propone elegir el menor número de componentes que conserve aproximadamente entre el 80 % y el 95 % de la varianza; superar el 90 % suele indicar que se retiene gran parte de la información original.

**Error de reconstrucción:** compara los datos originales con los reconstruidos desde el espacio reducido:

\[
E=\|X-\hat{X}\|^2
\]

Un error bajo indica que se conserva buena parte de la estructura original; un error alto sugiere que se ha perdido información significativa.

**Trustworthiness (fiabilidad):** se utiliza en métodos no lineales como t-SNE o UMAP. Mide hasta qué punto los vecinos más cercanos en el espacio reducido también eran vecinos en el espacio original. Varía entre 0 y 1; 1 es el valor ideal.

**Continuity (continuidad):** mide si los puntos que estaban próximos en el espacio original permanecen próximos después de la reducción. Junto con la fiabilidad permite valorar la conservación de las relaciones de vecindad.

La visualización es una ayuda exploratoria, no una prueba automática de que los grupos encontrados sean reales. Una proyección bidimensional puede ocultar parte de la información y las distancias que se observan en el plano no tienen por qué reflejar exactamente las del espacio original.

## 7. Reglas de asociación

Las reglas de asociación descubren elementos que aparecen juntos con frecuencia dentro de un conjunto de transacciones. No buscan predecir una etiqueta, sino describir patrones de coocurrencia.

Una regla tiene la forma:

\[
X\Rightarrow Y
\]

- `X`: antecedente (conjunto de ítems presentes).
- `Y`: consecuente (ítem o conjunto asociado).

Ejemplo: `{Leche, Pañales} ⇒ {Cerveza}`. Se interpreta como una asociación observada entre transacciones que contienen leche y pañales y la presencia de cerveza.

### Métricas de evaluación

**Soporte (*support*)**: proporción de transacciones que contienen el conjunto de ítems considerado.

\[
Support(X\Rightarrow Y)=P(X\cup Y)
\]

**Confianza (*confidence*)**: proporción de transacciones con el antecedente que también contienen el consecuente.

\[
Confidence(X\Rightarrow Y)=\frac{Support(X\cup Y)}{Support(X)}
\]

**Lift**: compara la confianza de la regla con la frecuencia general del consecuente.

\[
Lift(X\Rightarrow Y)=\frac{Confidence(X\Rightarrow Y)}{Support(Y)}
\]

Interpretación habitual:

- `Lift > 1`: asociación positiva; X e Y aparecen juntos más de lo esperado bajo independencia.
- `Lift = 1`: no se observa asociación respecto a la independencia.
- `Lift < 1`: asociación negativa.

Ejemplo del temario para `{Leche, Pañales} ⇒ {Cerveza}`:

- Soporte = `2/5 = 0,4`.
- Confianza = `2/3 ≈ 0,67`.
- Lift = `0,67/0,6 ≈ 1,11`.

El lift mayor que 1 indica una asociación positiva.

### Evaluar la utilidad de las reglas

No basta con que una regla tenga valores altos. También debe ser relevante y tener sentido en el dominio.

- Un soporte demasiado alto puede producir reglas triviales.
- Un soporte demasiado bajo puede generar asociaciones poco representativas.
- Una confianza alta con lift cercano a 1 no implica necesariamente una relación interesante.

El temario menciona métricas complementarias:

- **Conviction:** mide dependencia direccional de la regla.
- **Leverage:** compara la frecuencia observada con la esperada bajo independencia.
- **Kulczynski y Cosine:** medidas simétricas que valoran la asociación en ambas direcciones.

La evaluación puede incluir gráficos de soporte frente a confianza coloreados por lift, mapas de calor y grafos de asociación. La interpretación experta es necesaria para distinguir patrones útiles de coincidencias sin valor práctico.

## 8. Algoritmos para generar reglas

### Apriori

Apriori busca conjuntos frecuentes de ítems y se apoya en la **propiedad apriorística**:

> Si un conjunto de ítems es frecuente, todos sus subconjuntos también lo son. Si un conjunto no alcanza el soporte mínimo, ninguno de sus superconjuntos podrá alcanzarlo.

Funcionamiento:

1. Calcular el soporte de los conjuntos de un solo ítem.
2. Eliminar los que no alcanzan el soporte mínimo.
3. Combinar los conjuntos frecuentes para generar candidatos de mayor tamaño.
4. Calcular su soporte y volver a filtrar.
5. Repetir hasta que no se generen nuevos conjuntos frecuentes.
6. A partir de ellos, generar reglas y filtrar por confianza, lift u otras métricas.

Su limitación principal es que puede requerir muchas evaluaciones de candidatos y accesos a los datos en conjuntos grandes.

### FP-Growth

FP-Growth evita generar explícitamente todos los candidatos posibles. Primero comprime las transacciones en un **FP-tree** (árbol de patrones frecuentes), compartiendo ramas comunes; después extrae patrones frecuentes de forma recursiva.

El objetivo es reducir el coste de búsqueda cuando hay muchos ítems o transacciones. En términos generales, Apriori genera candidatos iterativamente, mientras que FP-Growth utiliza una estructura comprimida para crecer patrones.

### Ejemplo en Python con mlxtend

```python
import pandas as pd
from mlxtend.preprocessing import TransactionEncoder
from mlxtend.frequent_patterns import apriori, association_rules

transactions = [
    ['Pan', 'Leche'],
    ['Pan', 'Pañales', 'Cerveza', 'Huevos'],
    ['Leche', 'Pañales', 'Cerveza', 'Refresco'],
    ['Pan', 'Leche', 'Pañales', 'Cerveza'],
    ['Pan', 'Leche', 'Pañales', 'Refresco']
]

encoder = TransactionEncoder()
encoded = encoder.fit(transactions).transform(transactions)
df = pd.DataFrame(encoded, columns=encoder.columns_)

frequent = apriori(df, min_support=0.3, use_colnames=True)
rules = association_rules(frequent, metric='confidence', min_threshold=0.6)
```

Las transacciones deben convertirse a una matriz binaria (*one-hot*) antes de aplicar Apriori.

## 9. Naive Bayes

Naive Bayes es un clasificador probabilístico basado en el **Teorema de Bayes**. Estima la probabilidad posterior de cada clase dadas las características de una observación.

\[
P(y\mid X)=\frac{P(X\mid y)P(y)}{P(X)}
\]

Donde:

- `P(y|X)`: probabilidad posterior de la clase dadas las características.
- `P(y)`: probabilidad previa (*prior*) de la clase.
- `P(X|y)`: verosimilitud de observar las características si la clase es y.
- `P(X)`: evidencia.

### Hipótesis ingenua

Calcular la probabilidad conjunta de todas las características puede resultar costoso. Naive Bayes simplifica el cálculo suponiendo que las características son **condicionalmente independientes dada la clase**:

\[
P(X\mid y)\approx\prod_i P(x_i\mid y)
\]

Para clasificar se calcula la probabilidad posterior (o una expresión proporcional a ella) para cada clase y se elige la de mayor valor.

### Variantes

| Variante | Tipo de característica | Supuesto o uso |
|---|---|---|
| **Gaussian Naive Bayes** | Continua | Cada característica sigue una distribución normal condicionada a la clase |
| **Multinomial Naive Bayes** | Discreta o conteos | Frecuencias de palabras en documentos |
| **Bernoulli Naive Bayes** | Binaria | Presencia o ausencia de una característica |

### Suavizado de Laplace

Si una característica no aparece en los ejemplos de una clase, su probabilidad estimada podría ser cero y anular el producto. El suavizado de Laplace añade pequeños conteos (por ejemplo, +1) para evitar probabilidades nulas.

### Ventajas y limitaciones

**Ventajas:** sencillez conceptual, rapidez, pocos parámetros y buen comportamiento en espacios de alta dimensión, especialmente en clasificación de texto.

**Limitaciones:** la independencia condicional puede no cumplirse; GaussianNB supone normalidad de las variables continuas; Multinomial y Bernoulli requieren una representación adecuada de conteos o presencia/ausencia.

Se puede utilizar como modelo de referencia rápido y compararlo con modelos más complejos cuando existan datos y recursos suficientes.

## 10. Ideas clave para repasar

- Reducción de dimensionalidad intenta conservar información importante usando menos variables.
- Selección conserva variables originales; extracción genera nuevas características.
- PCA crea componentes lineales ordenadas por la varianza que explican.
- Soporte mide frecuencia; confianza mide la proporción de Y entre los casos con X; lift compara esa confianza con la frecuencia de Y.
- Apriori usa la propiedad de que los subconjuntos de un conjunto frecuente también deben ser frecuentes.
- FP-Growth utiliza un FP-tree comprimido para no generar todos los candidatos explícitamente.
- Naive Bayes aplica Bayes y supone independencia condicional entre características dada la clase.
- Gaussian, Multinomial y Bernoulli se adaptan a tipos distintos de variables.

---

*Documento sintetizado a partir del contenido extraído de Blackboard para la asignatura Aprendizaje Automático. Se han eliminado navegación, repeticiones y elementos de interfaz. Los apuntes mantienen el enfoque y la terminología del material original; cuando el extracto no desarrollaba una cuestión, no se ha completado con contenido externo.*
