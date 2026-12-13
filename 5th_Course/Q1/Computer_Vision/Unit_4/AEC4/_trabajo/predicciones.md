# Predicciones antes de medir

Escritas el 6 de diciembre de 2026, antes de entrenar ninguna red y antes de calcular ninguna métrica sobre el test. Las cifras son rangos falsables. Si los resultados las contradicen, lo diré y no reescribiré este documento.

## Ejercicio 1. Desbalanceo y exactitud

1. **Brecha entre exactitud y F1 macro.** Con las tres clases minoritarias al 8 % del entrenamiento y el test equilibrado, espero una exactitud entre 0,88 y 0,92 y un F1 macro entre 0,84 y 0,89. La brecha debería quedar entre 2 y 5 puntos. Si baja de 2 puntos, aplicaré la regla prevista en el enunciado y repetiré todo con el 4 %.
2. **Clases dañadas.** Camisa, jersey y abrigo serán las tres peores en F1. Camisa será la peor con diferencia: su F1 debería quedar entre 0,50 y 0,65, mientras jersey y abrigo estarán entre 0,65 y 0,75. Camiseta y pantalón serán las mejores, por encima de 0,95.
3. **F1 ponderado.** Quedará muy cerca de la exactitud, a menos de un punto, porque las clases mayoritarias dominan la media. Esa cercanía es justamente lo que lo hace inútil aquí.

## Ejercicio 2. Matriz de confusión

1. **Primera confusión.** Espero camisa → camiseta como primera celda fuera de la diagonal, con una fracción entre 0,15 y 0,30. La segunda debería ser camisa → jersey o camisa → abrigo. Las tres prendas de torso superior comparten silueta y mangas.
2. **Simetría.** Camisa → camiseta será asimétrica: el modelo confundirá camisa con camiseta mucho más de lo contrario, porque camiseta es mayoritaria y camisa no. Jersey ↔ abrigo debería ser más simétrica, porque las dos son minoritarias y se parecen entre sí.
3. **Reparto del daño.** Las tres minoritarias concentrarán entre el 45 % y el 65 % de los errores totales, muy por encima de su peso en el test (30 % de las clases, pero solo el 3,6 % del entrenamiento).
4. **Cota de mejora.** Arreglar la primera confusión subirá el F1 macro entre 0,01 y 0,03. No espero más de tres puntos: una sola celda no arregla el resto de la matriz.

## Ejercicio 3. Intervenciones

1. **Orden.** I1 (pesos) e I3 (aumento) quedarán por delante de I2 (sobremuestreo). El sobremuestreo puro repite las mismas 432 imágenes de camisa y sobreajustará; el aumento cambia la posición y la escala en cada época y debería generalizar algo mejor. La ganancia de F1 macro frente a la base será de 0,02 a 0,06 para la mejor.
2. **Exactitud.** La exactitud bajará entre 0,5 y 2 puntos en las tres intervenciones, salvo quizá en I3. Es el intercambio previsible: al penalizar los errores minoritarios, el modelo pierde algunos aciertos fáciles de las mayoritarias.
3. **Precisión y recall.** El recall medio de las minoritarias subirá entre 0,08 y 0,20; la precisión media bajará entre 0,02 y 0,10. I1 será la que más desplace el equilibrio hacia el recall.
4. **Matriz de la mejor.** La confusión camisa → camiseta se reducirá, pero no desaparecerá. Espero que parte de esos casos se mueva a camisa → jersey o camisa → abrigo. Si la celda principal baja a la mitad, lo daré por bueno.
5. **Elección para desplegar.** Elegiría I1 si el coste de un falso negativo es alto y no quiero tocar los datos. Elegiría I3 si puedo permitirme un entrenamiento más largo y quiero variedad real. I2 no la desplegaría: gana poco y el riesgo de memorizar es alto.

## Ejercicio 4. Autopsia

1. **Categorías dominantes.** Espero que dominen la confusión de silueta y el detalle perdido, con 6–9 casos cada una. La ambigüedad real y las etiquetas discutibles deberían ser minoría, 2–4 casos. Los atípicos, 1–3.
2. **Confianza.** Las veinte peores predicciones tendrán probabilidades entre 0,55 y 0,95. Si casi todas están por encima de 0,90, el modelo está sistemáticamente equivocado en esos casos y no solo dudando.
3. **Conclusión.** Si dominan silueta y detalle, la siguiente intervención debería ser más resolución o más capacidad, no más datos. Si dominan las etiquetas, el techo está en Fashion-MNIST.

## Ejercicio 5. Umbral

1. **Umbral óptimo de camisa.** Estará entre 0,25 y 0,55, por debajo del 0,5 ingenuo. El F1 de camisa subirá entre 0,03 y 0,10 respecto al argmax.
2. **Recall 0,90.** Se conseguirá bajando el umbral a 0,10–0,25, con una precisión de 0,45–0,65. Es decir, sacrificaré bastante precisión.
3. **Precisión 0,90.** Exigirá subir el umbral a 0,75–0,90, con un recall de 0,35–0,55. La curva será claramente decreciente.

## Riesgos que vigilaré

- Que el test se desbalancee por error. Lo comprobaré con un assert de 1000 ejemplos por clase.
- Que la parada temprana elija épocas distintas entre intervenciones y la comparación deje de ser justa. Guardaré la época y el historial de cada corrida.
- Que las dos semillas den resultados muy dispares. Si la desviación entre semillas supera la diferencia entre intervenciones, lo diré en vez de declarar un ganador.
