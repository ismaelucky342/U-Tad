# ex00 · Solución razonada

> Intenta el [enunciado](README.md) antes de leer esto.

## 0.1 · Clasifica el fragmento

| # | Bloque | Subparadigma | Justificación |
|---|---|---|---|
| 1 | Imperativo | Estructurado | Pasos explícitos que mutan `res` con secuencia + selección + iteración. |
| 2 | Declarativo | Funcional | Se describe *qué* transformar (`map`/`filter`), sin estado mutable explícito. |
| 3 | Declarativo | (SQL) | Se indica qué datos se quieren; el motor decide cómo obtenerlos. |
| 4 | Imperativo | Orientado a objetos | Se modela el estado con datos + comportamiento encapsulados. |
| 5 | Declarativo | Funcional | Se indica el criterio de orden (`key`), no el algoritmo de ordenación. |
| 6 | Imperativo | Estructurado (E/S por polling) | Bucle con estado y espera activa; consume CPU comprobando. |
| 7 | Declarativo | Reactivo | Flujo de datos + operadores + `subscribe` (patrón Observer). |
| 8 | Imperativo | Estructurado / procedimental | Modifica estado global paso a paso (efecto secundario). |

Nota fina: 1 y 2 resuelven lo mismo; la diferencia es el **estilo**, no el resultado.
Python es multiparadigma y admite ambos.

## 0.2 · Böhm-Jacopini

1. **Secuencia**, **selección** (`if/else`) e **iteración** (`while/for`).
2. El `goto` (salto incondicional). Genera **código espagueti**: flujo difícil de
   seguir, mantenibilidad y depuración costosas.
3. Reescritura con iteración (equivalente al `while`):

```python
while n != 0:
    print(n)
    n -= 1
```

## 0.3 · Polling vs. reactivo

1. E/S **imperativa síncrona por sondeo (polling)**.
2. El bucle comprueba continuamente aunque no haya datos: gasta CPU en vano. El
   patrón Observer notifica al cliente solo cuando hay algo nuevo; el cliente
   duerme mientras tanto.
3. En polling **el cliente pide**; en reactivo **el productor empuja** (push).

## 0.4 · R-R-E-M

1. **Resiliente**: sigue respondiendo aunque un componente falle.
2. **Elástico**: escala con la carga.
3. **Responsivo**: garantiza tiempos de respuesta.
4. **Orientado a mensajes**: bajo acoplamiento vía mensajes asíncronos.

## 0.5 · Elige paradigma

1. **Funcional** (mejor: transformaciones puras, componibles y paralelizables).
2. **Declarativo** en la vista (HTML/CSS) + **reactivo** para el estado de la UI.
3. **Imperativo** (control secuencial paso a paso de operaciones con efectos).
4. **Reactivo** (eventos asíncronos, propagación de pujas, baja latencia).
5. **Multiparadigma**: OO para el modelo de negocio, declarativo en la BD/UI,
   funcional para colecciones, imperativo para flujos concretos.

## 0.6 · Lenguajes

| Lenguaje | Paradigmas principales |
|---|---|
| C | Imperativo, estructurado, procedimental |
| Java | Imperativo, OO (+ funcional desde Java 8), multiparadigma |
| Python | Imperativo, procedimental, OO, funcional, reactivo (librerías) |
| JavaScript | Imperativo, OO (prototipos), funcional, reactivo (frameworks) |
| SQL | Declarativo |
| HTML | Declarativo (describe estructura y contenido) |

## 0.7 · Verdadero o falso

1. **Falso.** La mayoría de lenguajes modernos son multiparadigma.
2. **Falso.** Se mezclan continuamente (p. ej. usar funciones imperativas dentro
   de un pipeline declarativo).
3. **Verdadero.** Necesita el intérprete para traducir en tiempo de ejecución.
4. **Falso.** El reactivo se basa en notificaciones push (Observer), no en sondeo.
5. **Verdadero.** Sin entradas externas ni concurrencia, la secuencia da siempre
   la misma salida.
6. **Matiz.** El paradigma *persigue* la ausencia de efectos secundarios, pero no
   los prohíbe: el propio programa necesita E/S al final (imprimir, guardar…).
   En un lenguaje funcional puro los efectos se confinan (mónadas, `IO`).
