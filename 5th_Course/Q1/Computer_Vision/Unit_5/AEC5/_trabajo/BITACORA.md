# Bitácora de trabajo

Documento interno. No se entrega.

## 17 de diciembre de 2026

### Punto de partida

- El directorio `Unit_5/AEC5` solo contenía el enunciado
  `UtadOnline_VICO_Practica_U5.pdf`; lo copio a `_trabajo/enunciado_u5.pdf`.
- Reviso las rúbricas y comentarios de corrección de las AEC2, AEC3 y AEC4 y redacto
  `_trabajo/auditoria_rubrica_u4_u3_u2.md` con las medidas preventivas para U5.
- Escribo `PLAN.md`, `_trabajo/criterios_declarados.md` y
  `_trabajo/predicciones.md`, y los sello con SHA-256 en
  `_trabajo/orden_declaraciones.log` antes de generar resultados.

### Entorno

- Python 3.14.10, TensorFlow CPU 2.22.0, Keras 3.16.0. Sin GPU.
- Máquina: Intel Core i5-8350U, 8 hilos lógicos, 15 GB de RAM.
- Creo el venv en `_trabajo/venv` e instalo las versiones fijadas.
- CIFAR-10 y los pesos ImageNet de ResNet50 y MobileNetV2 se descargan una vez y
  quedan en la caché de Keras (`~/.keras`). Después se guarda el subconjunto fijo en
  `U5_Practica_Hernandez_Ismael/data/cifar10_u5.npz`.

### Decisión de presupuesto de cómputo

- Mido el coste real en CPU antes de fijar el tamaño del subconjunto:
  - Inferencia 96×96: MobileNetV2 ≈ 0,015 s/imagen; ResNet50 ≈ 0,026 s/imagen.
  - Un paso de entrenamiento completo (adelante + atrás): MobileNetV2 ≈ 46 min por
    45 000 imágenes; ResNet50 ≈ 137 min. Entrenar la rejilla de 10 filas sobre las
    45 000 imágenes sería inviable en esta máquina.
  - Prueba exploratoria con 4 000 train / 1 000 val: fase 1 con MobileNetV2 da
    `val_acc` ≈ 0,824; ResNet50 ≈ 0,806. No se usa test en esta prueba.
- Fijo el subconjunto estratificado de 2 000 train (200/clase), 1 000 validación
  (100/clase) y el test completo de 10 000 (1 000/clase), y lo declaro en los
  criterios como limitación de presupuesto. Resolución 96×96 para que el mapa final
  sea 3×3 en ambos backbones y el coste sea menor que a 128×128.
- En la fase 1 se precomputan las características GAP de la base congelada; es
  equivalente exacto a entrenar el modelo con la base congelada y permite entrenar
  la cabeza en segundos. El tiempo por época de `fase1.csv` se define como tiempo
  equivalente de extremo a extremo (pasada del backbone sobre train + época de cabeza)
  y se documenta en `fase1_detalle.csv`.

### Decisiones metodológicas

- La parada temprana vigila `val_loss` y se guardan también `val_acc` y
  `val_f1_macro`; la selección del backbone y de la configuración de fase 2 se hace
  por validación, nunca por test. El test se evalúa una sola vez por modelo al
  terminar.
- La rejilla de fase 2 se ejecuta con BN en modo inferencia (BN congeladas y
  `training=False`) en las 9 combinaciones; la décima fila repite la mejor
  combinación con BN en modo entrenamiento (`training=True` y BN entrenables).
- Las capas anteriores al corte se congelan por nombre de capa y se comprueba el
  número de parámetros entrenables con `trainable_weights` y
  `non_trainable_weights`. Se guarda el hash SHA-256 de los pesos iniciales de cada
  fila y se exige que sea el mismo en las diez filas.

### Pruebas de cordura

- Prueba A: seis fotografías en `data/prueba_a/` (elefante, taza, barco, persona,
  babuino, frutas) con su fuente documentada. Se evalúan los dos backbones con su
  preprocesado específico y dos controles (preprocesado genérico `/255` y doble
  preprocesado).
- Prueba B: 200 imágenes (20 por clase) del subconjunto de entrenamiento, modelo
  completo sin regularización ni aumento, Adam 1e-3, lote 32, hasta 40 épocas o
  exactitud ≥ 0,995. Se ejecuta primero con MobileNetV2 y, si el backbone elegido en
  fase 1 no es MobileNetV2, se repite con el elegido.
- Prueba C: `parametros_por_fase.csv` con fase 1 de ambos backbones y fase 2 del
  backbone elegido para las tres profundidades y los dos modos de BN.

### Pendiente

- Pasar la prueba de humo del script completo.
- Ejecutar el modo completo y revisar figuras, galería de errores y cifras.
- Asignar causas a los 12 errores de la galería y regenerar el análisis.
- Escribir `memoria/incidencias.md` y la memoria, generar `informe.pdf`.
- Verificar en limpio, empaquetar y revisar la rúbrica punto por punto.
