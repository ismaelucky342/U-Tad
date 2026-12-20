<!-- Apuntes de estudio sintetizados a partir del material SCORM exportado de Blackboard. -->

# Unidad 5. Modelos de agrupación — Aprendizaje no supervisado I

## 1. Qué es el aprendizaje no supervisado

El aprendizaje no supervisado trabaja con datos **sin etiquetas** ni una variable objetivo que indique la respuesta correcta. Cada observación se describe mediante sus características y el algoritmo intenta descubrir la estructura interna del conjunto.

A diferencia del aprendizaje supervisado, no se aprende una relación explícita entre entradas y salidas conocidas. La evaluación directa es más difícil y suele combinar métricas internas, análisis visual e interpretación del dominio.

Aplicaciones generales:

- Organizar o segmentar observaciones.
- Explorar datos sin categorías conocidas.
- Detectar similitudes, estructuras o posibles anomalías.
- Preparar datos para técnicas posteriores.

## 2. Conceptos básicos

- **Instancias u observaciones:** unidades individuales del conjunto, por ejemplo, clientes.
- **Atributos o características:** variables que describen cada instancia.
- **Espacio de características:** espacio multidimensional en el que cada observación ocupa una posición.
- **Medida de similitud o distancia:** cuantifica lo parecidas que son dos observaciones.
- **Algoritmo de análisis:** procedimiento que busca agrupaciones o patrones.

Las distancias habituales que presenta el temario son:

- **Euclídea:** distancia geométrica entre puntos; favorece agrupaciones compactas y aproximadamente esféricas.
- **Manhattan:** suma de diferencias absolutas por dimensión y es menos sensible a grandes diferencias aisladas en una característica.
- **Similitud coseno:** puede resultar más adecuada para representaciones como texto, donde interesa la orientación de los vectores.

La escala importa: una característica con valores mucho mayores puede dominar el cálculo de distancia. Por eso suele ser necesario escalar o normalizar los datos antes del clustering.

## 3. Principales tareas no supervisadas

| Tarea | Objetivo | Ejemplo o técnica |
|---|---|---|
| Clustering | Agrupar instancias similares | K-means, clustering jerárquico |
| Reducción de dimensionalidad | Simplificar la representación conservando información | PCA, t-SNE, UMAP |
| Reglas de asociación | Descubrir coocurrencias frecuentes | Apriori, FP-Growth |

Esta unidad profundiza en clustering. La reducción de dimensionalidad y las reglas de asociación se desarrollan en la unidad siguiente.

## 4. Evaluación en aprendizaje no supervisado

Como no hay etiquetas verdaderas, no se puede comparar la agrupación con una respuesta correcta conocida. La evaluación se realiza mediante:

- **Cohesión:** hasta qué punto las observaciones de un clúster son similares entre sí.
- **Separación:** hasta qué punto los clústeres se distinguen entre sí.
- **Métricas internas:** calculadas a partir de la estructura de los datos.
- **Análisis visual e interpretación:** comprobar si los grupos tienen sentido en el contexto.

Un resultado matemáticamente compacto no es necesariamente útil: la utilidad debe interpretarse en función del problema. En segmentación de clientes, por ejemplo, interesa que los grupos representen comportamientos diferenciados.

## 5. Qué es el clustering

El **clustering** o agrupamiento organiza un conjunto de datos en grupos homogéneos. Se busca que:

- Las observaciones de un mismo clúster sean similares.
- Las observaciones de clústeres diferentes sean distintas.

No existe una única agrupación universalmente correcta: distintos algoritmos o parámetros pueden revelar perspectivas distintas del conjunto.

### Tipos de clustering

El temario clasifica los métodos según el criterio de agrupación:

- **Basados en centroides:** representan cada grupo mediante un centro. **K-means** utiliza la media de los puntos del grupo; **K-medoids** utiliza una observación real como representante, por lo que es más robusto frente a valores atípicos.
- **Basados en densidad:** buscan regiones con muchos puntos separadas por zonas menos densas. **DBSCAN** detecta grupos de formas arbitrarias e identifica puntos aislados como ruido, sin exigir fijar previamente el número de clústeres. Depende de parámetros de densidad. **OPTICS** amplía este enfoque para tratar regiones con densidades variables.
- **Basados en conectividad o jerárquicos:** construyen relaciones entre observaciones o grupos mediante fusiones o divisiones sucesivas.
- **Basados en distribuciones:** suponen que los datos proceden de una combinación de modelos probabilísticos. Los **Gaussian Mixture Models (GMM)** representan los grupos mediante distribuciones gaussianas y asignan probabilidades de pertenencia.
- **Difusos (*fuzzy*):** permiten grados de pertenencia a varios grupos. **Fuzzy C-means** es un ejemplo: una observación no queda asignada de forma rígida a un único clúster, sino que recibe un grado de pertenencia a cada uno.

## 6. Flujo de trabajo para clustering

1. **Comprender el problema:** determinar qué estructura se quiere descubrir y cómo se interpretará.
2. **Explorar los datos:** revisar tipos de variables, distribuciones, relaciones y posibles anomalías.
3. **Preparar los datos:** tratar ausencias, codificar categorías y escalar características cuando sea necesario. El temario destaca la normalización Z-score, que resta la media y divide por la desviación estándar para obtener media cero y varianza uno. Cuando la distribución está muy sesgada, puede utilizarse una transformación logarítmica.
4. **Elegir una medida de distancia o similitud:** condiciona qué se entiende por observaciones cercanas.
5. **Seleccionar el algoritmo y sus parámetros:** por ejemplo, el número de clústeres en K-means o el criterio de enlace en clustering jerárquico.
6. **Entrenar o ejecutar el algoritmo:** obtener las asignaciones.
7. **Validar los resultados:** combinar métricas cuantitativas, gráficos y conocimiento del dominio.
8. **Interpretar:** describir qué caracteriza a cada grupo y valorar si la agrupación resulta útil.

## 7. K-means

K-means es un método de particionamiento basado en centroides. Divide los datos en `k` grupos y asigna cada observación al centroide más cercano.

### Funcionamiento

1. Se fija el número de clústeres `k`.
2. Se inicializan `k` centroides. Pueden seleccionarse aleatoriamente o mediante **K-means++**, una estrategia que mejora la inicialización y ayuda a evitar soluciones de baja calidad.
3. **Asignación:** cada observación se asigna al centroide más cercano según la distancia seleccionada.
4. **Actualización:** se recalcula cada centroide como la media de las observaciones asignadas al grupo.
5. Se repiten asignación y actualización hasta que las asignaciones o los centroides dejan de cambiar de forma significativa, o se alcanza el criterio de parada.

El proceso busca reducir la suma de las distancias cuadráticas de cada punto a su centroide (inercia o suma de cuadrados intra-clúster). Como distintas inicializaciones pueden producir particiones diferentes, se recomienda ejecutar el algoritmo varias veces y conservar la solución con menor error intra-clúster.

### Elegir el número de clústeres

`k` debe definirse antes de ejecutar K-means. Puede explorarse comparando la inercia para diferentes valores de `k`: al aumentar el número de grupos, la inercia disminuye. El método del codo busca el punto a partir del cual añadir más grupos produce mejoras cada vez menores.

### Ventajas y limitaciones

**Ventajas:** sencillo, eficiente y adecuado para conjuntos con agrupaciones relativamente compactas.

**Limitaciones:**

- Hay que fijar `k` de antemano.
- El resultado puede depender de la inicialización; K-means++ y varias ejecuciones ayudan a mitigar este problema.
- Es sensible a escalas distintas y a valores atípicos; K-medoids puede ser una alternativa más robusta.
- No detecta bien grupos de forma irregular o densidad heterogénea; DBSCAN o el clustering jerárquico pueden resultar más adecuados.
- Puede funcionar mal con grupos de formas no esféricas, densidades muy diferentes o estructuras complejas.

### Implementación orientativa

```python
from sklearn.cluster import KMeans

model = KMeans(n_clusters=3, random_state=42)
model.fit(X)
labels = model.labels_
centers = model.cluster_centers_
```

El resultado debe visualizarse y evaluarse, no basta con obtener las etiquetas.

## 8. Clustering jerárquico

El clustering jerárquico organiza las observaciones en una estructura de árbol. El resultado suele representarse mediante un **dendrograma**, que muestra en qué orden y a qué distancia se unen o separan los grupos.

Existen dos enfoques:

### Aglomerativo (de abajo hacia arriba)

1. Cada observación comienza como un clúster independiente.
2. Se calculan las distancias entre clústeres.
3. Se fusionan los dos grupos más próximos según el criterio de enlace.
4. Se recalculan las distancias entre los grupos resultantes.
5. Se repite hasta que todos los datos forman un único clúster o se alcanza el nivel deseado.

Es el enfoque jerárquico más habitual.

### Divisivo (de arriba hacia abajo)

1. Se comienza con un único clúster que contiene todos los datos.
2. Se identifica el grupo más heterogéneo y se divide.
3. Se repite la división de forma recursiva.
4. Se detiene al alcanzar el número de grupos o la granularidad deseada.

Es menos habitual. El temario muestra una implementación ilustrativa mediante divisiones recursivas con K-means.

### Criterios de enlace

El criterio de enlace determina cómo se calcula la distancia entre dos clústeres. Condiciona directamente la estructura jerárquica resultante. El temario utiliza el dendrograma para visualizar las fusiones y explorar dónde realizar un corte para obtener un número concreto de grupos.

### Dendrograma

Cada hoja representa una observación. Las ramas muestran cómo se combinan los grupos y la altura de una unión representa la distancia a la que se fusionan. Un corte horizontal permite definir grupos a un determinado nivel de granularidad.

## 9. Validación de resultados

Las métricas internas valoran la cohesión y separación entre clústeres.

- **Coeficiente de silueta:** compara para cada observación la distancia media a su propio clúster con la distancia media al clúster alternativo más cercano. Valores próximos a 1 indican buena asignación; próximos a 0, ambigüedad; negativos, posible asignación incorrecta.
- **Índice de Davies–Bouldin:** compara similitud entre clústeres y sus vecinos; cuanto menor, mejor separación y cohesión según este índice.
- **Índice de Calinski–Harabasz:** relaciona la dispersión entre clústeres con la dispersión interna.

En clustering jerárquico se añade el análisis visual del dendrograma. La validación final debe combinar métricas, inspección gráfica y sentido práctico de los grupos.

## 10. Comparación rápida

| Característica | K-means | Jerárquico |
|---|---|---|
| Enfoque | Particionamiento mediante centroides | Construcción de una jerarquía de grupos |
| Parámetro característico | Número de clústeres `k` | Criterio y nivel de corte del dendrograma |
| Resultado | Asignación a clústeres y centroides | Árbol de fusiones o divisiones |
| Punto fuerte | Simplicidad y eficiencia | Permite observar relaciones a distintos niveles |
| Aspecto a vigilar | Inicialización, escalas y forma de los grupos | Métrica de distancia y criterio de enlace |

## 11. Ideas clave para repasar

- El aprendizaje no supervisado no dispone de etiquetas ni de una respuesta correcta explícita.
- Clustering busca grupos internamente similares y externamente distintos.
- La distancia y el escalado condicionan el resultado.
- K-means alterna asignación al centroide más cercano y actualización de centroides.
- K-means requiere fijar `k` y puede fallar con grupos de forma o densidad complejas.
- El clustering jerárquico puede ser aglomerativo o divisivo y se visualiza con dendrogramas.
- Silueta, Davies–Bouldin y Calinski–Harabasz son métricas internas; deben acompañarse de interpretación.

---

*Documento sintetizado a partir del contenido extraído de Blackboard para la asignatura Aprendizaje Automático. Se han eliminado navegación, repeticiones y elementos de interfaz. Los apuntes mantienen el enfoque y la terminología del material original; cuando el extracto no desarrollaba una cuestión, no se ha completado con contenido externo.*
