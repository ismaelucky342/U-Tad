# Auditoría de las entregas U2, U3 y U4 y medidas para U5

Documento interno. Recoge lo que la rúbrica señaló en las prácticas anteriores y
cómo se previene cada problema en la AEC5.

## U4 (3,8/10) — errores que no se repiten

### Corrección técnica (1,2/3)

| Fallo | Causa | Medida preventiva en U5 |
|---|---|---|
| La parada temprana usaba `val_loss`, dominada por clases mayoritarias, y con 24 imágenes por minoritaria no se cambió ni se midió su efecto | Se dejó «como limitación» | En U5 se guardan `val_loss`, `val_acc` y `val_f1_macro`; el criterio de parada se declara y se comprueba su efecto en el mismo presupuesto |
| El presupuesto no era comparable entre intervenciones (cambia el número de ejemplos por época) | Se dejó «como limitación» | En U5 todas las filas de cada barrido usan los mismos datos, lote, épocas, paciencia y criterio de parada; además se guarda y reporta el coste real |
| I3 transformaba **todas** las minoritarias y la red aprendía «transformada = minoritaria»; recall de camisa 0,07–0,08 | No se conservaban originales | En U5 no hay aumento de datos; las variantes cambian solo profundidad, tasa y BN, y se verifica con `assert` que cada fila cambia lo que debe |

### Evidencia cuantitativa (1,2/4)

| Fallo | Medida preventiva en U5 |
|---|---|
| I3 sin explicar; se cerraba la memoria pidiendo revisarlo | Cualquier anomalía se explica con una comprobación concreta antes de cerrar |
| Recomendación contradicha por los propios datos (precisión de I3) | La conclusión se escribe después de mirar la tabla y se contrasta con todas las cifras |
| Ruido aplicado a medias: se llamaba conclusiva a una diferencia de 1,36 puntos con 2 semillas y se desplegaba I1 | En U5 se fija el criterio de selección **antes** de medir y se cumple; si dos configuraciones están dentro del ruido, se dice |
| Comprobación anunciada y no hecha (validación vs test) | Las cifras de validación y test se tabulan juntas para todas las decisiones |
| Autopsia: recuento sin justificar, «etiqueta discutible» sin asignar, conclusión de representación sin evidencias | En U5 la galería tiene 12 casos con causa asignada y justificada uno a uno; la propuesta final es **una** intervención ligada a una cifra |
| Explicaciones visuales genéricas | Cada explicación cita una imagen concreta de la figura y un rasgo observable |
| Cifras no regenerables (8 % frente a 4 %, tasas calculadas a mano) | Todo número de la memoria sale de un CSV que el código del zip regenera en limpio; no hay scripts «de trabajo» que produzcan cifras entregadas |

### Figuras y comunicación (1/1,5)

| Fallo | Medida preventiva en U5 |
|---|---|
| Pies sin configuración | Plantilla de pie obligatoria: backbone, resolución, LR, bloques descongelados, BN, semilla |
| Galería con confianzas redondeadas a 1.00 y sin causa | Confianza a 3 decimales, causa explícita en cada panel y en CSV |
| Memoria exportada de Notion con restos y saltos de apartado | Memoria generada desde Markdown con script propio y verificador de restos (`*`, `#`, `` ` ``, números duplicados) |
| Figuras con rótulos flotando / letra ilegible | Revisión página a página con rasterizado y comprobación de paneles vacíos |

### Reproducibilidad (0,4/1,5)

| Fallo | Medida preventiva en U5 |
|---|---|
| `practica_u4.py` no importaba: la cabecera decorativa estaba antes de `from __future__ import annotations` | El módulo entregable empieza por el docstring y solo después los imports; `from __future__` es la primera instrucción |
| El cuaderno fallaba al ejecutarse en limpio | Prueba obligatoria en directorio temporal con el zip descomprimido |
| La figura de categorías no se generaba si faltaban causas | No hay figuras condicionales: si falta un dato, el código falla con un error claro en lugar de omitir la figura |
| El README citaba `memoria/memoria_u4.md` y `memoria/figuras/` inexistentes | Verificador automático que comprueba que todo nombre de fichero citado existe en el zip |
| El código generaba otros PDF de los entregados | Se entrega exactamente el PDF que genera el código, y el README lo dice |

## U3 (8,5/10) — lo bueno y lo mejorable

Lo que se conserva: función de experimento parametrizada y reutilizada; partición fija
sin fugas; verificación de que cada variante cambia una sola clave; validación cruzada
pareada; modos de prueba; ejecución limpia verificada; determinismo; `requirements`
con versiones; y la entrega coincide con lo que produce el código (esto último falló
en U3: el README decía que el script generaba `informe.pdf` y se entregaban otros dos
PDF; en U5 se corrige definitivamente).

Lo que se mejora:
- El umbral de ruido (`0,0008`) no se aplicaba de forma coherente a las variantes cuya
  desviación era mayor que el umbral. En U5, el umbral de comparación es la desviación
  entre semillas o el error estándar y se aplica a todas las filas.
- Los límites derivados (por ejemplo el doble de la desviación) se explican en la
  memoria, no solo en un CSV.
- Los pies de figura generados deben ser legibles; se fija un tamaño mínimo de letra
  en los pies (~8,5–9 pt en el PDF) y se revisa el rasterizado.
- No dejar restos de exportación ni saltos en la numeración de secciones.
- En la curva de capacidad, no dejar un panel vacío con rótulos flotando.

## U2 (7,6/10) — lo bueno y lo mejorable

Lo que se conserva: rejillas completas con asserts de filas y columnas; criterios
declarados antes de medir; verificación de cifras contra CSV; tests de propiedades;
ejecución limpia comparando CSV; memoria clara con pies que llevan cifras.

Lo que se mejora:
- Las decisiones del Ejercicio 1 estaban registradas pero no justificadas: por qué se
  calibra un filtro con otro ruido, por qué se comparan tamaños de ventana distintos,
  por qué los dos bilaterales tienen los mismos σ. En U5 cada elección de
  configuración tiene un motivo escrito (por qué ese backbone, esa resolución, esa
  profundidad, esa tasa, ese modo de BN).
- La regla «máximo PSNR distinto de A» no garantizaba dos configuraciones realmente
  distintas. En U5 las configuraciones se definen de forma explícita y se comprueba
  que cada fila difiere en la clave que mide el eje.
- El barrido auxiliar que fijaba parámetros no estaba en el código entregado. En U5
  **todos** los barridos, incluida la prueba de memorización y los cálculos de
  parámetros, se ejecutan desde el código entregable.
- La memoria era demasiado larga (19 páginas, 9.400 palabras) con tablas que ya
  estaban en los CSV. En U5 la memoria será breve (~10–14 páginas), con las tablas
  esenciales y el resto referenciado a CSV.
- Etiquetas «Figura N» duplicadas y restos de Markdown. Se corrige con numeración
  automática y verificador.
- IMG_02 con el fondo saturado no servía como referencia de regiones uniformes. En U5
  las imágenes de la prueba A se eligen para ser reconocibles y se documenta su
  idoneidad; no se usan como referencia de métricas internas.

## Rúbrica U5 — lista de comprobación directa

- [ ] Ejercicio 0 documentado con salida textual de A, exactitud de B y CSV de C.
- [ ] Preprocesado específico de cada backbone, aplicado una vez y con `.copy()`.
- [ ] Dos backbones comparados con misma resolución, cabeza, épocas y semilla.
- [ ] `fase1.csv` con las ocho columnas exactas.
- [ ] `fase2.csv` con las 10 filas (9 + BN) y columnas exactas.
- [ ] Todas las filas de fase 2 parten de los mismos pesos de fase 1 (comprobado).
- [ ] Verificación por código de parámetros entrenables en cada fase.
- [ ] `curvas.csv` con historial de ambas fases de la mejor configuración.
- [ ] Las siete cifras de lectura de curvas presentes e interpretadas.
- [ ] Salto tras el descongelado cuantificado y relacionado con la tasa.
- [ ] Comparación de backbones en exactitud, tiempo por época y parámetros de cabeza.
- [ ] `memoria/incidencias.md` con los seis fallos, cuatro campos y comprobaciones reales.
- [ ] Test evaluado una sola vez y no usado para elegir nada.
- [ ] Matriz normalizada por filas y etiquetada.
- [ ] Galería de 12 errores con clase real, predicha y confianza (3 decimales) y causa.
- [ ] Curvas con descongelado marcado y épocas óptimas señaladas.
- [ ] Pies con backbone, resolución, LR y bloques descongelados.
- [ ] Semillas fijadas, código modular, rutas relativas, requirements con versiones,
      entorno registrado, sin pesos de modelos en el zip.
- [ ] Ejecución limpia en directorio temporal verificada.
- [ ] Estructura interna exacta de `U5_Practica_Apellidos_Nombre.zip` y PDF (no Word).
