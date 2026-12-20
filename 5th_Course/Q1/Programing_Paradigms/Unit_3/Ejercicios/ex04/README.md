# ex04 · asyncio básico

**Temario:** Unidad 3 §3 · **Tipo:** código · **Dificultad:** ⭐⭐⭐

Ejecuta:

```bash
python solucion.py
```

## Objetivos

- Escribir corrutinas (`async def`) y usar `await`.
- Diferenciar `await` directo, `create_task` y `gather`.
- Medir el ahorro en esperas de E/S.
- Gestionar timeout y cancelación.
- Usar generadores asíncronos.

## 4.1 · Corrutina básica

`saluda(nombre)` devuelve `"Hola, <nombre>"` tras un `await asyncio.sleep(0.01)`.
Comprueba que sin `await` no se ejecuta: `saluda("x")` devuelve una corrutina,
no el string. Consúmela con `await`.

## 4.2 · Secuencial vs concurrente

Tres corrutinas que duermen 0.3 s:

1. Ejecútalas una tras otra (`await`).
2. Ejecútalas con `asyncio.gather`.

Mide ambos tiempos y comprueba que el concurrente es claramente menor.
Explica: ¿se paralelizan o solo se solapan las esperas?

## 4.3 · `create_task`

1. Crea dos tareas con `asyncio.create_task` y comprueba que son `Task`.
2. Antes de `await`-earlas, verifica que ya están programadas (siguen vivas).
3. Recoge sus resultados con `await tarea`.

## 4.4 · `gather` y el orden

Lanza tres corrutinas con retardos distintos y devuelve sus nombres.
Comprueba que `gather` devuelve los resultados **en el orden de los argumentos**,
no en el orden de finalización.

## 4.5 · `wait_for` (timeout)

Una corrutina que duerme 1 s ejecutada con `asyncio.wait_for(..., timeout=0.1)`
debe lanzar `TimeoutError`. Captúrala y compruébalo.

## 4.6 · Cancelación

Crea una tarea larga con `create_task`, cancélala con `.cancel()` y captura
`asyncio.CancelledError` en el `await`. Comprueba `tarea.cancelled()`.

## 4.7 · Generador asíncrono

`async def cuenta()` que haga `yield` de 0, 1, 2 con un `await` entre medias.
Consúmelo con una comprensión asíncrona (`[x async for x in ...]`).

## 4.8 · No se puede anidar `asyncio.run`

Dentro de una corrutina en ejecución, intenta `asyncio.run(...)`: debe lanzar
`RuntimeError`. Captúralo y devuelve `"no se puede anidar"`. (Pista: en Jupyter
se resuelve con `nest_asyncio.apply()`.)

## Preguntas

1. ¿Qué es el event loop y qué decide?
2. ¿`await asyncio.sleep(1)` bloquea el hilo?
3. ¿`asyncio` acelera el cálculo intensivo de CPU? ¿Por qué?
4. `gather` vs `create_task` + `await`.
5. ¿Qué pasa si una corrutina lanza una excepción dentro de `gather`?
