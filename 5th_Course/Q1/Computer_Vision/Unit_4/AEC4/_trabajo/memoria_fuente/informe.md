<div class="portada">
<div class="kicker">Visión por Computador · Unidad 4</div>
<h1>Clasificación con clases desbalanceadas</h1>
<div class="sub">Un estudio de Fashion-MNIST con una CNN, tres intervenciones y una autopsia de errores</div>
<div class="linea"></div>
<div class="autor">Ismael Hernández</div>
<div class="fecha">13 de diciembre de 2026</div>
</div>

<div class="salto"></div>

# Resumen

A partir de Fashion-MNIST se construye un problema desbalanceado submuestreando camisa, jersey y abrigo al 4 % de sus ejemplos en entrenamiento y validación, y se mantiene el test equilibrado con 1 000 imágenes por clase. Una CNN sencilla de dos bloques convolucionales obtiene 0,8536 de exactitud y 0,8395 de F1 macro; la brecha es de 1,41 puntos, pero esconde que camisa se queda en 0,411 de F1 mientras cinco clases mayoritarias superan 0,96. El 89,3 % de los errores toca alguna clase minoritaria. Se comparan tres intervenciones: pesos de clase (F1 macro 0,8711), sobremuestreo (0,8575) y aumento dirigido (0,7317). La autopsia de los veinte errores más confiados reparte once casos de detalle perdido y siete de confusión de silueta. El umbral óptimo en validación no generaliza al test, y ese fracaso es una de las conclusiones metodológicas del trabajo.

# 1. Planteamiento y decisiones metodológicas

Fashion-MNIST contiene 70 000 imágenes en escala de grises de 28 × 28 píxeles repartidas en diez clases de prendas. La tarea es una clasificación multiclase: asignar a cada imagen una de las diez etiquetas. El conjunto original está equilibrado, con 6 000 imágenes de entrenamiento y 1 000 de test por clase, así que por sí solo no permite estudiar el problema que interesa en esta práctica.

Para construirlo reduzco tres clases al 8 % de sus ejemplos sobre el entrenamiento y la validación. Las elegidas son camisa (6), jersey (2) y abrigo (4), porque comparten silueta con otras prendas de la mitad superior del cuerpo. Si la distancia entre exactitud y F1 macro resulta pequeña, la regla fijada de antemano manda repetir todo con el 4 %. Esto es lo que ocurrió: la primera corrida base al 8 % dio 0,8551 de exactitud y 0,8475 de F1 macro, una brecha de 0,76 puntos, por debajo del umbral de 2 puntos. La fracción final es, por tanto, 0,04, y todo el estudio se repite con ella sin tocar ningún otro hiperparámetro.

El test no se desbalancea. Es una decisión deliberada: si el test tuviera la misma escasez de minoritarias, un modelo que las ignorase obtendría una exactitud alta porque casi no aparecerían en la evaluación. Manteniéndolo equilibrado, cada clase pesa lo mismo al medir y los errores de las minoritarias no quedan escondidos detrás de las mayoritarias. La contrapartida es que el modelo se entrena en una distribución y se evalúa en otra; eso es precisamente lo que se quiere estudiar, y se declara como limitación.

La CNN de referencia es sencilla: dos bloques de convolución con `BatchNormalization`, ReLU y `MaxPooling2D`, aplanado, una capa densa con dropout y una salida softmax de diez clases. Tiene 238 114 parámetros. La parada temprana vigila la pérdida de validación, con paciencia 5 y recuperación de los mejores pesos. El optimizador es Adam con tasa 1e-3 y la pérdida es la entropía cruzada categórica dispersa.

Las métricas que uso son la exactitud global, el F1 macro, el F1 ponderado y el F1, precisión y recall por clase. La exactitud mide la fracción de aciertos y no distingue clases; el F1 macro promedia las diez clases con el mismo peso; el F1 ponderado pesa por soporte y suele parecerse más a la exactitud, aunque aquí, con el test equilibrado, coincide con el macro; el F1 por clase es el único que dice qué le pasa concretamente a camisa, jersey y abrigo. Para el umbral del Ejercicio 5 uso además la curva precisión–recall de camisa frente al resto, que es más informativa que la ROC cuando la clase positiva es rara (Saito y Rehmsmeier, 2015).

El protocolo fija una partición estratificada de 54 000 imágenes de entrenamiento y 6 000 de validación (semilla 20260201). Las cuatro configuraciones usan la misma arquitectura, las mismas dos semillas de entrenamiento (20260101 y 20260102), el mismo lote, el mismo máximo de 30 épocas y la misma paciencia. La comparación es válida aunque el número de ejemplos por época cambie en el sobremuestreo y en el aumento; se declara en las limitaciones.

Las tres intervenciones se mantienen separadas: pesos de clase inversamente proporcionales a la frecuencia, sobremuestreo de las minoritarias hasta igualar a la mayoritaria y aumento dirigido solo en las minoritarias (giro horizontal, rotación suave, traslación y zoom). No se combinan, porque combinarlas impediría saber cuál produjo qué efecto.

Hay dos decisiones que conviene explicitar. La primera es que la validación sigue desbalanceada en las cuatro configuraciones: es el mismo conjunto para todas, de modo que la parada temprana se toma en igualdad de condiciones, aunque su pérdida esté dominada por las mayoritarias. La segunda es que las cifras del test se usan para comparar el rendimiento final, pero el umbral de decisión se selecciona con validación y se evalúa después en test. El test no participa en la elección del umbral.

# 2. Datos y construcción del desbalanceo

Fashion-MNIST se carga desde `data/fashion_mnist.npz` para que la entrega no dependa de la red. El entrenamiento original tiene 60 000 imágenes y el test 10 000; las imágenes son 28 × 28 × 1 y los píxeles se normalizan a [0, 1]. La partición reserva 6 000 imágenes para validación, estratificadas por clase.

| Conjunto | Imágenes por clase antes | Imágenes por clase después (mayoritarias) | Imágenes por clase después (minoritarias) | Total |
|---|---:|---:|---:|---:|
| Entrenamiento | 5 400 | 5 400 | 216 | 38 448 |
| Validación | 600 | 600 | 24 | 4 272 |
| Test | 1 000 | 1 000 | 1 000 | 10 000 |

La razón entre la clase más frecuente y la menos frecuente es 25 en entrenamiento y validación, y 1 en test. Las tres minoritarias ocupan el 1,7 % del entrenamiento y el 30 % del test. Ese contraste es el motor del estudio.

![Distribución del entrenamiento por clase antes y después del submuestreo.](fig:e1_desbalanceo.png)

# 3. Ejercicio 1. La línea base y la exactitud engañosa

## 3.1 La tabla base

La media de las dos semillas deja exactitud 0,8536, F1 macro 0,8395 y F1 ponderado 0,8395. El F1 ponderado coincide con el macro porque el test está equilibrado; con la distribución de entrenamiento no coincidiría. La exactitud sigue siendo más alta que el F1 macro porque este exige precisión y recall a la vez en cada clase.

| Métrica | Valor medio | Desviación entre semillas |
|---|---:|---:|
| Exactitud | 0,8536 | 0,0066 |
| F1 macro | 0,8395 | 0,0097 |
| F1 ponderado | 0,8395 | 0,0097 |
| F1 camisa | 0,4112 | 0,0537 |
| F1 jersey | 0,7354 | 0,0086 |
| F1 abrigo | 0,7394 | 0,0337 |

## 3.2 La distancia entre exactitud y F1 macro

La brecha es (0,8536 − 0,8395) × 100 = **1,41 puntos porcentuales**. Es menor que el umbral de 2 puntos que se usó para decidir la fracción, y conviene no exagerarla: el modelo acierta el 85 % de las imágenes. Pero la media esconde el reparto. La exactitud no distingue entre fallar un poco en las diez clases o fallar casi todo en una; el F1 macro tampoco lo dice del todo, porque promedia diez clases y nueve están bien. La que lo dice es la tabla por clase.

## 3.3 El F1 de cada clase

![F1 por clase del modelo base, media de dos semillas.](fig:e1_f1_por_clase_base.png)

Las tres minoritarias son las tres peores: camisa 0,411, jersey 0,735 y abrigo 0,739. Las mayoritarias van de 0,762 (camiseta) a 0,982 (pantalón y sandalia). Camiseta también paga las confusiones con camisa. La barra de camisa es la más corta con diferencia y su desviación entre semillas es la mayor (0,054): no solo falla, falla de forma inestable. La brecha agregada de 1,41 puntos se entiende mejor aquí: no es que el modelo sea malo en general, es que hay una clase rota.

# 4. Ejercicio 2. Leer la matriz de confusión

El análisis de la matriz se hace sobre la corrida base con mayor F1 macro de validación (semilla 20260102), no sobre la media. Es la regla fijada antes de medir: la semilla se elige con validación, nunca con test. Por eso las cifras de esta sección no coinciden exactamente con la media de la tabla anterior.

## 4.1 Matriz absoluta y matriz normalizada

![Matriz de confusión absoluta del modelo base representativo.](fig:e2_matriz_confusion_absoluta.png)

![Matriz de confusión normalizada por filas del modelo base representativo.](fig:e2_matriz_confusion_base.png)

La matriz absoluta tiene 8 602 aciertos de 10 000 y 1 398 errores. En la diagonal, las clases fáciles conservan casi toda su fila: pantalón 0,990, sandalia 0,987, bolso 0,985, camiseta 0,975, zapatilla 0,975, botín 0,968 y vestido 0,957. Camisa se queda en 315 aciertos de 1 000. Fuera de la diagonal, su fila manda: 427 a camiseta, 126 a abrigo, 62 a jersey y 50 a vestido. Jersey pierde 164 hacia abrigo y 141 hacia camiseta; abrigo pierde 79 hacia vestido.

La normalizada por filas divide cada fila por 1 000, así que cada celda es la fracción de la clase real que acaba en cada predicción. En un test equilibrado las dos matrices son proporcionales, pero la normalizada se lee como probabilidad empírica y permite comparar con la diagonal 1,0. La fila de camisa es la más dispersa: 0,427 a camiseta, 0,126 a abrigo, 0,062 a jersey, 0,050 a vestido y 0,315 en la diagonal.

## 4.2 Ranking de confusiones

![Diez confusiones más frecuentes del modelo base.](fig:e2_ranking_confusiones.png)

El primer puesto es camisa→camiseta con 0,427 (427 casos), muy por encima del resto. Le siguen jersey→abrigo (0,164; 164), jersey→camiseta (0,141; 141), camisa→abrigo (0,126; 126) y abrigo→vestido (0,079; 79). Los cinco primeros pares implican siempre a una minoritaria como clase real. El archivo `outputs/confusiones.csv` contiene exactamente esta tabla.

## 4.3 Las cinco primeras confusiones

![Dos imágenes reales de cada clase implicada en las cinco primeras confusiones.](fig:e2_ejemplos_confusiones.png)

**Camisa → camiseta.** Las dos son prendas superiores con mangas y torso parecido. Lo que distingue una camisa es el cuello, la botonera y los puños, detalles de pocos píxeles a 28 × 28. Camiseta es además la clase con más apoyo, así que el modelo tiende a ella cuando no ve el detalle.

**Jersey → abrigo.** Jersey y abrigo son prendas de manga larga y cuerpo ancho. El bajo y el cuello cambian, pero la silueta es casi la misma; el modelo parece leer el cuerpo ancho del jersey como un abrigo.

**Jersey → camiseta.** También comparten torso y mangas. La camiseta es la clase mayoritaria y la más simple visualmente; el jersey pierde por falta de un rasgo que lo separe.

**Camisa → abrigo.** Una camisa larga y un abrigo ligero se parecen en la silueta alargada y en la apertura frontal. La solapa del abrigo puede confundirse con la botonera de la camisa.

**Abrigo → vestido.** Un abrigo largo sin piernas visibles comparte el contorno vertical del vestido. La cintura y el bajo son las únicas pistas y están desdibujadas.

## 4.4 Confusiones simétricas y asimétricas

Los cinco primeros pares son asimétricos. Camisa→camiseta: 0,427 frente a 0,001 (cociente 0,002). Jersey→camiseta: 0,141 frente a 0,001. Abrigo→vestido: 0,079 frente a 0,005. Camisa→abrigo: 0,126 frente a 0,015. Jersey→abrigo: 0,164 frente a 0,043 (cociente 0,26, el menos asimétrico). No aparece ninguna confusión simétrica en el top 5.

La dirección dominante va siempre de una clase con menos apoyo a otra con más: es un sesgo hacia la clase frecuente, no solo una similitud visual. Jersey↔abrigo es el par más cercano a simétrico porque las dos son minoritarias y comparten forma.

## 4.5 Participación de las minoritarias en los errores

De los 1 398 errores del test, 1 249 tocan al menos una clase minoritaria (como real o como predicha): el **89,3 %**. Las minoritarias son el 30 % del test. Su tasa de error es **41,2 %**, frente al **2,3 %** de las mayoritarias. No es solo que se confundan entre ellas: camisa→camiseta y abrigo→vestido van hacia mayoritarias. El daño está concentrado en las tres clases.

## 4.6 Cota de mejora del F1 macro

Corregir la primera confusión (camisa→camiseta, 427 casos) suponiendo que todos pasan a acierto llevaría el F1 macro de 0,8492 a 0,9006: una ganancia de **0,0514** (5,1 puntos). Es una cota superior, no una mejora obtenida: no modela los efectos secundarios ni los falsos positivos que aparecerían en camiseta. Sirve para ordenar prioridades: esa celda valdría más que cualquier otra.

# 5. Ejercicio 3. Tres intervenciones, tres mediciones

Las tres intervenciones se entrenan por separado, con la misma arquitectura, las mismas dos semillas y el mismo presupuesto de épocas, lote y paciencia. La tabla es la media de las dos semillas; el detalle está en `outputs/intervenciones_por_semilla.csv`.

| Intervención | Exactitud | F1 macro | F1 camisa | F1 jersey | F1 abrigo | Recall min. medio | Precisión min. media |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 0,8536 | 0,8395 | 0,4112 | 0,7354 | 0,7394 | 0,5717 | 0,8080 |
| I1 · pesos | **0,8772** | **0,8711** | 0,5709 | **0,7975** | **0,7735** | **0,6653** | 0,7949 |
| I2 · sobremuestreo | 0,8635 | 0,8575 | **0,5791** | 0,7442 | 0,7301 | 0,6208 | 0,7802 |
| I3 · aumento | 0,7613 | 0,7317 | 0,1366 | 0,4991 | 0,5361 | 0,2740 | **0,8305** |

![Comparación de las cuatro configuraciones en test.](fig:e3_intervenciones.png)

## 5.1 Ordenación por F1 macro

I1 0,8711 (+0,0316), I2 0,8575 (+0,0180), base 0,8395, I3 0,7317 (−0,1078). I1 gana; I2 mejora la base pero menos; I3 empeora claramente. La diferencia I1−I2 es 0,0136; con dos semillas no es una diferencia estadísticamente concluyente.

## 5.2 Comportamiento de la exactitud

La exactitud **no baja**: I1 sube de 0,8536 a 0,8772 (+2,36 puntos), I2 a 0,8635 (+0,99) e I3 baja a 0,7613 (−9,23). Contradice la expectativa de que la exactitud caería mientras el F1 macro sube. La razón es que el test es equilibrado: I1 mejora a las minoritarias sin destrozar a las mayoritarias, así que ambas métricas suben. En un test desbalanceado la exactitud habría subido aunque las minoritarias empeorasen; aquí no puede engañar tanto. I3 sí baja porque sufre un colapso de recall en las minoritarias.

## 5.3 Compromiso entre precisión y recall

Minoritarias, media de las tres: recall 0,5717 (base) → 0,6653 (I1, +9,36 puntos), 0,6208 (I2, +4,91), 0,2740 (I3, −29,77). Precisión media: 0,8080 → 0,7949 (I1, −1,31), 0,7802 (I2, −2,78), 0,8305 (I3, +2,25). I1 gana recall con una precisión casi estable; I2 gana menos recall y pierde más precisión; I3 «gana» precisión porque casi no predice minoritarias (recall 0,274), no porque las detecte mejor.

Por clase, camisa es la que más se mueve: F1 0,4112 → 0,5709 (I1) → 0,5791 (I2) → 0,1366 (I3). Jersey: 0,7354 → 0,7975 → 0,7442 → 0,4991. Abrigo: 0,7394 → 0,7735 → 0,7301 → 0,5361.

## 5.4 Matriz de la mejor intervención

![Cambio de la matriz normalizada: I1 menos base.](fig:e3_delta_confusion.png)

La matriz de I1 (semilla 20260101) frente a la base (semilla 20260102) muestra un desplazamiento, no una desaparición. Camisa→camiseta baja de 0,427 a 0,288 (−13,9 puntos), jersey→camiseta de 0,141 a 0,054 (−8,7) y jersey→abrigo de 0,164 a 0,093 (−7,1). Camisa→abrigo apenas cambia (0,126 → 0,121) y abrigo→vestido empeora ligeramente (0,079 → 0,082). A cambio crecen camisa→jersey (0,062 → 0,088, +2,6) y abrigo→jersey (0,043 → 0,078, +3,5). La diagonal de camisa sube de 0,315 a 0,448; la de jersey de 0,632 a 0,779; la de abrigo baja de 0,818 a 0,780.

## 5.5 Qué estrategia elegir

Para desplegar elegiría **I1 (pesos de clase)** si el coste del falso negativo es alto, que es el caso de un cribado: sube el recall medio de las minoritarias 9,4 puntos con una precisión casi igual y mejora también la exactitud y el F1 macro. No elegiría I3: aunque tenga la mayor precisión media, pierde tres de cada cuatro casos minoritarios. I2 quedaría como segunda opción si no se puede tocar la pérdida. Si el falso positivo fuera muy caro, la balanza se inclinaría hacia I3, pero en un problema de detección de prendas raras el coste bajo es el de la alarma extra y el alto es el del caso perdido.

# 6. Ejercicio 4. Autopsia de los errores más confiados

El mejor modelo de las intervenciones es I1 con la semilla 20260101 (la de mayor F1 macro de validación dentro de I1: 0,8850). Se ordenan sus predicciones erróneas por la probabilidad asignada a la clase predicha y se toman las veinte primeras.

## 6.1 La galería

![Veinte errores con mayor confianza en la clase equivocada. Cada panel indica índice, clase real, clase predicha y confianza.](fig:e4_galeria_errores.png)

Las veinte predicciones erróneas más confiadas tienen probabilidades entre 0,9993 y 0,99997. El modelo no duda: se equivoca con seguridad. Esa es la información más útil de la galería, porque indica un aprendizaje sistemáticamente equivocado y no una simple indecisión.

## 6.2 Clasificación de las causas

![Recuento de causas en los veinte errores más confiados.](fig:e4_categorias.png)

El reparto es **detalle_perdido 11**, **confusion_silueta 7**, **ambiguedad_real 2**, etiqueta_discutible 0, atipico 0. El criterio: detalle perdido cuando el rasgo que distingue la clase real (cuello, botones, manga) es invisible a 28 × 28; confusión de silueta cuando la forma global induce el error; ambigüedad real cuando la imagen es difícil incluso para una persona. No se ha asignado etiqueta discutible ni atípico porque no hay ningún caso que lo justifique con claridad. La clasificación es subjetiva y se apoya en la inspección de la galería.

## 6.3 Conclusión y siguiente intervención

El recuento apunta a un problema de representación, no de datos: 18 de 20 errores son detalle perdido o silueta, 0 etiquetas discutibles y 0 atípicos. Si dominan silueta y detalle, la siguiente intervención debería ser más capacidad o una arquitectura que preserve detalle local (más canales, conexiones densas o atención), no más aumento de datos: I3 ya mostró que aumentar agresivamente empeora. También probaría un clasificador de dos etapas para el grupo camiseta/camisa/jersey/abrigo, o una pérdida focal que concentre el esfuerzo en los casos difíciles. No parece necesario reetiquetar el dataset.

# 7. Ejercicio 5. El umbral de decisión

La clase elegida es camisa (clase 6), la minoritaria con peor F1 y la que más se confunde con camiseta. Se plantea como problema binario: camisa frente al resto.

## 7.1 La curva

![Curva precisión–recall de camisa y F1 frente al umbral. La curva de validación es la que decide; la de test solo comprueba.](fig:e5_curva_pr.png)

![Precisión, recall y F1 de camisa en función del umbral, con los puntos elegidos en validación.](fig:e5_umbral_precision_recall.png)

El umbral se selecciona con validación y se evalúa después en test, para no elegir el punto mirando la misma partición con la que se presentan las métricas finales.

## 7.2 Umbral que maximiza F1

El umbral que maximiza F1 en validación es **0,79**: allí da precisión 0,933, recall 0,583 y F1 0,718. Aplicado en test da precisión 0,902, recall 0,322 y F1 0,475, peor que el argmax multiclase (precisión 0,779, recall 0,448, F1 0,569). La validación tiene solo 24 camisas: la curva es escalonada y el óptimo está sobreajustado a esos 24 casos.

## 7.3 Escenario de recall mínimo del 90 %

No se alcanza en validación: el máximo recall de la curva es 0,792, en el umbral mínimo 0,05. En test, ese umbral da recall 0,703, precisión 0,559 y F1 0,623, con 555 falsos positivos y 297 falsos negativos. Es decir, ni siquiera bajando al mínimo se llega al 90 % de recall, y el coste en falsos positivos es enorme.

## 7.4 Escenario de precisión mínima del 90 %

Sí se cumple en el umbral 0,79: en test da precisión 0,902, recall 0,322, 35 falsos positivos y 678 falsos negativos. La precisión exigida se logra a costa de perder dos tercios de las camisas.

## 7.5 Reflexión sobre el coste

El umbral no es una decisión técnica: depende del coste de cada error. Si un falso negativo en camisa es muy caro (cribado), habría que bajar el umbral y aceptar muchos falsos positivos; si el falso positivo es caro (una alerta o una campaña), habría que subirlo y aceptar perder casos. Los datos no contienen ese coste. La comparación de arriba muestra el compromiso, no cuál es la respuesta correcta. Lo que sí ha quedado claro es que, con 24 ejemplos de validación, mover el umbral puede ser peor que no tocarlo: el argmax batió al umbral “óptimo” en test.

# 8. Conclusiones

El desbalanceo construido es severo (razón 25:1 en entrenamiento, test intacto) y el modelo base lo acusa: exactitud 0,8536, F1 macro 0,8395 y una brecha de 1,41 puntos que, aunque modesta, esconde una clase camisa con F1 0,411 frente a clases mayoritarias por encima de 0,96. El F1 ponderado coincide con el macro porque el test está equilibrado; esa coincidencia es una advertencia sobre el uso ingenuo del F1 ponderado.

La matriz de confusión muestra que el daño es sistemático y asimétrico: camisa→camiseta (0,427), jersey→abrigo (0,164), jersey→camiseta (0,141), camisa→abrigo (0,126) y abrigo→vestido (0,079). El 89,3 % de los errores toca una minoritaria y su tasa de error (41,2 %) es diecisiete veces la de las mayoritarias (2,3 %). Corregir solo camisa→camiseta subiría el F1 macro como máximo 5,1 puntos.

De las tres intervenciones, I1 (pesos de clase) es la mejor: F1 macro 0,8711 (+0,0316), exactitud 0,8772 (+2,36 puntos) y recall medio de minoritarias 0,6653 (+9,36) con precisión casi estable (−1,31). I2 (sobremuestreo) mejora menos (F1 0,8575) y pierde más precisión. I3 (aumento dirigido) fracasa (F1 0,7317, recall de minoritarias 0,274): las transformaciones son demasiado agresivas para 28 × 28 y para una CNN pequeña, y desplazan la distribución de entrenamiento respecto al test limpio.

La autopsia de los veinte errores más confiados (todos con confianza > 0,999) reparte once casos de detalle perdido, siete de confusión de silueta y dos de ambigüedad real. Ninguno parece una etiqueta discutible ni un atípico claro. El problema es de representación: la resolución y la arquitectura no capturan los detalles que separan camisa, camiseta, jersey y abrigo.

El estudio de umbrales deja una lección metodológica: el umbral óptimo en validación (0,79) generaliza mal al test (F1 0,475 frente a 0,569 del argmax) porque la validación solo tiene 24 camisas. El umbral no es gratis; con pocos datos de validación, moverlo puede empeorar.

Me quedaría con I1 para un despliegue en el que el falso negativo sea caro, y con el argmax como referencia si no hay un conjunto de validación más grande. Las mejoras que probaría después: una CNN con más capacidad o atención local, una pérdida focal, un clasificador de dos etapas para el grupo de prendas superiores, y una validación cruzada para elegir el umbral. No invertiría en reetiquetar ni en más aumento genérico.

# 9. Reproducibilidad

El cuaderno y el módulo `practica_u4.py` se ejecutan de principio a fin con las versiones de `codigo/requirements.txt`. La semilla de la partición y del submuestreo es 20260201; las de entrenamiento son 20260101 y 20260102. Cada corrida fija `tf.keras.utils.set_random_seed` antes de construir el modelo. El entorno es CPU, sin GPU.

El motor guarda las probabilidades del test y de la validación en `outputs/probabilidades.npz` y un historial por corrida. El cuaderno reutiliza esa caché cuando `REENTRENAR = False`; con `REENTRENAR = True` repite las ocho corridas. Los CSV y las figuras se generan desde el código: no se editan a mano. La única entrada manual es la categoría de causa de los veinte errores, asignada tras inspeccionar la galería y registrada en el propio código para que el CSV se regenere igual.

Los modelos entrenados no se incluyen en la entrega final. Los resultados se pueden regenerar con el código y las semillas.

# 10. Referencias

- Buda, M., Maki, A., & Mazurowski, M. A. (2018). A systematic study of the class imbalance problem in convolutional neural networks. *Neural Networks*, 106, 249-259.
- He, H., & Garcia, E. A. (2009). Learning from imbalanced data. *IEEE Transactions on Knowledge and Data Engineering*, 21(9), 1263-1284.
- Ioffe, S., & Szegedy, C. (2015). Batch normalization: Accelerating deep network training by reducing internal covariate shift. *ICML*.
- Johnson, J. M., & Khoshgoftaar, T. M. (2019). Survey on deep learning with class imbalance. *Journal of Big Data*, 6(1), 27.
- Kingma, D. P., & Ba, J. (2015). Adam: A method for stochastic optimization. *ICLR*.
- Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLoS ONE*, 10(3), e0118432.
- Srivastava, N., Hinton, G., Krizhevsky, A., Sutskever, I., & Salakhutdinov, R. (2014). Dropout: A simple way to prevent neural networks from overfitting. *JMLR*, 15(1), 1929-1958.
- Xiao, H., Rasul, K., & Vollgraf, R. (2017). Fashion-MNIST: a novel image dataset for benchmarking machine learning algorithms. *arXiv:1708.07747*.
