#!/usr/bin/env python3
"""ex04 · Solución: lambda, map, filter y reduce.

Ejecuta con: python solucion.py
"""

from functools import reduce


# ---------------------------------------------------------------------------
# 4.1 · lambdas
# ---------------------------------------------------------------------------

invertir = lambda s: s[::-1]                              # noqa: E731
media3 = lambda x1, x2, x3: (x1 + x2 + x3) / 3             # noqa: E731


# ---------------------------------------------------------------------------
# 4.2 · map
# ---------------------------------------------------------------------------

def triplicar(lista):
    return list(map(lambda x: 3 * x, lista))


def unir_con_mas(numeros):
    return "+".join(map(str, numeros))


def sumar_tres_listas(a, b, c):
    return list(map(lambda x, y, z: x + y + z, a, b, c))


# ---------------------------------------------------------------------------
# 4.3 · filter
# ---------------------------------------------------------------------------

def pares_hasta(n):
    return list(filter(lambda x: x % 2 == 0, range(n)))


def mayores_que_100(lista):
    return list(filter(lambda x: x > 100, lista))


def solo_mayusculas(palabras):
    return list(filter(str.isupper, palabras))   # sin paréntesis


# ---------------------------------------------------------------------------
# 4.4 · reduce
# ---------------------------------------------------------------------------

def suma(lista):
    return reduce(lambda x, y: x + y, lista, 0)


def concatenar(lista):
    return reduce(lambda x, y: x + y, lista, "")


def maximo(lista):
    return reduce(lambda x, y: x if x > y else y, lista)


def factorial(n):
    return reduce(lambda x, y: x * y, range(1, n + 1), 1)


def aplanar(listas):
    return reduce(lambda acc, lst: acc + lst, listas, [])


def contar_palabras(palabras):
    return reduce(
        lambda acc, p: {**acc, p: acc.get(p, 0) + 1},
        palabras,
        {},
    )


# ---------------------------------------------------------------------------
# 4.5 · Pipelines
# ---------------------------------------------------------------------------

def suma_cuadrados_pares(lista):
    return reduce(
        lambda acc, x: acc + x * x,
        filter(lambda x: x % 2 == 0, lista),
        0,
    )


def ventas_por_categoria(ventas):
    return reduce(
        lambda acc, v: {**acc, v[0]: acc.get(v[0], 0) + v[1]},
        ventas,
        {},
    )


def media(lista):
    total, n = reduce(lambda acc, x: (acc[0] + x, acc[1] + 1), lista, (0, 0))
    return total / n


def notas_a_texto(notas):
    textos = map(lambda n: "APTO" if n >= 5 else "NO APTO", notas)
    return list(filter(lambda t: t == "APTO", textos))


# ---------------------------------------------------------------------------
# Comprobaciones
# ---------------------------------------------------------------------------

def comprobar():
    # 4.1
    assert invertir("I am a string") == "gnirts a ma I"
    assert media3(9, 6, 6) == 7
    assert callable(invertir)

    # 4.2
    assert triplicar([1, 3, 5, 6, 2, 10]) == [3, 9, 15, 18, 6, 30]
    assert unir_con_mas([1, 2, 3, 4, 5]) == "1+2+3+4+5"
    assert sumar_tres_listas([1, 2, 3], [10, 20, 30], [100, 200, 300]) == [111, 222, 333]

    # pereza: no se ejecuta hasta consumir
    ejecutados = []
    perezoso = map(lambda x: ejecutados.append(x) or x * 2, [1, 2, 3])
    assert ejecutados == []           # nada ejecutado todavía
    assert next(perezoso) == 2
    assert ejecutados == [1]          # solo el primero
    assert list(perezoso) == [4, 6]
    assert ejecutados == [1, 2, 3]

    # 4.3
    assert pares_hasta(20) == [0, 2, 4, 6, 8, 10, 12, 14, 16, 18]
    assert mayores_que_100([1, 111, 2, 222, 3, 333]) == [111, 222, 333]
    assert solo_mayusculas(["cat", "Cat", "CAT", "dog", "Dog", "DOG", "emu", "Emu", "EMU"]) == ["CAT", "DOG", "EMU"]

    # 4.4
    assert suma([1, 2, 3, 4, 5]) == 15
    assert suma([]) == 0
    assert concatenar(["cat", "dog", "hedgehog"]) == "catdoghedgehog"
    assert maximo([5, 23, 8, 10, 35, 42, 6, 15]) == 42
    assert factorial(5) == 120
    assert factorial(0) == 1
    assert aplanar([[1, 2], [3], [4, 5]]) == [1, 2, 3, 4, 5]
    assert contar_palabras(["a", "b", "a", "c", "b", "a"]) == {"a": 3, "b": 2, "c": 1}

    # 4.5
    assert suma_cuadrados_pares([1, 2, 3, 4]) == 4 + 16
    ventas = [("libro", 12.5), ("curso", 40), ("libro", 7.5)]
    assert ventas_por_categoria(ventas) == {"libro": 20.0, "curso": 40}
    assert media([1, 2, 3, 4]) == 2.5
    assert notas_a_texto([3, 5, 9, 4.9, 6]) == ["APTO", "APTO", "APTO"]

    print("ex04 · ¡todo correcto! ✔")


if __name__ == "__main__":
    comprobar()
