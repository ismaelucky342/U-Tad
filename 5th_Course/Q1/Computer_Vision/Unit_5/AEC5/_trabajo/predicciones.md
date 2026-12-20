# Predicciones antes de medir

Escritas el 17 de diciembre de 2026, antes de generar los resultados definitivos.
Son hipótesis cualitativas y rangos aproximados, no compromisos. Se revisarán al final
y se dirá explícitamente en qué se acertó y en qué no.

## Ejercicio 0

- **Prueba A.** Con el preprocesado específico de cada backbone, ResNet50 y
  MobileNetV2 deberían clasificar correctamente al menos 5 de las 6 fotografías
  corrientes en el top-1, con etiquetas ImageNet razonables (elefante, taza, barco,
  fruta, persona, babuino). Con preprocesado genérico `/255` o con preprocesado
  aplicado dos veces, espero que la exactitud top-1 baje claramente (≤ 3 de 6).
- **Prueba B.** El modelo completo con 200 imágenes debe alcanzar exactitud de
  entrenamiento ≥ 0,99 en menos de 25 épocas; si no, habría un fallo de montaje.
- **Prueba C.** En fase 1 los parámetros entrenables serán exactamente los de la
  cabeza: 20 490 (ResNet50) y 12 810 (MobileNetV2). Al descongelar el último bloque,
  los dos últimos o toda la base, los entrenables crecerán de forma monótona; la
  comprobación por código debe dar números distintos en cada fase.

## Ejercicio 1

- ResNet50 debería obtener algo más de `val_acc` que MobileNetV2 en fase 1 (rango
  esperado: ResNet50 0,78–0,87; MobileNetV2 0,73–0,83 sobre 2 000 imágenes de
  entrenamiento), a costa de un tiempo por época mayor y más parámetros de cabeza
  (20 490 frente a 12 810). ResNet50 tarda aproximadamente entre 1,5 y 2 veces más por
  época que MobileNetV2 en esta CPU.
- Con `Flatten`, los parámetros de la cabeza serán mucho mayores (del orden de
  1,8·10⁵ en ResNet50 y 1,1·10⁵ en MobileNetV2 a 96×96) que con GAP.

## Ejercicio 2

- Al descongelar solo el último bloque o los dos últimos, el ajuste será más estable
  que al descongelar toda la base, especialmente con tasas altas.
- Con `toda_la_base` y tasa `1e-3` espero un deterioro claro en la primera época
  (posible caída de `val_acc` y salto grande de `val_loss`), coherente con la regla de
  bajar la tasa al pasar a fase 2.
- Las tasas `1e-4` y `1e-5` deberían mejorar sobre la fase 1 en alguna configuración
  parcial; la mejor combinación probablemente estará entre `1e-4` y `1e-5` y entre
  «último bloque» y «dos últimos bloques».
- BN en modo inferencia debería ser más estable que BN en modo entrenamiento sobre un
  conjunto de validación pequeño (1 000 imágenes) y lotes de 64.

## Ejercicio 4

- El salto de `val_loss` tras el descongelado será mayor con tasas altas (`1e-3`) y
  menor con `1e-5`.
- La fase 2 tardará al menos una o dos épocas en superar el mejor resultado de fase 1
  en validación; si el ajuste no compensa, la mejora de test será pequeña frente al
  coste de tiempo.

## Ejercicio 5

- Exactitud del mejor modelo en test esperada en torno a 0,75–0,86 (depende de la
  dificultad del subconjunto de 2 000 imágenes), con F1 macro parecido a la exactitud
  porque el test está equilibrado.
- Las confusiones principales serán entre clases visualmente próximas de CIFAR-10:
  gato/perro, automóvil/camión, pájaro/ciervo o avión/barco. La galería mostrará
  imágenes de 32×32 píxeles donde detalles finos son difíciles de distinguir.
