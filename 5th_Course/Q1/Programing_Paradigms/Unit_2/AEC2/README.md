# Chat reactivo sobre Apache Kafka

**Autor:** Ismael Hernández
**Asignatura:** Programación, paradigmas · Unidad 2 (AEC2)
**Curso:** 5.º de Ingeniería Informática · U-tad

---

## Índice

1. [Descripción del proyecto](#1-descripción-del-proyecto)
2. [Estructura del código](#2-estructura-del-código)
3. [Cómo ponerlo en marcha](#3-cómo-ponerlo-en-marcha)
4. [Cómo se usa la aplicación](#4-cómo-se-usa-la-aplicación)
5. [La idea de fondo: pensar en flujos](#5-la-idea-de-fondo-pensar-en-flujos)
6. [Recorrido por el código, pieza a pieza](#6-recorrido-por-el-código-pieza-a-pieza)
7. [El viaje de un mensaje, de principio a fin](#7-el-viaje-de-un-mensaje-de-principio-a-fin)
8. [El formato de los mensajes en Kafka](#8-el-formato-de-los-mensajes-en-kafka)
9. [Decisiones de diseño y limitaciones](#9-decisiones-de-diseño-y-limitaciones)
10. [Operadores reactivos que utilizo y para qué](#10-operadores-reactivos-que-utilizo-y-para-qué)

---

## 1. Descripción del proyecto

La aplicación es un chat de escritorio. Tiene una ventana hecha con Tkinter en la que se escribe un nombre de usuario, se elige un topic de Kafka y se empieza a conversar. Todo lo que se envía viaja a través de Kafka, y todo lo que escriben las demás personas conectadas al mismo topic llega a la ventana y se añade al historial con este aspecto:

```text
18/11/2026 18:12:24 alice: hola desde alice
18/11/2026 18:12:26 bob: hola desde bob
```

La recepción, el formato del historial y el envío están implementados con **flujos de datos** mediante **ReactiveX** (la librería `reactivex` de Python): `Subject`, `Observable`, `Observer`, `pipe`, `map`, `filter`, `merge` y `observe_on`. No hay ningún bucle de consulta a Kafka en el hilo de la interfaz ni esperas bloqueantes al confirmar un envío, de modo que la ventana no se bloquea ni al recibir ni al enviar.

---

## 2. Estructura del código

```text
AEC2/
├── main.py                     # arranque de la aplicación
├── chat/
│   ├── messages.py             # ChatMessage, serialización JSON y formato
│   ├── kafka_receiver.py       # KafkaConsumer -> Observable (hilo propio)
│   ├── kafka_sender.py         # Observer que publica en Kafka
│   ├── service.py              # pipelines de recepción, envío y eco local
│   ├── tk_scheduler.py         # scheduler de Rx que ejecuta en el hilo de Tk
│   ├── text_updater.py         # Observer que escribe en el widget Text
│   └── ui.py                   # ventana Tkinter
├── requirements.txt
├── explicacion_programacion_reactiva.pdf
└── README.md
```

Cada fichero tiene una única responsabilidad:

| Pieza | Qué hace |
|---|---|
| `main.py` | Monta todas las piezas y arranca la ventana. |
| `messages.py` | Define qué es un mensaje y cómo lo convierto a JSON, desde JSON y a texto legible. |
| `kafka_receiver.py` | Convierte lo que llega de Kafka en un `Observable`. |
| `kafka_sender.py` | Es el `Observer` que publica en Kafka cada mensaje pendiente. |
| `service.py` | Es el núcleo: conecta recepción, envío y presentación con pipelines reactivos. |
| `tk_scheduler.py` | Permite que los flujos actualicen la interfaz respetando las reglas de Tkinter. |
| `text_updater.py` | Escribe cada línea en el historial de la ventana. |
| `ui.py` | Es la ventana. Solo se suscribe a flujos y emite eventos; nunca habla con Kafka. |

---

## 3. Cómo ponerlo en marcha

### Requisitos

- Python 3.10 o superior.
- Un bróker Kafka accesible en `localhost:9092`.
- Las dependencias de Python, que dejo fijadas en `requirements.txt`:
  - `reactivex==6.1.1`, para los observables, los subjects y los operadores.
  - `kafka-python==3.0.13`, para el productor y el consumidor de Kafka.
  - `tkinter`, que viene con la instalación estándar de Python y no hay que instalar con pip.

### Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Arrancar Kafka

La forma más rápida es usar Docker:

```bash
docker run -d --name kafka -p 9092:9092 apache/kafka:4.1.0
docker exec -it kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --create --topic chat --if-not-exists
```

También sirve cualquier instalación local de Kafka que escuche en `localhost:9092`. El topic se puede crear a mano, como en el ejemplo, o dejar que Kafka lo cree al publicarse el primer mensaje.

### Ejecutar la aplicación

```bash
python main.py
```

Con parámetros opcionales:

```bash
python main.py --bootstrap localhost:9092 --topic chat
```

Esos mismos valores se pueden fijar con las variables de entorno `KAFKA_BOOTSTRAP` y `KAFKA_TOPIC`. Si no indico nada, la aplicación usa `localhost:9092` y `chat`.

---

## 4. Cómo se usa la aplicación

Para comprobar que el chat funciona hay que abrir **dos instancias** de la aplicación, igual que se necesitan dos personas para mantener una conversación:

```bash
# Terminal 1
python main.py --topic chat

# Terminal 2
python main.py --topic chat
```

En cada ventana:

1. Se escribe un **nombre de usuario distinto** (por ejemplo `alice` en una y `bob` en la otra).
2. Se comprueba que el **topic** es el mismo en las dos.
3. Se pulsa **Conectar** (o Intro en cualquiera de los dos campos).
4. Se escribe en la caja de mensaje y se pulsa **Enviar** o Intro.

A partir de ahí, lo que se envía desde una ventana aparece en las dos. Para cortar la conexión, el mismo botón pasa a llamarse **Desconectar**. Mientras la ventana está conectada, los campos de usuario y topic quedan bloqueados para que no puedan cambiarse a medias.

En la parte inferior hay una barra de estado que informa de lo que ocurre: que se está escuchando un topic, que se ha producido la desconexión, o que ha habido un error con el bróker. Si Kafka no está disponible, el error se muestra ahí y el resto de la interfaz sigue funcionando, de modo que se puede reintentar la conexión.

---

## 5. La idea de fondo: pensar en flujos

El planteamiento tradicional sería abrir un consumidor, hacer un bucle que pida mensajes y, cada vez que llegue uno, actualizar la pantalla. Ese bucle bloquea: en el hilo de la ventana la congela, y en otro hilo no puede tocar widgets de Tkinter, que no es seguro entre hilos.

La programación reactiva invierte el planteamiento. En vez de **ir a buscar** los datos, se **declara qué hacer cuando lleguen**:

- Existe una **fuente** que emite valores a lo largo del tiempo: los mensajes que llegan de Kafka y los que escribe el usuario.
- Se declara una **cadena de transformaciones**: convertir el JSON en un objeto, descartar los mensajes propios, darles formato.
- Al final de la cadena hay una **suscripción** que reacciona: pintar la línea en el historial.

Conceptos utilizados:

- **Observable**: fuente que emite valores a lo largo del tiempo. No ocurre nada hasta que alguien se suscribe.
- **Observer**: quien recibe esos valores. Tiene tres métodos: `on_next` (ha llegado un valor), `on_error` (algo ha fallado) y `on_completed` (el flujo ha terminado).
- **Subject**: es a la vez Observable y Observer. Se introducen valores con `on_next(...)` y todos los suscritos los reciben. Sirve de puente entre el mundo imperativo (un botón que se pulsa) y el reactivo (un flujo).
- **pipe y operadores** (`map`, `filter`, `merge`...): encadenan transformaciones sobre un flujo sin modificar la fuente.
- **Scheduler** y **observe_on**: deciden en qué hilo se ejecuta cada tramo del flujo, de modo que la espera de red queda fuera del hilo de la ventana.

En la aplicación la ventana **no consulta al bróker ni espera su respuesta**. Solo emite eventos (el usuario ha pulsado Enviar) y reacciona a valores (ha llegado una línea que mostrar). Todo lo demás sucede por detrás, en otros hilos.

---

## 6. Recorrido por el código, pieza a pieza

### 6.1 `messages.py`: qué es un mensaje

Este módulo concentra todo lo relativo a los datos, sin red ni interfaz.

**`ChatMessage`** es un `dataclass` **inmutable** (`frozen=True`) con cuatro campos: `usuario`, `texto`, `enviado_en` (fecha y hora) e `id_cliente`. Al ser inmutable, el mismo mensaje puede atravesar varios operadores y varios hilos sin riesgo de modificación.

El campo `id_cliente` es un identificador aleatorio generado **una vez por instancia**. Permite reconocer los mensajes propios cuando Kafka los devuelve (apartado 7).

El módulo contiene además cuatro funciones:

- **`to_payload()`** convierte el mensaje en un JSON codificado en UTF-8, listo para publicar en Kafka.
- **`message_from_payload()`** hace el camino inverso, y tolera payloads inesperados: si el payload es un JSON válido, construye el `ChatMessage`; si es texto plano de otro productor, o un JSON inválido, **no falla ni pierde el mensaje**, sino que lo muestra con el usuario `desconocido` y la hora de recepción. Un dato inesperado no rompe el flujo.
- **`_parse_datetime()`** recupera la fecha en formato ISO y, si el valor no es válido, usa la fecha actual como respaldo.
- **`format_message()`** es una **función pura** (misma entrada, misma salida, sin efectos secundarios) que produce exactamente el formato que pide el enunciado: `fecha-hora usuario: mensaje`, con la fecha como `dd/mm/aaaa hh:mm:ss`.

### 6.2 `kafka_receiver.py`: de consumidor de Kafka a Observable

`KafkaReceiver` es el adaptador que convierte un `KafkaConsumer` (bloqueante) en un `Observable`.

`as_observable()` devuelve un `Observable` creado con `reactivex.create`. Lo importante es **cuándo ocurre cada cosa**:

1. Mientras nadie se suscribe, no pasa nada.
2. Cuando alguien se suscribe, `_subscribe()` **arranca un hilo daemon** propio. Ese hilo crea el `KafkaConsumer`, recorre los registros que llegan y, por cada uno, llama a `observer.on_next(record.value)`.
3. El hilo de Tkinter no participa en esa espera, así que nunca se bloquea.

Detalles de configuración y ciclo de vida:

- El consumidor se crea con **`group_id=None`**, de modo que **cada instancia recibe todos los mensajes del topic**. Con un grupo compartido, Kafka repartiría las particiones entre las dos ventanas y cada una vería solo una parte de la conversación.
- Usa **`auto_offset_reset="latest"`**: solo se muestran los mensajes que llegan *después* de conectar, no el histórico del topic.
- Si algo falla (bróker caído, topic borrado...), el error se comunica al flujo con `observer.on_error(...)`, salvo que el fallo sea consecuencia de haber cancelado la suscripción.
- La suscripción devuelve un **`Disposable`** que cancela la escucha: activa un `Event` de parada y llama a `consumer.wakeup()`, que desbloquea el `poll()` que pudiera estar esperando. El consumidor se cierra siempre en el bloque `finally`, así que no quedan conexiones abiertas.

### 6.3 `kafka_sender.py`: publicar en Kafka como Observer

`KafkaSender` hereda de `Observer[ChatMessage]`. Recibe los mensajes pendientes de enviar:

- **`on_next(message)`**: ReactiveX lo llama por cada mensaje pendiente. Obtiene el productor, publica `message.to_payload()` y ejecuta `future.get(timeout=10)`, que **espera la confirmación del bróker**. Cumple el papel del `flush()` del enunciado: fuerza a que el envío se complete en ese momento. Si algo falla, avisa con un callback `on_error` pero **no cancela el flujo**, de modo que el fallo de un mensaje no impide que se intenten los siguientes.
- **`on_error` y `on_completed`**: cierran el productor con `close()`, que antes lo vacía (`flush`) y después lo cierra de forma ordenada.
- **`prepare()`**: crea el productor por adelantado, al conectar y en segundo plano. Así, si el bróker no responde, el problema se detecta enseguida y no al enviar el primer mensaje.
- **`_get_producer()`**: crea el `KafkaProducer` de forma **perezosa**, protegido por un `Lock`. Se configura con `acks="all"` (el envío solo se da por bueno cuando está plenamente confirmado), `retries=3` y tiempos de espera acotados a 10 segundos.

Con la creación perezosa, el constructor de `KafkaSender` no bloquea la interfaz aunque el bróker tarde en responder, porque el productor real se crea dentro de un hilo de E/S.

### 6.4 `service.py`: el núcleo de la aplicación

`ChatService` une todas las piezas. Expone tres flujos, los tres `Subject`:

- **`_outgoing`**: aquí entran los `ChatMessage` que produce la interfaz cuando alguien pulsa Enviar.
- **`messages`**: aquí salen las **líneas ya formateadas** que debe mostrar la vista.
- **`status`**: avisos para la barra de estado («Escuchando el topic...», errores, «Desconectado»).

El método principal es **`connect(username, topic)`**. Primero valida que usuario y topic no estén vacíos, llama a `disconnect()` para limpiar cualquier conexión anterior y genera un `id_cliente` nuevo. Después construye tres pipelines.

**a) El pipe de recepción:**

```python
incoming = receiver.as_observable().pipe(
    ops.do_action(on_error=self._report_receive_error),
    ops.on_error_resume_next(empty()),
    ops.map(message_from_payload),
    ops.filter(lambda message: message.id_cliente != self._sender_id),
)
```

De arriba abajo:

1. Si la fuente da un error, **se notifica** en la barra de estado (`do_action`).
2. A continuación **el error no se propaga** al resto de la aplicación: se sustituye por un flujo vacío (`on_error_resume_next(empty())`). Así un fallo de Kafka no tumba la interfaz.
3. Cada payload se **transforma** en un `ChatMessage` (`map`).
4. Se **descartan** los mensajes cuyo `id_cliente` es el de esta instancia (`filter`), porque ya se pintaron al enviarlos.

**b) El pipe de presentación:**

```python
display = merge(incoming, self._outgoing).pipe(ops.map(format_message))
```

`merge` junta en un único flujo los mensajes que **llegan** y los que **se envían localmente**, y a ese flujo se le aplica `format_message`. Así el historial muestra los dos tipos de mensaje en el orden en que ocurren. El resultado se vuelca en el `Subject` `messages`, que es el que escucha la vista.

**c) El pipe de envío:**

```python
sending = self._outgoing.pipe(ops.observe_on(self._io_scheduler))
sending.subscribe(sender)
```

El mismo `_outgoing` alimenta también al `KafkaSender`, pasando por `observe_on(io_scheduler)`, que **traslada el trabajo a un hilo de un pool de entrada/salida**. De este modo la espera de la red ocurre fuera del hilo de la ventana.

Todas las suscripciones se guardan en un `CompositeDisposable`, de manera que **`disconnect()`** las cancela de golpe, cierra el consumidor, programa el cierre del productor en el hilo de E/S (cerrarlo puede tardar) y publica el estado «Desconectado». Así, reconectar no deja consumidores ni productores abiertos.

**`send(text)`** es mínimo: si hay conexión y el texto no está vacío, crea un `ChatMessage` con la hora actual y el `id_cliente`, lo emite con `_outgoing.on_next(...)` y devuelve `True`. **No envía nada a Kafka directamente**: convierte el acto de enviar en un evento del flujo, y de ahí en adelante se encargan los pipelines.

Por último, `_report_send_error` y `_report_receive_error` convierten las excepciones en avisos que salen por el `Subject` `status`, para que la ventana los muestre.

### 6.5 `tk_scheduler.py`: el puente con Tkinter

Este módulo existe por una limitación de Tkinter: **solo el hilo que ejecuta `mainloop` puede tocar los widgets**, mientras que los mensajes de Kafka llegan por otro hilo. Para pintarlos sin romper esa regla se implementa un **scheduler propio** de ReactiveX, `TkScheduler`, que funciona así:

- Recibe acciones desde **cualquier hilo** (`schedule`, `schedule_relative`, `schedule_absolute`).
- **No toca Tk** al recibirlas: solo las guarda en una cola de prioridad (un *heap*) protegida con un `Lock`, y devuelve un `Disposable` para poder cancelarlas.
- En el constructor se programa con `root.after(...)` una función `_drain` que se ejecuta **cada 20 ms dentro del hilo principal**. Esa función saca de la cola las acciones que ya les toca ejecutarse, las ejecuta y se vuelve a programar.
- Si una acción falla, se imprime el error pero la interfaz sigue viva.
- `stop()` cancela el temporizador al cerrar la ventana.

Con esto, `observe_on(TkScheduler)` significa «procesa el valor en el hilo de la interfaz».

### 6.6 `text_updater.py`: pintar en el historial

`TextUpdater` es un `Observer[str]` muy sencillo. En `on_next(line)`:

1. Habilita temporalmente el widget `Text` (normalmente está en modo solo lectura).
2. Inserta la línea al final, con su salto de línea.
3. Hace scroll hasta el final.
4. Vuelve a deshabilitar el widget.

`on_error` y `on_completed` solo dejan constancia en el log. Es el último eslabón de la cadena.

### 6.7 `ui.py`: la ventana

`ChatWindow` construye la interfaz con `ttk`: una cabecera con **Usuario**, **Topic** y el botón **Conectar/Desconectar**; el **historial** (un `Text` de solo lectura con barra de scroll); la **caja de envío** con el botón **Enviar**; y la **barra de estado**. Intro envía el mensaje desde la caja de texto y conecta desde los campos de la cabecera.

La clase nunca consulta al bróker. Su única conexión con el servicio está en `_subscribe_to_streams()`:

```python
mensajes = self._service.messages.pipe(ops.observe_on(self._ui_scheduler))
mensajes.subscribe(TextUpdater(self._chat))
```

Lo mismo ocurre con `status`, que actualiza la barra de estado. En ambos casos se usa `observe_on(ui_scheduler)`, de manera que todo lo que toca la pantalla se ejecuta en el hilo de Tk.

Los demás métodos son:

- **`_on_connect()`**: si ya hay conexión, desconecta. Si no, valida que usuario y topic no estén vacíos, llama a `service.connect()` y cambia el estado de la interfaz. Los errores se muestran en la barra de estado.
- **`_on_send()`**: llama a `service.send(...)`, limpia el campo si el mensaje se envió y devuelve `"break"` para que Intro no añada un salto de línea.
- **`_set_connected()`**: cambia el texto del botón y habilita o deshabilita los campos según el estado.
- **`_on_close()`**: libera las suscripciones, desconecta, detiene el `TkScheduler`, apaga el pool de E/S y destruye la ventana, para que al cerrar no quede nada vivo en segundo plano.

### 6.8 `main.py`: el arranque

`main.py` lee los argumentos `--bootstrap` y `--topic` (con las variables de entorno como valor por defecto), configura el logging y monta las piezas en este orden:

1. Crea la ventana raíz de Tk.
2. Crea el `TkScheduler`, que es el scheduler de la interfaz.
3. Crea un `ThreadPoolScheduler(max_workers=4)` para la entrada/salida. Un pool pequeño es suficiente: la lectura de Kafka usa su propio hilo y los envíos se serializan con `observe_on`.
4. Crea el `ChatService` y la `ChatWindow`.
5. Entra en `mainloop()`.

Es el único punto donde se conocen todas las piezas; el resto del código recibe sus dependencias por parámetro.

---

## 7. El viaje de un mensaje, de principio a fin

Ejemplo con un mensaje concreto: Alice escribe «hola desde alice» y pulsa Enviar, con Bob conectado al mismo topic.

**En la ventana de Alice:**

1. `ChatWindow._on_send()` llama a `ChatService.send("hola desde alice")`.
2. `send()` crea un `ChatMessage` (con el usuario, la hora y el `id_cliente` de la instancia de Alice) y lo emite con `_outgoing.on_next(...)`. En ese instante la interfaz ya queda libre.
3. `_outgoing` tiene dos suscriptores y los dos reciben el mensaje:
   - **El camino del eco local:** entra por `merge`, se le aplica `format_message` y sale por `messages`. Pasa por `observe_on(TkScheduler)` y `TextUpdater` lo pinta. **Alice lo ve al instante**, sin esperar a Kafka.
   - **El camino del envío:** pasa por `observe_on(io_scheduler)`, es decir, salta a un hilo del pool, y allí `KafkaSender.on_next` lo publica y espera la confirmación del bróker. Si el bróker tarda, solo se retrasa ese hilo de fondo.

**En la ventana de Bob:**

4. El hilo del `KafkaReceiver` de Bob recibe el registro y llama a `observer.on_next(payload)`.
5. El pipe de recepción lo convierte con `message_from_payload` y aplica el filtro: el `id_cliente` es el de Alice, no el de Bob, así que **pasa**.
6. `merge` → `format_message` → `messages` → `observe_on(TkScheduler)` → `TextUpdater`. **Bob ve la línea** `18/11/2026 18:12:24 alice: hola desde alice`.

**Y el eco que vuelve a Alice:**

7. Como el consumidor de Alice también está suscrito al topic, Kafka le devuelve su propio mensaje.
8. El `filter` compara el `id_cliente` del mensaje con el de Alice: **coinciden, así que se descarta**. Sin ese filtro, Alice vería su mensaje duplicado, una vez por el eco local y otra por el que devuelve el bróker.

Por eso el eco local y el filtro van siempre juntos: el eco local da inmediatez y el filtro evita la duplicación.

---

## 8. El formato de los mensajes en Kafka

El *payload* que se publica en el topic es un JSON en UTF-8:

```json
{
  "usuario": "alice",
  "texto": "hola",
  "enviado_en": "2026-11-18T18:12:24.123456",
  "id_cliente": "3f2c..."
}
```

- `usuario` y `texto`: quién escribe y qué escribe.
- `enviado_en`: fecha y hora en formato ISO 8601. Solo se convierte al formato legible `dd/mm/aaaa hh:mm:ss` al mostrarla.
- `id_cliente`: identifica la instancia que envió el mensaje, para poder descartar los ecos propios.

Si otro productor escribe **texto plano** en el topic (por ejemplo, alguien que use la consola de Kafka), el receptor no falla: lo muestra con el usuario `desconocido` y la hora de recepción.

---

## 9. Decisiones de diseño y limitaciones

**Decisiones de diseño**

- **`group_id=None` en el consumidor.** Cada instancia recibe todos los mensajes. Con un grupo compartido, Kafka repartiría las particiones entre las ventanas y la conversación quedaría partida.
- **`auto_offset_reset="latest"`.** Solo se muestran los mensajes posteriores a la conexión; al entrar no se ve el histórico del topic.
- **El envío no ocurre en el hilo de la interfaz.** La ventana emite un evento y sigue; la espera de red queda en un hilo de E/S gracias a `observe_on`.
- **La ventana no conoce a Kafka.** Solo se suscribe a flujos del servicio, de modo que cambiar de transporte afectaría únicamente al servicio, al receptor y al emisor.
- **Un error no tumba la aplicación.** Los fallos de recepción y de envío se convierten en avisos de la barra de estado; la interfaz sigue viva y se puede volver a conectar.

**Limitaciones**

- No gestiono los **nombres de usuario repetidos**: dos personas pueden llamarse igual y el chat no lo impide.
- No se tratan de forma especial los **mensajes muy largos** ni los **caracteres no ASCII**, tal como indica el enunciado. El JSON se genera con `ensure_ascii=False` y se codifica en UTF-8, pero no está validado de forma específica.
- Si se produce un **error de recepción**, el flujo de entrada termina: la ventana y el envío siguen funcionando, pero para volver a recibir hay que desconectar y reconectar.
- La interfaz **no guarda histórico**: solo se ve lo que llega mientras se está conectado.

---

## 10. Operadores reactivos utilizados y para qué

| Elemento | Dónde | Para qué lo uso |
|---|---|---|
| `create` | `KafkaReceiver.as_observable` | Convertir el consumidor bloqueante de Kafka en un Observable. |
| `Subject` | `_outgoing`, `messages`, `status` | Puentes entre el mundo de eventos (botones, avisos) y los flujos. |
| `Observer` | `KafkaSender`, `TextUpdater` | Los extremos que *hacen* algo: publicar en Kafka y pintar en la ventana. |
| `pipe` | `ChatService.connect`, `ChatWindow` | Encadenar transformaciones sin modificar la fuente. |
| `map` | `message_from_payload`, `format_message` | Transformar cada valor: de bytes a mensaje y de mensaje a línea de texto. |
| `filter` | recepción | Descartar los mensajes propios que Kafka devuelve. |
| `merge` | presentación | Unir recibidos y enviados en un solo flujo para el historial. |
| `do_action` + `on_error_resume_next` | recepción | Avisar de un error sin que se propague y rompa la interfaz. |
| `observe_on` | envío y vista | Decidir en qué hilo se ejecuta cada tramo: pool de E/S para enviar, `TkScheduler` para pintar. |
| `Disposable` / `CompositeDisposable` | receptor, servicio, ventana | Cancelar suscripciones y liberar recursos al desconectar o cerrar. |
| `TkScheduler` (propio) | `tk_scheduler.py` | Que `observe_on` pueda ejecutar en el hilo de `mainloop`. |
| `ThreadPoolScheduler` | `main.py` | Hilos de entrada/salida para no bloquear la ventana al enviar. |

---

### Cómo probarlo en cinco pasos

1. `pip install -r requirements.txt`
2. Arrancar Kafka en `localhost:9092`.
3. Ejecutar `python main.py` dos veces.
4. Conectar ambas ventanas al mismo topic con usuarios distintos.
5. Enviar mensajes: cada línea del historial muestra fecha y hora, usuario y texto, **tanto en quien envía como en quien recibe**.
