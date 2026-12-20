#!/usr/bin/env python3
"""ex02 · Solución: productor-consumidor y sincronización avanzada.

Ejecuta con: python solucion.py
"""

import queue
import random
import threading
import time
from collections import deque
from threading import Barrier, Condition, Event, Lock, RLock, Thread, local


# ---------------------------------------------------------------------------
# 2.1 · Productor-consumidor con Queue
# ---------------------------------------------------------------------------

def productor_consumidor():
    cola: queue.Queue = queue.Queue()
    procesados = []
    lock = Lock()

    def productor():
        for i in range(10):
            cola.put(i)
        for _ in range(2):              # un centinela por consumidor
            cola.put(None)

    def consumidor(nombre):
        while True:
            item = cola.get()
            if item is None:
                cola.task_done()
                return
            time.sleep(0.001)
            with lock:
                procesados.append(item)
            cola.task_done()

    consumidores = [Thread(target=consumidor, args=(f"c{i}",)) for i in range(2)]
    for c in consumidores: c.start()
    Thread(target=productor).start()
    for c in consumidores: c.join(timeout=5)
    cola.join()

    assert sorted(procesados) == list(range(10)), procesados


# ---------------------------------------------------------------------------
# 2.2 · Cola acotada
# ---------------------------------------------------------------------------

def cola_acotada():
    cola: queue.Queue = queue.Queue(maxsize=1)
    cola.put("a")

    try:
        cola.put_nowait("b")
        raise AssertionError("debía lanzar queue.Full")
    except queue.Full:
        pass

    hueco_liberado = Event()

    def productor_bloqueado():
        cola.put("b")                   # se bloquea hasta que haya hueco
        hueco_liberado.set()

    hilo = Thread(target=productor_bloqueado, daemon=True)
    hilo.start()
    time.sleep(0.05)
    assert not hueco_liberado.is_set()   # sigue bloqueado: cola llena

    assert cola.get() == "a"
    cola.task_done()
    hilo.join(timeout=1)
    assert hueco_liberado.is_set()       # se desbloqueó al consumir

    assert cola.get() == "b"
    cola.task_done()
    cola.join()                          # sin tareas pendientes


# ---------------------------------------------------------------------------
# 2.3 · Buzón acotado con Condition
# ---------------------------------------------------------------------------

class Buzon:
    def __init__(self, capacidad=3):
        self.capacidad = capacidad
        self.items = deque()
        self.cond = Condition()

    def poner(self, item):
        with self.cond:
            while len(self.items) >= self.capacidad:
                self.cond.wait()          # espera hueco
            self.items.append(item)
            self.cond.notify_all()

    def coger(self):
        with self.cond:
            while not self.items:
                self.cond.wait()          # espera datos
            item = self.items.popleft()
            self.cond.notify_all()
            return item


def demo_buzon():
    buzon = Buzon(capacidad=3)
    recibidos = []
    lock = Lock()

    def productor():
        for i in range(5):
            buzon.poner(i)
            time.sleep(0.005)
        for _ in range(2):
            buzon.poner(None)

    def consumidor():
        while True:
            item = buzon.coger()
            if item is None:
                return
            with lock:
                recibidos.append(item)

    consumidores = [Thread(target=consumidor) for _ in range(2)]
    for c in consumidores: c.start()
    Thread(target=productor).start()
    for c in consumidores: c.join(timeout=5)

    assert sorted(recibidos) == list(range(5)), recibidos


# ---------------------------------------------------------------------------
# 2.4 · Barrier
# ---------------------------------------------------------------------------

def demo_barrera():
    n = 4
    barrera = Barrier(n)
    lock = Lock()
    fases = {1: [], 2: [], 3: []}
    errores = []

    def corredor(nombre):
        for fase in (1, 2, 3):
            time.sleep(random.uniform(0, 0.01))
            with lock:
                if fase > 1 and len(fases[fase - 1]) != n:
                    errores.append(f"{nombre} empezó la fase {fase} sin que todos acabaran la {fase - 1}")
                fases[fase].append(nombre)
            barrera.wait(timeout=2)

    hilos = [Thread(target=corredor, args=(f"c{i}",)) for i in range(n)]
    for h in hilos: h.start()
    for h in hilos: h.join()

    assert errores == []
    assert all(len(fases[f]) == n for f in fases)


# ---------------------------------------------------------------------------
# 2.5 · Event de parada
# ---------------------------------------------------------------------------

def demo_evento_parada():
    parar = Event()
    ciclos = {"n": 0}

    def worker():
        while not parar.is_set():
            ciclos["n"] += 1
            time.sleep(0.001)

    hilo = Thread(target=worker, daemon=True)
    hilo.start()
    time.sleep(0.05)
    parar.set()
    hilo.join(timeout=1)

    assert not hilo.is_alive()
    assert ciclos["n"] > 0


# ---------------------------------------------------------------------------
# 2.6 · Lock vs RLock
# ---------------------------------------------------------------------------

def demo_rlock():
    rlock = RLock()

    def interna():
        with rlock:
            return "ok"

    def externa():
        with rlock:
            return interna()            # el mismo hilo vuelve a entrar

    assert externa() == "ok"

    lock = Lock()
    with lock:
        assert lock.acquire(timeout=0.05) is False   # no reentrante


# ---------------------------------------------------------------------------
# 2.7 · Deadlock y orden de locks
# ---------------------------------------------------------------------------

def demo_deadlock():
    # Versión con timeout: se evita el bloqueo eterno
    lock1, lock2 = Lock(), Lock()
    barrera = Barrier(2)
    resultados = []

    def hilo_a():
        barrera.wait()
        with lock1:
            time.sleep(0.02)
            adquirido = lock2.acquire(timeout=0.2)
            resultados.append(("A", adquirido))
            if adquirido:
                lock2.release()

    def hilo_b():
        barrera.wait()
        with lock2:
            time.sleep(0.02)
            adquirido = lock1.acquire(timeout=0.2)
            resultados.append(("B", adquirido))
            if adquirido:
                lock1.release()

    hilos = [Thread(target=hilo_a), Thread(target=hilo_b)]
    for h in hilos: h.start()
    for h in hilos: h.join()
    assert any(no_adquirido is False for _, no_adquirido in resultados), resultados

    # Versión correcta: orden global de adquisición
    lock1, lock2 = Lock(), Lock()
    barrera = Barrier(2)
    ok = []

    def ordenado(nombre):
        barrera.wait()
        with lock1:
            time.sleep(0.01)
            with lock2:
                ok.append(nombre)

    hilos = [Thread(target=ordenado, args=(n,)) for n in ("A", "B")]
    for h in hilos: h.start()
    for h in hilos: h.join()
    assert sorted(ok) == ["A", "B"]


# ---------------------------------------------------------------------------
# 2.8 · threading.local
# ---------------------------------------------------------------------------

def demo_threadlocal():
    datos = local()
    vistos = {}
    lock = Lock()

    def worker(nombre):
        datos.valor = nombre
        time.sleep(0.01)               # el otro hilo también escribe...
        with lock:
            vistos[nombre] = datos.valor   # ...pero cada hilo ve el suyo

    hilos = [Thread(target=worker, args=(n,)) for n in ("x", "y")]
    for h in hilos: h.start()
    for h in hilos: h.join()

    assert vistos == {"x": "x", "y": "y"}, vistos


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    productor_consumidor()
    print("2.1 Queue          : OK")
    cola_acotada()
    print("2.2 maxsize/join   : OK")
    demo_buzon()
    print("2.3 Condition      : OK")
    demo_barrera()
    print("2.4 Barrier        : OK")
    demo_evento_parada()
    print("2.5 Event          : OK")
    demo_rlock()
    print("2.6 Lock vs RLock  : OK")
    demo_deadlock()
    print("2.7 deadlock       : OK")
    demo_threadlocal()
    print("2.8 thread local   : OK")
    print("ex02 · ¡todo correcto! ✔")


if __name__ == "__main__":
    main()
