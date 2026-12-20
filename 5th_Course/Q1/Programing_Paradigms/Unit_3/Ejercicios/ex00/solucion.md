# ex00 · Solución razonada

> Intenta el [enunciado](README.md) antes de leer esto.

## 0.1 · Concurrencia vs paralelismo

| # | Respuesta | Motivo |
|---|---|---|
| 1 | Solo concurrencia | Tareas en progreso alternadas en un núcleo. |
| 2 | Solo paralelismo (y concurrencia) | Se ejecutan a la vez de verdad; al ser independientes, hay paralelismo. |
| 3 | Solo concurrencia | Muchas tareas en curso, un único hilo/event loop. |
| 4 | solo paralelismo | Ejecución simultánea real en hardware masivo. |
| 5 | Ambos | Se estructura concurrentemente y se ejecuta en paralelo. |
| 6 | Ninguno | Secuencial: una instrucción tras otra. |

## 0.2 · Relaciones

1. **Independencia** (no comparten nada; incluso equipos distintos).
2. **Competencia** (recursos comunes, sin objetivo común).
3. **Cooperación** (partes del mismo problema, intercambio de información).
4. **Competencia** (recurso compartido) y, si buscan un objetivo común, **cooperación**.
5. **Cooperación** (se pasan datos por la cola).

## 0.3 · Estados

1. **Preparado** (listo, sin CPU).
2. **En ejecución**.
3. **Bloqueado** (espera E/S).
4. **Preparado** (vuelve a la cola).
5. **Bloqueado** (espera un suceso: liberación del lock).

## 0.4 · Sincronización

1. Condicional (esperar a que haya datos).
2. Exclusión mutua (sección crítica del fichero).
3. Condicional (esperar a que termine la carga).
4. Exclusión mutua (reservar el asiento).
5. Condicional (esperar hueco) + exclusión mutua sobre el buffer.

## 0.5 · Modelos

1. **Variables compartidas** → `Lock` (o `Semaphore`).
2. **Paso de mensajes** → `Pipe` (o `Queue`).
3. **Paso de mensajes** → `Queue`.
4. **Variables compartidas** → `Lock` protegiendo el saldo.

## 0.6 · Condición de carrera

1. Intercalado que pierde una actualización:

```
Hilo A: saldo >= 500  → True; nuevo_A = 1000 - 500 = 500
[cambio de contexto]
Hilo B: saldo >= 700  → True (¡lee 1000!); nuevo_B = 1000 - 700 = 300; saldo = 300
[cambio de contexto]
Hilo A: saldo = nuevo_A = 500
```

Resultado: saldo = 500, pero se aceptaron dos retiradas de 1200 sobre 1000. Ni siquiera es -200: una escritura pisó a la otra.

2. `saldo -= importe` son varios pasos a bajo nivel: **leer** el valor a un
   registro, **restar** y **escribir** de vuelta en memoria. Entre medias puede
   haber un cambio de contexto.

3. Soluciones:
   - Envolver comprobación + actualización en una sección crítica con
     `threading.Lock` (hilos).
   - Representar el saldo como recurso de un único proceso dueño y comunicarse
     por cola (paso de mensajes): escala a procesos sin memoria compartida.
   - Para procesos: `multiprocessing.Lock` + `Value` (memoria compartida
     gestionada).

## 0.7 · Interbloqueo

1. A coge `lock1`, B coge `lock2`, y cada uno espera para siempre el del otro.
2. Condiciones necesarias (Coffman): exclusión mutua, retención y espera,
   sin expropiación y espera circular.
3. Arreglos:
   - **Orden global**: ambos hilos adquieren siempre `lock1` y luego `lock2`.
   - **Timeout**: `acquire(timeout=…)`; si falla, liberar lo adquirido y
     reintentar (o abortar con error).

## 0.8 · Mecanismo

1. Calcular hashes → **multiprocessing** (CPU-bound; el GIL no paraleliza hilos).
2. 2000 URLs → **asyncio** + `aiohttp` (muchas esperas de red, poca CPU).
3. 3 ficheros → **threading** (pocas tareas, E/S rápida; el GIL se libera en E/S).
4. Contador entre hilos → **Lock** (o `Value` atómico con lock en procesos).
5. Datos binarios entre procesos → **Pipe** (o `Queue` si se desacopla).

## 0.9 · Verdadero o falso

1. **Falso.** El GIL se libera durante E/S; los hilos sí sirven para E/S.
2. **Verdadero** (por defecto; `multiprocessing` ofrece mecanismos controlados).
3. **Falso.** Optimiza esperas, no cálculo.
4. **Falso.** En un núcleo puede haber concurrencia por alternancia.
5. **Verdadero** en la práctica (semáforo binario ≈ mutex); matiz: un semáforo
   puede liberarse desde otro hilo, un lock normalmente no.
6. **Verdadero.**
