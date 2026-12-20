#!/usr/bin/env python3
"""ex05 · Solución extra: recursión, composición, decoradores y gotchas.

Ejecuta con: python solucion.py
"""

import copy
import functools
import itertools
import time
from functools import lru_cache, reduce, wraps


# ---------------------------------------------------------------------------
# 5.1 · Recursión
# ---------------------------------------------------------------------------

def factorial_rec(n: int) -> int:
    if n <= 1:                      # caso base
        return 1
    return n * factorial_rec(n - 1)  # caso recursivo


llamadas = {"sin_memo": 0, "con_memo": 0}


def fib(n: int) -> int:
    llamadas["sin_memo"] += 1
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


@lru_cache(maxsize=None)
def fib_memo(n: int) -> int:
    llamadas["con_memo"] += 1
    if n < 2:
        return n
    return fib_memo(n - 1) + fib_memo(n - 2)


def suma_lista(lista: list[int]) -> int:
    if not lista:
        return 0
    return lista[0] + suma_lista(lista[1:])


# ---------------------------------------------------------------------------
# 5.2 · Composición y currying
# ---------------------------------------------------------------------------

def componer_varias(*funciones):
    """componer_varias(f, g, h)(x) == f(g(h(x)))."""
    return reduce(lambda f, g: lambda x: f(g(x)), funciones, lambda x: x)


def suma_curry(a):
    return lambda b: lambda c: a + b + c


def potencia_curry(base):
    return lambda exp: base ** exp


# ---------------------------------------------------------------------------
# 5.3 · Ordenación avanzada
# ---------------------------------------------------------------------------

PERSONAS = [("Ana", 25), ("Luis", 25), ("Marta", 22), ("Pablo", 30)]


def por_edad_y_nombre(personas):
    return sorted(personas, key=lambda p: (p[1], p[0]))


def por_edad_desc_nombre_asc(personas):
    # -edad para descendente, nombre para ascendente
    return sorted(personas, key=lambda p: (-p[1], p[0]))


# ---------------------------------------------------------------------------
# 5.4 · Mutabilidad
# ---------------------------------------------------------------------------

def demo_mutabilidad():
    a = [1, 2]
    b = a
    b.append(3)
    assert a == [1, 2, 3]           # ¡b y a son el mismo objeto!

    anidada = [[1], [2]]
    superficial = anidada[:]
    profunda = copy.deepcopy(anidada)
    superficial[0].append(99)
    assert anidada == [[1, 99], [2]]   # la copia superficial comparte las sublistas
    assert profunda == [[1], [2]]

    def con_bug(x, lista=[]):         # argumento mutable por defecto: ¡se comparte!
        lista.append(x)
        return lista

    assert con_bug(1) == [1]
    assert con_bug(2) == [1, 2]        # el bug clásico

    def sin_bug(x, lista=None):
        lista = [] if lista is None else lista
        lista.append(x)
        return lista

    assert sin_bug(1) == [1]
    assert sin_bug(2) == [2]

    return "mutabilidad comprobada"


# ---------------------------------------------------------------------------
# 5.5 · Decoradores
# ---------------------------------------------------------------------------

def registrar(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        resultado = func(*args, **kwargs)
        print(f"  {func.__name__}{args} -> {resultado!r}")
        return resultado
    return wrapper


def contar_llamadas(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.llamadas += 1
        return func(*args, **kwargs)
    wrapper.llamadas = 0
    return wrapper


def memoizar(func):
    cache = {}

    @wraps(func)
    def wrapper(*args):
        if args not in cache:
            cache[args] = func(*args)
        return cache[args]

    return wrapper


@memoizar
def fib_memo_propio(n):
    if n < 2:
        return n
    return fib_memo_propio(n - 1) + fib_memo_propio(n - 2)


# ---------------------------------------------------------------------------
# 5.6 · Generadores perezosos
# ---------------------------------------------------------------------------

def naturales():
    n = 0
    while True:
        yield n                     # perezoso: no sigue hasta pedir el siguiente
        n += 1


def tomar(n, iterable):
    return list(itertools.islice(iterable, n))


# ---------------------------------------------------------------------------
# Comprobaciones
# ---------------------------------------------------------------------------

def comprobar():
    # 5.1
    assert factorial_rec(0) == 1
    assert factorial_rec(5) == 120
    assert fib(10) == 55
    assert fib_memo(50) == 12586269025
    assert llamadas["sin_memo"] == 177
    assert llamadas["con_memo"] <= 51
    assert llamadas["con_memo"] < llamadas["sin_memo"]
    assert suma_lista([1, 2, 3, 4]) == 10
    assert suma_lista([]) == 0

    # 5.2
    f = componer_varias(str, lambda x: x * 2, lambda x: x + 1)
    assert f(3) == "8"                              # (3+1)*2 -> "8"
    assert componer_varias()(7) == 7
    assert suma_curry(1)(2)(3) == 6
    assert potencia_curry(2)(10) == 1024

    # 5.3
    assert por_edad_y_nombre(PERSONAS) == [("Marta", 22), ("Ana", 25), ("Luis", 25), ("Pablo", 30)]
    assert por_edad_desc_nombre_asc(PERSONAS) == [("Pablo", 30), ("Ana", 25), ("Luis", 25), ("Marta", 22)]

    # estabilidad: ordenar por nombre y luego por edad deja nombres ordenados dentro de cada edad
    por_nombre = sorted(PERSONAS, key=lambda p: p[0])
    por_edad = sorted(por_nombre, key=lambda p: p[1])
    assert por_edad == [("Marta", 22), ("Ana", 25), ("Luis", 25), ("Pablo", 30)]

    # 5.4
    assert demo_mutabilidad() == "mutabilidad comprobada"

    # 5.5
    @registrar
    def doble(x):
        return x * 2

    assert doble(21) == 42

    @contar_llamadas
    def saluda(nombre):
        return f"hola {nombre}"

    saluda("a"); saluda("b"); saluda("c")
    assert saluda.llamadas == 3

    assert fib_memo_propio(30) == 832040

    # 5.6
    assert tomar(5, naturales()) == [0, 1, 2, 3, 4]

    producidos = []

    def espia():
        for n in naturales():
            producidos.append(n)
            yield n

    assert tomar(3, espia()) == [0, 1, 2]
    assert len(producidos) == 3          # no se generó nada de más

    print("ex05 · ¡todo correcto! ✔")


if __name__ == "__main__":
    comprobar()
