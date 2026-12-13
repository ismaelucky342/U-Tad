# Ficha del modelo

**Nombre:** CNN de Fashion-MNIST con minorías submuestreadas  
**Versión:** 1.0 · 13 de diciembre de 2026  
**Autor:** Ismael Hernández  
**Uso previsto:** clasificación de imágenes 28 × 28 × 1 de prendas en las diez clases de Fashion-MNIST, con interés especial en camisa, jersey y abrigo.

## 1. Qué hace el modelo y sobre qué imágenes

Es una red convolucional sencilla: dos bloques de `Conv2D` + `BatchNormalization` + ReLU + `MaxPooling2D`, aplanado, una capa densa de 96 unidades con dropout 0,3 y una salida softmax de diez clases. Recibe una imagen en escala de grises de 28 × 28 × 1 normalizada a [0, 1] y devuelve una probabilidad por clase. Se ha entrenado con las tres clases minoritarias (camisa, jersey y abrigo) reducidas al 4 % de sus ejemplos.

## 2. Con qué datos

- 54 000 imágenes de entrenamiento, 6 000 de validación y 10 000 de test, con partición estratificada (semilla 20260201).
- Clases minoritarias: camisa (6), jersey (2) y abrigo (4). En entrenamiento pasan de 5 400 a 216 cada una; en validación, de 600 a 24.
- El test **no** se submuestrea: mantiene 1 000 imágenes por clase.
- Razón entre la clase más frecuente y la menos frecuente: **25:1** en entrenamiento y validación; **1:1** en test.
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

**Qué métrica mirar.** El F1 macro y el F1 por clase, no la exactitud. La exactitud global puede ser alta aunque una clase esté rota: en la base, 0,8536 de exactitud convivía con 0,411 de F1 en camisa. El F1 macro da el mismo peso a las diez clases y el F1 por clase dice cuál falla. El F1 ponderado no aporta aquí: como el test está equilibrado, coincide numéricamente con el macro.

## 4. Limitaciones conocidas

- **Confusiones principales de la base:** camisa→camiseta 0,427; jersey→abrigo 0,164; jersey→camiseta 0,141; camisa→abrigo 0,126; abrigo→vestido 0,079. Todas son asimétricas y apuntan hacia clases con más apoyo.
- **Causas dominantes en los 20 errores más confiados:** detalle perdido 11, confusión de silueta 7 y ambigüedad real 2. No hay etiquetas discutibles ni atípicos claros.
- **Validación pequeña para las minoritarias:** 24 imágenes por clase. La elección de umbral es inestable.
- **Un solo dataset, una sola resolución y ningún test externo.** La generalización a otras cámaras, prendas o dominios no está demostrada.
- **Confianza no calibrada:** los 20 errores más confiados tenían probabilidades superiores a 0,999.

## 5. Umbral de decisión recomendado

Para camisa frente al resto, el umbral que maximiza F1 en validación es **0,79**. En validación da precisión 0,933 y recall 0,583; en test, precisión 0,902 y recall 0,322 (F1 0,475), peor que el argmax multiclase (F1 0,569). **Recomiendo el argmax por defecto** y no mover el umbral sin una validación mayor o validación cruzada. Si el escenario de costes prioriza el recall (un falso negativo es muy caro, por ejemplo en un cribado), usaría I1 con un umbral bajo (0,05) solo después de comprobar el coste en falsos positivos: en test da recall 0,703 con precisión 0,559. Si prioriza la precisión (un falso positivo es caro), el umbral 0,79 es defendible, pero pierde dos tercios de las camisas.

## 6. Qué vigilar tras el despliegue

- Deriva de la distribución de entrada: resolución, contraste, fondo y tipo de prenda.
- Caída del F1 macro y, sobre todo, del F1 de camisa, jersey y abrigo.
- Fracción de errores que tocan una minoritaria: en este test es el 89,3 % de los errores, con una tasa de error del 41,2 % frente al 2,3 % de las mayoritarias.
- Confusiones camisa→camiseta y abrigo→vestido, que son las que más pesan.
- Calibración y confianza: una probabilidad de 0,999 no garantiza un acierto.
- Cambios de catálogo o de etiquetas; si aparece una categoría nueva, el modelo no la conoce.
- Reentrenar con más ejemplos de las minoritarias si el recall cae por debajo del 0,60.
