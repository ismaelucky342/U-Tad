# ex01 · Threads, carreras y locks

**Temario:** Unidad 3 §2 · **Tipo:** código · **Dificultad:** ⭐⭐⭐

Ejecuta:

```bash
python solucion.py
```

## Objetivos

- Crear hilos con **subclase de `Thread`** y con **`target`/`args`**.
- Entender `start()`, `join()` y `daemon`.
- Reproducir una **condición de carrera** y corregirla con `Lock` y `Semaphore`.
- Comprobar el efecto del **GIL** midiendo CPU vs E/S.
- Usar `Event` y `ThreadPoolExecutor`.

## 1.1 · Crear hilos

1. Subclase `MiHilo(threading.Thread)` que redefina `run()` y añada su nombre a una lista.
2. Función `tarea(nombre)` lanzada con `Thread(target=..., args=...)`.
3. Lanza ambos, haz `join()` y comprueba que ambos terminaron.
   ¿Qué pasa si no haces `join`?

## 1.2 · Carrera en la cuenta bancaria

Implementa `Cuenta` con `retirar(importe)` que:

- compruebe el saldo,
- calcule el nuevo saldo,
- `sleep(0.05)` (simula una operación lenta),
- escriba el saldo.

Dos hilos retiran 500 y 700 de un saldo de 1000:

1. **Sin lock**: ¿cuánto queda? ¿se rechazó alguna retirada? ¿debería?
2. **Con lock**: exactamente una retirada debe fallar y el saldo final debe ser 300 o 500 (nunca inconsistente).

## 1.3 · Contador sin/con lock

Dos hilos incrementan 100 000 veces un contador común.

1. Sin lock: ejecuta y explica el resultado (pista: `sys.setswitchinterval`).
2. Con lock: el resultado debe ser exactamente 200 000.

¿El GIL hace atómica la operación `contador += 1`? Justifica.

## 1.4 · Semáforo

Con `Semaphore(2)` y 6 hilos que duermen dentro de la sección, registra cuántos
hilos hay a la vez como máximo. Debe ser exactamente 2 (usa una `Barrier(2)`
interna para forzar el solapamiento por parejas).

## 1.5 · Event

Tres workers esperan con `evento.wait()` a que el principal dé la señal.
Comprueba que ninguno trabajó antes de `evento.set()` y todos después.

## 1.6 · GIL: CPU vs E/S

Mide con `time.perf_counter`:

1. Cuenta atrás de 3 000 000 dos veces: secuencial vs 2 hilos.
2. Cuatro `sleep(0.2)`: secuencial vs 4 hilos.

Responde: ¿por qué los hilos mejoran la E/S pero no el cálculo?

## 1.7 · ThreadPoolExecutor

Lanza 8 tareas con `sleep(0.05)` en un pool de 4 workers y comprueba que
terminan todas en menos de lo que tardaría secuencialmente.
