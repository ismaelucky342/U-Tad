# ex02 · Productor-consumidor y sincronización avanzada

**Temario:** Unidad 3 §2 ampliado · **Tipo:** código · **Dificultad:** ⭐⭐⭐

Ejecuta:

```bash
python solucion.py
```

## Objetivos

- Resolver el patrón **productor-consumidor** con `queue.Queue`.
- Usar `task_done()` / `join()` y colas acotadas (`maxsize`).
- Implementar un **buzón acotado** con `Condition` (sin `Queue`).
- Coordinar con `Barrier`, `Event` y `threading.local`.
- Detectar un **deadlock** con timeout y arreglarlo por **orden de locks**.
- Diferenciar `Lock` de `RLock`.

## 2.1 · Productor-consumidor con `Queue`

1 productor mete `0…9` y un centinela `None` por cada consumidor (2). Cada
consumidor procesa hasta recibir su centinela y llama `task_done()`. Comprueba
que cada número se procesó **exactamente una vez**.

## 2.2 · Cola acotada

Con `Queue(maxsize=1)` ya llena:

1. Demuestra que `put_nowait` lanza `queue.Full`.
2. Usa `put` bloqueante en un hilo y comprueba que se desbloquea al consumir.
3. Llama a `join()` y comprueba que espera hasta el último `task_done()`.

## 2.3 · Buzón con `Condition`

Implementa `Buzon(capacidad)` con `deque` + `Condition`:

- `poner(item)`: espera si está lleno; añade y notifica.
- `coger()`: espera si está vacío; extrae y notifica.

Prueba con 1 productor (5 ítems) y 2 consumidores (total 5) y comprueba que
salen todos y en orden.

## 2.4 · Barrier

4 corredores recorren 3 fases. Tras cada fase esperan en una `Barrier(4)`.
Comprueba (dentro de la sección crítica) que **nadie empieza la fase 2 hasta que
los 4 acabaron la 1** (análogo con 2→3). Recoge errores en una lista y valídalos
al final: no lances asserts dentro de hilos.

## 2.5 · Event de parada

Un worker incrementa un contador hasta que se activa un `Event` de parada.
Comprueba que el hilo termina y que hizo trabajo antes.

## 2.6 · `Lock` vs `RLock`

- Con `RLock`: `externa()` adquiere y llama a `interna()`, que vuelve a adquirir → funciona.
- Con `Lock`: el mismo patrón bloquea; demuéstralo con `acquire(timeout=0.05) is False`.

## 2.7 · Deadlock y orden de locks

Dos hilos adquieren `lock1`/`lock2` en orden opuesto y luego intentan el otro con
`acquire(timeout=0.2)`. Comprueba que **al menos uno falla** (deadlock evitado por
timeout). Después haz la versión correcta: ambos adquieren siempre en el mismo
orden y los dos terminan.

## 2.8 · `threading.local`

Dos hilos escriben y leen `local.dato` con un `sleep` en medio. Comprueba que
cada uno ve su propio valor (no se pisan).
