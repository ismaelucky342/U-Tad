# Plan de la práctica U5 — Transfer learning instrumentado

Práctica individual: **«Transfer learning instrumentado: diagnosticar antes de entrenar»**.
Entrega: `U5_Practica_Hernandez_Ismael.zip`. Autor: Ismael Hernández.

Este plan se escribe después de revisar el enunciado de la Unidad 5 y la rúbrica, y
después de auditar las entregas de las Unidades 2, 3 y 4 para no repetir sus errores.
Las comprobaciones concretas de esa auditoría están en
`_trabajo/auditoria_rubrica_u4_u3_u2.md`.

## 1. Reglas de trabajo heredadas de las prácticas anteriores

- **La entrega tiene que reproducirse en limpio.** El código entregado es la única
  fuente de los CSV, las figuras y la memoria. Antes de empaquetar se copia la entrega
  a un directorio temporal, se ejecuta desde cero y se comparan los resultados. No se
  entrega ningún CSV que el código no regenere.
- **El README describe exactamente lo que existe.** Si se cita un fichero, está en el
  zip; si se genera un PDF, es el PDF que se entrega. Nada de rutas que solo existen
  en el equipo de trabajo.
- **Cero restos de edición.** La memoria se genera desde una fuente y se revisa el PDF
  final: sin Markdown suelto, sin numeración duplicada de figuras, sin saltos de
  apartados, sin pies de figura ilegibles.
- **Las decisiones se justifican, no solo se registran.** Cada umbral, tasa, época o
  configuración tiene motivo escrito antes de medir y una comprobación en el código.
  Si un resultado contradice la hipótesis, se escribe la contradicción y se cambia la
  conclusión, no se maquilla.
- **Un test, una sola evaluación.** El test no se usa para elegir época, backbone,
  configuración ni umbral. La elección del backbone para la fase 2 se hace con
  validación; el test se mide una vez al final de cada fase y se reporta.
- **Presupuesto comparable.** Todas las configuraciones que se comparan usan los
  mismos datos, lotes, épocas máximas, criterio de parada y semilla. Si algo cambia
  (por ejemplo, el número de parámetros entrenables), se declara y se mide.
- **Errores de método no se dejan «como limitación».** Si la parada temprana, el
  criterio de selección o el diseño de una intervención tiene un sesgo conocido, se
  corrige en el diseño o se mide su efecto. En esta práctica el equivalente es: la
  pérdida de validación y la exactitud de validación se guardan juntas, el salto tras
  el descongelado se cuantifica y el criterio de selección de configuración se
  declara antes de mirar test.
- **Figuras legibles y autoexplicativas.** Pies con backbone, resolución, tasa de
  aprendizaje, bloques descongelados y modo de BN. Ejes con unidades, escalas
  comparables, sin paneles vacíos, sin etiquetas flotando y sin confianzas redondeadas
  a `1.00`.
- **Memoria breve y densa.** Se evitan tablas gigantes que ya están en los CSV; las
  cifras se citan en el texto y se acompañan de su interpretación. Las figuras se
  numeran una sola vez y cada pie tiene su cifra principal.

## 2. Decisiones de partida

| Tema | Decisión | Motivo |
|---|---|---|
| Dataset | CIFAR-10 (50 000 train, 10 000 test) | Lo fija el enunciado |
| Partición | Subconjunto estratificado fijo por presupuesto de CPU: 2 000 train (200/clase), 1 000 validación (100/clase), semilla 20260101; test completo intacto (10 000, 1 000 por clase) | Permite recorrer la rejilla completa en CPU sin tocar test |
| Resolución | 96×96 con `tf.image.resize` bilineal | ResNet50 y MobileNetV2 reducen 32×32 a 1×1 (pérdida de mapa); a 96×96 el mapa final es 3×3 en ambos y el coste en CPU es menor que a 128×128 (4×4) |
| Backbones | ResNet50 y MobileNetV2 con pesos ImageNet (`include_top=False`) | Los dos modelos del enunciado |
| Preprocesado | `preprocess_input` propio de cada backbone, aplicado una sola vez y sobre copia | Evita el fallo silencioso de doble preprocesado |
| Cabeza | `GlobalAveragePooling2D` → `Dense(10, softmax)` | 20 490 parámetros en ResNet50 y 12 810 en MobileNetV2; se compara con `Flatten` en número de parámetros |
| Semilla principal | 20260101 | Coherente con U2 y U3 |
| Fase 1 | Base congelada; cabeza entrenada; parada temprana sobre `val_loss` (paciencia 5, restaurar mejores pesos); máx. 30 épocas | Es la fase barata y fija la referencia |
| Selección de backbone | Mayor `val_acc` en la época óptima de la fase 1; desempate por menor `val_loss` | Se decide sin mirar test |
| Fase 2 | Barrido 3 profundidades × 3 tasas (9 combinaciones) con BN en modo inferencia; más la comparación BN entrenamiento sobre la mejor combinación (10 filas) | Rejilla del enunciado |
| Profundidades | Último bloque residual / dos últimos bloques residuales / toda la base | Se definen en el código por nombre de capa y se verifican los parámetros |
| Tasas fase 2 | 1e-3, 1e-4, 1e-5 | Rejilla del enunciado; una décima parte de la fase 1 (1e-3) como punto de partida |
| Parada fase 2 | `val_loss` con paciencia 2 y restaurar mejores pesos; máx. 3 épocas | Mismo presupuesto para las diez filas; se guardan también `val_acc` y `val_f1_macro` |
| Semillas | Fijar `random`, `numpy`, `tf` y `keras.utils.set_random_seed`; determinismo de operaciones cuando sea posible | Reproducibilidad verificada en limpio |
| Entorno | Python 3.14 + TensorFlow CPU 2.22; sin GPU. Versiones fijadas en `requirements.txt` y hardware en `outputs/entorno.txt` | La máquina no tiene GPU; se declara |
| Pesos | No se incluyen en el zip. El código los guarda en `_trabajo/artefactos/` durante la ejecución y los borra al empaquetar | El enunciado prohíbe incluir pesos salvo petición expresa |
| Datos | CIFAR-10 se descarga con Keras si no está en caché; `data/prueba_a/` contiene las seis fotos de la prueba A con su fuente | Prueba A necesita imágenes reconocibles por ImageNet; se documenta la fuente |

## 3. Fases de ejecución

### Fase 0. Reconocimiento y andamiaje

- [x] Leer el enunciado y la rúbrica; copiar el enunciado a `_trabajo/`.
- [x] Auditar U2, U3 y U4 y escribir el documento de lecciones.
- [x] Crear la estructura de trabajo y de entrega.
- [ ] Crear el venv de U5 e instalar versiones fijadas.
- [ ] Comprobar que CIFAR-10 y los pesos ImageNet se descargan y que las métricas base funcionan.

**Hecho cuando:** el venv importa TensorFlow, Keras, NumPy, pandas, scikit-learn, matplotlib, seaborn, mistune y WeasyPrint; CIFAR-10 está disponible; el plan y los criterios están escritos.

### Fase 1. Criterios y predicciones antes de entrenar

- [ ] Escribir `_trabajo/criterios_declarados.md` con todas las decisiones y umbrales.
- [ ] Escribir `_trabajo/predicciones.md` con cifras o rangos esperados antes de medir.
- [ ] Sellar ambos con SHA-256 y hora.

**Hecho cuando:** los dos ficheros están escritos antes de cualquier CSV de `outputs/` y las predicciones son comprobables.

### Fase 2. Ejercicio 0 (pruebas de cordura)

- [ ] **Prueba A.** Cargar ResNet50 y MobileNetV2 con cabeza ImageNet; pasar seis fotografías de objetos comunes con el preprocesado propio de cada backbone y guardar las predicciones textuales (top-3 con probabilidad). Se repite con el preprocesado del otro backbone o con doble preprocesado como control si se quiere mostrar el fallo.
- [ ] **Prueba B.** Tomar 200 imágenes de entrenamiento, montar el modelo completo tal como se entrenará (sin regularización ni aumento), sobreajustar hasta exactitud de entrenamiento ≥ 0,99; reportar exactitud alcanzada y épocas necesarias.
- [ ] **Prueba C.** Construir la fase 1 y descongelar la fase 2; llamar a `resumen_parametros` y escribir `outputs/parametros_por_fase.csv` con entrenables, congelados y porcentaje. Verificar que los entrenables cambian entre fases y entre profundidades.
- [ ] Dejar las tres salidas en `outputs/` y en la memoria.

**Hecho cuando:** las tres pruebas pasan y sus evidencias están en CSV/texto.

### Fase 3. Ejercicio 1 (fase 1 con los dos backbones)

- [ ] Implementar extracción de features congeladas y cabeza común. La extracción se hace una vez por backbone y se cronometra; el tiempo por época equivalente = pasada del backbone sobre train + época de cabeza (documentado).
- [ ] Entrenar la cabeza con parada temprana; guardar historial, métricas de validación y test; escribir `outputs/fase1.csv` con las columnas exactas.
- [ ] Calcular la tabla de parámetros GAP frente a Flatten para ambos backbones (`outputs/cabeza_gap_vs_flatten.csv`).
- [ ] Elegir el backbone para la fase 2 por validación y dejarlo escrito.
- [ ] Guardar pesos de fase 1 en `_trabajo/artefactos/` para reutilizarlos en todas las filas de fase 2.

**Hecho cuando:** `fase1.csv` tiene dos filas con las columnas exactas y cada fila se regenera desde el código.

### Fase 4. Ejercicio 2 (fase 2, barrido de ajuste fino)

- [ ] Implementar el modelo de ajuste fino que parte siempre de los pesos de fase 1.
- [ ] Comprobar por código que todas las filas parten de los mismos pesos (hash de pesos iniciales) y que los parámetros entrenables coinciden con la profundidad.
- [ ] Ejecutar las 9 combinaciones (3 profundidades × 3 tasas) con BN inferencia y la 10.ª combinación con BN entrenamiento sobre la mejor combinación por `val_acc` (desempate `val_loss`).
- [ ] Guardar `outputs/fase2.csv` con las columnas exactas y una fila por combinación; guardar también `outputs/fase2_detalle.csv` con tiempos, F1, hash de pesos y número de épocas.
- [ ] Guardar curvas por configuración en `outputs/curvas.csv` (fase 1 + fase 2 de la mejor configuración, con bloque `fase1`/`fase2`).

**Hecho cuando:** hay 10 filas, los entrenables son coherentes con la profundidad y el delta frente a fase 1 está calculado.

### Fase 5. Ejercicio 3 (incidencias)

- [ ] Escribir `memoria/incidencias.md` con una entrada por cada uno de los seis fallos del enunciado, con Síntoma, Hipótesis, Comprobación y Resultado.
- [ ] Incluir las incidencias reales encontradas en esta práctica y las comprobaciones de los fallos que no ocurrieron.

**Hecho cuando:** las seis entradas están completas, con comprobación real (código, cifra o test) y no solo suposición.

### Fase 6. Ejercicio 4 (lectura cuantitativa de curvas)

- [ ] Generar la figura de pérdida y exactitud de las dos fases concatenadas con línea vertical del descongelado y marcas de épocas óptimas.
- [ ] Extraer y reportar las siete cifras: época óptima y `val_loss` de fase 1; época óptima y `val_loss` de fase 2; salto de `val_loss` en la primera época tras descongelar; épocas hasta superar el mejor resultado de fase 1; brecha train−val al final de cada fase; mejora total de test; coste en tiempo de fase 2 frente a fase 1 y si compensa.
- [ ] Escribir las cifras en un CSV (`outputs/lectura_curvas.csv`) y citarlas en la memoria.

**Hecho cuando:** las siete cifras existen, salen del CSV y están interpretadas en el texto (incluido el «no compensa» si procede).

### Fase 7. Ejercicio 5 (evaluación final y análisis de errores)

- [ ] Evaluar una sola vez el modelo elegido (mejor configuración por validación) sobre test: exactitud, F1 macro, F1 por clase.
- [ ] Matriz de confusión normalizada por filas con clases etiquetadas (y matriz de conteos como auxiliar).
- [ ] Ranking de confusiones; explicar las tres principales con una razón visual concreta y citar imágenes de la galería.
- [ ] Galería de 12 errores con clase real, clase predicha y confianza con al menos 3 decimales (sin redondear a 1,00), más la categoría de causa revisada a mano.
- [ ] Párrafo final con **una sola intervención** concreta justificada con una cifra obtenida (no una lista).

**Hecho cuando:** métricas, matriz, ranking, galería y propuesta son coherentes entre sí y están en PDF y datos.

### Fase 8. Memoria y comunicación

- [ ] Generar `memoria/informe.pdf` desde `_trabajo/memoria_fuente/informe.md` con las cifras interpoladas desde los CSV.
- [ ] Revisar el PDF página a página: sin restos de Markdown, figuras numeradas una vez, índices completos, pies con todos los hiperparámetros, tablas sin desbordes.
- [ ] Comprobar que cada afirmación cuantitativa se puede rastrear a un CSV generado por el código.

**Hecho cuando:** el PDF final es legible, coherente con los datos y contiene todas las evidencias.

### Fase 9. Reproducibilidad y cierre

- [ ] Crear `codigo/requirements.txt` con versiones fijadas y `outputs/entorno.txt` con versiones y hardware.
- [ ] Ejecutar en limpio en `/tmp/opencode/aec5_limpio` con un venv nuevo y el zip descomprimido; comprobar que regenera CSV, figuras y PDF.
- [ ] Verificar con script externo: filas y columnas de los cuatro CSV obligatorios, coherencia de métricas, figuras referenciadas, ausencia de pesos en el zip, ausencia de restos de formato.
- [ ] Empaquetar `U5_Practica_Hernandez_Ismael.zip` con la estructura obligatoria y comprobar tamaño (< 200 MB) y contenido.

**Hecho cuando:** la ejecución limpia pasa y el zip tiene exactamente la estructura pedida.

## 4. Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| El entrenamiento en CPU es lento | 96×96, subconjunto estratificado fijo de 2 000 imágenes de entrenamiento y 1 000 de validación (test completo de 10 000), precomputar features en fase 1 y entrenar solo el sufijo descongelado en la fase 2 |
| El modelo no llega a memorizar 200 imágenes | Subir épocas o tasa solo en la prueba B, sin regularización, y documentar la curva |
| Fuga de test o selección con test | Separar `elegir_*` de funciones que reciben `y_val`; asserts que comprueban que test no entra en decisiones |
| Parada temprana con `val_loss` sesgada | Guardar y reportar también `val_acc` y `val_f1_macro`; no ocultar discrepancias |
| Figura de galería con confianzas `1.00` | Formatear con 3 decimales y mostrar la probabilidad real de la clase predicha |
| README/memoria desincronizados | Generar la memoria desde CSV de la misma ejecución y comprobar nombres citados con un verificador |
| Zip demasiado grande por datos o pesos | No incluir pesos; CIFAR-10 se descarga si falta; el zip solo lleva código, memoria, figuras, CSV y fotos de la prueba A |
