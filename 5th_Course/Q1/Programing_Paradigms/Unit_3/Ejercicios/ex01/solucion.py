#!/usr/bin/env python3
"""ex01 · Solución: threads, condiciones de carrera, locks y GIL.

Ejecuta con: python solucion.py
"""

import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from threading import Barrier, Event, Lock, Semaphore


# ---------------------------------------------------------------------------
# 1.1 · Crear hilos de las dos formas
# ---------------------------------------------------------------------------

def hilos_basicos():
    resultados = []
    lock = Lock()

    class MiHilo(threading.Thread):
        def run(self):
            time.sleep(0.05)
            with lock:
                resultados.append(self.name)

    h1 = MiHilo(name="hilo-A")
    h2 = threading.Thread(target=lambda: resultados.append("hilo-B"), name="hilo-B")
    h1.start(); h2.start()
    h1.join(); h2.join()

    assert sorted(resultados) == ["hilo-A", "hilo-B"]
    assert not h1.is_alive() and not h2.is_alive()
    return resultados


# ---------------------------------------------------------------------------
# 1.2 · Carrera en la cuenta bancaria
# ---------------------------------------------------------------------------

class Cuenta:
    def __init__(self, saldo=0, con_lock=False):
        self.saldo = saldo
        self._lock = Lock() if con_lock else None
        self.errores = []

    def retirar(self, importe):
        with (self._lock if self._lock else nullcontext()):
            if self.saldo >= importe:
                nuevo = self.saldo - importe
                time.sleep(0.05)            # simula operación lenta
                self.saldo = nuevo
                return nuevo
            raise ValueError("saldo insuficiente")


def retiros_competitivos(con_lock):
    cuenta = Cuenta(1000, con_lock=con_lock)
    exitos, errores = [], []

    def trabajar(importe):
        try:
            exitos.append(cuenta.retirar(importe))
        except ValueError as e:
            errores.append(str(e))

    hilos = [threading.Thread(target=trabajar, args=(importe,))
             for importe in (500, 700)]
    for h in hilos: h.start()
    for h in hilos: h.join()
    return cuenta.saldo, exitos, errores


def demo_cuenta():
    saldo_sin, exitos_sin, errores_sin = retiros_competitivos(con_lock=False)
    # Sin lock: las DOS retiradas se aceptan aunque sumen 1200 > 1000
    assert len(exitos_sin) == 2 and errores_sin == []
    assert saldo_sin in (300, 500)

    saldo_con, exitos_con, errores_con = retiros_competitivos(con_lock=True)
    # Con lock: exactamente una retirada se rechaza
    assert len(exitos_con) == 1 and len(errores_con) == 1
    assert saldo_con in (300, 500)

    return [(saldo_sin, exitos_sin, errores_sin),
            (saldo_con, exitos_con, errores_con)]


# ---------------------------------------------------------------------------
# 1.3 · Contador sin/con lock
# ---------------------------------------------------------------------------

class Contador:
    def __init__(self, lento=False):
        self.valor = 0
        self.lento = lento

    def incrementar(self):
        actual = self.valor          # leer
        if self.lento:
            time.sleep(0)            # cede el GIL entre leer y escribir
        self.valor = actual + 1      # escribir: NO es atómico


def contar(en_hilos, n=100_000, lento=False):
    contador = Contador(lento=lento)
    lock = Lock() if en_hilos else None
    barrera = Barrier(2)

    def trabajar():
        barrera.wait()           # arrancan a la vez
        for _ in range(n):
            if lock:
                with lock:
                    contador.incrementar()
            else:
                contador.incrementar()

    hilos = [threading.Thread(target=trabajar) for _ in range(2)]
    for h in hilos: h.start()
    for h in hilos: h.join()
    return contador.valor


def demo_contador():
    anterior = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)   # fuerza cambios de contexto frecuentes
    try:
        rapido = contar(en_hilos=False)
    finally:
        sys.setswitchinterval(anterior)

    lento = contar(en_hilos=False, n=1000, lento=True)   # carrera garantizada
    con_lock = contar(en_hilos=True)

    assert rapido <= 200_000
    assert lento < 2_000             # se pierden actualizaciones
    assert con_lock == 200_000
    return rapido, lento, con_lock


# ---------------------------------------------------------------------------
# 1.4 · Semáforo
# ---------------------------------------------------------------------------

def demo_semaforo():
    sem = Semaphore(2)
    barrera = Barrier(2)
    lock = Lock()
    estado = {"actual": 0, "maximo": 0}

    def tarea():
        with sem:
            with lock:
                estado["actual"] += 1
                estado["maximo"] = max(estado["maximo"], estado["actual"])
            barrera.wait(timeout=2)      # las parejas se solapan sí o sí
            time.sleep(0.02)
            with lock:
                estado["actual"] -= 1

    hilos = [threading.Thread(target=tarea) for _ in range(6)]
    for h in hilos: h.start()
    for h in hilos: h.join()

    assert estado["maximo"] == 2, estado
    return estado["maximo"]


# ---------------------------------------------------------------------------
# 1.5 · Event
# ---------------------------------------------------------------------------

def demo_evento():
    evento = Event()
    hechos = []
    lock = Lock()

    def worker(nombre):
        evento.wait()
        with lock:
            hechos.append(nombre)

    hilos = [threading.Thread(target=worker, args=(f"w{i}",)) for i in range(1, 4)]
    for h in hilos: h.start()
    time.sleep(0.05)
    assert hechos == []              # nadie ha trabajado aún
    evento.set()
    for h in hilos: h.join()
    assert sorted(hechos) == ["w1", "w2", "w3"]


# ---------------------------------------------------------------------------
# 1.6 · GIL: CPU vs E/S
# ---------------------------------------------------------------------------

def countdown(n):
    while n > 0:
        n -= 1


def medir(funcion):
    inicio = time.perf_counter()
    funcion()
    return time.perf_counter() - inicio


def demo_gil():
    N = 3_000_000
    t_seq_cpu = medir(lambda: (countdown(N), countdown(N)))

    def cpu_en_hilos():
        hilos = [threading.Thread(target=countdown, args=(N,)) for _ in range(2)]
        for h in hilos: h.start()
        for h in hilos: h.join()

    t_hilos_cpu = medir(cpu_en_hilos)

    def io_secuencial():
        for _ in range(4):
            time.sleep(0.2)

    def io_en_hilos():
        hilos = [threading.Thread(target=time.sleep, args=(0.2,)) for _ in range(4)]
        for h in hilos: h.start()
        for h in hilos: h.join()

    t_seq_io = medir(io_secuencial)
    t_hilos_io = medir(io_en_hilos)

    # E/S: los hilos sí ganan (el GIL se libera al esperar)
    assert t_hilos_io < t_seq_io * 0.6, (t_seq_io, t_hilos_io)
    # CPU: no se afirma nada estricto; normalmente los hilos no mejoran la
    # cuenta atrás y a veces empeoran (cambios de contexto).
    return {"cpu_seq": t_seq_cpu, "cpu_hilos": t_hilos_cpu,
            "io_seq": t_seq_io, "io_hilos": t_hilos_io}


# ---------------------------------------------------------------------------
# 1.7 · ThreadPoolExecutor
# ---------------------------------------------------------------------------

def tarea_io(x):
    time.sleep(0.05)
    return x * 2


def demo_pool():
    inicio = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        resultados = list(pool.map(tarea_io, range(8)))
    duracion = time.perf_counter() - inicio

    assert resultados == [x * 2 for x in range(8)]
    assert duracion < 0.3, duracion     # secuencial sería ~0.4 s
    return duracion


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    print("1.1 hilos       :", hilos_basicos())
    print("1.2 cuenta      :", demo_cuenta(), "(sin lock, con lock)")
    rapido, lento, con_lock = demo_contador()
    print(f"1.3 contador    : rápido sin lock={rapido} / lento sin lock={lento} "
          f"/ con lock={con_lock} (esperado 200000)")
    print("1.4 semáforo    : máximo concurrente =", demo_semaforo())
    demo_evento()
    print("1.5 event        : OK")
    tiempos = demo_gil()
    print("1.6 GIL         : " + ", ".join(f"{k}={v:.3f}s" for k, v in tiempos.items()))
    print(f"1.7 pool        : {demo_pool():.3f}s para 8 tareas de 0.05s")
    print("ex01 · ¡todo correcto! ✔")


if __name__ == "__main__":
    main()
