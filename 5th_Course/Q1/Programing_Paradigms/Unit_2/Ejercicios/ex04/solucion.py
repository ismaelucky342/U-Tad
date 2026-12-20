#!/usr/bin/env python3
"""ex04 · Solución: Kafka simulado + puente reactivo + GUI.

Uso:
    python solucion.py              # ejercicios de consola y Rx
    python solucion.py --gui        # GUI de mensajes
    python solucion.py --gui --smoke

No necesita un broker real: Broker simula topics, offsets y notificaciones.
"""

import queue
import sys
import threading
import time
from collections import defaultdict
from dataclasses import dataclass

try:
    import tkinter as tk
except ImportError:                 # entornos sin Tkinter
    tk = None


# ---------------------------------------------------------------------------
# 4.1 · Broker simulado
# ---------------------------------------------------------------------------

@dataclass
class Mensaje:
    topico: str
    valor: str
    offset: int


class Broker:
    """Versión mínima de Kafka: topics, offsets y consumidores que esperan."""

    def __init__(self):
        self._topicos: dict[str, list[Mensaje]] = defaultdict(list)
        self._cond = threading.Condition()
        self._cerrado = False

    def crear_topico(self, nombre: str) -> None:
        with self._cond:
            self._topicos[nombre]             # crea la entrada si no existe

    def publicar(self, topico: str, valor: str) -> None:
        with self._cond:
            offset = len(self._topicos[topico])
            self._topicos[topico].append(Mensaje(topico, valor, offset))
            self._cond.notify_all()          # despierta consumidores

    def cerrar(self) -> None:
        with self._cond:
            self._cerrado = True
            self._cond.notify_all()

    def consumir(self, topico: str, parar: threading.Event | None = None):
        """Generador: emite mensajes del topic a medida que llegan."""
        offset = 0
        while True:
            with self._cond:
                mensajes = self._topicos[topico]
                while offset >= len(mensajes) and not self._cerrado:
                    if parar is not None and parar.is_set():
                        return
                    self._cond.wait(timeout=0.05)
                if offset < len(mensajes):
                    mensaje = mensajes[offset]
                    offset += 1
                else:
                    return                    # broker cerrado y nada pendiente
            yield mensaje


def producir(broker, topico, n, parar=None, intervalo=0.01, prefijo="mensaje"):
    for i in range(1, n + 1):
        broker.publicar(topico, f"{prefijo}-{i}")
        time.sleep(intervalo)
    if parar is not None:
        parar.set()


# ---------------------------------------------------------------------------
# 4.2 · Consola
# ---------------------------------------------------------------------------

def ejercicio_consola() -> list[str]:
    broker = Broker()
    broker.crear_topico("paradigmas")
    parar = threading.Event()
    hilo = threading.Thread(
        target=producir, args=(broker, "paradigmas", 5),
        kwargs={"parar": parar, "prefijo": "mensaje"},
    )
    hilo.start()

    recibidos = []
    for mensaje in broker.consumir("paradigmas", parar):
        recibidos.append(mensaje.valor)
        if len(recibidos) == 5:
            break
    hilo.join()
    assert recibidos == [f"mensaje-{i}" for i in range(1, 6)], recibidos
    return recibidos


# ---------------------------------------------------------------------------
# 4.3 · Puente reactivo (opcional: requiere rx)
# ---------------------------------------------------------------------------

def ejercicio_rx():
    try:
        from rx import create, operators as ops
    except ImportError:
        print("rx no instalado: se omite el puente reactivo (pip install rx)")
        return None

    broker = Broker()
    broker.crear_topico("peliculas")
    parar = threading.Event()
    hilo = threading.Thread(
        target=producir, args=(broker, "peliculas", 6),
        kwargs={"parar": parar, "prefijo": "peli"}, daemon=True,
    )
    hilo.start()

    def fuente(observer, scheduler):
        for mensaje in broker.consumir("peliculas", parar):
            observer.on_next(mensaje.valor)
        observer.on_completed()

    valores, completado = [], []
    create(fuente).pipe(
        ops.map(str.upper),
        ops.filter(lambda s: not s.endswith("3")),
    ).subscribe(
        valores.append,
        lambda error: valores.append(("error", error)),
        lambda: completado.append(True),
    )
    hilo.join()

    esperado = ["PELI-1", "PELI-2", "PELI-4", "PELI-5", "PELI-6"]
    assert valores == esperado, valores
    assert completado == [True]
    return valores


# ---------------------------------------------------------------------------
# 4.4 · GUI: hilo consumidor -> cola -> after
# ---------------------------------------------------------------------------

class KafkaGUI:
    def __init__(self, root: "tk.Tk", broker: Broker, interactivo=True):
        self.root = root
        self.broker = broker
        self.cola: queue.Queue[str] = queue.Queue()
        self.parar = threading.Event()

        root.title("Kafka UI (simulada)")
        root.geometry("460x340")

        self.topico = tk.StringVar(value="paradigmas")
        tk.Entry(root, textvariable=self.topico, width=25).grid(
            row=0, column=0, padx=5, pady=10, sticky="ew"
        )
        tk.Button(root, text="Iniciar", command=self.iniciar).grid(
            row=0, column=1, padx=5, pady=10
        )
        self.texto = tk.Text(root, height=12, width=54)
        self.texto.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        root.protocol("WM_DELETE_WINDOW", self.cerrar)
        if interactivo:
            root.after(100, self.drenar)

    def iniciar(self):
        topico = self.topico.get().strip()
        if topico:
            threading.Thread(target=self.escuchar, args=(topico,), daemon=True).start()

    def escuchar(self, topico):
        for mensaje in self.broker.consumir(topico, self.parar):
            # el hilo NO toca widgets: solo encola
            self.cola.put(f"[{mensaje.offset}] {mensaje.valor}")

    def drenar(self):
        while not self.cola.empty():
            self.texto.insert(tk.END, self.cola.get() + "\n")
            self.texto.see(tk.END)
        if not self.parar.is_set():
            self.root.after(100, self.drenar)      # no bloquea el mainloop

    def cerrar(self):
        self.parar.set()
        self.broker.cerrar()
        self.root.destroy()


def run_gui(smoke_mode=False):
    if tk is None:
        print("Tkinter no está disponible en este entorno.")
        return

    broker = Broker()
    broker.crear_topico("paradigmas")
    root = tk.Tk()

    if smoke_mode:
        root.withdraw()
        KafkaGUI(root, broker, interactivo=False)
        root.update()
        root.destroy()
        print("ex04 · smoke GUI OK ✔")
        return

    gui = KafkaGUI(root, broker, interactivo=True)

    def producir_infinito():
        i = 0
        while not gui.parar.is_set():
            i += 1
            broker.publicar("paradigmas", f"mensaje-{i}")
            time.sleep(0.4)

    threading.Thread(target=producir_infinito, daemon=True).start()
    root.after(200, gui.iniciar)
    root.mainloop()


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    args = sys.argv[1:]
    if "--gui" in args:
        run_gui(smoke_mode="--smoke" in args)
        return

    print("consola:", ejercicio_consola())
    valores_rx = ejercicio_rx()
    if valores_rx is not None:
        print("reactivo:", valores_rx)
    print("ex04 · ¡todo correcto! ✔")


if __name__ == "__main__":
    main()
