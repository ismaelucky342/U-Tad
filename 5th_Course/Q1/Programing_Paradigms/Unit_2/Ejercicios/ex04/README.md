# ex04 · Kafka + reactivo + GUI (simulado)

**Temario:** Unidad 2 §4 · **Tipo:** código · **Dificultad:** ⭐⭐⭐

No hace falta Kafka real: [`solucion.py`](solucion.py) incluye un **broker
simulado** con topics y consumidores, y el puente a RxPY/Tkinter es idéntico al
del temario. Ejecuta:

```bash
python solucion.py              # consola + puente reactivo (si rx está instalado)
python solucion.py --gui        # ventana que muestra los mensajes del broker
python solucion.py --gui --smoke
```

## Objetivos

- Entender **topic**, **productor**, **consumidor** y **offset** de Kafka.
- Conectar un flujo de mensajes con un **Observable** de RxPY.
- Conectar un flujo con una **GUI** sin bloquear el hilo de Tkinter.
- Saber por qué el consumo va en un **hilo aparte** y los datos se pasan por
  **cola** a la GUI.

## 4.1 · El broker simulado

`Broker` implementa:

| Operación | Kafka real | Simulador |
|---|---|---|
| `crear_topico(nombre)` | `kafka-topics.sh --create` | diccionario nombre → lista |
| `publicar(topic, valor)` | `KafkaProducer.send` | añade y notifica |
| `consumir(topic)` | `KafkaConsumer` | generador que espera mensajes nuevos |
| offset | por consumidor | índice dentro del topic |

## 4.2 · Ejercicio consola

1. Crea el topic `paradigmas`.
2. Lanza un hilo productor que publique `mensaje-1 … mensaje-5`.
3. Consume hasta recibir los 5 y comprueba la lista exacta.

## 4.3 · Puente reactivo

Si `rx` está instalado, envuelve el consumidor en un Observable con `create()` y
aplica un pipe con `map` (mayúsculas) y `filter` (descarta el `3`). Comprueba:

```
["PELI-1", "PELI-2", "PELI-4", "PELI-5", "PELI-6"]
```

y que `on_completed` se llamó al terminar el productor.

## 4.4 · GUI

La ventana tiene `Entry` (topic), `Button` (Iniciar) y `Text` (mensajes).

Arquitectura obligatoria:
- **Hilo consumidor**: lee del broker y deposita en `queue.Queue`.
- **Hilo GUI**: `root.after(100, drenar)` vacía la cola y actualiza el `Text`.

Responde:
1. ¿Qué ocurre si consumes Kafka dentro del hilo de `mainloop`?
2. ¿Por qué una cola y no actualizar el widget desde el hilo consumidor?
3. ¿Qué hace `after` y por qué no bloquea?

## 4.5 · Con Kafka real (opcional)

Con `kafka-python` instalado y un broker en `localhost:9092`:

```python
from kafka import KafkaProducer, KafkaConsumer

producer = KafkaProducer(bootstrap_servers="localhost:9092")
producer.send("paradigmasdeprogramacion", b"hola kafka")

consumer = KafkaConsumer("paradigmasdeprogramacion",
                         bootstrap_servers="localhost:9092",
                         auto_offset_reset="latest")
for msg in consumer:
    print(msg.value.decode("utf-8"))
```

Sustituye el broker simulado por estas clases y el resto del ejercicio (Rx,
GUI, hilo, cola) no cambia: esa es la gracia del desacoplamiento.
