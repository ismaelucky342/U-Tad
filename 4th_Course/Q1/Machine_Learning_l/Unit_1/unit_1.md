<!-- Apuntes de estudio sintetizados a partir del material SCORM exportado de Blackboard. -->

# Unidad 1. Introducción al Aprendizaje Automático

## 1. Qué es el aprendizaje automático

El **aprendizaje automático** (*Machine Learning*, ML) es una rama de la inteligencia artificial que desarrolla sistemas capaces de aprender patrones a partir de datos y mejorar su rendimiento en tareas concretas sin tener que programar explícitamente todas las reglas para cada situación.

La idea central es construir un **modelo** que identifique relaciones presentes en los datos y pueda utilizarlas para realizar predicciones o tomar decisiones sobre observaciones nuevas. Su funcionamiento depende de la experiencia disponible, de la representación de los datos y de la forma de evaluar el resultado.

La expansión del Big Data —grandes volúmenes de datos generados a gran velocidad y en formatos variados— ha impulsado este campo. El aprendizaje automático se aplica, entre otros ámbitos, a salud, finanzas, logística, entretenimiento y educación.

### Programación tradicional frente a aprendizaje automático

| Enfoque | Información que recibe | Resultado |
|---|---|---|
| Programación tradicional | Datos + reglas definidas por una persona | Resultado calculado siguiendo esas reglas |
| Aprendizaje automático | Datos + ejemplos o resultados conocidos | Reglas aprendidas que forman un modelo |

La diferencia no consiste en que el sistema deje de utilizar reglas matemáticas, sino en que estas se ajustan a partir de ejemplos en lugar de escribirse una por una para cada caso.

### Definición formal de Mitchell

Tom M. Mitchell (1997) define el aprendizaje de un programa mediante tres elementos:

- **T (tarea):** aquello que debe realizar el sistema.
- **E (experiencia):** los datos o ejemplos utilizados para aprender.
- **P (rendimiento):** la medida que permite comprobar si mejora.

Un programa aprende de la experiencia E respecto a una tarea T y una medida P cuando su rendimiento en T, medido por P, mejora con E.

Ejemplo: si la tarea es clasificar imágenes de animales, la experiencia son imágenes etiquetadas como perro, gato, etc., y la medida de rendimiento puede ser el *accuracy* de la clasificación.

## 2. Breve contexto histórico

- **Ada Augusta Byron (1843):** reflexionó sobre los límites de las máquinas analíticas, que ejecutaban las instrucciones que se les proporcionaban.
- **Alan Turing (1936):** formuló el concepto de máquina universal, una base teórica de la informática moderna.
- **Arthur Samuel (1952):** desarrolló un programa de damas que mejoraba jugando contra sí mismo.
- **Arthur Samuel (1959):** describió el aprendizaje automático como el campo que permite a los ordenadores aprender sin ser programados explícitamente para cada situación.
- **Tom M. Mitchell (1997):** formuló la definición basada en tarea, experiencia y medida de rendimiento.

Las máquinas no aprenden del mismo modo que las personas: ajustan su comportamiento a partir de datos y experiencia para mejorar en tareas específicas.

## 3. Tipos de aprendizaje automático

La clasificación depende principalmente de si existen etiquetas y de cómo recibe retroalimentación el modelo.

### Aprendizaje supervisado

El modelo aprende con un conjunto de datos **etiquetado**. Cada instancia tiene unos atributos de entrada y una salida conocida. El objetivo es aprender una función que relacione ambos elementos y generalice a nuevos ejemplos.

Sus dos tareas principales son:

- **Clasificación:** la salida es una categoría discreta. Ejemplo: decidir si un correo es spam o no.
- **Regresión:** la salida es un valor numérico continuo. Ejemplo: estimar el precio de una vivienda.

### Aprendizaje no supervisado

Trabaja con datos **sin etiquetas** ni una variable objetivo conocida. El modelo busca estructuras, similitudes y patrones internos. Entre sus tareas destacan:

- **Clustering:** agrupar observaciones similares.
- **Reducción de dimensionalidad:** representar los datos con menos variables conservando información relevante.
- **Reglas de asociación:** descubrir elementos o eventos que aparecen juntos con frecuencia.

Es útil cuando etiquetar es costoso o cuando todavía no se conoce la estructura de los datos. Su evaluación es más difícil porque no existe una respuesta correcta de referencia.

### Aprendizaje semi-supervisado

Combina datos etiquetados y no etiquetados. El modelo utiliza los ejemplos etiquetados como base y aprovecha la estructura de los datos restantes para ampliar lo aprendido. Es útil cuando obtener etiquetas requiere tiempo o conocimiento experto, como ocurre con imágenes médicas o documentos legales.

Técnicas citadas en el temario: propagación de etiquetas, autoencoders o modelos generativos y modelos híbridos que combinan objetivos supervisados y no supervisados.

**Ventaja:** reduce la dependencia del etiquetado manual. **Limitación:** si las pocas etiquetas disponibles no representan bien todas las clases, el modelo puede extender patrones incorrectos; además, la implementación puede ser más compleja.

### Aprendizaje por refuerzo

Un **agente** aprende interactuando con un entorno. Realiza acciones y recibe recompensas o penalizaciones. Su objetivo es aprender una estrategia que maximice la recompensa acumulada a largo plazo.

Elementos fundamentales:

- **Estado:** situación actual del entorno.
- **Acción:** decisión que toma el agente.
- **Recompensa:** retroalimentación que recibe tras actuar.

Ejemplos: un agente que aprende a jugar al ajedrez o un robot que aprende a desplazarse evitando obstáculos. Puede ser lento o costoso porque requiere muchas interacciones y pruebas.

## 4. Elementos de una solución de aprendizaje automático

Toda solución se apoya en tres componentes relacionados:

1. **Datos:** observaciones sobre las que se aprende.
2. **Ingeniería de atributos (*feature engineering*):** selección, construcción y transformación de las características que describen cada observación.
3. **Modelo:** representación matemática entrenada que se utilizará para predecir.

Es importante distinguir **algoritmo** y **modelo**:

- El algoritmo es el procedimiento que determina cómo se aprende a partir de los datos.
- El modelo es el resultado de aplicar ese algoritmo a unos datos concretos; contiene los parámetros ya ajustados y puede generar predicciones.

El modelo no puede compensar indefinidamente unos datos deficientes o una representación inadecuada. La calidad depende del equilibrio entre los tres componentes.

## 5. Etapas de un proyecto de ML

El desarrollo no consiste únicamente en escoger un algoritmo. Es un ciclo iterativo en el que se revisan etapas anteriores cuando los resultados no son satisfactorios.

1. **Definir el problema:** concretar qué se quiere predecir o descubrir y qué significa que la solución sea útil.
2. **Adquirir datos:** recopilar información desde sensores, bases de datos, APIs, ficheros, plataformas abiertas o *web scraping*.
3. **Preprocesar:** limpiar y transformar los datos. Incluye tratar valores ausentes, codificar variables categóricas, escalar y normalizar.
4. **Visualizar y explorar:** estudiar distribuciones, relaciones, valores atípicos, sesgos y posibles errores.
5. **Elegir y entrenar el algoritmo:** ajustar los parámetros del modelo utilizando los datos de entrenamiento.
6. **Validar y evaluar:** comprobar el comportamiento con datos no utilizados para ajustar el modelo y utilizar métricas apropiadas.
7. **Ajustar y comparar:** revisar atributos, hiperparámetros y alternativas cuando el rendimiento no sea adecuado.
8. **Desplegar:** utilizar el modelo en el contexto para el que fue diseñado y vigilar su comportamiento.

### Calidad y representatividad de los datos

No basta con acumular datos. Hay que revisar su calidad, cantidad, estructura y relevancia. Los problemas habituales incluyen errores, ruido, sesgos, formatos inconsistentes y muestras que no representan el escenario real.

La naturaleza de los datos condiciona las decisiones posteriores. Por ejemplo, con pocas muestras puede ser preferible un modelo sencillo o utilizar regularización; si hay muchas variables y pocos ejemplos puede ser necesario seleccionar atributos o reducir dimensiones; y para texto o series temporales se necesitan representaciones y técnicas adecuadas a su estructura.

### Entrenamiento, validación y prueba

- **Entrenamiento:** datos utilizados para ajustar los parámetros del modelo.
- **Validación:** datos utilizados durante el desarrollo para comparar alternativas y ajustar hiperparámetros.
- **Test o prueba:** conjunto reservado para una evaluación final con datos que el modelo no ha utilizado durante el desarrollo.

También se utilizan procedimientos como *hold-out*, validación cruzada (*cross-validation*) y *bootstrapping*. La validación cruzada permite repetir el entrenamiento y la evaluación sobre distintas particiones, proporcionando una estimación más robusta cuando hay pocos datos.

### Sobreajuste y subajuste

- **Sobreajuste (*overfitting*):** el modelo se adapta demasiado a los ejemplos de entrenamiento, incluidos ruido o particularidades accidentales, y empeora con datos nuevos.
- **Subajuste (*underfitting*):** el modelo es demasiado simple o no está suficientemente ajustado para captar la relación presente en los datos.

La evaluación con datos no vistos permite detectar si el rendimiento de entrenamiento refleja realmente la capacidad de generalización.

## 6. Métricas básicas de rendimiento

La métrica debe elegirse según el tipo de problema y el coste de los errores.

### Clasificación

- **Accuracy:** proporción total de predicciones correctas.
- **Precision:** de los casos predichos como positivos, cuántos lo son realmente.
- **Recall:** de los positivos reales, cuántos detecta el modelo.
- **F1-score:** equilibrio entre precision y recall.
- **Matriz de confusión:** tabla que compara clases reales y predichas para localizar aciertos y errores.
- **ROC/AUC:** permite estudiar la relación entre verdaderos positivos y falsos positivos para distintos umbrales en clasificación binaria.
- **Kappa de Cohen:** mide el acuerdo entre predicción y realidad corrigiendo el acuerdo atribuible al azar.

### Regresión

| Métrica | Qué mide | Lectura general |
|---|---|---|
| MAE | Media de errores absolutos | Error medio en la unidad original; menos sensible a extremos que MSE |
| MSE | Media de errores al cuadrado | Penaliza especialmente los errores grandes |
| RMSE | Raíz del MSE | Mantiene la penalización de errores grandes y vuelve a la unidad original |
| R² | Proporción de variabilidad explicada | Cuanto más cerca de 1, mayor capacidad explicativa; puede ser negativo si el modelo es peor que predecir la media |

### Elegir una métrica y un modelo

No existe un algoritmo universalmente mejor. La elección depende del objetivo, los datos, el desequilibrio entre clases y las consecuencias de cada error.

- En diagnóstico médico puede ser prioritario reducir falsos negativos y aumentar el *recall*.
- En sistemas donde importa no marcar casos incorrectamente como positivos puede priorizarse la *precision*.
- En regresión, RMSE penaliza más los errores grandes; MAE es más robusto frente a valores extremos.

Conviene utilizar varias métricas en paralelo. Un *accuracy* elevado puede ocultar un *recall* bajo, y un error de entrenamiento reducido junto a un error de test alto puede indicar sobreajuste.

## 7. Ideas clave para repasar

- ML aprende patrones a partir de la experiencia; la definición de Mitchell se articula mediante T, E y P.
- Supervisado utiliza etiquetas; no supervisado busca estructura; semi-supervisado combina ambos tipos de datos; refuerzo aprende mediante recompensas.
- Algoritmo y modelo no son lo mismo.
- La calidad de los datos y su preprocesamiento condicionan el rendimiento final.
- Entrenamiento, validación y test cumplen funciones diferentes.
- La evaluación debe medir generalización, no solo el ajuste sobre los datos conocidos.
- La métrica se escoge según el problema y el coste de los errores.

---

*Documento sintetizado a partir del contenido extraído de Blackboard para la asignatura Aprendizaje Automático. Se han eliminado navegación, repeticiones y elementos de interfaz. Los apuntes mantienen el enfoque y la terminología del material original; cuando el extracto no desarrollaba una cuestión, no se ha completado con contenido externo.*
