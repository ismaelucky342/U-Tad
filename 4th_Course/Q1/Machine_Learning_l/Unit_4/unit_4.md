<!-- Apuntes de estudio sintetizados a partir del material SCORM exportado de Blackboard. -->

# Unidad 4. Modelos de clasificación — Aprendizaje supervisado II

## 1. Qué es la clasificación

La clasificación es una tarea de **aprendizaje supervisado**. El modelo recibe ejemplos etiquetados, aprende la relación entre sus características y una clase conocida, y después asigna clases a nuevas observaciones.

A diferencia de la regresión, que predice un valor continuo, la clasificación predice una categoría. Ejemplos: spam/no spam, especie de una flor o dígito manuscrito.

## 2. Tipos de clasificación

### Clasificación binaria

Solo existen dos clases mutuamente excluyentes: positiva y negativa. “Positiva” es la clase que interesa detectar, no significa necesariamente buena o mala.

Muchos modelos generan una puntuación o probabilidad de pertenencia a la clase positiva. Después se aplica un **umbral** para tomar la decisión final. El valor 0,5 es habitual, pero no siempre es el más apropiado.

- Un umbral menor puede aumentar la detección de positivos (*recall*), aunque también puede incrementar los falsos positivos.
- Un umbral mayor puede reducir falsos positivos, pero dejar más positivos reales sin detectar.

La elección depende del riesgo y del coste de cada tipo de error.

### Clasificación multiclase

Hay más de dos clases posibles, pero cada instancia pertenece a una sola. Ejemplo: clasificar una flor Iris como setosa, versicolor o virginica.

Dos estrategias habituales para abordar problemas multiclase:

- **One-vs-Rest (OvR):** se entrena un clasificador binario por cada clase, distinguiéndola del resto.
- **One-vs-One (OvO):** se entrena un clasificador para cada pareja de clases y se combinan sus resultados.

También hay algoritmos que manejan directamente varias clases, como árboles de decisión o regresión logística multiclase.

### Clasificación multietiqueta

Una misma instancia puede recibir varias etiquetas simultáneamente. Ejemplo: una noticia puede ser de economía, política y sociedad; una imagen puede contener persona, bosque y animal.

Una estrategia sencilla consiste en entrenar un clasificador binario por etiqueta y establecer un umbral para cada una. Si las etiquetas están relacionadas, puede ser necesario preservar esas dependencias; representar todas las combinaciones como clases compuestas puede aumentar mucho el número de clases y la necesidad de datos.

## 3. Evaluación de modelos de clasificación

La evaluación no debe limitarse al porcentaje global de aciertos. En conjuntos desbalanceados, una métrica global puede ocultar que el modelo apenas detecta la clase minoritaria. Además, las métricas dependen del umbral de decisión.

### Matriz de confusión

En clasificación binaria se distinguen cuatro resultados:

| Resultado | Significado |
|---|---|
| **TP — Verdadero positivo** | El caso es positivo y el modelo lo predice positivo |
| **TN — Verdadero negativo** | El caso es negativo y el modelo lo predice negativo |
| **FP — Falso positivo** | El caso es negativo, pero se predice positivo |
| **FN — Falso negativo** | El caso es positivo, pero se predice negativo |

La matriz de confusión permite ver qué tipos de errores comete el clasificador, no solo cuántos aciertos acumula.

### Métricas principales

\[
Accuracy=\frac{TP+TN}{TP+TN+FP+FN}
\]

Proporción total de predicciones correctas.

\[
Precision=\frac{TP}{TP+FP}
\]

De los casos predichos como positivos, qué proporción era realmente positiva. Es importante cuando preocupa marcar falsos positivos.

\[
Recall=\frac{TP}{TP+FN}
\]

De los positivos reales, qué proporción detecta el modelo. Es importante cuando preocupa dejar casos positivos sin detectar.

\[
F1=2\cdot\frac{Precision\cdot Recall}{Precision+Recall}
\]

Media armónica de precision y recall; resume el equilibrio entre ambas.

Otras medidas citadas:

- **ROC/AUC:** analiza la relación entre tasa de verdaderos positivos y tasa de falsos positivos al variar el umbral.
- **Kappa de Cohen:** mide el acuerdo entre predicciones y realidad descontando el acuerdo atribuible al azar.

### Promedios en clasificación multiclase y multietiqueta

- **Macro average:** calcula la métrica por clase y después promedia dando el mismo peso a cada clase.
- **Micro average:** agrega las contribuciones de todas las clases antes de calcular la métrica.
- **Weighted average:** promedia por clase ponderando por el número de ejemplos de cada una.

Estas variantes responden a preguntas diferentes, especialmente cuando las clases están desbalanceadas.

## 4. Regresión logística

Aunque su nombre contiene “regresión”, la **regresión logística es un algoritmo de clasificación**. Parte de una combinación lineal de las características y transforma su resultado mediante la función sigmoide para obtener una probabilidad entre 0 y 1.

\[
z=w\cdot x+b
\]

\[
\sigma(z)=\frac{1}{1+e^{-z}}
\]

La probabilidad obtenida se compara con un umbral para asignar la clase. El umbral puede modificarse según los costes de falsos positivos y falsos negativos.

Es un modelo de transición entre la regresión lineal y la clasificación: conserva una combinación lineal de atributos, pero transforma la salida para interpretarla como probabilidad.

## 5. K-Nearest Neighbors (KNN)

KNN clasifica una instancia nueva observando las **k observaciones más cercanas** en el espacio de características. Es un método basado en instancias o de aprendizaje perezoso (*lazy learning*): conserva los datos de entrenamiento y realiza el trabajo principal en el momento de predecir.

Funcionamiento:

1. Se elige el número de vecinos `k`.
2. Se calcula la distancia entre la nueva instancia y las observaciones de entrenamiento.
3. Se seleccionan los `k` vecinos más cercanos.
4. Se asigna la clase más frecuente entre ellos.

Distancias citadas en el temario:

- **Euclídea:** distancia geométrica habitual.
- **Manhattan:** suma de diferencias absolutas por dimensión.
- **Minkowski:** generaliza distintas métricas de distancia.

La elección de `k` condiciona el resultado: un valor pequeño puede hacer que la decisión sea sensible a observaciones concretas; un valor mayor suaviza la clasificación, aunque puede mezclar regiones con clases distintas. Se puede explorar el valor mediante una curva de error frente a distintos `k` (método del codo).

Como se basa en distancias, el escalado de características es especialmente importante.

## 6. Árboles de decisión

Un árbol de decisión es un modelo supervisado que puede utilizarse tanto para clasificación como para regresión. Su estructura es jerárquica:

- **Raíz:** contiene todos los ejemplos iniciales.
- **Nodos internos:** plantean una prueba sobre una característica.
- **Ramas:** representan los resultados de la prueba.
- **Hojas:** contienen la predicción final.

Para predecir, se comienza en la raíz y se recorren las ramas según los valores de la instancia hasta llegar a una hoja.

### Criterios de partición

El algoritmo busca divisiones que produzcan subconjuntos más homogéneos respecto a la variable objetivo.

- **Entropía:** mide incertidumbre o impureza. Es 0 cuando el nodo contiene una única clase.
- **Ganancia de información:** mide cuánto disminuye la entropía al realizar una división. Se elige la característica que más reduce la incertidumbre.
- **Índice de Gini:** mide impureza; un valor bajo indica mayor pureza. Se busca la división que lo reduzca.

Algoritmos mencionados:

- **ID3:** utiliza ganancia de información basada en entropía y se presenta para variables categóricas.
- **CART:** utilizado en bibliotecas como scikit-learn; emplea Gini como criterio habitual en clasificación y realiza divisiones binarias. También aborda regresión.
- El temario también menciona C4.5 y CHAID.

**Ventaja:** interpretabilidad y poco preprocesamiento; no requieren normalización y pueden manejar variables numéricas y categóricas según el método. **Limitación:** un árbol individual puede sobreajustar si crece demasiado. Controlar la profundidad y otros parámetros ayuda a limitarlo.

## 7. Random Forest

Random Forest es un método de *ensemble learning*: combina muchos árboles de decisión para mejorar la precisión y estabilidad frente a un árbol individual.

Funcionamiento:

1. Se generan muestras aleatorias del conjunto original mediante *bootstrap sampling*.
2. Cada árbol se entrena con una muestra diferente.
3. En cada división se considera un subconjunto aleatorio de características.
4. Cada árbol produce una predicción.
5. En clasificación, la predicción final se obtiene mediante votación mayoritaria.

La aleatoriedad introduce diversidad entre los árboles. La combinación de predicciones reduce la dependencia de un único árbol y ayuda a controlar el sobreajuste.

## 8. Máquinas de Vectores Soporte (SVM)

Las SVM buscan una frontera de decisión que separe las clases maximizando el margen entre esa frontera y los ejemplos más cercanos.

### Hiperplano y vectores soporte

El hiperplano se representa como:

\[
w\cdot x+b=0
\]

Los **vectores soporte** son los puntos más cercanos al hiperplano. Son los que determinan directamente su posición. Un margen amplio favorece la generalización.

### Margen duro y margen blando

- **Margen duro:** presupone que los datos pueden separarse sin errores.
- **Margen blando (*soft margin*):** admite ciertos incumplimientos mediante variables de holgura, lo que permite tratar datos con ruido o no perfectamente separables.

El parámetro **C** controla el equilibrio entre margen amplio y penalización de errores:

- C alto: penaliza mucho las clasificaciones incorrectas y puede producir un margen más estrecho.
- C bajo: tolera más errores para permitir un margen más amplio.

La función de pérdida *hinge* citada en el temario es:

\[
L=\max(0,1-y_i(w\cdot x_i+b))
\]

### Kernels

Cuando los datos no se separan mediante una frontera lineal, el *kernel trick* permite trabajar como si se hubieran transformado a un espacio de mayor dimensión, sin realizar necesariamente esa transformación de forma explícita.

- **Lineal:** producto escalar; apropiado para separaciones aproximadamente lineales.
- **Polinómico:** permite fronteras polinómicas.
- **RBF:** permite fronteras más flexibles; `gamma` controla la forma o alcance de la influencia de los puntos.

Las SVM también se pueden utilizar en regresión, aunque esta unidad se centra en clasificación.

## 9. Comparación rápida de los algoritmos

| Algoritmo | Idea principal | Aspecto a vigilar |
|---|---|---|
| Regresión logística | Probabilidad obtenida a partir de una combinación lineal y sigmoide | Umbral y desequilibrio de clases |
| KNN | Vota entre los vecinos más cercanos | Escalado, distancia y elección de `k` |
| Árbol de decisión | Divide los datos mediante preguntas sucesivas | Sobreajuste por exceso de profundidad |
| Random Forest | Combina muchos árboles aleatorizados | Coste y ajuste de parámetros; interpretación menos directa que un árbol simple |
| SVM | Busca un hiperplano con margen máximo | Escalado, `C`, kernel y `gamma` |

## 10. Implementación en Python

El temario utiliza `scikit-learn` y el conjunto Iris para ilustrar el flujo común: cargar datos, separar características y etiquetas, dividir train/test, crear el estimador, entrenar, predecir y evaluar.

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, classification_report

iris = load_iris()
X, y = iris.data, iris.target
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

print(confusion_matrix(y_test, y_pred))
print(classification_report(y_test, y_pred, target_names=iris.target_names))
```

El patrón es similar para los demás clasificadores, cambiando el estimador y sus hiperparámetros.

## 11. Ideas clave para repasar

- Binaria: dos clases excluyentes; multiclase: más de dos clases y una sola etiqueta por observación; multietiqueta: varias etiquetas simultáneas.
- Accuracy no basta cuando las clases están desbalanceadas o los errores tienen costes distintos.
- Precision se centra en las predicciones positivas; recall, en detectar los positivos reales.
- La regresión logística es clasificación, pese a su nombre.
- KNN decide por proximidad y necesita atender a las escalas.
- Los árboles son interpretables, pero pueden sobreajustar.
- Random Forest combina árboles diversos y vota.
- SVM busca margen máximo; C regula la penalización y el kernel permite fronteras no lineales.

---

*Documento sintetizado a partir del contenido extraído de Blackboard para la asignatura Aprendizaje Automático. Se han eliminado navegación, repeticiones y elementos de interfaz. Los apuntes mantienen el enfoque y la terminología del material original; cuando el extracto no desarrollaba una cuestión, no se ha completado con contenido externo.*
