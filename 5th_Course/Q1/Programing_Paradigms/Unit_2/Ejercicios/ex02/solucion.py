#!/usr/bin/env python3
"""ex02 · Solución: operadores y pipes en RxPY.

Ejecuta con: python solucion.py
Requiere: pip install rx
"""

try:
    from rx import (
        combine_latest,
        concat,
        create,
        merge,
        of,
        operators as ops,
        zip as rx_zip,
    )
    from rx.subject import Subject
except ImportError:
    print("Este ejercicio necesita RxPY:  pip install rx")
    raise SystemExit(0)


PELICULAS = [
    {"Title": "Interstellar", "Type": "movie", "Year": "2014",
     "imdbID": "tt0816692", "Poster": "http://img/inter.jpg"},
    {"Title": "Interstellar: Beyond", "Type": "series", "Year": "2019",
     "imdbID": "tt9999999", "Poster": "http://img/serie.jpg"},
    {"Title": "The Science of Interstellar", "Type": "movie", "Year": "2014",
     "imdbID": "tt4415360", "Poster": "http://img/science.jpg"},
    {"Title": "Cosmos", "Type": "series", "Year": "1980",
     "imdbID": "tt0081846", "Poster": "http://img/cosmos.jpg"},
]


def recolectar(observable):
    """Lista con los on_next emitidos."""
    valores = []
    observable.subscribe(valores.append)
    return valores


# ---------------------------------------------------------------------------
# Comprobaciones
# ---------------------------------------------------------------------------

def comprobar():
    # 2.1 · transformación y filtrado
    origen = of(1, 2, 2, 3, 1, 4)
    assert recolectar(origen.pipe(ops.distinct())) == [1, 2, 3, 4]
    assert recolectar(origen.pipe(ops.distinct_until_changed())) == [1, 2, 3, 1, 4]
    assert recolectar(origen.pipe(ops.take(3))) == [1, 2, 2]
    assert recolectar(origen.pipe(ops.skip(2))) == [2, 3, 1, 4]
    assert recolectar(of(1, 2, 3).pipe(ops.scan(lambda acc, x: acc + x, 0))) == [1, 3, 6]

    # 2.2 · combinación
    assert recolectar(merge(of(1, 2), of(3, 4))) == [1, 2, 3, 4]
    assert recolectar(concat(of(1, 2), of(3, 4))) == [1, 2, 3, 4]
    assert recolectar(of(2, 3).pipe(ops.start_with(1))) == [1, 2, 3]

    # zip y combine_latest con Subjects (emisiones controladas en el tiempo)
    a, b = Subject(), Subject()
    pares = []
    rx_zip(a, b).subscribe(pares.append)
    a.on_next(1); b.on_next("a"); a.on_next(2); b.on_next("b"); a.on_next(3)
    assert pares == [(1, "a"), (2, "b")]

    a, b = Subject(), Subject()
    combinados = []
    combine_latest(a, b).subscribe(combinados.append)
    a.on_next(1); b.on_next("x"); a.on_next(2); b.on_next("y"); a.on_next(3)
    assert combinados == [(1, "x"), (2, "x"), (2, "y"), (3, "y")]

    # 2.3 · agregación
    assert recolectar(of(1, 2, 3).pipe(ops.reduce(lambda acc, x: acc + x, 0))) == [6]
    assert recolectar(of(1, 2, 3).pipe(ops.to_list())) == [[1, 2, 3]]

    # 2.4 · errores
    recuperado = recolectar(
        of(1).pipe(
            ops.map(lambda x: 1 / 0),
            ops.catch(lambda error, fuente: of("recuperado")),
        )
    )
    assert recuperado == ["recuperado"]

    intentos = {"n": 0}

    def generador(observer, scheduler):
        intentos["n"] += 1
        if intentos["n"] < 3:
            observer.on_error(f"fallo {intentos['n']}")
        else:
            observer.on_next("ok")
            observer.on_completed()

    flaky = create(generador)
    resultado = []
    flaky.pipe(ops.retry(3)).subscribe(
        resultado.append,
        lambda e: resultado.append(("error", e)),
        lambda: resultado.append("completado"),
    )
    assert resultado == ["ok", "completado"]
    assert intentos["n"] == 3

    # 2.5 · integrador
    peliculas = recolectar(
        of(*PELICULAS).pipe(
            ops.filter(lambda m: m["Type"] == "movie"),
            ops.map(lambda m: f'({m["imdbID"]}) - {m["Title"]} ({m["Year"]})'),
        )
    )
    assert peliculas == [
        "(tt0816692) - Interstellar (2014)",
        "(tt4415360) - The Science of Interstellar (2014)",
    ]

    # 2.6 · marble-to-code
    assert recolectar(of(1, 2, 3, 4).pipe(ops.map(lambda x: x * 2))) == [2, 4, 6, 8]
    assert recolectar(of("a", "b", "c").pipe(ops.take(2))) == ["a", "b"]
    assert recolectar(of(1, 2, 3, 4).pipe(ops.filter(lambda x: x % 2 == 0))) == [2, 4]
    assert recolectar(of(1, 1, 2, 1, 2, 3).pipe(ops.distinct())) == [1, 2, 3]
    assert recolectar(of(1, 2, 3).pipe(ops.scan(lambda acc, x: acc + x, 0))) == [1, 3, 6]

    # 2.7 · flat_map
    assert recolectar(of(1, 2, 3).pipe(ops.flat_map(lambda x: of(x, x * 10)))) == [1, 10, 2, 20, 3, 30]

    print("ex02 · ¡todo correcto! ✔")


if __name__ == "__main__":
    comprobar()
