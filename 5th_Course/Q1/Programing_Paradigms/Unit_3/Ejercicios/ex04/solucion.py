#!/usr/bin/env python3
"""ex04 · Solución: asyncio básico.

Ejecuta con: python solucion.py
"""

import asyncio
import time


# ---------------------------------------------------------------------------
# 4.1 · Corrutina básica
# ---------------------------------------------------------------------------

async def saluda(nombre):
    await asyncio.sleep(0.01)
    return f"Hola, {nombre}"


async def ej_41():
    corrutina = saluda("U-tad")
    assert not isinstance(corrutina, str)     # sin await no se ejecuta
    resultado = await corrutina
    assert resultado == "Hola, U-tad"


# ---------------------------------------------------------------------------
# 4.2 · Secuencial vs concurrente
# ---------------------------------------------------------------------------

async def espera(nombre, segundos=0.3):
    await asyncio.sleep(segundos)
    return nombre


async def ej_42():
    inicio = time.perf_counter()
    await espera("a"); await espera("b"); await espera("c")
    secuencial = time.perf_counter() - inicio

    inicio = time.perf_counter()
    resultados = await asyncio.gather(espera("a"), espera("b"), espera("c"))
    concurrente = time.perf_counter() - inicio

    assert resultados == ["a", "b", "c"]
    assert concurrente < secuencial * 0.6, (secuencial, concurrente)
    return secuencial, concurrente


# ---------------------------------------------------------------------------
# 4.3 · create_task
# ---------------------------------------------------------------------------

async def ej_43():
    t1 = asyncio.create_task(espera("uno", 0.05))
    t2 = asyncio.create_task(espera("dos", 0.05))
    assert isinstance(t1, asyncio.Task) and isinstance(t2, asyncio.Task)
    assert not t1.done() and not t2.done()     # ya programadas, no terminadas

    resultados = [await t1, await t2]
    assert resultados == ["uno", "dos"]
    assert t1.done() and t2.done()


# ---------------------------------------------------------------------------
# 4.4 · gather y el orden
# ---------------------------------------------------------------------------

async def ej_44():
    resultados = await asyncio.gather(
        espera("lenta", 0.2),
        espera("rápida", 0.05),
        espera("media", 0.1),
    )
    assert resultados == ["lenta", "rápida", "media"]   # orden de argumentos


# ---------------------------------------------------------------------------
# 4.5 · wait_for
# ---------------------------------------------------------------------------

async def ej_45():
    try:
        await asyncio.wait_for(espera("demasiado lenta", 1), timeout=0.1)
        raise AssertionError("debía lanzar TimeoutError")
    except asyncio.TimeoutError:
        pass


# ---------------------------------------------------------------------------
# 4.6 · Cancelación
# ---------------------------------------------------------------------------

async def ej_46():
    tarea = asyncio.create_task(espera("larga", 5))
    await asyncio.sleep(0.05)
    tarea.cancel()
    try:
        await tarea
        raise AssertionError("debía lanzar CancelledError")
    except asyncio.CancelledError:
        pass
    assert tarea.cancelled()


# ---------------------------------------------------------------------------
# 4.7 · Generador asíncrono
# ---------------------------------------------------------------------------

async def cuenta():
    for i in range(3):
        await asyncio.sleep(0.01)
        yield i


async def ej_47():
    valores = [x async for x in cuenta()]
    assert valores == [0, 1, 2]


# ---------------------------------------------------------------------------
# 4.8 · asyncio.run anidado
# ---------------------------------------------------------------------------

async def ej_48():
    coro = asyncio.sleep(0)
    try:
        asyncio.run(coro)               # event loop ya activo -> RuntimeError
        raise AssertionError("debía lanzar RuntimeError")
    except RuntimeError:
        coro.close()                    # evita "coroutine was never awaited"
        return "no se puede anidar"


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

async def main():
    await ej_41()
    print("4.1 corrutina       : OK")
    secuencial, concurrente = await ej_42()
    print(f"4.2 gather          : secuencial={secuencial:.2f}s concurrente={concurrente:.2f}s")
    await ej_43(); print("4.3 create_task     : OK")
    await ej_44(); print("4.4 orden de gather : OK")
    await ej_45(); print("4.5 wait_for        : OK")
    await ej_46(); print("4.6 cancelación     : OK")
    await ej_47(); print("4.7 async generator : OK")
    print("4.8 run anidado     :", await ej_48())
    print("ex04 · ¡todo correcto! ✔")


if __name__ == "__main__":
    asyncio.run(main())
