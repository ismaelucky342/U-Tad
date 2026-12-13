# Bitácora de trabajo

Documento interno. No se entrega.

## 6 de diciembre de 2026

### Punto de partida

- El directorio `Unit_4` no existía. El enunciado estaba en `~/Descargas/UtadOnline_VICO_Practica_U4-1.pdf` (15 páginas). Lo copio a `_trabajo/enunciado.pdf`.
- No hay material de la Unidad 4 en el repositorio de la asignatura: solo están las unidades 1, 2 y 3. Trabajo con el enunciado y con la bibliografía estándar de desbalanceo y clasificación.
- La práctica de la Unidad 2 (`Unit_2/AEC2/U2_Practica_Hernandez_Ismael/`) se usa como referencia de estructura, tono y generación del PDF.
- La práctica de la Unidad 1 (`Unit_1/AEC1/U1_Practica_Hernandez_Ismael/`) se usa como referencia de créditos, tablas y estilo de las referencias.

### Entorno

- Python del sistema: 3.14.9. TensorFlow 2.21.0 y Keras 3.15.1 ya instalados.
- `uv` no está disponible. Creo un venv con `--system-site-packages` en `_trabajo/venv` y añado WeasyPrint, nbformat, nbconvert e ipykernel.
- 8 núcleos, 15 GB de RAM, sin GPU. El entrenamiento va en CPU.
- Fashion-MNIST se descarga una vez y se guarda en `data/fashion_mnist.npz` para que la entrega no dependa de la red.
- El primer banco de pruebas con dos convoluciones por bloque tardaba 199 s por época. Lo reduzco a una convolución por bloque (24 y 48 filtros): 30–40 s por época, misma estructura de dos bloques + agrupamiento que pide el enunciado. La arquitectura final tiene 238 114 parámetros.

### Decisiones

1. **Reparto.** 54 000 entrenamiento / 6 000 validación, estratificado con semilla 20260201. El test de 10 000 se queda intacto y equilibrado.
2. **Submuestreo.** Solo entrenamiento y validación, con generadores propios. Minoritarias camisa (6), jersey (2) y abrigo (4) al 8 %. Si la brecha de la base es menor que 2 puntos, repito todo al 4 %.
3. **Semillas.** 20260101 y 20260102, como en la AEC2. Cada corrida fija la semilla antes de construir el modelo.
4. **Arquitectura única.** Conv 24 + BN + ReLU + pool; Conv 48 + BN + ReLU + pool; densa 96 + BN + ReLU + dropout 0,3; salida 10. Adam 1e-3, lote 256, 30 épocas máximo y parada temprana sobre `val_loss` con paciencia 5.
5. **Intervenciones separadas.** I1 pesos balanceados; I2 sobremuestreo con reemplazo hasta 5 400 por clase; I3 mismo conjunto que I2 con aumento solo en minoritarias. I2 e I3 comparten tamaño para que la única diferencia sea el aumento.
6. **Aumento.** Giro horizontal, rotación ±10,8°, traslación ±8 % y zoom ±8 %, con relleno constante. Descarto giro vertical, cizalla y cambios de color. El giro horizontal no cambia la etiqueta en ropa; en dígitos no lo usaría.
7. **Selección de modelos.** La base representativa del Ejercicio 2 es la corrida base con mayor F1 macro de validación. La mejor intervención sale del F1 macro medio en test; dentro de ella, la corrida de los Ejercicios 4 y 5 se elige por F1 macro de validación.
8. **Test equilibrado.** Un assert comprueba 1 000 imágenes por clase antes de medir. Si falla, no se escribe ningún CSV.
9. **Categorías de error.** Se asignan a mano tras ver la galería. El criterio queda en `_trabajo/categorias_errores.md` y la asignación se congela en el código para que el CSV se regenere igual.
10. **Memoria.** PDF generado con WeasyPrint desde HTML, con las cifras interpoladas desde los CSV. Se entrega también el Markdown editable.

### Problemas y cómo se resolvieron

- **La validación se queda desbalanceada.** Es lo que pide el enunciado, pero la parada temprana mira una pérdida dominada por las mayoritarias. Lo dejo así para que las cuatro configuraciones comparen con el mismo conjunto y lo explico en las limitaciones. Como control, guardo el F1 macro de validación de cada corrida.
- **BatchNormalization tarda en estabilizar sus estadísticas.** Con una época, la exactitud de validación se queda en 0,53 aunque la de entrenamiento sea 0,91. No es una fuga: son las medias móviles. A partir de la tercera época se corrige. Lo comprobé antes de escalar el entrenamiento.
- **El aumento con `tf.data.map` elemento a elemento era lento.** Lo implemento con `PyDataset` y aplico las capas a la máscara de minoritarias de cada lote.
- **Reproducibilidad en CPU.** TensorFlow no garantiza el último bit entre ejecuciones con distinto número de hilos. Fijo semillas y 8 hilos, y comparo las dos semillas. Las diferencias de la última décima se declaran, no se maquillan.

### Decisión 8 % → 4 %

- La primera corrida base al 8 % (semilla 20260101) terminó en la época 8 con exactitud 0,8551, F1 macro 0,8475 y una brecha de 0,76 puntos. El F1 de camisa fue 0,540, el de abrigo 0,670 y el de jersey 0,780.
- La brecha quedó por debajo del umbral de 2,0 puntos que había fijado. Aplico la regla del enunciado y repito todo con fracción 0,04. No toco ningún otro hiperparámetro.
- La validación al 4 % tiene 24 ejemplos por minoritaria; la matriz del test sigue con 1 000 por clase. Es una validación muy pequeña para las minoritarias, y eso afecta a la parada temprana. Lo dejo escrito porque es una limitación real, no un detalle.

### Pendiente

- Entrenar las ocho corridas al 4 %.
- Revisar la galería y asignar categorías.
- Generar la memoria y la ficha.
- Ejecutar la libreta en limpio, empaquetar y revisar la rúbrica.
