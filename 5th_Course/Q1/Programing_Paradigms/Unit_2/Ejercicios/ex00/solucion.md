# ex00 · Solución razonada

> Intenta el [enunciado](README.md) antes de leer esto.

## 0.1 · Clasificación

| # | Enfoque | Justificación |
|---|---|---|
| 1 | Imperativo | Bucle de sondeo (*polling*): el cliente pregunta continuamente. |
| 2 | Orientado a eventos | El sistema espera el clic y dispara un manejador. |
| 3 | Reactivo | Flujo observable + transformaciones declarativas + suscripción. |
| 4 | Imperativo | Pasos secuenciales con estado acumulado. |
| 5 | Reactivo | Notificación *push* a suscriptores (patrón Observer). |
| 6 | Orientado a eventos | `mainloop()` es un bucle que atiende eventos y repinta. |

## 0.2 · Anatomía

1. **Observable**: el flujo que envuelve al consumidor de Kafka
   (`create(kafka_listener.observable_kafka)`).
2. **Observer**: `TextUpdater` (implementa `on_next`, `on_error`, `on_completed`).
3. **Operador**: cualquier paso de un `pipe` (por ejemplo `map`/`filter` entre
   Kafka y la GUI).
4. **`on_next` lo llama** el productor del flujo (el observable, al recibir un
   mensaje); **lo implementa** el observer (`TextUpdater.on_next` inserta el
   texto en el widget).
5. **`on_completed`**: el flujo terminó con éxito; ya no habrá más eventos.

## 0.3 · Marble diagrams

1. `-1-2-3-|` · `map(x -> x*2)` → **`-2-4-6-|`**
2. `-1-2-3-4-|` · `filter(par)` → **`---2---4-|`** (los impares desaparecen, el tiempo no cambia)
3. `-a-b-c-|` · `take(2)` → **`-a-b|`** (completa en cuanto emite el segundo)
4. `merge(A, B)` → **`-ac-b-d|`** (intercala según el tiempo: a, c, b, d)
5. `zip(A, B)` → **(1,a), (2,b), (3,c)** (agrupa por índice; si uno termina antes, se acaba la pareja)
6. `debounceTime(2)` con `-12----3-|` → emite **2** (el 1 se descarta porque llegó 2 antes de 2 frames) y luego **3**. Semántica: solo emite un valor si pasa el tiempo indicado sin nuevas emisiones.
7. `-a-b-X` → el observer recibe `on_next(a)`, `on_next(b)` y **`on_error(X)`**; nunca `on_completed`.

## 0.4 · Refactor reactivo

```python
crear_observable(url_pelis).pipe(
    map(lambda datos: datos["poster"]),                  # 1. extrae el póster
    flat_map(lambda poster: crear_observable(poster["url"])),  # 2. nueva petición
    map(lambda final: formatear(final)),                  # 3. transforma
).subscribe(
    on_next=print,                                       # 4. consume
    on_error=lambda e: print(f"Error: {e}"),
)
```

- `map` transforma cada valor.
- `flat_map` (= `map` + aplanado) encadena una petición que **depende** de la anterior sin anidar callbacks.
- `subscribe` une flujo y observer; el error se centraliza en `on_error`.

## 0.5 · R-R-E-M

1. Broker de mensajes → **Orientado a mensajes** (desacopla emisor y receptor).
2. Réplicas con la carga → **Elástico**.
3. Timeout y recuperación → **Resiliente**.
4. SLA de 200 ms → **Responsivo**.

## 0.6 · Polling vs push

1. El bucle ejecuta comprobaciones constantemente: consume CPU aunque no haya datos que procesar (espera activa).
2. El Observer no hace nada hasta que le notifican: la CPU queda libre para otros procesos.
3. En **polling** el cliente pide; en **push** el productor empuja el dato al cliente cuando ocurre.

## 0.7 · ¿Cuándo NO usar reactivo?

| Escenario | ¿Reactivo? | Motivo |
|---|---|---|
| Script diario de 3 ficheros | **No** | Flujo lineal y finito: imperativo es más simple. |
| UI con estado complejo | **Sí** | Múltiples fuentes asíncronas y estados derivados. |
| Cálculo matemático puntual | **No** | No hay flujo de eventos que gestionar. |
| Miles de eventos/segundo | **Sí** | Backpressure, composición y desacoplamiento. |

Regla: reactivo aporta cuando hay **varias fuentes asíncronas** que combinar o
cuando el estado depende de muchos eventos. Si no, añade complejidad gratis.
