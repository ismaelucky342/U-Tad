# Ficha del modelo

**Nombre:** CNN de Fashion-MNIST con minorías submuestreadas, entrenada con pesos de clase  
**Versión:** 1.0 · 13 de diciembre de 2026  
**Autor:** Ismael Hernández  
**Uso previsto:** clasificación de imágenes de prendas de 28 × 28 × 1 en las diez clases de Fashion-MNIST, con interés especial en camisa, jersey y abrigo.

## 1. Qué hace el modelo y sobre qué imágenes

Es una red convolucional sencilla: dos bloques de `Conv2D` + `BatchNormalization` + ReLU + `MaxPooling2D`, un aplanado, una capa densa de 96 unidades (con `BatchNormalization`, ReLU y dropout de 0,3) y una salida softmax de diez clases. Recibe una imagen en escala de grises de 28 × 28 × 1 normalizada a [0, 1] y devuelve una probabilidad por clase. La entreno con camisa, jersey y abrigo reducidas al 4 % de sus ejemplos y con pesos de clase inversamente proporcionales a la frecuencia (intervención I1).

El modelo concreto que guardo es `outputs/modelos/I1_pesos_20260101.keras`, la corrida de I1 con mayor F1 macro de validación. Las métricas de la sección 3 son la media de las dos semillas de I1 (20260101 y 20260102).

## 2. Con qué datos

- 54 000 imágenes de entrenamiento y 6 000 de validación, con partición estratificada (semilla 20260201), más 10 000 de test.
- Clases minoritarias: camisa (6), jersey (2) y abrigo (4). En entrenamiento pasan de 5 400 a 216 imágenes cada una y en validación de 600 a 24.
- El test **no** se submuestrea: mantiene 1 000 imágenes por clase.
- Razón entre la clase más frecuente y la menos frecuente: **25:1** en entrenamiento y validación y **1:1** en test.
- Semillas de entrenamiento: 20260101 y 20260102.

## 3. Rendimiento

Modelo recomendado: **I1, pesos de clase** (media de las dos semillas).

| Métrica | Base | I1 (pesos) |
|---|---:|---:|
| Exactitud | 0,8536 | **0,8772** |
| F1 macro | 0,8395 | **0,8711** |
| F1 ponderado | 0,8395 | 0,8711 |
| F1 camisa | 0,4112 | **0,5709** |
| F1 jersey | 0,7354 | **0,7975** |
| F1 abrigo | 0,7394 | **0,7735** |
| Recall medio minoritarias | 0,5717 | **0,6653** |
| Precisión media minoritarias | 0,8080 | 0,7949 |

F1 por clase de I1: camiseta 0,816; pantalón 0,985; jersey 0,797; vestido 0,885; abrigo 0,773; sandalia 0,982; camisa 0,571; zapatilla 0,962; bolso 0,971; botín 0,968.

**Qué métrica mirar.** El F1 macro y, sobre todo, el F1 por clase. La exactitud sola no dice cuál falla: en la base, 0,8536 de exactitud convivía con 0,411 de F1 en camisa. El F1 macro da el mismo peso a las diez clases. El F1 ponderado no aporta nada distinto aquí, porque el test está equilibrado y coincide con el macro.

## 4. Limitaciones conocidas

- **Confusiones principales de la base** (corrida de la semilla 20260102): camisa→camiseta 0,427; jersey→abrigo 0,164; jersey→camiseta 0,141; camisa→abrigo 0,126; abrigo→vestido 0,079. Todas son asimétricas. Tres van hacia clases mayoritarias y dos (camisa→abrigo y jersey→abrigo) entre minoritarias, así que la frecuencia no lo explica todo.
- **Con I1 el error baja en las minoritarias y sube algo en las mayoritarias.** La tasa de error de las minoritarias pasa de 42,8 % a 33,5 % y la de las mayoritarias de 2,6 % a 3,2 % (medias de las dos semillas, calculadas desde `probabilidades.npz`). Aun así, en I1 alrededor del 85 % de los errores sigue tocando una minoritaria.
- **Camisa sigue siendo la clase más débil:** con I1 su recall en test es 0,447 y su F1 0,571.
- **Causas dominantes en los 20 errores más confiados de I1:** detalle perdido 11, confusión de silueta 7 y ambigüedad real 2. Quince de los veinte son camisas. No he visto etiquetas discutibles ni atípicos claros. La clasificación la hice a mano y es subjetiva.
- **Validación pequeña para las minoritarias:** 24 imágenes por clase. La elección de umbral es inestable.
- **Solo dos semillas por configuración.** Una diferencia como la de I1 frente a I2 (0,0136 de F1 macro) no es concluyente.
- **Un solo dataset, una sola resolución y ningún test externo.** No he comprobado que generalice a otras cámaras, prendas o dominios.
- **Confianza no calibrada:** los 20 errores más confiados tenían probabilidades superiores a 0,999.

## 5. Umbral de decisión recomendado

Para camisa frente al resto, con las probabilidades de I1 (semilla 20260101), el umbral que maximiza el F1 en validación es **0,79**. En validación da precisión 0,933 y recall 0,583. En test da precisión 0,902 y recall 0,322 (F1 0,475), peor que el argmax multiclase (F1 0,569). **Recomiendo el argmax por defecto** y no mover el umbral sin una validación mayor o validación cruzada.

Si el escenario de costes prioriza el recall (un falso negativo muy caro, por ejemplo en un cribado), usaría I1 con un umbral bajo (0,05, el más bajo que he probado) solo después de comprobar el coste en falsos positivos: en test da recall 0,703 con precisión 0,559. Si prioriza la precisión (un falso positivo caro), el umbral 0,79 es defendible, pero pierde dos tercios de las camisas.

## 6. Qué vigilar tras el despliegue

- Deriva de la distribución de entrada: resolución, contraste, fondo y tipo de prenda.
- Caída del F1 macro y, sobre todo, del F1 de camisa, jersey y abrigo.
- Fracción de errores que tocan una minoritaria: en la base de la semilla 20260102 es el 89,3 % (tasa de error del 41,2 % frente al 2,3 % de las mayoritarias) y en I1 ronda el 85 %.
- Confusiones camisa→camiseta y abrigo→vestido, que en la base son las que más pesan.
- Calibración y confianza: una probabilidad de 0,999 no garantiza un acierto.
- Cambios de catálogo o de etiquetas; si aparece una categoría nueva, el modelo no la conoce.
- Reentrenar con más ejemplos de las minoritarias si el recall medio de las tres cae por debajo de 0,60 (con I1 es 0,665). Camisa por sí sola ya está por debajo de ese valor (0,447), así que conviene vigilarla por separado.
