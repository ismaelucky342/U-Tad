#!/usr/bin/env python3
"""ex03 · Solución: multiprocessing.

Ejecuta con: python solucion.py
"""

import os
import threading
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import Lock, Pipe, Pool, Process, Queue, Value


# ---------------------------------------------------------------------------
# 3.1 · Procesos básicos
# ---------------------------------------------------------------------------

def _worker_basico(nombre, cola):
    cola.put((nombre, os.getpid()))


def procesos_basicos():
    cola: Queue = Queue()
    procesos = [Process(target=_worker_basico, args=(n, cola)) for n in ("A", "B")]
    for p in procesos: p.start()
    mensajes = [cola.get(timeout=5) for _ in range(2)]
    for p in procesos: p.join(timeout=5)

    assert {m[0] for m in mensajes} == {"A", "B"}
    pids = {m[1] for m in mensajes}
    assert len(pids) == 2
    assert os.getpid() not in pids          # los hijos no son el padre


# ---------------------------------------------------------------------------
# 3.2 · Ping-pong con Pipe
# ---------------------------------------------------------------------------

def _ping(conn, cola):
    conn.send("ping")
    respuesta = conn.recv()
    cola.put(("A recibió", respuesta))
    conn.close()


def _pong(conn, cola):
    mensaje = conn.recv()
    cola.put(("B recibió", mensaje))
    conn.send("pong")
    conn.close()


def pipe_ping_pong():
    conn_a, conn_b = Pipe()
    cola: Queue = Queue()
    p1 = Process(target=_ping, args=(conn_a, cola))
    p2 = Process(target=_pong, args=(conn_b, cola))
    p1.start(); p2.start()
    conn_a.close(); conn_b.close()          # el padre ya no los necesita
    p1.join(timeout=5); p2.join(timeout=5)

    recibido = {cola.get(timeout=5) for _ in range(2)}
    assert recibido == {("A recibió", "pong"), ("B recibió", "ping")}, recibido


# ---------------------------------------------------------------------------
# 3.3 · Productor-consumidor entre procesos
# ---------------------------------------------------------------------------

def _productor(cola):
    for i in range(1, 6):
        cola.put(i)
    cola.put(None)


def _consumidor(entrada, salida):
    total = 0
    while True:
        item = entrada.get()
        if item is None:
            break
        total += item
    salida.put(total)


def productor_consumidor_procesos():
    entrada: Queue = Queue()
    salida: Queue = Queue()
    p_prod = Process(target=_productor, args=(entrada,))
    p_cons = Process(target=_consumidor, args=(entrada, salida))
    p_prod.start(); p_cons.start()
    total = salida.get(timeout=5)
    p_prod.join(timeout=5); p_cons.join(timeout=5)
    assert total == 15


# ---------------------------------------------------------------------------
# 3.4 · Pool
# ---------------------------------------------------------------------------

def _cuadrado(n):
    return n * n


def demo_pool():
    with Pool(4) as pool:
        resultados = pool.map(_cuadrado, range(10))
    assert resultados == [n * n for n in range(10)]


# ---------------------------------------------------------------------------
# 3.5 · Estado compartido
# ---------------------------------------------------------------------------

def _incrementar(contador, lock, veces):
    for _ in range(veces):
        with lock:
            contador.value += 1


def estado_compartido():
    contador = Value("i", 0)
    lock = Lock()
    procesos = [Process(target=_incrementar, args=(contador, lock, 1000))
                for _ in range(4)]
    for p in procesos: p.start()
    for p in procesos: p.join(timeout=10)
    assert contador.value == 4000, contador.value


# ---------------------------------------------------------------------------
# 3.6 · ProcessPoolExecutor
# ---------------------------------------------------------------------------

def demo_executor():
    with ProcessPoolExecutor(max_workers=4) as executor:
        futuros = {executor.submit(_cuadrado, n): n for n in range(1, 5)}
        resultados = [f.result() for f in as_completed(futuros)]
    assert sorted(resultados) == [1, 4, 9, 16]


# ---------------------------------------------------------------------------
# 3.7 · CPU-bound: secuencial vs hilos vs procesos
# ---------------------------------------------------------------------------

def _countdown(n):
    while n > 0:
        n -= 1


def medir(funcion):
    inicio = time.perf_counter()
    funcion()
    return time.perf_counter() - inicio


def comparativa_cpu(n=4_000_000, tareas=4):
    secuencial = medir(lambda: [_countdown(n) for _ in range(tareas)])

    def con_hilos():
        hilos = [threading.Thread(target=_countdown, args=(n,)) for _ in range(tareas)]
        for h in hilos: h.start()
        for h in hilos: h.join()

    hilos = medir(con_hilos)

    def con_procesos():
        with Pool(tareas) as pool:
            pool.map(_countdown, [n] * tareas)

    procesos = medir(con_procesos)

    # Con 4 tareas y varios núcleos, los procesos deben ganar claramente
    assert procesos < secuencial, (secuencial, procesos)
    return secuencial, hilos, procesos


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    procesos_basicos()
    print("3.1 Process/Queue   : OK")
    pipe_ping_pong()
    print("3.2 Pipe            : OK")
    productor_consumidor_procesos()
    print("3.3 prod/cons       : OK")
    demo_pool()
    print("3.4 Pool.map        : OK")
    estado_compartido()
    print("3.5 Value + Lock    : OK")
    demo_executor()
    print("3.6 ProcessPoolExecutor: OK")
    t_seq, t_hilos, t_proc = comparativa_cpu()
    print(f"3.7 CPU  secuencial={t_seq:.2f}s  hilos={t_hilos:.2f}s  procesos={t_proc:.2f}s")
    print("ex03 · ¡todo correcto! ✔")


if __name__ == "__main__":
    main()
