# ex00 · Conceptos de concurrencia

**Temario:** Unidad 3 §1 · **Tipo:** teoría · **Dificultad:** ⭐⭐☆

> Responde y contrasta con [`solucion.md`](solucion.md).

## 0.1 · Concurrencia vs paralelismo

Clasifica: **solo concurrencia**, **solo paralelismo**, **ambos** o **ninguno**.

1. Dos hilos se alternan en un único núcleo.
2. Cuatro procesos calculan a la vez en cuatro núcleos.
3. Un servidor atiende 1000 conexiones con un event loop en un solo hilo.
4. Una GPU lanza miles de hilos a la vez.
5. Un programa se estructura en tareas concurrentes y el SO lo ejecuta en varios núcleos.
6. Un único proceso secuencial.

## 0.2 · Relaciones entre procesos

Clasifica en **independencia**, **competencia** o **cooperación**:

1. Dos renders de fotogramas en máquinas distintas.
2. Procesos del SO peleando por CPU y memoria.
3. Cuatro nodos de una simulación meteorológica intercambiando datos.
4. Dos hilos sumando a un mismo contador.
5. Productor y consumidor de una cola.

## 0.3 · Estados de un proceso

Indica el estado (**preparado**, **en ejecución**, **bloqueado**) en cada caso:

1. Está listo pero no hay CPU disponible.
2. El procesador ejecuta sus instrucciones.
3. Espera la respuesta de un disco o de la red.
4. Se le acaba el quantum y vuelve a la cola.
5. Espera a que un `Lock` se libere.

## 0.4 · Sincronización condicional vs exclusión mutua

Indica qué tipo de sincronización (o ambas) se necesita:

1. Un consumidor espera hasta que la cola tenga datos.
2. Dos hilos no pueden escribir el mismo fichero a la vez.
3. Un hilo espera a que otro termine de cargar la configuración antes de leerla.
4. Dos procesos no pueden reservar el mismo asiento.
5. El productor necesita que haya hueco en el buffer antes de meter otro elemento.

## 0.5 · Modelos de concurrencia

Para cada caso, indica el modelo (**variables compartidas** o **paso de
mensajes**) y una primitiva adecuada (`Lock`, `Semaphore`, `Queue`, `Pipe`):

1. Dos hilos incrementan un contador común.
2. Un proceso calcula y envía el resultado a otro.
3. Varios workers consumen tareas de una cola.
4. Un banco tiene un saldo protegido entre hilos.

## 0.6 · Condición de carrera

Dado:

```python
saldo = 1000

def retirar(importe):
    if saldo >= importe:
        nuevo = saldo - importe
        # cambio de contexto aquí
        saldo = nuevo
```

1. Dos hilos retiran 500 y 700. ¿Puede quedar un saldo negativo o incorrecto?
   Escribe un intercalado que pierda una actualización.
2. ¿Por qué `saldo -= importe` no es atómico a nivel de máquina?
3. Propón dos soluciones y di cuál escala mejor a varios procesos.

## 0.7 · Interbloqueo (deadlock)

Dos hilos:

```python
# hilo A                  # hilo B
lock1.acquire()           lock2.acquire()
lock2.acquire()           lock1.acquire()
...
lock2.release()           lock1.release()
lock1.release()           lock2.release()
```

1. Explica cómo puede producirse un interbloqueo.
2. ¿Qué condiciones necesarias se dan?
3. Propón dos arreglos: uno por **orden de adquisición** y otro por **timeout**.

## 0.8 · ¿Qué mecanismo elegir?

Justifica con una frase:

1. Calcular millones de hashes.
2. Descargar 2000 URLs con poca CPU.
3. Leer 3 ficheros grandes con E/S rápida.
4. Contador compartido entre hilos.
5. Comunicar dos procesos que se pasan datos binarios.

## 0.9 · Verdadero o falso

1. El GIL impide que los hilos de Python hagan E/S.
2. Los hilos comparten memoria; los procesos no.
3. `asyncio` acelera el cálculo intensivo de CPU.
4. En un solo núcleo no puede haber concurrencia.
5. Un semáforo con valor 1 equivale a un lock.
6. Una corrutina puede suspenderse y ceder el control al event loop.
