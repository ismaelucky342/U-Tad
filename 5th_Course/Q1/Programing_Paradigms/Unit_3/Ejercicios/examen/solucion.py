#!/usr/bin/env python3
"""Examen Unidad 3 · Solución práctica (P1-P4).

Ejecuta con: python solucion.py
"""

import asyncio
import queue
import threading
import time
from multiprocessing import Pool
from threading import Lock, Thread


# ---------------------------------------------------------------------------
# P1 · Arregla la carrera
# ---------------------------------------------------------------------------

class ContadorRoto:
    def __init__(self):
        self.valor = 0

    def incrementar(self):
        actual = self.valor
        time.sleep(0)              # cede el GIL entre leer y escribir
        self.valor = actual + 1


class Contador:
    def __init__(self):
        self.valor = 0
        self._lock = Lock()

    def incrementar(self):
        with self._lock:           # sección crítica: leer + escribir
            actual = self.valor
            time.sleep(0)
            self.valor = actual + 1


def _incrementar_muchas(contador, veces=1000):
    for _ in range(veces):
        contador.incrementar()


def _lanzar_dos_hilos(contador):
    hilos = [Thread(target=_incrementar_muchas, args=(contador,)) for _ in range(2)]
    for h in hilos: h.start()
    for h in hilos: h.join()
    return contador.valor


def p1():
    roto = _lanzar_dos_hilos(ContadorRoto())
    arreglado = _lanzar_dos_hilos(Contador())
    assert roto < 2000, roto
    assert arreglado == 2000, arreglado
    return roto, arreglado


# ---------------------------------------------------------------------------
# P2 · Productor-consumidor con cola acotada
# ---------------------------------------------------------------------------

def p2():
    cola: queue.Queue = queue.Queue(maxsize=3)
    procesados = []
    lock = Lock()

    def productor(nombre):
        for i in range(1, 6):
            cola.put((nombre, i))

    def consumidor():
        while True:
            item = cola.get()
            if item is None:
                cola.task_done()
                return
            time.sleep(0.001)
            with lock:
                procesados.append(item)
            cola.task_done()

    consumidores = [Thread(target=consumidor) for _ in range(3)]
    for c in consumidores: c.start()

    productores = [Thread(target=productor, args=(nombre,)) for nombre in ("A", "B")]
    for p in productores: p.start()
    for p in productores: p.join()

    for _ in consumidores:        # un centinela por consumidor
        cola.put(None)
    for c in consumidores: c.join(timeout=5)
    cola.join()

    esperado = [("A", i) for i in range(1, 6)] + [("B", i) for i in range(1, 6)]
    assert sorted(procesados) == sorted(esperado), procesados

    # la cola respeta maxsize
    llena: queue.Queue = queue.Queue(maxsize=1)
    llena.put("x")
    try:
        llena.put_nowait("y")
        raise AssertionError("debía lanzar queue.Full")
    except queue.Full:
        pass


# ---------------------------------------------------------------------------
# P3 · Procesos
# ---------------------------------------------------------------------------

def _cuadrado(n):
    return n * n


def _countdown(n):
    while n > 0:
        n -= 1


def p3():
    with Pool(4) as pool:
        cuadrados = pool.map(_cuadrado, range(10))
    assert cuadrados == [n * n for n in range(10)]
    assert sum(cuadrados) == 285

    N = 2_000_000
    inicio = time.perf_counter()
    [_countdown(N) for _ in range(4)]
    t_seq = time.perf_counter() - inicio

    inicio = time.perf_counter()
    with Pool(4) as pool:
        pool.map(_countdown, [N] * 4)
    t_proc = time.perf_counter() - inicio

    assert t_proc < t_seq, (t_seq, t_proc)
    return t_seq, t_proc


# ---------------------------------------------------------------------------
# P4 · asyncio
# ---------------------------------------------------------------------------

async def p4():
    sem = asyncio.Semaphore(2)
    activos = {"n": 0, "max": 0}

    async def limitada(nombre, retardo=0.02):
        async with sem:
            activos["n"] += 1
            activos["max"] = max(activos["max"], activos["n"])
            await asyncio.sleep(retardo)
            activos["n"] -= 1
            return nombre

    async def lenta():
        await asyncio.sleep(1)

    resultados = await asyncio.gather(
        limitada("a"),
        limitada("b"),
        limitada("c"),
        asyncio.wait_for(lenta(), timeout=0.1),
        limitada("d"),
        return_exceptions=True,
    )

    assert resultados[0] == "a"
    assert resultados[1] == "b"
    assert resultados[2] == "c"
    assert isinstance(resultados[3], asyncio.TimeoutError)
    assert resultados[4] == "d"
    assert activos["max"] <= 2, activos


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    roto, arreglado = p1()
    print(f"P1 carrera        : roto={roto} arreglado={arreglado} (esperado 2000)")
    p2()
    print("P2 prod/cons      : OK")
    t_seq, t_proc = p3()
    print(f"P3 procesos       : secuencial={t_seq:.2f}s proceso_pool={t_proc:.2f}s")
    asyncio.run(p4())
    print("P4 asyncio        : OK")
    print("examen Unidad 3 · ¡todo correcto! ✔")


if __name__ == "__main__":
    main()
