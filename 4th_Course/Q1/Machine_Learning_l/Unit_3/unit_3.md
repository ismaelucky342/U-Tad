<!-- Apuntes de estudio sintetizados a partir del material SCORM exportado de Blackboard. -->

# Unidad 3. Modelos de regresión — Aprendizaje supervisado I

## 1. Regresión dentro del aprendizaje supervisado

El aprendizaje supervisado utiliza datos etiquetados: cada observación contiene unos atributos de entrada y una salida conocida. El modelo aprende una función que aproxima la relación entre ambos elementos y la aplica a nuevos datos.

La naturaleza de la salida permite distinguir dos tareas:

- **Clasificación:** predice una categoría o clase.
- **Regresión:** predice un valor numérico continuo.

Esta unidad se centra en la regresión lineal simple y múltiple, su ajuste, supuestos, diagnóstico y evaluación.

## 2. Componentes de un problema supervisado

- **Instancia:** observación individual del conjunto de datos.
- **Atributos o features:** variables que describen cada instancia.
- **Etiqueta o target:** valor que queremos predecir.
- **Algoritmo:** procedimiento que ajusta los parámetros a partir de los ejemplos.
- **Modelo:** función entrenada que produce predicciones.

De forma general, se busca una función `f(X) ≈ Y`. El modelo puede representarse como:

\[
\hat{y}=f(x;\theta)
\]

El entrenamiento busca los parámetros `θ` que minimizan el error de predicción según una función de coste.

Los datos no siempre llegan en formato numérico. Por ejemplo, el texto puede transformarse en vectores de características mediante una representación como bolsa de palabras. La calidad de esa representación condiciona el resultado del modelo.

## 3. Regresión lineal simple

La regresión lineal simple utiliza **una variable independiente** `x` para predecir **una variable dependiente** `y` continua. Representa la relación mediante una recta.

\[
y=ax+b+\varepsilon
\]

Donde:

- `y`: variable dependiente que se desea predecir.
- `x`: variable independiente o predictora.
- `a`: pendiente; indica cuánto cambia `y` cuando `x` aumenta una unidad.
- `b`: intercepto; valor esperado de `y` cuando `x = 0`.
- `ε`: error o perturbación que recoge los factores no explicados por el modelo.

En notación habitual de aprendizaje automático se expresa como `ŷ = wx + b`, donde `w` es el peso y `b` el sesgo.

### Interpretación de los coeficientes

- Si `a > 0`, la relación lineal es positiva: al aumentar `x`, `y` tiende a aumentar.
- Si `a < 0`, la relación lineal es negativa: al aumentar `x`, `y` tiende a disminuir.
- Si `a = 0`, no hay relación lineal representada por la recta.
- El intercepto `b` es el valor estimado cuando `x = 0`, aunque ese punto puede no tener sentido práctico en algunos contextos.

Ejemplo del temario: una recta aproximada para relacionar el peso de un automóvil (en miles de kg) con su eficiencia puede ser:

\[
\hat{y}=-4.6x+34
\]

Para `x = 3.2`, la predicción es `ŷ = -4.6 × 3.2 + 34 = 19.28 km/l`. La pendiente negativa representa que, según ese ajuste, un aumento de una unidad en el peso (miles de kg) se asocia a una disminución aproximada de 4.6 km/l.

## 4. Ajuste del modelo: residuos y mínimos cuadrados

Para cada observación, el residuo es la diferencia entre el valor real y el predicho:

\[
e_i=y_i-\hat{y}_i
\]

En aprendizaje automático se habla habitualmente de error y función de pérdida (*loss function*).

### Pérdida L1 y L2

- **L1 / MAE:** utiliza el valor absoluto del error. Penaliza de forma proporcional a su magnitud y es menos sensible a valores extremos.
- **L2 / MSE:** eleva al cuadrado el error. Penaliza de forma más intensa las desviaciones grandes.

La diferencia clave es el cuadrado: un error grande pesa mucho más en L2 que en L1.

### Método de mínimos cuadrados ordinarios (OLS)

El método OLS busca la recta que minimiza la suma de los cuadrados de los residuos:

\[
\min_{a,b}\sum_{i=1}^{n}(y_i-(ax_i+b))^2
\]

La función objetivo evita que los errores positivos y negativos se cancelen y penaliza más los errores grandes. Al dividir la suma por el número de observaciones se obtiene el MSE.

En regresión lineal simple, los parámetros óptimos pueden obtenerse resolviendo el sistema de ecuaciones derivado de la función objetivo. La pendiente se interpreta como el cambio promedio esperado en `y` por cada unidad de `x`.

## 5. Supuestos y limitaciones de la regresión lineal

La validez del modelo depende de ciertos supuestos. El incumplimiento puede producir estimaciones sesgadas, errores mayores o predicciones poco fiables.

1. **Linealidad:** la relación entre predictor y respuesta debe poder representarse mediante una recta. Se inspecciona con gráficos de dispersión y residuos frente a valores ajustados.
2. **Independencia de errores:** los errores de observaciones distintas no deben depender unos de otros. En datos temporales se pueden revisar residuos frente al tiempo y utilizar pruebas como Durbin-Watson.
3. **Homocedasticidad:** la varianza de los residuos debe mantenerse constante a lo largo del rango de predicciones. Un patrón en forma de cono o abanico puede indicar heterocedasticidad.
4. **Normalidad de los residuos:** se espera que los errores sigan una distribución aproximadamente normal con media cero. Puede revisarse mediante histogramas y pruebas como Shapiro-Wilk o Kolmogorov-Smirnov.

La regresión lineal simple también tiene límites estructurales: una recta no representa adecuadamente relaciones claramente no lineales y solo utiliza un predictor.

## 6. Regresión lineal múltiple

La regresión lineal múltiple amplía el modelo simple utilizando **dos o más variables independientes** para predecir una variable dependiente continua.

\[
y=a_1x_1+a_2x_2+\cdots+a_px_p+b+\varepsilon
\]

Cada coeficiente `aⱼ` expresa el cambio esperado en `y` cuando `xⱼ` aumenta una unidad, **manteniendo constantes los demás predictores**. El intercepto representa el valor de `y` cuando todos los predictores valen cero.

En notación matricial:

\[
y=Xa+\varepsilon
\]

La solución de mínimos cuadrados, cuando existe la inversa indicada, se expresa como:

\[
\hat{a}=(X^T X)^{-1}X^T y
\]

La RLM permite incorporar varios factores —por ejemplo, superficie, habitaciones, ubicación y antigüedad para estimar el precio de una vivienda—, pero exige controlar la redundancia entre predictores y el riesgo de sobreajuste.

## 7. Selección de variables y multicolinealidad

### Selección de variables

Incluir predictores irrelevantes o redundantes aumenta la complejidad y puede empeorar la generalización. La selección busca conservar variables que aporten información.

Estrategias presentadas en el temario:

- **Correlación simple:** estudiar la relación entre cada predictor y la variable objetivo. Una correlación marginal baja no significa necesariamente que una variable sea irrelevante si interactúa con otras.
- **Significancia estadística:** revisar los valores p de los coeficientes en un modelo preliminar. El temario cita 0,05 como umbral habitual.
- **Selección paso a paso:** *forward selection* añade predictores; *backward elimination* elimina los menos relevantes. Puede apoyarse en criterios como AIC o BIC.
- **Regularización:** Ridge y Lasso penalizan los coeficientes; Lasso puede llevar algunos a cero.

### Multicolinealidad

Aparece cuando dos o más predictores están fuertemente correlacionados o uno puede aproximarse mediante una combinación lineal de otros. Sus consecuencias son:

- Coeficientes inestables ante pequeños cambios en los datos.
- Menor interpretabilidad del efecto individual de cada variable.
- Errores estándar más elevados y más dificultad para detectar significancia.

Formas de diagnosticarla:

- **Matriz de correlaciones:** valores absolutos cercanos a 1 entre predictores sugieren asociación lineal fuerte.
- **Factor de Inflación de la Varianza (VIF):** para cada predictor se ajusta un modelo auxiliar con los restantes.

\[
VIF_j=\frac{1}{1-R_j^2}
\]

Referencias que utiliza el material:

| VIF | Interpretación orientativa |
|---|---|
| 1 | Sin colinealidad |
| Entre 1 y 5 | Colinealidad moderada |
| Mayor que 5 | Posible problema |
| Mayor que 10 | Problema grave |

Soluciones posibles: eliminar una variable redundante, combinar predictores o aplicar regularización como Ridge o Lasso.

## 8. Diagnóstico de regresión múltiple

Además de los supuestos generales, en regresión múltiple es especialmente importante comprobar la ausencia de multicolinealidad.

| Supuesto | Comprobación citada en el temario |
|---|---|
| Linealidad | Residuos frente a cada predictor |
| Independencia | Residuos frente al tiempo; Durbin-Watson |
| Homocedasticidad | Residuos frente a valores ajustados; Breusch-Pagan |
| Normalidad | Histograma de residuos; Shapiro-Wilk o Kolmogorov-Smirnov |
| Ausencia de multicolinealidad | Correlación entre predictores y VIF |

Un `R²` alto no garantiza que el modelo generalice bien. Añadir predictores puede incrementar el R² del ajuste, pero también aumentar el riesgo de sobreajuste. Por eso se debe evaluar con datos no vistos y, cuando proceda, validación cruzada.

## 9. Métricas para evaluar modelos de regresión

La evaluación debe contemplar tanto el error de predicción como la capacidad explicativa del modelo.

### MAE — Error Absoluto Medio

\[
MAE=\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat{y}_i|
\]

Promedia los errores absolutos. Se expresa en las mismas unidades que la variable objetivo y es menos sensible a errores extremos que MSE/RMSE.

### MSE — Error Cuadrático Medio

\[
MSE=\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2
\]

Penaliza especialmente las desviaciones grandes. Su inconveniente es que se expresa en unidades al cuadrado.

### RMSE — Raíz del Error Cuadrático Medio

\[
RMSE=\sqrt{MSE}
\]

Mantiene la sensibilidad a errores grandes, pero vuelve a expresarse en las unidades originales de la variable objetivo.

### R² — Coeficiente de determinación

\[
R^2=1-\frac{\sum_i(y_i-\hat{y}_i)^2}{\sum_i(y_i-\bar{y})^2}
\]

Indica qué proporción de la variabilidad de la variable dependiente explica el modelo. Un valor cercano a 1 indica mayor capacidad explicativa. Puede ser negativo cuando el modelo rinde peor que utilizar la media como predicción.

### R² ajustado

El R² ajustado introduce una penalización por el número de predictores y el tamaño de la muestra. Su fórmula es:

\[
R^2_{ajustado}=1-(1-R^2)\frac{n-1}{n-k-1}
\]

Donde `k` es el número de variables explicativas y `n` el número de observaciones. Solo aumenta cuando la nueva variable mejora el ajuste más de lo que se esperaría por azar, por lo que resulta útil al comparar modelos con diferente número de predictores y evitar la sobreparametrización.

## 10. Ideas clave para repasar

- Regresión predice valores continuos; clasificación predice categorías.
- En la regresión simple hay un predictor; en la múltiple, varios.
- La pendiente mide el cambio esperado de la variable objetivo por unidad de predictor.
- OLS minimiza la suma de los cuadrados de los residuos.
- MAE es menos sensible a valores extremos; MSE/RMSE penalizan con más fuerza los errores grandes.
- En regresión múltiple, cada coeficiente se interpreta manteniendo constantes los demás predictores.
- La multicolinealidad vuelve inestables y difíciles de interpretar los coeficientes; puede diagnosticarse con correlaciones y VIF.
- Un R² alto no sustituye a la validación con datos no vistos.

---

*Documento sintetizado a partir del contenido extraído de Blackboard para la asignatura Aprendizaje Automático. Se han eliminado navegación, repeticiones y elementos de interfaz. Los apuntes mantienen el enfoque y la terminología del material original; cuando el extracto no desarrollaba una cuestión, no se ha completado con contenido externo.*
