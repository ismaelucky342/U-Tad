#!/usr/bin/env python3
"""Examen Unidad 2 · Solución práctica.

Ejecuta con: python solucion.py
Requiere rx para las partes reactivas: pip install rx
"""

import contextlib
import io
from functools import partial

import tkinter as tk

try:
    from rx import combine_latest, of, operators as ops
    from rx.subject import Subject
    HAY_RX = True
except ImportError:
    HAY_RX = False
    print("Aviso: instala rx para ejecutar las partes reactivas:  pip install rx")


# ---------------------------------------------------------------------------
# P1 · Pipeline Rx
# ---------------------------------------------------------------------------

PELICULAS = [
    {"Title": "Interstellar", "Type": "movie", "Year": "2014", "imdbID": "tt0816692"},
    {"Title": "Interstellar: Beyond", "Type": "series", "Year": "2019", "imdbID": "tt9999999"},
    {"Title": "The Science of Interstellar", "Type": "movie", "Year": "2014", "imdbID": "tt4415360"},
    {"Title": "Cosmos", "Type": "series", "Year": "1980", "imdbID": "tt0081846"},
]


def p1_pipeline():
    recolector = []
    of(*PELICULAS).pipe(
        ops.filter(lambda m: m["Type"] == "movie"),
        ops.map(lambda m: f'({m["imdbID"]}) - {m["Title"]} ({m["Year"]})'),
        ops.to_list(),
    ).subscribe(recolector.append)

    esperado = [[
        "(tt0816692) - Interstellar (2014)",
        "(tt4415360) - The Science of Interstellar (2014)",
    ]]
    assert recolector == esperado, recolector


# ---------------------------------------------------------------------------
# P2 · Errores
# ---------------------------------------------------------------------------

def p2_errores():
    # 2.1 retry(3) sobre un observable flaky
    intentos = {"n": 0}

    def generador(observer, scheduler):
        intentos["n"] += 1
        if intentos["n"] < 3:
            observer.on_error(f"fallo {intentos['n']}")
        else:
            observer.on_next("ok")
            observer.on_completed()

    from rx import create
    salida = []
    create(generador).pipe(ops.retry(3)).subscribe(
        salida.append,
        lambda e: salida.append(("error", e)),
        lambda: salida.append("completado"),
    )
    assert salida == ["ok", "completado"], salida
    assert intentos["n"] == 3

    # 2.2 catch: recuperar una excepción lanzada en map
    recuperado = []
    of(1).pipe(
        ops.map(lambda x: 1 / 0),
        ops.catch(lambda error, fuente: of("recuperado")),
    ).subscribe(recuperado.append)
    assert recuperado == ["recuperado"], recuperado


# ---------------------------------------------------------------------------
# P3 · GUI con partial
# ---------------------------------------------------------------------------

class VentanaBotones:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Examen · botones")
        self.resultado = tk.StringVar(value="Pulsa un botón")

        tk.Label(root, textvariable=self.resultado, font=("Arial", 14)).pack(pady=10)

        for n in (1, 2, 3):
            # partial fija n: un único método para los tres botones
            tk.Button(root, text=f"N{n}", command=partial(self.pulsar, n)).pack(pady=2)

        self.entrada = tk.Entry(root)
        self.entrada.pack(pady=5)
        tk.Button(root, text="Copiar", command=self.copiar).pack(pady=2)

    def pulsar(self, n):
        self.resultado.set(f"Botón N{n} pulsado")

    def copiar(self):
        self.resultado.set(self.entrada.get())


def p3_gui_smoke():
    root = tk.Tk()
    root.withdraw()
    ventana = VentanaBotones(root)

    ventana.pulsar(2)
    assert ventana.resultado.get() == "Botón N2 pulsado"

    ventana.entrada.insert(0, "texto de prueba")
    ventana.copiar()
    assert ventana.resultado.get() == "texto de prueba"

    root.update()
    root.destroy()


# ---------------------------------------------------------------------------
# P4 · Combinación de flujos
# ---------------------------------------------------------------------------

def p4_combinacion():
    temperatura, humedad = Subject(), Subject()
    salida = []
    combine_latest(temperatura, humedad).subscribe(
        lambda par: salida.append(f"{par[0]}ºC {par[1]}%")
    )

    temperatura.on_next(20)
    humedad.on_next(40)
    temperatura.on_next(22)
    humedad.on_next(45)
    temperatura.on_next(21)

    assert salida == ["20ºC 40%", "22ºC 40%", "22ºC 45%", "21ºC 45%"], salida


# ---------------------------------------------------------------------------
# P5 · Caza el bug
# ---------------------------------------------------------------------------

def p5_bugs():
    # 1) print() se ejecuta ya (imprime una línea vacía) y pasa None como callback
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        of(1, 2, 3).subscribe(print())
    assert buffer.getvalue() == "\n"      # solo la línea vacía del print(), no 1, 2, 3

    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        of(1, 2, 3).subscribe(print)
    assert buffer.getvalue() == "1\n2\n3\n"

    # 2) map es perezoso: sin subscribe no se ejecuta
    flujo = of(1, 2, 3).pipe(ops.map(lambda x: x * 10))
    assert hasattr(flujo, "subscribe")
    resultado = []
    flujo.subscribe(resultado.append)
    assert resultado == [10, 20, 30]


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    if HAY_RX:
        p1_pipeline()
        p2_errores()
        p4_combinacion()
        p5_bugs()
        print("Parte reactiva ✔")
    else:
        print("Parte reactiva omitida (falta rx).")

    try:
        p3_gui_smoke()
        print("Parte GUI ✔")
    except tk.TclError:
        print("Parte GUI omitida (sin display).")

    print("examen Unidad 2 · fin")


if __name__ == "__main__":
    main()
