#!/usr/bin/env python3
"""ex01 · Solución: RxPY básico.

Ejecuta con: python solucion.py
Requiere: pip install rx
"""

try:
    from rx import create, from_, of, operators as ops
    from rx import range as rx_range
    from rx.core import Observer
except ImportError:
    print("Este ejercicio necesita RxPY:  pip install rx")
    raise SystemExit(0)


# ---------------------------------------------------------------------------
# 1.3 · Observer como clase
# ---------------------------------------------------------------------------

class Recolector(Observer):
    """Observer de prueba: guarda valores, error y finalización."""

    def __init__(self):
        self.valores = []
        self.error = None
        self.completado = False

    def on_next(self, valor):
        self.valores.append(valor)

    def on_error(self, error):
        self.error = error

    def on_completed(self):
        self.completado = True


# ---------------------------------------------------------------------------
# 1.1 / 1.4 / 1.6 · Observables con create
# ---------------------------------------------------------------------------

def observable_hola():
    def generador(observer, scheduler):
        observer.on_next("Hola")
        observer.on_next("Adiós")
        observer.on_completed()
    return create(generador)


def observable_teclado(mensajes):
    """Simula un observable de teclado sin bloquear con input()."""
    def generador(observer, scheduler):
        for mensaje in mensajes:
            observer.on_next(mensaje)
        observer.on_completed()
    return create(generador)


def observable_con_error():
    def generador(observer, scheduler):
        observer.on_next(1)
        observer.on_next(2)
        observer.on_error("boom")
        observer.on_completed()      # no debería tener efecto tras el error
    return create(generador)


# ---------------------------------------------------------------------------
# Comprobaciones
# ---------------------------------------------------------------------------

def recolectar(observable):
    r = Recolector()
    observable.subscribe(r)
    return r


def comprobar():
    # 1.1
    r = recolectar(observable_hola())
    assert r.valores == ["Hola", "Adiós"]
    assert r.completado and r.error is None

    # 1.2 · factorías
    assert recolectar(of(1, 2, 3)).valores == [1, 2, 3]
    assert recolectar(from_([10, 20, 30])).valores == [10, 20, 30]
    assert recolectar(rx_range(1, 4)).valores == [1, 2, 3]

    # 1.3 · observer clase + lambda
    vistos = []
    of("a", "b").subscribe(vistos.append)
    assert vistos == ["a", "b"]
    assert recolectar(of("x")).valores == ["x"]

    # 1.4
    r = recolectar(observable_teclado(["hola", "qué tal", "adios"]))
    assert r.valores == ["hola", "qué tal", "adios"]
    assert r.completado

    # 1.5 · pipe
    original = of("Hola", "Adiós")
    transformado = original.pipe(
        ops.map(lambda s: s.upper()),
        ops.map(lambda s: f"Recibido: {s}"),
    )
    r_pipe, r_orig = Recolector(), Recolector()
    transformado.subscribe(r_pipe)
    original.subscribe(r_orig)
    assert r_pipe.valores == ["Recibido: HOLA", "Recibido: ADIÓS"]
    assert r_orig.valores == ["Hola", "Adiós"]     # el original no cambia

    una_linea = []
    of("uno", "dos").pipe(ops.map(str.upper)).subscribe(una_linea.append)
    assert una_linea == ["UNO", "DOS"]

    # 1.6 · error
    r = recolectar(observable_con_error())
    assert r.valores == [1, 2]
    assert r.error == "boom"
    assert not r.completado

    # 1.7 · mini reto
    reto = recolectar(
        rx_range(10).pipe(
            ops.filter(lambda x: x % 2 == 0),
            ops.map(lambda x: x * x),
            ops.take(3),
        )
    )
    assert reto.valores == [0, 4, 16]

    print("ex01 · ¡todo correcto! ✔")


if __name__ == "__main__":
    comprobar()
