# VISIÓN POR COMPUTADOR

22 ejercicios resueltos · versión definitiva

*Material reorganizado, revisado y preparado para estudiar y resolver variantes.*

> Nota de formato: Markdown no conserva el color de fuente del documento Word; se mantienen la estructura, los títulos, las listas, las tablas y las fórmulas.


# Cómo utilizar este documento

Este documento reúne los 22 ejercicios del material original con sus datos esenciales, las preguntas y una resolución razonada. Las soluciones están redactadas íntegramente en azul. Se han integrado correcciones conceptuales y se han hecho explícitas las hipótesis que no pueden deducirse únicamente de una gráfica.

- Primero intenta resolver cada apartado sin mirar la respuesta; después compara el procedimiento, no solo el resultado numérico.

- En cálculos de imagen, conserva las unidades hasta el final y comprueba si el resultado tiene sentido.

- En evaluación de modelos, identifica siempre qué clase es positiva y qué tipo de error resulta más costoso.

# Índice por unidades

- Unidades 1 y 2 · Imagen digital, filtrado y puntos de interés: ejercicios 1–6.

- Unidad 3 · Entrenamiento y optimización: ejercicios 7–8.

- Unidad 4 · CNN, métricas y aumento de datos: ejercicios 9–12.

- Unidad 5 · Arquitecturas, transfer learning y detección: ejercicios 13–17.

- Unidad 6 · Segmentación y modelos generativos: ejercicios 18–22.

> **Convenciones.** MB y GB se usan en sentido decimal (10^6 y 10^9 bytes). Cuando interesa, se indica también la equivalencia aproximada en MiB/GiB. VP = verdadero positivo; FP = falso positivo; FN = falso negativo; VN = verdadero negativo.

# Unidades 1 y 2 · Imagen digital, filtrado y puntos de interés

## Ejercicio 1 · Digitalización de telas: muestreo y cuantización

**Unidad 1 \| Dificultad: Difícil**

**Situación y datos.** El hilo se repite cada 0,21 mm. La cámara A cubre 0,04 mm/píxel y la B, 0,20 mm/píxel. La B genera Moiré. Una mancha modifica el nivel de gris en solo 0,4 unidades de una escala de 8 bits.

**Qué se pide.** Calcular muestras por hilo, límite de resolución espacial, solución óptica antialiasing, niveles de gris con 12 bits y compromiso entre resolución espacial y profundidad de bits.

**Resolución razonada**

- **Muestreo.** Píxeles por hilo = periodo / mm por píxel. A: 0,21/0,04 = **5,25 px/hilo**. B: 0,21/0,20 = **1,05 px/hilo**. Nyquist exige al menos 2 muestras por periodo; A supera el límite y B no, por eso B produce aliasing y un patrón Moiré.

- La frecuencia del hilo es 1/0,21 = **4,76 ciclos/mm**. B muestrea a 1/0,20 = 5 muestras/mm; su frecuencia de Nyquist es 2,5 ciclos/mm. La frecuencia alias observada es aproximadamente \|5 − 4,76\| = **0,24 ciclos/mm**, es decir, un periodo aparente de unos **4,2 mm** o 21 píxeles de B.

**Resolución máxima teórica: 0,21/2 = 0,105 mm/píxel.**

- **Solución óptica.** Colocar un filtro óptico paso bajo antialiasing o desenfocar ligeramente antes del muestreo. Así se atenúan las frecuencias que la cámara B no puede representar. Se pierde nitidez y puede desaparecer el detalle del propio hilo y de defectos pequeños. Cerrar mucho el diafragma también puede aumentar la difracción, pero no equivale a un filtro ideal.

- **Cuantización.** 12 bits representan 2^12 = **4.096 niveles**. En una escala normalizada de 0 a 255, un escalón de 12 bits equivale aproximadamente a 256/4096 = **0,0625 niveles de 8 bits**. Una diferencia de 0,4 niveles equivale a unas 6,4 subdivisiones de 12 bits; con 8 bits queda por debajo de un escalón y puede redondearse al mismo valor.

- **Compromiso.** Para detectar manchas extensas cuyo problema es el contraste, conviene conservar 12 bits y reducir algo la resolución espacial mediante binning o agrupación, después de filtrar para evitar aliasing. Si también hay que inspeccionar defectos del tamaño del hilo, no se puede reducir por debajo de 2 píxeles por periodo.

## Ejercicio 2 · Color y memoria de una imagen

**Unidad 1 \| Dificultad: Fácil**

**Situación y datos.** Una cámara Full HD captura 1920 × 1080 píxeles, RGB de 8 bits por canal, a 30 FPS. La pelota naranja queda parcialmente en sombra sobre césped; el umbral del canal rojo falla.

**Qué se pide.** Calcular memoria sin comprimir, explicar por qué falla el umbral R \> 150, proponer segmentación HSV y describir H, S y V.

**Resolución razonada**

- **Memoria.** Cada píxel RGB ocupa 3 bytes. Un fotograma ocupa 1920 × 1080 × 3 = **6.220.800 bytes = 6,22 MB**. Un minuto ocupa 6.220.800 × 30 × 60 = **11.197.440.000 bytes ≈ 11,2 GB** (unos 10,43 GiB). No se incluye compresión, cabeceras ni audio.

- La sombra reduce la intensidad reflejada y el canal R cae aproximadamente de 245 a 40. Un umbral R \> 150 recoge la zona iluminada, pero descarta la parte en sombra.

- El canal más útil es **H (tono)**: la pelota está cerca de 28° y el césped de 125°. Un intervalo inicial razonable es **15° ≤ H ≤ 45°**. En OpenCV, H se representa entre 0 y 179, por lo que corresponde aproximadamente a **7–22**. Se pueden añadir S \> 180 y V \> 25 para evitar píxeles casi grises o casi negros; son umbrales de partida que deben calibrarse con datos reales.

- **HSV.** H indica el tono dominante; S, la saturación o pureza del color; V, el brillo. Si la iluminación solo multiplica R, G y B por un factor parecido, las proporciones cambian poco y H tiende a mantenerse, mientras V varía. H deja de ser fiable con iluminación de color distinta, saturación del sensor o valores muy oscuros.

## Ejercicio 3 · Lectura de matrículas: contraste, bordes y binarización

**Unidades 1 y 2 \| Dificultad: Media**

**Situación y datos.** Una matrícula en escala de grises presenta deslumbramiento por un faro en un extremo y sombra en el otro. El histograma contiene niveles oscuros, claros y una acumulación en 255; un umbral fijo de 127 falla en los extremos.

**Qué se pide.** Interpretar el histograma, comparar media y gaussiano, explicar la supresión de no máximos de Canny y elegir una binarización.

**Resolución razonada**

- **Contraste.** Los picos en zonas oscuras y claras y el pico en 255 indican iluminación muy desigual y píxeles saturados. Una imagen de bajo contraste suele concentrar el histograma en un intervalo estrecho. CLAHE mejora el contraste local por regiones y limita la amplificación mediante recorte del histograma. No elimina por completo el riesgo de amplificar ruido. La ecualización global aplica una transformación común y no corrige de forma independiente sombra y deslumbramiento.

- **Suavizado.** Para Canny suele preferirse un gaussiano: los pesos decrecen suavemente con la distancia y su respuesta en frecuencia evita los cortes bruscos de una caja. El filtro de media también suaviza y reduce ruido, pero su respuesta tiene lóbulos laterales y puede producir artefactos de frecuencia. Ambos desenfocan bordes; no es correcto decir que la caja no filtra ruido.

- **Canny.** Sin supresión de no máximos, las respuestas del gradiente quedan como bandas gruesas de varios píxeles. La supresión conserva solo máximos locales en la dirección del gradiente y afina el borde aproximadamente a un píxel. Después se aplican umbrales dobles e histéresis.

- **Binarización.** A la izquierda, el faro eleva fondo y caracteres por encima de 127 y se pierden trazos; a la derecha, la sombra baja el fondo de la placa por debajo del umbral y se pierde la matrícula. Otsu selecciona un único umbral global y no resuelve una iluminación local muy distinta. Conviene un umbral adaptativo (media gaussiana local o Sauvola), posiblemente tras CLAHE. La saturación real no se recupera: hay que mejorar captura, iluminación, polarización o HDR.

## Ejercicio 4 · Convolución a mano

**Unidad 2 \| Dificultad: Fácil**

**Situación y datos.** Imagen 5 × 5: cada fila es \[10, 10, 10, 80, 80\]. Kernel 3 × 3: \[-1,0,1; -2,0,2; -1,0,1\]. Se aplica sin voltearlo, con paso 1 y sin padding.

**Qué se pide.** Calcular la salida, identificar el kernel, explicar el tamaño de salida y analizar zonas uniformes y bordes horizontales.

**Resolución razonada**

- El kernel se multiplica elemento a elemento por cada ventana 3 × 3 y se suman los productos. Como las tres filas de la imagen son iguales, el resultado equivale a 4 × (columna derecha − columna izquierda). Los tres desplazamientos horizontales producen 0, 280 y 280. La salida completa es:

> **0.** | **1** | **2**
| 0     | 280   | 280   |
| 0     | 280   | 280   |
| 0     | 280   | 280   |

- Es el **Sobel Gx** (derivada horizontal): detecta cambios en x, por tanto responde a bordes verticales. Es un operador derivativo de paso alto; además, los pesos de las filas suavizan en vertical. El valor 280 supera 255, por lo que no se debe acumular directamente en uint8: se usa una representación con signo y mayor rango, como float o int16.

- La salida es 3 × 3 porque un kernel 3 × 3, con paso 1 y sin padding, cabe en 5 − 3 + 1 = **3 posiciones por eje**. Para conservar 5 × 5 se añade padding de 1 píxel, preferiblemente por reflexión o réplica si no se quieren introducir bordes artificiales.

- En una zona uniforme, el resultado es **0**. Un borde horizontal ideal también da 0 con Gx; se detecta con el kernel traspuesto, **Sobel Gy**.

> **Precisión terminológica.** Como el enunciado indica que el kernel no se voltea, la operación de la librería es técnicamente una correlación cruzada. En visión por computador y aprendizaje profundo suele llamarse informalmente convolución.

## Ejercicio 5 · Ruido de sal y pimienta

**Unidad 2 \| Dificultad: Fácil**

**Situación y datos.** Una ventana 3 × 3 centrada en un píxel impulsivo contiene: \[12,10,11; 9,255,12; 10,11,10\]. El resto de la imagen llega nítido.

**Qué se pide.** Calcular media y mediana, valorar el tamaño de ventana, comparar conservación de bordes y estimar el coste para 4K a 30 FPS.

**Resolución razonada**

- La suma es 340, así que la media es 340/9 = **37,78**. Ordenados: 9, 10, 10, 10, 11, 11, 12, 12, 255; la mediana es **11**. La mediana elimina el chispazo porque el 255 es un valor extremo y no controla el valor central; la media queda desplazada hacia el valor corrupto.

- Una ventana 15 × 15 puede borrar trazos finos: si el texto ocupa una minoría de la ventana, la mediana reemplaza sus píxeles por el fondo. También redondea esquinas y detalles pequeños. Se debe elegir el menor tamaño que elimine el ruido.

- La mediana suele conservar mejor los bordes que la media ante ruido impulsivo, porque devuelve un valor de la ventana y no crea una transición promedio tan extendida. No es perfecta: puede eliminar líneas finas y detalles cuya presencia sea minoritaria.

- Para 4K: 3840 × 2160 × 30 = **248.832.000 ventanas/s por canal**. Una implementación de mediana de 3 × 3 que requiriese del orden de 19 comparaciones por ventana supondría unos **4,7 mil millones de comparaciones/s por canal**. Es una carga importante para CPU secuencial, aunque se puede acelerar con SIMD, GPU, FPGA o algoritmos especializados.

## Ejercicio 6 · Puntos de interés y manchas

**Unidad 2 \| Dificultad: Media**

**Situación y datos.** Una aplicación AR necesita referencias robustas a 60 FPS. Sobre una imagen de monedas, el detector A marca cientos de puntos y el B dibuja 24 círculos, uno por moneda, con radio dependiente de escala.

**Qué se pide.** Distinguir esquinas y blobs, identificar FAST y LoG, explicar la velocidad de FAST y la pirámide de escalas.

**Resolución razonada**

- Una **esquina (keypoint)** es una posición donde la intensidad cambia con fuerza en dos o más direcciones; suele estar en la intersección de bordes. Una **mancha (blob)** es una región local más clara u oscura que su entorno en todas direcciones y tiene un tamaño característico.

- **A = FAST**: detecta esquinas y por eso genera muchos puntos en bordes y detalles. **B = LoG**: el Laplaciano del Gaussiano responde a estructuras tipo mancha a distintas escalas; el círculo representa la escala/tamaño de la respuesta. Para contar monedas resulta más directo LoG: 24 detecciones = 4 filas × 6 monedas.

- FAST compara el píxel central con 16 píxeles de una circunferencia. Una versión común FAST-9 declara esquina si existe un arco de 9 contiguos suficientemente más claros u oscuros que el centro. Es rápido porque usa comparaciones simples y descarta pronto muchos candidatos; la variante concreta puede cambiar el umbral de arco.

- FAST con radio fijo no es invariante a escala. Al acercarse la cámara, la estructura cambia de tamaño en píxeles y puede dejar de cumplir el patrón. Una pirámide repite la detección en versiones redimensionadas de la imagen; así, una misma estructura puede aparecer con un tamaño compatible en algún nivel. ORB combina FAST con una pirámide de escalas.

# Unidad 3 · Entrenamiento y optimización

## Ejercicio 7 · Diagnóstico de curvas de entrenamiento

**Unidad 3 \| Dificultad: Fácil**

**Situación y datos.** Un clasificador se entrena con 600 imágenes. La pérdida de entrenamiento baja casi a cero hacia la época 10; la de validación baja primero, alcanza aproximadamente 0,55 y después sube hasta 0,73. En otro gráfico, X (lotes de 2) es muy ruidosa e Y (lotes de 64) es más suave.

**Qué se pide.** Identificar el fenómeno, elegir parada, describir underfitting, técnicas de regularización y relacionar el tamaño de lote con el ruido.

**Resolución razonada**

- Las curvas indican **sobreajuste**: la red sigue mejorando en entrenamiento, pero empeora en datos no vistos. Pararía cerca de la **época 8**, donde la pérdida de validación es mínima, guardando los mejores pesos mediante early stopping.

- Con underfitting, las pérdidas de entrenamiento y validación quedarían ambas relativamente altas y próximas; el modelo no tendría capacidad suficiente o no estaría aprendiendo bien ni siquiera el conjunto de entrenamiento.

- Tres medidas: **Dropout**, regularización **L2/weight decay** y **data augmentation**. También se puede reducir la complejidad, usar early stopping o aprovechar transfer learning.

- X corresponde a lotes de 2 imágenes y presenta gradientes muy variables porque cada lote representa poco al conjunto. Y corresponde a lotes de 64, que promedian más ejemplos y dan una curva más estable. Aumentar el lote suele reducir la variabilidad del gradiente, aunque consume más memoria y puede cambiar la dinámica de generalización.

## Ejercicio 8 · La tasa de aprendizaje

**Unidad 3 \| Dificultad: Media**

**Situación y datos.** Red densa: 784 entradas, una capa oculta de 128 ReLU y 10 salidas. Se comparan tasas 0,001, 0,1 y 3. La curva A salta y termina cerca de ln(10) = 2,30; B baja lentamente y C baja con rapidez hasta aproximadamente 0,3.

**Qué se pide.** Asignar tasas, interpretar la pérdida cercana al azar, proponer mejoras para B y calcular parámetros.

**Resolución razonada**

- **A = 3**: pasos excesivos, oscilaciones/inestabilidad. **B = 0,001**: descenso estable pero lento. **C = 0,1**: aprendizaje rápido y pérdida baja; para esta comparación es la mejor de las tres.

- ln(10) ≈ 2,303 es la entropía cruzada de una predicción uniforme para 10 clases. La curva sugiere que el modelo termina sin distinguir las clases y se comporta cerca del azar. **La pérdida por sí sola no demuestra que las ReLU estén muertas**: eso es una posible causa, no una conclusión. Para comprobarla hay que inspeccionar activaciones, logits, distribución de predicciones y gradientes.

- La curva B todavía desciende: probaría una tasa intermedia en una búsqueda controlada (por ejemplo 0,003, 0,01 o 0,03), un planificador de tasa o Adam. Más épocas pueden ayudar, pero no resuelven una tasa innecesariamente baja con eficiencia.

**Capa oculta: 784 × 128 + 128 = 100.480 parámetros. Salida: 128 × 10 + 10 = 1.290. Total = 101.770 parámetros.**

> **Interpretación del baseline.** Una pérdida media cercana a ln(10) es compatible con predicciones uniformes, pero no identifica por sí sola el estado interno de la red. Inspecciona la distribución de probabilidades y las activaciones antes de atribuir el fallo a neuronas muertas.

# Unidad 4 · CNN, métricas y aumento de datos

## Ejercicio 9 · Diseño de una CNN para un dispositivo pequeño

**Unidad 4 \| Dificultad: Media**

**Situación y datos.** Entrada en gris de 32 × 32 × 1; Conv2D con 8 filtros 3 × 3 sin padding; MaxPooling 2 × 2; Flatten; Dense de 2 salidas. El mapa de pooling es \[\[1,3,2,0\],\[5,9,1,1\],\[0,2,8,4\],\[1,1,6,2\]\].

**Qué se pide.** Completar dimensiones, calcular parámetros, comparar pooling y justificar la necesidad de no linealidades.

**Resolución razonada**

- Convolución válida 3 × 3: (32 − 3 + 1) × (32 − 3 + 1) × 8 = **30 × 30 × 8**. MaxPooling 2 × 2 con paso 2: **15 × 15 × 8**. Flatten: 15 × 15 × 8 = **1.800 valores**. La convolución sin padding reduce ancho y alto en 2.

**Conv2D: (3 × 3 × 1 + 1) × 8 = 80 parámetros. Dense final: 1.800 × 2 + 2 = 3.602. Total = 3.682.**

**Dense de 8 neuronas sobre 1.024 píxeles: 1.024 × 8 + 8 = 8.200 parámetros.**

- La convolución comparte el mismo filtro en todas las posiciones y solo conecta una vecindad local; por eso necesita unos 102,5 veces menos parámetros que esa Dense de comparación. Aun así, hay que contar la memoria de activaciones: 30 × 30 × 8 = 7.200 valores intermedios.

> **Pooling.** | **Salida 2 × 2**
| Máximo      | fila 1: 9 \| 2; fila 2: 2 \| 8   |
| Media       | fila 1: 4,5 \| 1; fila 2: 1 \| 5 |

- MaxPooling conserva la activación más alta y mantiene rasgos fuertes; AveragePooling promedia y suaviza. Para señales nítidas y bordes suele conservarse mejor la respuesta fuerte con MaxPooling.

**Dos capas lineales: y = W₂(W₁x + b₁) + b₂ = (W₂W₁)x + (W₂b₁ + b₂) = W'x + b'.**

- La composición sigue siendo una transformación afín. Sin una activación no lineal entre capas, apilar capas lineales no permite representar funciones más complejas que una única capa lineal.

## Ejercicio 10 · Matriz de confusión y métricas

**Unidad 4 \| Dificultad: Fácil**

**Situación y datos.** En 100 fotos hay 50 gatos y 50 no gatos. La aplicación predice 60 fotos como gato; 45 son gatos y 15 no lo son.

**Qué se pide.** Completar la matriz y calcular precisión, recall, accuracy y F1; explicar el efecto del desbalanceo.

**Resolución razonada**

> **Real / Predicción.** | **Gato** | **No gato** | **Total real**
| Es gato               | VP = 45  | FN = 5      | 50             |
| No es gato            | FP = 15  | VN = 35     | 50             |
| Total predicho        | 60       | 40          | 100            |

**Precisión = VP/(VP+FP) = 45/60 = 0,75 = 75 %.**

- La precisión indica qué proporción de las predicciones positivas son realmente gatos. El recall indica qué proporción de todos los gatos existentes ha encontrado el modelo.

**Recall = VP/(VP+FN) = 45/50 = 0,90 = 90 %.**

- La queja de que se cuelan perros, cojines y peluches está relacionada con los **falsos positivos** y, por tanto, con una precisión insuficiente.

**Accuracy = (VP+VN)/N = (45+35)/100 = 0,80 = 80 %. F1 = 2PR/(P+R) = 0,818 = 81,8 %.**

- Con 990 perros y 10 gatos, predecir siempre «no gato» da 99 % de accuracy, pero recall de gato = 0 y F1 = 0. La accuracy oculta el fracaso sobre la clase minoritaria. F1 resulta útil como resumen cuando precisión y recall importan de forma parecida; si un tipo de error cuesta mucho más, hay que examinar ambas métricas por separado o usar Fβ.

## Ejercicio 11 · Data augmentation que cambia la etiqueta

**Unidad 4 \| Dificultad: Media**

**Situación y datos.** Clasificador de señales europeas: curva peligrosa a la derecha. Variantes: (a) volteo horizontal, (b) rotación 180°, (c) cambio fuerte de tono/color, (d) recorte aleatorio con ampliación y (e) Cutout que tapa parte de la señal.

**Qué se pide.** Identificar transformaciones, decidir si mantienen la etiqueta, explicar Cutout, TTA y el riesgo de imágenes sintéticas poco realistas.

**Resolución razonada**

- \(a\) es un **volteo horizontal**; puede convertir curva a derecha en curva a izquierda. (b) es una **rotación de 180°**; invierte la forma triangular y puede parecer otra señal. (c) es un **hue shift/color jitter** excesivo y altera el color reglamentario. (d) es un **recorte con ampliación**; puede cortar la forma global. (e) es **Cutout**, una oclusión artificial.

- No todas conservan la etiqueta. En señales, forma, orientación, color y dirección de la flecha son información semántica. Son más seguras pequeñas rotaciones (por ejemplo ±10°), traslaciones y cambios moderados de brillo/contraste, siempre que los datos de despliegue lo justifiquen.

- Cutout fuerza a no depender de una única zona y simula oclusiones parciales. Si tapa la flecha que define la dirección, la etiqueta deja de ser deducible: debe limitarse su tamaño y ubicación.

- **Test time augmentation (TTA)** puede estabilizar predicciones al combinar varias vistas válidas. El coste es proporcional al número de vistas: cinco recortes implican aproximadamente cinco inferencias. Solo se deben usar transformaciones que conserven la etiqueta.

- Las imágenes sintéticas poco realistas pueden introducir artefactos o correlaciones falsas. El modelo puede aprender el estilo del generador en vez de las señales reales. Hay que revisar las muestras y evaluar siempre con imágenes reales independientes.

## Ejercicio 12 · Clasificación de defectos con clases desbalanceadas

**Unidades 4 y 5 \| Dificultad: Media**

**Situación y datos.** De 1.150 tornillos, 1.000 son correctos y 150 tienen un microdefecto. El modelo de referencia predice todos como correctos.

**Qué se pide.** Calcular accuracy y recall de la clase defectuosa, elegir métrica prioritaria, proponer augmentation, transfer learning y validación cruzada.

**Resolución razonada**

**Accuracy = 1.000/1.150 = 86,96 %. Recall de defectos = 0/150 = 0 %.**

- La métrica crítica es el **recall de la clase defectuosa**, porque el error más caro es un falso negativo: dejar pasar un tornillo defectuoso. La precisión también se vigila para que las falsas alarmas no hagan inviable la inspección.

- Augmentation geométrico válido: rotaciones moderadas, traslaciones pequeñas y zoom moderado. Un volteo solo si la orientación y la rosca no cambian el significado. El aumento expone al modelo a variantes del mismo objeto y reduce la memorización, pero no reemplaza defectos reales nuevos.

- Con una base preentrenada, primero se congela el extractor y se entrena la cabeza nueva; después se descongelan gradualmente capas superiores con tasa muy baja. Descongelar todo desde el inicio con tasa alta puede destruir características útiles ya aprendidas.

- Con 150 defectuosos conviene una **K-fold estratificada** (por ejemplo, 5 pliegues: 30 defectuosos y 200 correctos por pliegue). La estratificación conserva la proporción de clases. El augmentation se aplica solo al entrenamiento de cada pliegue y todas las imágenes de un mismo tornillo deben permanecer en el mismo grupo para evitar fuga de información.

# Unidad 5 · Arquitecturas, transfer learning y detección

## Ejercicio 13 · Inception, ResNet y VGG

**Unidad 5 \| Dificultad: Difícil**

**Situación y datos.** Un módulo Inception recibe 192 canales y debe generar 32 mapas 5 × 5. Se compara convolución directa con reducción previa a 16 canales mediante 1 × 1. También se comparan gradientes residuales y parámetros de VGG-19/ResNet-50.

**Qué se pide.** Calcular parámetros, explicar el gradiente desvanecido, la conexión residual y el alto número de parámetros de VGG.

**Resolución razonada**

**Convolución 5 × 5 directa: (5 × 5 × 192 + 1) × 32 = 153.632 parámetros.**

**Cuello de botella 1 × 1: (1 × 1 × 192 + 1) × 16 = 3.088. Después 5 × 5: (5 × 5 × 16 + 1) × 32 = 12.832. Total = 15.920.**

- La reducción usa unas 9,65 veces menos parámetros. La 1 × 1 mezcla y reduce canales antes de una operación espacial costosa. La no linealidad aparece si se aplica una función de activación después de la convolución; no es inherente a la operación 1 × 1 por sí sola.

- En redes profundas, la regla de la cadena multiplica derivadas de muchas capas. Si sus magnitudes suelen ser menores que 1, el gradiente puede desvanecerse y las primeras capas apenas aprender. También puede aparecer degradación: aumentar profundidad no siempre mejora el error de entrenamiento.

**Bloque residual: y = x + F(x) ⇒ ∂y/∂x = I + ∂F/∂x.**

- El atajo identidad facilita el paso del gradiente y permite aprender una corrección F(x). Si la transformación ideal es identidad, basta con que F(x) ≈ 0.

**VGG: 7 × 7 × 512 × 4.096 + 4.096 = 102.764.544; 4.096 × 4.096 + 4.096 = 16.781.312; 4.096 × 1.000 + 1.000 = 4.097.000.**

- Las capas densas suman aproximadamente **123,6 millones de parámetros**, alrededor del 86 % del total de VGG-19 en esa configuración. ResNet-50 usa global average pooling y una cabeza mucho menor. Para equilibrar coste y convergencia, ResNet-50 suele ser una opción sólida; InceptionV3 también es eficiente. La cifra concreta depende de la implementación y de incluir o no la cabeza de clasificación.

## Ejercicio 14 · Transfer learning paso a paso

**Unidad 5 \| Dificultad: Media**

**Situación y datos.** Hay 1.000 fotos por clase para cinco clases. Se usa InceptionV3 sin la cabeza original, congelada, seguida de GlobalAveragePooling y Dense de cinco salidas. Las imágenes se introducen entre 0 y 255 sin preprocess_input.

**Qué se pide.** Calcular parámetros entrenables y congelados, justificar transfer learning, explicar el preprocesado, fine-tuning y cambio de tamaño.

**Resolución razonada**

- Se entrenan **10.245 parámetros**: 2.048 × 5 pesos + 5 sesgos. Quedan congelados **21.802.784** de la base InceptionV3 sin la cabeza de clasificación. El pooling global convierte el mapa 8 × 8 × 2.048 en un vector de 2.048 valores.

- Con 5.000 imágenes es preferible reutilizar una base preentrenada que aprender desde cero más de 21 millones de parámetros, lo que elevaría el coste y el riesgo de sobreajuste.

- InceptionV3 espera su preprocesado: aproximadamente x/127,5 − 1, con valores entre −1 y 1. Alimentar 0–255 no produce error de forma, pero desplaza la distribución de entrada y perjudica las activaciones y BatchNorm.

- Para fine-tuning, primero se entrena la cabeza; después se descongelan progresivamente los bloques superiores y se usa una tasa 10–100 veces menor (por ejemplo 10⁻⁵ frente a 10⁻³). Se recompila el modelo y se mantiene BatchNorm en modo inferencia si el conjunto es pequeño.

- Con entrada 150 × 150, el mapa final es aproximadamente 3 × 3 × 2.048 en vez de 8 × 8 × 2.048. GlobalAveragePooling sigue devolviendo 2.048 valores, por lo que la cabeza puede seguir funcionando si la entrada admite ese tamaño. Puede bajar la precisión al perder detalle.

## Ejercicio 15 · Detección en tiempo real

**Unidad 5 \| Dificultad: Media**

**Situación y datos.** Un detector YOLO emite 39 cajas persona, 31 solapadas sobre tres personas. En CPU de dos núcleos: 320² tarda 25 ms (40,1 FPS), 416² 41 ms (24,7 FPS), 640² 79 ms (12,7 FPS), 960² 185 ms (5,4 FPS) y 1280² 370 ms (2,7 FPS).

**Qué se pide.** Comparar Faster R-CNN y YOLO, explicar NMS, seleccionar resoluciones, considerar pérdida de detalle y backbone.

**Resolución razonada**

- Faster R-CNN es un detector de dos etapas: genera propuestas de regiones (RPN) y después las clasifica y ajusta. YOLO predice cajas y clases en una sola pasada, sin una etapa separada de propuestas; suele ser más rápido, aunque puede perder precisión en objetos pequeños.

- **NMS (non-maximum suppression):** filtrar primero por confianza, ordenar las cajas de una clase de mayor a menor puntuación, aceptar la de mayor confianza y suprimir las cajas restantes cuyo IoU con ella supere el umbral. Repetir hasta terminar. Se aplica por clase o con variante class-aware.

- El mínimo de 20 FPS equivale a 50 ms: cumplen **320 × 320 (40,1 FPS)** y **416 × 416 (24,7 FPS)**. Solo 320 × 320 llega a 30 FPS. El tiempo crece aproximadamente con el número de píxeles porque crecen las posiciones espaciales de los mapas de características; no es exactamente lineal en toda la red.

- Al bajar resolución se pierden peatones lejanos o pequeños y detalle para separar personas próximas u ocultas. Puede ayudar recortar primero la región relevante, por ejemplo el paso de cebra.

- Para CPU modesta elegiría **MobileNet**: las convoluciones separables en profundidad reducen operaciones. ResNet-101 puede ofrecer más capacidad, pero probablemente no cumpla el presupuesto temporal.

## Ejercicio 16 · IoU y NMS a mano

**Unidad 5 \| Dificultad: Difícil**

**Situación y datos.** Cinco cajas: A (1,1)-(5,5), B (2,1)-(6,5), C (3,3)-(7,7), D (8,2)-(11,6), E (8,3)-(11,7). Confianzas A=0,90; D=0,85; B=0,75; C=0,60; E=0,50.

**Qué se pide.** Calcular IoU A-B, A-C y D-E; aplicar NMS con 0,5 y con 0,1; modificar umbral de confianza.

**Resolución razonada**

> **Par.** | **Área intersección** | **Área unión**    | **IoU**
| A–B     | 3 × 4 = 12            | 16 + 16 − 12 = 20 | 0,60    |
| A–C     | 2 × 2 = 4             | 16 + 16 − 4 = 28  | 0,143   |
| D–E     | 3 × 3 = 9             | 12 + 12 − 9 = 15  | 0,60    |

- Con umbral IoU 0,5, se acepta A y se elimina B; C permanece porque su IoU con A es 0,143. Después se acepta D y se elimina E. Sobreviven **A, D y C: 3 detecciones**, una de más.

- Con umbral IoU 0,1, A suprime B y C, y D suprime E. Sobreviven **A y D**. El riesgo de un umbral tan bajo es eliminar personas reales que se solapan parcialmente en una acera concurrida.

- Sin tocar NMS, se puede subir el umbral de confianza a un valor entre 0,60 y 0,85, por ejemplo **0,70**. C y E se descartan; tras NMS sobreviven A y D. Se arriesga a perder personas reales detectadas con baja confianza, por distancia, oclusión o mala iluminación.

## Ejercicio 17 · Anchors para objetos alargados

**Unidad 5 \| Dificultad: Difícil**

**Situación y datos.** YOLOv3 debe detectar petroleros de 300 × 40 píxeles (proporción 7,5) y boyas de 22 × 22. Anchors de referencia: 116 × 90, 373 × 326 y 33 × 23.

**Qué se pide.** Definir anchor, calcular IoU, explicar asignación, rediseñar plantillas y estimar coste de pasar de 3 a 9 anchors.

**Resolución razonada**

- Un **anchor** es una plantilla de ancho y alto predefinidos asociada a una celda. La red predice desplazamiento del centro, cambios de escala, confianza de objeto y probabilidades de clase. Por ejemplo: bw = pw·eᵗʷ y bh = ph·eᵗʰ.

> **Caja / anchor.** | **Intersección** | **Unión**                           | **IoU**
| Petrolero 300×40 / 116×90  | 116×40 = 4.640   | 12.000 + 10.440 − 4.640 = 17.800    | 0,261   |
| Petrolero 300×40 / 373×326 | 300×40 = 12.000  | 12.000 + 121.598 − 12.000 = 121.598 | 0,099   |
| Boyas 22×22 / 33×23        | 22×22 = 484      | 759                                 | 0,638   |

- La clase mal cubierta es **petroleros**: su relación ancho/alto 7,5 es muy distinta de los anchors por defecto, de proporciones cercanas a 1,4. El mejor IoU de los dos anchors analizados apenas llega a 0,261.

- Durante el entrenamiento se asigna el objeto a la celda donde cae su centro y al anchor con mayor IoU de forma (según la implementación y reglas de asignación). Un IoU bajo obliga a aprender correcciones grandes y dificulta la regresión.

- Recalcular anchors con las cajas anotadas del dron mediante k-means usando distancia 1 − IoU, tras normalizar al tamaño de entrada. Deben aparecer plantillas alargadas para petroleros y pequeñas/cuadradas para boyas. Si hay orientaciones arbitrarias, valorar cajas rotadas.

- Con dos clases, cada anchor emite 5 + 2 = 7 valores. Por celda se pasa de 3 × 7 = **21** a 9 × 7 = **63** salidas. A 416 px, hay 13² + 26² + 52² = 3.549 celdas: las candidatas pasan de **10.647 a 31.941**. Se triplican salidas y trabajo de NMS, pero no el coste del backbone.

# Unidad 6 · Segmentación y modelos generativos

## Ejercicio 18 · Segmentación médica

**Unidad 6 \| Dificultad: Media**

**Situación y datos.** Imagen de 160 × 160 = 25.600 píxeles. El tumor real ocupa 688 píxeles; la caja rectangular ocupa 1.292. La máscara predicha cubre todo el tumor y ocupa 1.376 píxeles.

**Qué se pide.** Comparar YOLO con U-Net, analizar conexiones de salto, desbalanceo y calcular métricas de la máscara.

**Resolución razonada**

- YOLO localiza con una caja, pero no sigue el contorno. U-Net clasifica cada píxel y puede delimitar el tumor. La caja contiene **1.292 − 688 = 604 píxeles sanos**, el 46,75 % de su área.

- Las conexiones de salto trasladan **detalle espacial** de las capas de alta resolución del codificador al decodificador. Sin ellas, el contorno tiende a salir borroso, redondeado y desalineado.

- Un modelo que marque todo como sano obtiene (25.600 − 688)/25.600 = **97,31 % de accuracy**, pero no detecta ningún tumor. Conviene usar IoU o Dice de la clase tumor y recall; como pérdidas, Dice loss, entropía cruzada ponderada o focal loss.

**VP = 688; FP = 688; FN = 0; VN = 25.600 − 688 − 688 = 24.224.**

**Precisión = 688/1.376 = 0,50. Recall = 688/688 = 1,00. IoU = 688/1.376 = 0,50.**

**Accuracy = (688 + 24.224)/25.600 = 97,31 %. Dice = 2×688/(2×688 + 688 + 0) = 0,667.**

- No es una segmentación adecuada para guiar al cirujano: detecta todo el tumor, pero la mitad del tejido marcado como tumor es sano. La accuracy coincide con la del modelo que no detecta nada, por lo que no representa la calidad de la máscara.

## Ejercicio 19 · Tres máscaras, tres arquitecturas

**Unidad 6 \| Dificultad: Media**

**Situación y datos.** Tres redes comparten codificador, datos y entrenamiento: FCN amplía el mapa final sin atajos; SegNet reutiliza índices de pooling; U-Net concatena mapas del codificador. La máscara X rellena el hueco de un dígito; Y conserva trazos y huecos; Z recupera bordes, pero deja cortes.

**Qué se pide.** Asignar máscaras, explicar huecos, ordenar IoU y comparar la memoria de SegNet y U-Net.

**Resolución razonada**

- **X = FCN**: el decodificador solo recibe un mapa final de baja resolución, por eso la forma queda gruesa. **Y = U-Net**: concatena mapas completos del codificador y conserva detalle fino y huecos. **Z = SegNet**: usa posiciones ganadoras del max-pooling para orientar la ampliación, pero no recupera todos los valores de activación.

- X rellena el hueco porque tras varios downsampling el hueco desaparece en el mapa de baja resolución; al interpolar no se puede reconstruir un detalle que ya no existe.

- Orden esperado: **U-Net \> SegNet \> FCN**, porque la cantidad de detalle espacial que llega al decodificador disminuye desde mapas completos, a índices de pooling, a ningún atajo.

- SegNet guarda índices del max-pooling (en una ventana 2 × 2 bastan conceptualmente 2 bits para señalar cuál ganó). U-Net guarda mapas de activaciones completos, por lo que necesita mucha más memoria de activación. En términos de memoria de atajos, SegNet suele ser más eficiente.

## Ejercicio 20 · Segmentación de instancias

**Unidades 5 y 6 \| Dificultad: Difícil**

**Situación y datos.** Un coche autónomo usa una U-Net que segmenta la clase persona, pero varias personas que se tocan forman una única región conexa. El módulo de trayectorias interpreta el grupo como un objeto grande.

**Qué se pide.** Distinguir segmentación semántica, de instancias y panóptica; describir Mask R-CNN; explicar RoI Pooling frente a RoI Align.

**Resolución razonada**

- La segmentación semántica asigna una clase a cada píxel. Si varias personas se tocan, la máscara binaria de clase puede ser correcta pero formar una sola componente conexa. El conteo por componentes las fusiona y el sistema pierde centros, tamaños y trayectorias individuales.

- La **segmentación de instancias** genera una máscara separada por objeto. La **panóptica** combina clases semánticas para todos los píxeles e identificadores por instancia para los objetos contables. El coche necesita al menos instancias; panóptica puede aportar además contexto de carretera, acera y fondo.

- Mask R-CNN hereda backbone (a menudo con FPN), RPN y cabezas de clasificación/regresión de cajas de Faster R-CNN. Añade una rama convolucional de máscara por región y usa RoI Align. Devuelve clase, confianza, caja y máscara para cada instancia.

- En el ejemplo, x=100 cae en la coordenada 100/16 = 6,25 del mapa. Si RoI Pooling trunca a la celda 6, la referencia corresponde a x=96: **4 px de desplazamiento**. El error depende del redondeo: puede acercarse a una celda de mapa (16 px) con truncamiento; con redondeo al entero más cercano queda limitado a media celda (8 px). Para clasificar, el objeto suele seguir reconocible; para segmentar, el borde se desalinea. RoI Align conserva coordenadas fraccionarias y usa interpolación bilineal.

## Ejercicio 21 · Datos sintéticos con IA generativa

**Unidad 6 \| Dificultad: Media**

**Situación y datos.** Solo hay 10 fotos reales de aisladores rotos frente a miles de sanos. Se comparan dos generadores de dígitos: A produce imágenes parecidas para ruidos distintos; B mejora al aumentar el número de pasos y acepta una etiqueta de dígito.

**Qué se pide.** Distinguir GAN y difusión, explicar colapso de modo, condicionamiento por prompt, pasos de muestreo y brecha de dominio.

**Resolución razonada**

- **A = GAN** y **B = modelo de difusión**. A muestra colapso de modo: ante ruidos diferentes genera casi la misma salida. El generador puede encontrar un subconjunto estrecho de imágenes que engaña al discriminador sin cubrir la variedad real.

- Los modelos de difusión suelen ofrecer entrenamiento estable y buena cobertura de diversidad; pueden condicionarse con texto, clase, máscara o imagen. La generación suele ser más lenta porque requiere varios pasos de eliminación de ruido.

- En Stable Diffusion, el texto se transforma en embeddings mediante un codificador de texto (habitualmente CLIP en versiones clásicas). La U-Net recibe esa condición mediante atención cruzada durante el proceso de eliminación de ruido. Classifier-free guidance controla cuánto se sigue el condicionamiento.

- Aumentar los pasos de muestreo suele mejorar la calidad hasta que las mejoras se estabilizan, a cambio de más tiempo de inferencia. Cambiar los pasos de muestreo no exige reentrenar el modelo; es un parámetro de generación.

- Entrenar con 90 % sintético y 10 % real puede causar **brecha de dominio**: el modelo aprende artefactos del generador y no la variedad de roturas reales. Con solo 10 casos de defecto, el generador tampoco conoce la diversidad del mundo real. Hay que revisar las sintéticas, reservar defectos reales para test y seguir recopilando datos reales.

## Ejercicio 22 · Una GAN «en equilibrio»

**Unidad 6 \| Dificultad: Difícil**

**Situación y datos.** Tras 8 épocas, el discriminador asigna 0,50 a reales y 0,51 a generadas; el clasificador final no mejora. El generador no usa BatchNorm y aprende con tasa 0,002; el discriminador es pequeño y usa 0,0001; se hacen dos pasos de generador por cada paso de discriminador.

**Qué se pide.** Interpretar salidas 0,5, explicar por qué las pérdidas no bastan, proponer pruebas y corregir la configuración con recomendaciones DCGAN.

**Resolución razonada**

- Que D responda cerca de 0,5 significa que no distingue reales de generadas. Puede ser una buena señal si G reproduce la distribución real; también puede indicar que D es débil, está mal ajustado o aprende demasiado lento. El valor por sí solo no distingue ambos casos.

- Las pérdidas son relativas al rival y pueden acercarse a valores de equilibrio aunque las imágenes sean malas. Los valores teóricos asociados a D=0,5 son **2·ln2 ≈ 1,386** para la pérdida de D y **ln2 ≈ 0,693** para la pérdida de G (según la formulación habitual), pero no certifican calidad ni diversidad.

- Primero inspeccionaría muchas muestras de semillas distintas y las compararía con imágenes reales. Un buen G debe producir muestras plausibles y variadas; un mal G puede producir ruido, imágenes borrosas o repetidas. Después evaluaría con un discriminador independiente y bien entrenado o con FID/KID sobre conjuntos de referencia adecuados.

> **FID no es accuracy.** FID (Fréchet Inception Distance) compara distribuciones de características de imágenes reales y generadas; valores más bajos suelen indicar mayor similitud. No es un porcentaje de acierto y no debe escribirse como «50 % de accuracy».

> **Configuración observada.** | **Corrección orientativa DCGAN**
| G sin BatchNorm             | BatchNorm en G salvo salida; en D salvo entrada.                        |
| Tasa G=0,002 y D=0,0001     | Probar tasas equilibradas, por ejemplo 0,0002, con Adam y β₁=0,5.       |
| Discriminador pequeño       | Aumentar su capacidad y comprobar que aprende sin dominar al generador. |
| Dos pasos G por cada D      | Empezar con una relación 1:1 y ajustar según estabilidad.               |
