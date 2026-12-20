#!/usr/bin/env python3
"""ex05 · Solución: asyncio avanzado.

Ejecuta con: python solucion.py
aiohttp/aiofiles son opcionales: hay alternativas con asyncio.to_thread.
"""

import asyncio
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


# ---------------------------------------------------------------------------
# 5.1 · Hamburguesería encadenada
# ---------------------------------------------------------------------------

async def cocinar_carne(tipo):
    await asyncio.sleep(0.3)
    return tipo


async def añadir_extra(tipo, extra):
    await asyncio.sleep(0.1)
    return f"Hamburguesa de {tipo} con {extra}"


async def preparar_hamburguesa(tipo, extra):
    carne = await cocinar_carne(tipo)        # fase 1 (dependencia)
    return await añadir_extra(carne, extra)  # fase 2


async def ej_51():
    inicio = time.perf_counter()
    resultados = await asyncio.gather(
        preparar_hamburguesa("ternera", "queso"),
        preparar_hamburguesa("pollo", "bacon"),
        preparar_hamburguesa("vegetal", "aguacate"),
    )
    duracion = time.perf_counter() - inicio

    assert len(resultados) == 3
    # secuencial serían ~1.2 s; concurrente ~0.4 s
    assert duracion < 0.8, duracion
    return duracion


# ---------------------------------------------------------------------------
# 5.2 · Productor-consumidor con asyncio.Queue
# ---------------------------------------------------------------------------

async def ej_52():
    cola: asyncio.Queue = asyncio.Queue(maxsize=3)
    procesados = []

    async def productor():
        for i in range(10):
            await cola.put(i)

    async def consumidor(nombre):
        while True:
            item = await cola.get()
            await asyncio.sleep(0.01)
            procesados.append(item)
            cola.task_done()

    consumidores = [asyncio.create_task(consumidor(f"c{i}")) for i in range(3)]
    await productor()
    await cola.join()                        # todo procesado
    for c in consumidores:
        c.cancel()                           # están esperando en get()
    await asyncio.gather(*consumidores, return_exceptions=True)

    assert sorted(procesados) == list(range(10)), procesados


# ---------------------------------------------------------------------------
# 5.3 · Torneo de ajedrez
# ---------------------------------------------------------------------------

async def torneo(n_tableros=4, movimientos=10, pro=0.005, amateur=0.02):
    ready_pro: asyncio.Queue = asyncio.Queue()
    ready_amateur: asyncio.Queue = asyncio.Queue()

    juegos = [{"board": i + 1, "moves": 0, "done": False} for i in range(n_tableros)]
    for juego in juegos:
        await ready_pro.put(juego)

    async def profesional():
        while True:
            juego = await ready_pro.get()
            if not juego["done"]:
                if juego["moves"] % 2 == 0:          # turno par: pro
                    await asyncio.sleep(pro)
                    juego["moves"] += 1
                    if juego["moves"] >= movimientos:
                        juego["done"] = True
                    else:
                        await ready_amateur.put(juego)
                else:
                    await ready_amateur.put(juego)
            ready_pro.task_done()

    async def amateur_worker(nombre):
        while True:
            juego = await ready_amateur.get()
            if not juego["done"]:
                if juego["moves"] % 2 == 1:          # turno impar: amateur
                    await asyncio.sleep(amateur)
                    juego["moves"] += 1
                    if juego["moves"] >= movimientos:
                        juego["done"] = True
                    else:
                        await ready_pro.put(juego)
                else:
                    await ready_pro.put(juego)
            ready_amateur.task_done()

    pro_task = asyncio.create_task(profesional())
    amateurs = [asyncio.create_task(amateur_worker(f"A{i+1}")) for i in range(n_tableros)]

    await ready_pro.join()
    await ready_amateur.join()

    pro_task.cancel()
    for t in amateurs:
        t.cancel()
    await asyncio.gather(pro_task, *amateurs, return_exceptions=True)

    assert all(j["done"] and j["moves"] == movimientos for j in juegos), juegos


# ---------------------------------------------------------------------------
# 5.4 · Descargas HTTP locales + límite de concurrencia
# ---------------------------------------------------------------------------

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        cuerpo = f"hola desde {self.path}".encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def log_message(self, *args):
        pass


async def descargar(url):
    try:
        import aiohttp
    except ImportError:
        from urllib.request import urlopen
        return await asyncio.to_thread(lambda: urlopen(url, timeout=5).read().decode())

    async with aiohttp.ClientSession() as session:
        async with session.get(url) as respuesta:
            respuesta.raise_for_status()
            return await respuesta.text()


async def ej_54():
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    puerto = servidor.server_address[1]
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    try:
        urls = [f"http://127.0.0.1:{puerto}/hola"] * 3
        textos = await asyncio.gather(*(descargar(u) for u in urls))
        assert all("hola desde /hola" in t for t in textos), textos
    finally:
        servidor.shutdown()
        hilo.join()
        servidor.server_close()

    # límite de concurrencia
    sem = asyncio.Semaphore(2)
    activos = {"n": 0, "max": 0}

    async def limitada(i):
        async with sem:
            activos["n"] += 1
            activos["max"] = max(activos["max"], activos["n"])
            await asyncio.sleep(0.05)
            activos["n"] -= 1
            return i

    resultados = await asyncio.gather(*(limitada(i) for i in range(6)))
    assert sorted(resultados) == list(range(6))
    assert activos["max"] == 2, activos


# ---------------------------------------------------------------------------
# 5.5 · Ficheros asíncronos
# ---------------------------------------------------------------------------

async def escribir(path, texto):
    try:
        import aiofiles
    except ImportError:
        await asyncio.to_thread(Path(path).write_text, texto, encoding="utf-8")
        return
    async with aiofiles.open(path, "w", encoding="utf-8") as f:
        await f.write(texto)


async def leer(path):
    try:
        import aiofiles
    except ImportError:
        return await asyncio.to_thread(Path(path).read_text, encoding="utf-8")
    async with aiofiles.open(path, encoding="utf-8") as f:
        return await f.read()


async def ej_55():
    path = Path(tempfile.gettempdir()) / "papr_ex05_async.txt"
    await escribir(path, "contenido asíncrono")
    assert await leer(path) == "contenido asíncrono"
    path.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# 5.6 · asyncio.Lock
# ---------------------------------------------------------------------------

async def ej_56():
    async def prueba(con_lock):
        contador = {"v": 0}
        lock = asyncio.Lock()

        async def tarea():
            if con_lock:
                async with lock:
                    actual = contador["v"]
                    await asyncio.sleep(0)       # punto de interleaving
                    contador["v"] = actual + 1
            else:
                actual = contador["v"]
                await asyncio.sleep(0)
                contador["v"] = actual + 1

        await asyncio.gather(*(tarea() for _ in range(10)))
        return contador["v"]

    sin_lock = await prueba(con_lock=False)
    con_lock = await prueba(con_lock=True)
    assert sin_lock < 10, sin_lock
    assert con_lock == 10, con_lock
    return sin_lock, con_lock


# ---------------------------------------------------------------------------
# 5.7 · Event + errores en gather
# ---------------------------------------------------------------------------

async def ej_57():
    evento = asyncio.Event()

    async def esperar():
        await evento.wait()
        return "despierto"

    tarea = asyncio.create_task(esperar())
    await asyncio.sleep(0.01)
    assert not tarea.done()
    evento.set()
    assert await tarea == "despierto"

    resultados = await asyncio.gather(
        asyncio.wait_for(asyncio.sleep(1), timeout=0.05),
        asyncio.sleep(0.01),
        return_exceptions=True,
    )
    assert isinstance(resultados[0], asyncio.TimeoutError)
    assert resultados[1] is None


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

async def main():
    print(f"5.1 hamburguesería : {await ej_51():.2f}s")
    await ej_52(); print("5.2 cola async     : OK")
    await torneo(); print("5.3 torneo         : OK")
    await ej_54(); print("5.4 http + semáforo: OK")
    await ej_55(); print("5.5 ficheros       : OK")
    sin, con = await ej_56()
    print(f"5.6 asyncio.Lock   : sin lock={sin} con lock={con}")
    await ej_57(); print("5.7 Event + errores: OK")
    print("ex05 · ¡todo correcto! ✔")


if __name__ == "__main__":
    asyncio.run(main())
