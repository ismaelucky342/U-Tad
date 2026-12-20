#!/usr/bin/env python3
"""ex03 · Solución: GUIs con Tkinter.

Uso:
    python solucion.py basico|grid|calculadora|tareas|reloj|hilo
    python solucion.py smoke      # crea y destruye cada GUI sin mostrarla
"""

import queue
import sys
import threading
import time
import tkinter as tk
import tkinter.font          # deja tk.font disponible
from datetime import datetime
from functools import partial
from tkinter import ttk


# ---------------------------------------------------------------------------
# 3.1 · Básico: widgets y variables enlazadas
# ---------------------------------------------------------------------------

class DemoBasico:
    def __init__(self, root: tk.Tk, interactivo=True):
        self.root = root
        root.title("Hola Tkinter")
        root.geometry("340x260")

        self.hello = tk.Label(root, text="¡Hola!")
        self.hello.pack(pady=5)

        self.entrada = tk.Entry(root)
        self.entrada.pack(pady=5)

        self.combo = ttk.Combobox(root, values=["Opción 1", "Opción 2", "Opción 3"])
        self.combo.current(0)
        self.combo.pack(pady=5)

        self.check_var = tk.BooleanVar(value=False)
        tk.Checkbutton(root, text="Aceptar términos", variable=self.check_var).pack(pady=5)

        # callback SIN paréntesis: Tkinter lo llamará al pulsar
        tk.Button(root, text="Mostrar", command=self.mostrar_texto).pack(pady=5)

        self.resultado = tk.Label(root, text="")
        self.resultado.pack(pady=5)

    def mostrar_texto(self):
        texto = self.entrada.get()
        seleccionado = self.combo.get()
        aceptado = "Sí" if self.check_var.get() else "No"
        self.resultado.config(text=f"{texto} | {seleccionado} | Acepta: {aceptado}")


# ---------------------------------------------------------------------------
# 3.2 · Grid
# ---------------------------------------------------------------------------

class DemoGrid:
    def __init__(self, root: tk.Tk, interactivo=True):
        root.title("Tkinter Grid")
        root.geometry("500x200")

        tk.Label(root, text="Hola!", font=("Arial Bold", 40)).grid(column=0, row=0, padx=10, pady=10)
        tk.Label(root, text="Esto sale más pequeño", font=("Arial", 14)).grid(column=1, row=0, padx=10)

        self.entrada = tk.Entry(root, bg="#eeeeee", fg="#111111")
        self.entrada.grid(column=0, row=1, sticky="ew", padx=10, pady=5)

        self.combo = ttk.Combobox(root, values=["Cero", "Uno", "Dos", "Tres"], state="readonly")
        self.combo.current(2)
        self.combo.grid(column=0, row=2, sticky="ew", padx=10, pady=5)

        self.check = tk.BooleanVar(value=True)
        tk.Checkbutton(root, text="Sí o No", var=self.check).grid(column=0, row=3, sticky="w", padx=10)

        tk.Button(root, text="Pulsa", command=self.on_click).grid(
            column=1, row=1, rowspan=2, sticky="nsew", padx=10, pady=5
        )

    def on_click(self):
        print(f"clic: entrada={self.entrada.get()!r}, combo={self.combo.get()!r}, check={self.check.get()}")


# ---------------------------------------------------------------------------
# 3.3 · Calculadora con partial
# ---------------------------------------------------------------------------

class Calculadora:
    SIMBOLOS = ["7", "8", "9", "+", "4", "5", "6", "-", "1", "2", "3", "*", "0", "/", "="]

    def __init__(self, root: tk.Tk, interactivo=True):
        root.title("Calculadora")
        root.geometry("250x330")
        fuente = tk.font.Font(family="Helvetica", size=10, weight=tk.font.BOLD)

        self.pantalla = tk.StringVar()
        tk.Entry(root, font=fuente, textvariable=self.pantalla).grid(
            row=0, column=0, columnspan=4, ipadx=50, ipady=10, pady=2
        )

        fila, col = 1, 0
        for simbolo in self.SIMBOLOS:
            boton = tk.Button(
                root, text=simbolo, font=fuente,
                # partial fija el símbolo: un único método sirve para 16 botones
                command=partial(self.pulsar, simbolo),
            )
            if simbolo == "=":
                boton.grid(row=fila, column=col, columnspan=2, ipadx=50, ipady=20, padx=1, pady=1)
            else:
                boton.grid(row=fila, column=col, ipadx=20, ipady=20, padx=1, pady=1)
            col = (col + 1) % 4
            if col == 0:
                fila += 1

    def pulsar(self, simbolo):
        if simbolo == "=":
            try:
                self.pantalla.set(str(eval(self.pantalla.get())))   # solo didáctico
            except Exception:
                self.pantalla.set("Error")
        else:
            self.pantalla.set(self.pantalla.get() + simbolo)


# ---------------------------------------------------------------------------
# 3.4 · Lista de tareas
# ---------------------------------------------------------------------------

class ListaTareas:
    def __init__(self, root: tk.Tk, interactivo=True):
        root.title("Tareas")
        root.geometry("360x320")

        self.nueva = tk.StringVar()
        self.contador = tk.IntVar(value=0)

        tk.Entry(root, textvariable=self.nueva).pack(fill="x", padx=10, pady=5)
        tk.Button(root, text="Añadir", command=self.añadir).pack(padx=10, pady=2)
        tk.Button(root, text="Eliminar seleccionada", command=self.eliminar).pack(padx=10, pady=2)

        self.lista = tk.Listbox(root)
        self.lista.pack(fill="both", expand=True, padx=10, pady=5)

        tk.Label(root, textvariable=self.contador).pack(pady=2)

        root.bind("<Return>", self.añadir)

    def añadir(self, _evento=None):
        texto = self.nueva.get().strip()
        if texto:
            self.lista.insert(tk.END, texto)
            self.nueva.set("")
            self.contador.set(self.contador.get() + 1)

    def eliminar(self):
        seleccion = self.lista.curselection()
        for indice in reversed(seleccion):
            self.lista.delete(indice)
            self.contador.set(self.contador.get() - 1)


# ---------------------------------------------------------------------------
# 3.5 · Reloj con after
# ---------------------------------------------------------------------------

class Reloj:
    def __init__(self, root: tk.Tk, interactivo=True):
        root.title("Reloj")
        self.etiqueta = tk.Label(root, font=("Consolas", 32))
        self.etiqueta.pack(padx=20, pady=20)
        self.vivo = True
        self.actualizar()
        if interactivo:
            root.protocol("WM_DELETE_WINDOW", self.cerrar)

    def actualizar(self):
        if not self.vivo:
            return
        self.etiqueta.config(text=datetime.now().strftime("%H:%M:%S"))
        # after: no bloquea el hilo de la GUI
        self.etiqueta.after(1000, self.actualizar)

    def cerrar(self):
        self.vivo = False
        self.etiqueta.winfo_toplevel().destroy()


# ---------------------------------------------------------------------------
# 3.6 · Hilo productor -> cola -> GUI
# ---------------------------------------------------------------------------

class HiloAGui:
    def __init__(self, root: tk.Tk, interactivo=True):
        root.title("Hilo -> cola -> GUI")
        root.geometry("480x280")
        self.root = root
        self.cola = queue.Queue()
        self.parar = threading.Event()

        self.texto = tk.Text(root, height=12, width=56)
        self.texto.pack(padx=10, pady=10, fill="both", expand=True)

        root.protocol("WM_DELETE_WINDOW", self.cerrar)

        if interactivo:                     # en smoke no arrancamos el hilo
            threading.Thread(target=self.productor, name="productor", daemon=True).start()
            self.root.after(100, self.consumir)

    def productor(self):
        n = 0
        while not self.parar.is_set():
            n += 1
            self.cola.put(f"mensaje {n} generado por {threading.current_thread().name}")
            time.sleep(0.3)

    def consumir(self):
        # drena lo pendiente sin bloquear el hilo de la GUI
        while not self.cola.empty():
            self.texto.insert(tk.END, self.cola.get() + "\n")
        if not self.parar.is_set():
            self.root.after(100, self.consumir)

    def cerrar(self):
        self.parar.set()
        self.root.destroy()


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

DEMOS = {
    "basico": (DemoBasico, "Widgets y variables enlazadas"),
    "grid": (DemoGrid, "Distribución con grid"),
    "calculadora": (Calculadora, "partial como callback"),
    "tareas": (ListaTareas, "Entry + Listbox"),
    "reloj": (Reloj, "after periódico"),
    "hilo": (HiloAGui, "thread + queue + after"),
}


def smoke():
    """Crea cada GUI oculta, procesa eventos y la destruye."""
    for nombre, (clase, _desc) in DEMOS.items():
        root = tk.Tk()
        root.withdraw()
        clase(root, interactivo=False)
        root.update()
        root.destroy()
        print(f"smoke OK: {nombre}")


def main():
    if "smoke" in sys.argv[1:]:
        smoke()
        return

    nombre = sys.argv[1] if len(sys.argv) > 1 else "basico"
    if nombre not in DEMOS:
        print(__doc__)
        return

    clase, _desc = DEMOS[nombre]
    root = tk.Tk()
    clase(root, interactivo=True)
    root.mainloop()


if __name__ == "__main__":
    main()
