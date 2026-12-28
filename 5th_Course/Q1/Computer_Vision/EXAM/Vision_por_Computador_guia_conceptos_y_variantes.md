# VISIÓN POR COMPUTADOR

Guía de conceptos, fórmulas y ejemplos para resolver variantes

*Material reorganizado, revisado y preparado para estudiar y resolver variantes.*

> Nota de formato: Markdown no conserva el color de fuente del documento Word; se mantienen la estructura, los títulos, las listas, las tablas y las fórmulas.


# Objetivo y método de estudio

Esta guía convierte los temas que aparecen en los 22 ejercicios en un mapa de conceptos reutilizable. No pretende memorizar las respuestas del solucionario: busca que puedas reconocer qué herramienta se aplica, seleccionar la fórmula adecuada, desarrollar el cálculo y justificar la decisión ante datos diferentes.

# Método general para resolver cualquier variante

> 1\. **Identifica el tipo de problema.** ¿Es muestreo, filtrado, entrenamiento, clasificación, detección, segmentación o generación?
>
> 2\. **Anota los datos con unidades.** Separa dimensiones de imagen, número de canales, bits, FPS, tamaños de kernel, clases y áreas.
>
> 3\. **Escribe la fórmula antes de sustituir.** Así puedes detectar qué variable falta y evitas mezclar unidades.
>
> 4\. **Calcula y comprueba.** Revisa órdenes de magnitud, límites (una precisión no puede superar 1), dimensiones y si la interpretación coincide con el escenario.
>
> 5\. **Justifica el compromiso.** Explica qué gana el método y qué pierde: detalle frente a velocidad, precisión frente a recall, memoria frente a resolución, diversidad frente a coste.

# Unidad 1 · Imagen digital, muestreo, cuantización y color

## 1.1 Cómo se representa una imagen

Una imagen digital puede verse como una matriz de píxeles. Cada píxel almacena uno o varios valores. Una imagen en escala de grises suele tener un canal; una RGB tiene tres canales (rojo, verde y azul). La resolución espacial describe cuántas muestras hay; la profundidad de bits describe cuántos valores distintos puede representar cada canal.

- Resolución espacial: ancho × alto píxeles. Más píxeles no significa automáticamente más detalle real: también importa la óptica, el enfoque y el muestreo.

- Profundidad: b bits por canal permiten 2^b valores. En 8 bits hay 256 valores (0–255); en 12 bits, 4.096 valores (0–4.095).

- Una imagen RGB de 8 bits por canal usa 24 bits = 3 bytes por píxel, sin contar cabeceras ni compresión.

## 1.2 Muestreo espacial y criterio de Nyquist

Muestrear consiste en medir una señal continua en posiciones discretas. Si una textura se repite cada T milímetros, su frecuencia espacial es f = 1/T ciclos por milímetro. Para reconstruir esa periodicidad sin aliasing se necesitan, como mínimo, dos muestras por periodo.

**Frecuencia espacial: f = 1/T · Muestras por periodo = T / (mm por píxel)**

**Nyquist: fs ≥ 2f · Resolución límite: mm/píxel ≤ T/2**

**Ejemplo resuelto.** Una textura tiene periodo T = 0,30 mm. Una cámara cubre 0,10 mm/píxel: capta 0,30/0,10 = 3 píxeles por periodo y cumple Nyquist. Si cubre 0,18 mm/píxel: 0,30/0,18 = 1,67 píxeles por periodo y no cumple.

> **Cómo reconocer aliasing.** Si aparecen ondas o patrones que no existen en la escena (Moiré), sospecha que la frecuencia de la textura supera Nyquist. La solución física es filtrar paso bajo antes de muestrear; una vez que el aliasing se ha producido, el software no siempre puede reconstruir la señal original.

## 1.3 Cuantización y profundidad de bits

Después del muestreo, cada medida se cuantiza: se asigna a uno de un conjunto finito de niveles. Cuantos más bits, menor puede ser el escalón de cuantización para el mismo rango dinámico.

**Niveles = 2^b · Escalón aproximado = rango / (2^b − 1)**

**Ejemplo resuelto.** Para representar intensidades de 0 a 255: 8 bits dan 256 niveles. 12 bits dan 4.096 niveles. Si una variación es menor que un escalón de 8 bits, puede desaparecer por redondeo; en 12 bits la misma variación puede abarcar varios escalones y hacerse visible.

No confundas resolución espacial con profundidad tonal. Si el defecto es grande pero tiene contraste muy bajo, puede ser más útil conservar bits y reducir algo el número de píxeles. Si el defecto es muy pequeño, reducir resolución puede hacerlo desaparecer.

## 1.4 RGB, HSV y segmentación por color

> **Espacio.** | **Canales** | **Uso y limitaciones**
| RGB         | R, G, B     | Representa intensidades de primarios. Umbrales directos son sensibles a iluminación y sombras.                                                |
| HSV         | H, S, V     | Separa tono, saturación y brillo. H puede ser más estable ante cambios multiplicativos de luz; es inestable cerca del negro o con saturación. |

En HSV, H indica el color dominante, S cuánto se aleja del gris y V la intensidad luminosa. Si una sombra multiplica R, G y B por un factor similar, las proporciones tienden a conservarse y el tono varía menos que la intensidad.

**Ejemplo de variante.** Se quiere segmentar una pelota azul con H alrededor de 210° y césped con H alrededor de 120°. Se propone primero un intervalo de H cercano a 195°–225° y se combina con límites de S y V. Después se valida con imágenes bajo sol, sombra y luces artificiales. No se debe trasladar un intervalo de H sin considerar la escala concreta de la librería (OpenCV usa H entre 0 y 179).

## 1.5 Memoria y caudal de vídeo

**Bytes/fotograma = ancho × alto × canales × bits_por_canal / 8**

**Bytes/segundo = bytes/fotograma × FPS**

**Ejemplo resuelto.** 1280 × 720 RGB a 8 bits/canal: 1280 × 720 × 3 = 2.764.800 bytes por fotograma. A 25 FPS: 69.120.000 bytes/s ≈ 69,12 MB/s. En 10 segundos: 691,2 MB. Es memoria sin comprimir.

> **Unidades.** MB y GB son decimales. MiB = 1.048.576 bytes y GiB = 1.073.741.824 bytes. Indica qué convención usas para no confundir resultados.

# Unidad 2 · Histograma, filtrado, bordes y puntos de interés

## 2.1 Histograma y mejora de contraste

Un histograma cuenta cuántos píxeles hay en cada nivel de intensidad. Si está concentrado en una franja estrecha, suele haber poco contraste global; si ocupa gran parte del rango, hay más dispersión de intensidades. Los picos no dicen por sí solos dónde están esos píxeles en la imagen: se pierde información espacial.

- Ecualización global: redistribuye intensidades con una transformación común. Puede mejorar contraste global, pero no corrige bien zonas con iluminaciones muy distintas.

- CLAHE: ecualización adaptativa por bloques con recorte del histograma. Mejora contraste local y limita la amplificación excesiva de ruido; el tamaño de bloques y clip limit deben ajustarse.

**Variante.** Si una matrícula tiene faro a la izquierda y sombra a la derecha, un único umbral global falla aunque el histograma parezca amplio. Prueba CLAHE y luego umbral adaptativo por vecindad.

## 2.2 Correlación, convolución y tamaño de salida

Un kernel recorre la imagen, multiplica cada elemento de la ventana por el peso correspondiente y suma los productos. En la convolución matemática se voltea el kernel; muchas librerías de visión profunda aplican correlación cruzada (no lo voltean) y la llaman convolución por convención.

**Salida = floor((N + 2P − K)/S) + 1**

N es el tamaño de entrada, K el tamaño del kernel, P el padding y S el stride. Para una entrada 32 × 32 y kernel 3 × 3, P=0 y S=1: salida 30 × 30. Con padding 1: salida 32 × 32. Si S=2, se reduce el número de posiciones evaluadas.

**Ejemplo resuelto.** Entrada 64 × 64; kernel 5 × 5; padding 0; stride 1: (64−5)/1 + 1 = 60. La salida es 60 × 60 por filtro. Con 16 filtros, la salida será 60 × 60 × 16.

## 2.3 Filtros de media, gaussiano y mediana

> **Filtro.** | **Operación**                              | **Cuándo conviene**                                            | **Limitación**
| Media (caja) | Promedia todos los valores de la ventana.  | Ruido aproximadamente aleatorio; suavizado sencillo.           | Desenfoca bordes; kernel uniforme.                 |
| Gaussiano    | Promedio ponderado, más peso en el centro. | Suavizado antes de gradientes/Canny; ruido de alta frecuencia. | También difumina bordes y detalles.                |
| Mediana      | Ordena y toma el valor central.            | Ruido impulsivo de sal y pimienta.                             | Puede borrar líneas finas o detalles minoritarios. |

**Ejemplo resuelto.** Ventana \[10, 10, 11; 9, 255, 10; 10, 11, 10\]. La media es 336/9 = 37,33; la mediana es 10. Si el fondo ronda 10, la mediana elimina el impulso sin crear un gris elevado.

El filtro de media también reduce ruido, pero la forma abrupta de su kernel genera una respuesta en frecuencia con lóbulos laterales. El gaussiano tiene una transición más suave. No existe un filtro que preserve todos los detalles: ventana grande implica más suavizado y más pérdida de rasgos pequeños.

## 2.4 Sobel y Canny

Sobel aproxima derivadas horizontales y verticales. Gx responde a cambios en x y, por tanto, a bordes verticales; Gy responde a cambios en y y detecta bordes horizontales. La magnitud del gradiente puede estimarse como sqrt(Gx² + Gy²), y la dirección como atan2(Gy,Gx).

Canny suele seguir esta secuencia: suavizado gaussiano; cálculo de gradiente; supresión de no máximos para afinar; doble umbral; histéresis para conservar bordes débiles conectados a fuertes.

**Variante.** Una imagen contiene una transición vertical de 20 a 90. El kernel Gx produce una respuesta distinta de cero a ambos lados según orientación y signo; Gy responde aproximadamente cero para un borde vertical ideal. Si el borde cambia de sentido, el signo se invierte, aunque la magnitud siga siendo positiva.

## 2.5 Keypoints, blobs, FAST y LoG

- Keypoint/esquina: cambio de intensidad fuerte en varias direcciones; útil para correspondencias, seguimiento y AR.

- Blob/mancha: región local clara u oscura en todas direcciones; suele tener escala o tamaño asociado; útil para detectar objetos circulares o regiones compactas.

- FAST: compara el centro con un anillo de 16 píxeles; busca arcos contiguos más claros u oscuros. Es muy rápido, pero el radio fijo no aporta invariancia de escala.

- LoG: suaviza con Gaussiano y calcula Laplaciano; responde a blobs. Se busca la máxima respuesta a través de escalas para estimar tamaño.

Una pirámide de escalas repite detección sobre imágenes reducidas o ampliadas. ORB combina FAST con una pirámide para mejorar robustez a escala; la pirámide no convierte cualquier detector en perfectamente invariante.

> **Elección rápida.** Si quieres localizar esquinas para seguir movimiento, piensa en FAST/ORB. Si quieres localizar manchas y estimar su radio, piensa en LoG/DoG u otro detector de blobs.

# Unidad 3 · Entrenamiento, pérdida y optimización

## 3.1 Pérdida de entrenamiento y validación

La pérdida mide el error según una función objetivo; no es lo mismo que accuracy. La curva de entrenamiento evalúa ejemplos usados para ajustar pesos. La de validación evalúa ejemplos no usados para actualizar los pesos y estima generalización.

> **Patrón.** | **Interpretación**                            | **Respuesta típica**
| Train baja; validación baja          | El modelo aprende y generaliza mejor.         | Seguir monitorizando.                                 |
| Train sigue bajando; validación sube | Sobreajuste.                                  | Early stopping y regularización.                      |
| Ambas altas y cercanas               | Underfitting o entrenamiento insuficiente.    | Más capacidad, mejor features o ajustar optimización. |
| Ambas oscilan mucho                  | Tasa alta, lotes pequeños o datos inestables. | Revisar tasa, batch size, normalización y datos.      |

Early stopping detiene el entrenamiento cuando la métrica de validación deja de mejorar y restaura el mejor checkpoint. El punto correcto no es necesariamente la última época.

## 3.2 Regularización

- L2 / weight decay: penaliza pesos grandes y limita complejidad efectiva.

- Dropout: desactiva aleatoriamente neuronas durante entrenamiento para reducir coadaptación.

- Data augmentation: genera variantes de entrenamiento que mantengan la etiqueta.

- Reducir arquitectura o usar transfer learning cuando hay pocos datos.

- K-fold: divide datos en K particiones para repetir entrenamiento y validación. Estratificar mantiene la proporción de clases. La fuga entre pliegues (fotos del mismo objeto en train y test) invalida la evaluación.

## 3.3 Descenso de gradiente, tasa y tamaño de lote

**θₜ₊₁ = θₜ − η · ∇L(θₜ)**

η es la tasa de aprendizaje. Si es demasiado alta, los pasos pueden saltar el mínimo, oscilar o divergir. Si es demasiado baja, la pérdida baja lentamente. SGD usa el gradiente de un lote; Adam adapta escalas efectivas por parámetro mediante momentos del gradiente.

Batch pequeño: estimación ruidosa del gradiente, menos memoria y más actualizaciones por época. Batch grande: gradiente más estable y más memoria por lote. No hay un tamaño universalmente óptimo.

**Ejemplo.** Si una red de 5 clases predice uniformemente, la entropía cruzada por ejemplo es ln(5) ≈ 1,609. Para 10 clases es ln(10) ≈ 2,303. Es un baseline de predicción uniforme, no una prueba automática de que todas las imágenes sean tratadas exactamente igual: conviene inspeccionar las probabilidades.

## 3.4 Parámetros de una red densa

**Parámetros Dense = entradas × neuronas + neuronas (sesgos)**

**Ejemplo resuelto.** Red 784 → 128 → 10: primera capa 784×128 +128 =100.480; segunda 128×10 +10=1.290; total 101.770 parámetros. Para cambiar el ejemplo, sustituye el número de entradas, neuronas y salidas y suma pesos y sesgos por capa.

> **No infieras demasiado de una curva.** Una pérdida alta o pegada al baseline sugiere un problema, pero no identifica por sí sola la causa (ReLU muertas, tasa excesiva, etiquetas erróneas, bug de preprocesado, etc.). Inspecciona activaciones, gradientes, logits, etiquetas y datos.

# Unidad 4 · CNN, clasificación, métricas y augmentation

## 4.1 Convoluciones y parámetros de CNN

**Dimensión salida = floor((N + 2P − K)/S) + 1**

**Parámetros Conv2D = (K_h × K_w × C_in + 1) × filtros**

El +1 corresponde al sesgo de cada filtro. Los pesos se comparten por todas las posiciones espaciales. La cantidad de activaciones puede ser grande aunque los parámetros sean pocos.

**Ejemplo resuelto.** Entrada 28 × 28 × 3, 16 filtros 3 × 3, padding 1, stride 1: salida 28 × 28 × 16. Parámetros: (3×3×3+1)×16 = 448. Si se usa padding 0, la salida pasa a 26 × 26 × 16.

## 4.2 Pooling y Flatten

MaxPooling conserva el máximo de cada ventana; AveragePooling calcula su media. Ambos reducen dimensión espacial. MaxPooling preserva respuestas fuertes, AveragePooling suaviza. Flatten convierte un tensor en vector y puede hacer que una Dense posterior tenga muchísimos parámetros.

Dos capas 2×2 con stride 2 reducen cada dimensión espacial aproximadamente a una cuarta parte respecto a la entrada. Revisa siempre si el tamaño es divisible y qué padding/stride usa la implementación.

## 4.3 Por qué hacen falta activaciones no lineales

Componer transformaciones afines produce otra transformación afín. Si todas las capas son lineales, una pila profunda puede reducirse matemáticamente a una sola capa. ReLU, sigmoid, tanh u otra activación no lineal permite modelar fronteras y funciones más complejas.

## 4.4 Matriz de confusión y métricas

|               | **Predice positivo** | **Predice negativo** |
|---------------|----------------------|----------------------|
| Real positivo | VP                   | FN                   |
| Real negativo | FP                   | VN                   |

**Precisión = VP/(VP+FP) · Recall = VP/(VP+FN)**

**Accuracy = (VP+VN)/N · F1 = 2·Precisión·Recall/(Precisión+Recall)**

Precisión responde: de lo que he marcado como positivo, ¿cuánto es correcto? Recall responde: de todos los positivos reales, ¿cuántos he encontrado? F1 es la media armónica de precisión y recall. Accuracy mide aciertos globales y puede ser engañosa con clases desbalanceadas.

**Ejemplo variante.** Hay 200 piezas defectuosas y 800 correctas. El detector encuentra 180 defectuosas, deja escapar 20 y marca como defectuosas 40 piezas correctas. Entonces VP=180, FN=20, FP=40, VN=760. Precisión=180/220=81,8 %; recall=180/200=90 %; accuracy=940/1000=94 %; F1≈85,7 %. En seguridad industrial prioriza recall de defectos, pero vigila las falsas alarmas.

## 4.5 Data augmentation, Cutout y TTA

La transformación debe mantener la etiqueta. En objetos con orientación semántica (señales, dígitos, roscas), el volteo o la rotación grande puede cambiar la clase. Brillo, contraste, traslación y zoom moderados suelen ser más seguros, siempre que reflejen variaciones plausibles.

- Cutout: oculta una región y fomenta robustez a oclusiones. Si tapa justo el rasgo que define la clase, la etiqueta deja de ser coherente.

- TTA: transforma varias veces una imagen en inferencia y combina predicciones. Puede ganar estabilidad/precisión y aumenta latencia casi en proporción a las vistas.

- Las imágenes generadas deben revisarse. El modelo puede aprender artefactos o una distribución distinta de la real.

# Unidad 5 · Arquitecturas, transfer learning y detección

## 5.1 Convolución 1 × 1 e Inception

Una convolución 1 × 1 mezcla canales en cada posición espacial y puede reducir canales antes de aplicar una convolución espacial grande. Se conoce como cuello de botella. Reduce parámetros y operaciones cuando la reducción de canales compensa el coste de esa capa adicional.

**Ejemplo.** Entrada de 192 canales, salida de 32 filtros 5×5: directa (25×192+1)×32=153.632. Reduciendo 192→16 con 1×1: (192+1)×16=3.088; después (25×16+1)×32=12.832; total 15.920. La reducción resulta aproximadamente 9,65 veces.

## 5.2 Gradiente desvanecido y ResNet

En retropropagación se multiplican derivadas a través de capas. Si muchas tienen magnitud inferior a 1, el gradiente hacia capas tempranas puede hacerse diminuto. Una conexión residual suma la entrada al resultado de un bloque: y=x+F(x). Su derivada contiene el término identidad, que facilita el flujo del gradiente.

## 5.3 VGG frente a ResNet e Inception

- VGG: arquitectura secuencial, convoluciones 3×3 y cabeza densa grande; muchos parámetros pueden concentrarse en las capas totalmente conectadas.

- ResNet: bloques residuales, profundidad mayor y optimización facilitada por atajos; cabeza global average pooling más compacta.

- Inception: ramas paralelas con varios tamaños de filtro y cuellos de botella 1×1 para reducir coste.

El número de parámetros depende de la versión y de incluir la cabeza de clasificación. Para comparar, fija la implementación, la cantidad de clases y si se cuenta include_top.

## 5.4 Transfer learning y fine-tuning

Con pocos datos, se reutiliza una red preentrenada como extractor. Primero se congela la base y se entrena una cabeza nueva. Después se descongelan gradualmente las capas superiores con una tasa baja. Las primeras capas suelen capturar bordes y texturas genéricas; las capas superiores son más específicas de la tarea de origen.

El preprocesado debe coincidir con el entrenamiento original. InceptionV3, en su configuración habitual, escala RGB a aproximadamente \[-1,1\]. Alimentar \[0,255\] mantiene dimensiones válidas pero cambia la distribución. Al hacer fine-tuning con pocos ejemplos, BatchNorm suele mantenerse en modo inferencia para no desestabilizar sus estadísticas.

## 5.5 Detección: dos etapas y una etapa

> **Método.** | **Idea**                                                | **Ventaja/limitación**
| Faster R-CNN | RPN propone regiones; después clasifica y ajusta cajas. | Suele priorizar precisión, pero requiere más etapas y tiempo.           |
| YOLO         | Predice cajas y clases en una pasada.                   | Rápido; los objetos pequeños y la resolución pueden ser puntos débiles. |

## 5.6 IoU y NMS

**IoU = área(intersección) / área(unión)**

**Área(unión) = área(A) + área(B) − área(intersección)**

NMS ordena por confianza, conserva la caja mejor puntuada y suprime cajas de la misma clase que se solapan con ella por encima de un umbral IoU. Un umbral bajo elimina más solapamientos, pero puede borrar objetos reales cercanos; uno alto puede dejar duplicados.

**Ejemplo.** Caja A tiene área 100, caja B área 80 y su intersección es 60. Unión=100+80−60=120; IoU=60/120=0,5. Si el umbral NMS es 0,5 y la regla suprime cuando IoU supera estrictamente el umbral, el resultado depende de si se usa \> o ≥; en los ejercicios suele tomarse el criterio de supresión cuando alcanza/supera el umbral indicado. Comprueba la convención del enunciado.

## 5.7 Anchors

Los anchors son plantillas de ancho y alto asociadas a celdas de la rejilla. La red predice desplazamientos del centro y escalas relativas; en YOLOv3 se representa típicamente bw=pw·e^tw y bh=ph·e^th. Los objetos se asignan al anchor que mejor se ajusta según IoU y reglas de la implementación.

Si las cajas del dataset tienen relaciones ancho/alto diferentes de los anchors, se ajustan mal. Se pueden recalcular con k-means usando distancia 1−IoU y el tamaño de entrada de la red. Pasar de B anchors a B′ anchors multiplica las salidas por celda y las cajas candidatas, no el coste del backbone.

**Ejemplo.** Objeto 200×30 y anchor 100×80, centrados: intersección=100×30=3.000; áreas=6.000 y 8.000; unión=11.000; IoU=0,273. Un anchor ancho y bajo probablemente encajaría mejor.

# Unidad 6 · Segmentación y modelos generativos

## 6.1 Detección frente a segmentación

Detección entrega cajas delimitadoras, clases y puntuaciones. Segmentación asigna una clase a cada píxel. Si se necesita el contorno de un órgano o tumor, una caja es insuficiente: se necesita una máscara.

## 6.2 U-Net, FCN y SegNet

- FCN: sustituye capas densas por operaciones totalmente convolucionales y amplía mapas de baja resolución. Sin atajos espaciales, los contornos pueden ser gruesos.

- SegNet: guarda índices de max-pooling del codificador y los utiliza para orientar el upsampling; es más eficiente en memoria que guardar todos los mapas.

- U-Net: concatena mapas de alta resolución del codificador con el decodificador; recupera detalle espacial y bordes, a costa de más memoria.

Las conexiones de salto de U-Net no transportan solo semántica: aportan coordenadas y detalle fino de las primeras etapas. La parte profunda aporta contexto semántico.

## 6.3 Segmentación semántica, de instancias y panóptica

> **Tipo.** | **Qué predice**                                                      | **Ejemplo**
| Semántica  | Clase de cada píxel.                                                 | Todos los píxeles de peatones comparten clase.       |
| Instancias | Máscara y etiqueta separada por objeto.                              | Persona 1 y persona 2, aunque se toquen.             |
| Panóptica  | Clase para todos los píxeles e identidad por instancia para objetos. | Peatones individualizados y también carretera/cielo. |

Contar componentes conexas de una máscara semántica falla si dos personas se tocan: se convierten en una única región. Para seguimiento y trayectorias necesitas identidades por instancia.

## 6.4 Métricas de segmentación y desbalanceo

**IoU = VP/(VP+FP+FN)**

**Dice = 2VP/(2VP+FP+FN) = 2·IoU/(1+IoU)**

En máscaras con pocos píxeles positivos, la accuracy puede ser alta aunque el modelo no detecte nada, porque domina el fondo. Evalúa IoU o Dice de la clase minoritaria y también recall. Para entrenar, considera entropía cruzada ponderada, Dice loss o focal loss.

**Ejemplo resuelto.** Máscara real con 80 píxeles del objeto. La predicción tiene 100 píxeles, de los que 60 coinciden: VP=60, FP=40, FN=20. Precisión=60/100=0,60; recall=60/80=0,75; IoU=60/(60+40+20)=0,50; Dice=120/(120+40+20)=0,667.

## 6.5 Mask R-CNN, RoI Pooling y RoI Align

Mask R-CNN combina una propuesta de regiones, una cabeza que clasifica y ajusta cajas y una rama que predice máscara por región. RoI Pooling cuantiza coordenadas al mapa de características, lo que puede desplazar bordes. RoI Align conserva coordenadas fraccionarias y calcula valores mediante interpolación bilineal; por eso es más adecuado para máscaras precisas.

Si el stride del mapa es 16, una celda equivale a 16 píxeles de la imagen. Un error de media celda son 8 píxeles; truncar puede acercarse a un stride completo. En clasificación el objeto suele seguir dentro de la región; en segmentación, el desplazamiento afecta la alineación del contorno.

## 6.6 GAN: generador, discriminador y colapso de modo

Una GAN contiene un generador G que crea muestras y un discriminador D que intenta distinguir muestras reales de generadas. Entrenan de forma adversaria. Si D devuelve 0,5, no distingue; eso puede indicar equilibrio o un discriminador demasiado débil. No basta con observar las pérdidas.

- Colapso de modo: G genera pocas variantes o casi la misma imagen para muchas semillas.

- Evalúa muchas semillas, compara con datos reales y usa métricas complementarias como FID/KID y rendimiento downstream en datos reales.

- FID compara distribuciones de características extraídas de imágenes reales y sintéticas. Menor suele ser mejor en la misma configuración; no es una tasa de acierto ni se interpreta en porcentaje.

## 6.7 Difusión y generación condicionada por texto

Un modelo de difusión aprende a invertir un proceso que añade ruido gradualmente. En generación comienza desde ruido y aplica una secuencia de pasos de eliminación de ruido. Más pasos pueden mejorar la calidad hasta un límite, pero elevan el tiempo de inferencia. No hace falta reentrenar solo para cambiar el número de pasos.

En modelos texto-imagen como Stable Diffusion, el prompt se codifica en embeddings de texto y condiciona la U-Net mediante atención cruzada. Classifier-free guidance regula el peso de la condición. La salida debe validarse: un generador puede introducir artefactos o no reproducir variaciones reales de defectos.

## 6.8 Pautas de partida DCGAN

> **Componente.** | **Pauta habitual**
| Generador      | BatchNorm en capas internas; ReLU en capas internas; tanh en salida.          |
| Discriminador  | LeakyReLU; BatchNorm salvo en la entrada según la arquitectura base.          |
| Convoluciones  | Convoluciones con stride para downsampling/upsampling en vez de pooling fijo. |
| Optimización   | Adam con β₁ cercano a 0,5; una tasa inicial habitual es 0,0002 para ambos.    |
| Equilibrio     | Ajustar capacidad y ritmo de G y D; revisar muestras, no solo pérdidas.       |
| Inicialización | Pesos iniciales normales de media 0 y desviación típica aproximada 0,02.      |

> **Cuidado.** Las recomendaciones DCGAN son puntos de partida históricos, no garantías. La estabilidad depende de arquitectura, normalización, datos, optimizador y balance entre generador y discriminador.

# Hoja rápida de fórmulas

> **Tema.** | **Fórmula / regla**
| Niveles de cuantización       | 2^b                                                                            |
| Muestreo Nyquist              | fs ≥ 2f; píxeles por periodo ≥ 2                                               |
| Frecuencia espacial           | f = 1/T                                                                        |
| Memoria por frame             | W × H × canales × bits/canal / 8                                               |
| Bytes/s vídeo                 | bytes/frame × FPS                                                              |
| Tamaño de salida conv/pooling | floor((N + 2P − K)/S) + 1                                                      |
| Parámetros Conv2D             | (K_h × K_w × C_in + 1) × filtros                                                |
| Parámetros Dense              | entradas × neuronas + neuronas                                                 |
| Precisión                     | VP/(VP+FP)                                                                     |
| Recall                        | VP/(VP+FN)                                                                     |
| Accuracy                      | (VP+VN)/N                                                                      |
| F1                            | 2PR/(P+R)                                                                      |
| IoU                           | intersección/unión = VP/(VP+FP+FN)                                             |
| Dice                          | 2VP/(2VP+FP+FN)                                                                |
| Anchor centrado               | intersección = min(ancho_objeto, ancho_anchor) × min(alto_objeto, alto_anchor) |
| GAN en equilibrio ideal       | D(real)≈D(fake)≈0,5; no certifica calidad por sí solo.                         |

# Checklist antes de entregar una respuesta

- ¿He indicado si uso bytes, MB o MiB y si el vídeo está comprimido?

- ¿He comparado píxeles por periodo con el mínimo de Nyquist?

- ¿He distinguido resolución espacial, cuantización y rango dinámico?

- ¿He aplicado padding/stride correctamente al calcular dimensiones?

- ¿He contado también los sesgos al calcular parámetros?

- ¿He identificado cuál es la clase positiva al construir la matriz de confusión?

- ¿He elegido precisión o recall según el coste de FP y FN?

- ¿He comprobado que cada augmentation conserva la etiqueta?

- ¿He separado detección, segmentación semántica y segmentación de instancias?

- ¿He interpretado FID como distancia entre distribuciones y no como porcentaje de acierto?

# Mini-banco de variantes para practicar

Intenta resolver estos cambios sin consultar el solucionario. La respuesta se puede obtener aplicando las fórmulas y criterios desarrollados arriba.

- **Muestreo:** un patrón tiene periodo 0,18 mm. Una cámara cubre 0,12 mm/píxel. ¿Cuántas muestras por periodo obtiene? ¿Cumple Nyquist? ¿Cuál es la cobertura máxima teórica en mm/píxel?

- **Cuantización:** una cámara pasa de 10 a 12 bits. ¿Cuántos niveles tiene antes y después? ¿Por qué no se ha duplicado la resolución espacial?

- **Vídeo:** calcula memoria sin comprimir de una imagen 1280 × 720, RGB 8 bits, a 25 FPS durante 12 s.

- **Convolución:** entrada 128 × 128, kernel 5 × 5, padding 2 y stride 2. Calcula la dimensión de salida.

- **CNN:** entrada 28 × 28 × 3, 12 filtros 3 × 3 sin padding. Calcula la forma y el número de parámetros.

- **Métricas:** VP=72, FP=18, FN=8 y VN=202. Calcula precisión, recall, accuracy y F1. ¿Qué métrica priorizarías si los FN son peligrosos?

- **Pooling:** calcula MaxPooling y AveragePooling para la matriz \[\[2,4\],\[6,8\]\].

- **IoU:** dos cajas tienen áreas 120 y 80, e intersección 40. Calcula IoU y decide qué haría NMS con umbral 0,3.

- **Anchor:** objeto 240 × 30 y anchor 120 × 60, centrados. Calcula intersección, unión e IoU. ¿Qué proporción debería tener un anchor mejor?

- **Segmentación:** VP=45, FP=15, FN=5. Calcula precisión, recall, IoU y Dice.

- **Transfer learning:** explica qué revisarías si una red preentrenada obtiene resultados muy malos sin error de ejecución: pesos congelados, preprocess_input, etiquetas, tamaño de imagen y BatchNorm.

- **GAN:** D(real)=0,5 y D(fake)=0,5, pero G produce siempre el mismo objeto. ¿Por qué esto no es equilibrio satisfactorio? ¿Qué pruebas adicionales harías?

# Soluciones del mini-banco

> 1\. 0,18/0,12 = 1,5 muestras por periodo: no cumple. Límite teórico 0,18/2 = 0,09 mm/píxel.
>
> 2\. 10 bits = 1.024 niveles; 12 bits = 4.096 niveles. Aumenta la precisión tonal, no el número de píxeles.
>
> 3\. Frame = 1280×720×3 = 2.764.800 bytes. 25×12 = 300 frames. Total = 829.440.000 bytes = 829,44 MB.
>
> 4\. floor((128+4−5)/2)+1 = floor(127/2)+1 = 63+1 = 64. Salida 64×64 por filtro.
>
> 5\. Salida 26×26×12. Parámetros=(3×3×3+1)×12=336.
>
> 6\. Precisión=72/90=0,80. Recall=72/80=0,90. Accuracy=(72+202)/300=0,9133. F1=2×0,8×0,9/1,7≈0,847. Si FN son caros, prioriza recall.
>
> 7\. MaxPooling=8. AveragePooling=(2+4+6+8)/4=5.
>
> 8\. Unión=120+80−40=160; IoU=40/160=0,25. Con umbral 0,3 no se suprime por solapamiento si la regla es IoU\>0,3.
>
> 9\. Intersección=120×30=3.600; áreas=7.200 y 7.200; unión=10.800; IoU=0,333. Un anchor con proporción cercana a 8:1 se ajustaría mejor que 2:1.
>
> 10\. Precisión=45/60=0,75; recall=45/50=0,90; IoU=45/(45+15+5)=0,6923; Dice=90/(90+15+5)=0,8182.
>
> 11\. Verifica primero el rango de entrada/preprocesado esperado, luego nombres y codificación de etiquetas, tamaño de entrada, capas realmente entrenables, modo de BatchNorm y coherencia de las particiones.
>
> 12\. La salida 0,5 puede deberse a un discriminador débil y la repetición indica colapso de modo. Inspecciona muchas semillas, compara diversidad, entrena un juez independiente y calcula FID/KID con un conjunto real representativo.

# Cierre

La clave de estos temas es elegir la herramienta a partir de la estructura del problema: muestreo y cuantización para digitalizar; filtros para limpiar y extraer cambios; entrenamiento y métricas para generalizar; CNN y transfer learning para aprender rasgos; IoU/NMS/anchors para localizar objetos; máscaras e instancias para delimitar y contar; y evaluación visual más métricas de distribución para juzgar modelos generativos.
