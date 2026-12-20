# ex00 · Mapa de paradigmas

**Temario:** Unidad 1 §1–§4 · **Tipo:** teoría · **Dificultad:** ⭐⭐☆

## Objetivos

- Distinguir **imperativo** vs **declarativo** y sus subparadigmas.
- Justificar la elección de paradigma según el problema.
- Manejar vocabulario de examen: *Böhm-Jacopini, patrón Observer, R-R-E-M*.

> Responde en papel o en tu propio `.md`. Las soluciones razonadas están en
> [`solucion.md`](solucion.md).

---

## 0.1 · Clasifica el fragmento

Para cada fragmento indica: **(a)** bloque (imperativo / declarativo), **(b)**
subparadigma si aplica y **(c)** una frase de justificación.

1. `for x in lista: if x > 0: res.append(x * 2)`
2. `res = list(map(lambda x: x * 2, filter(lambda x: x > 0, lista)))`
3. `SELECT nombre FROM alumnos WHERE nota >= 5;`
4. Una clase `Cuenta` con atributos privados y métodos `ingresar` / `retirar`.
5. `sorted(palabras, key=len)`
6. `while not hay_dato(): esperar(); procesar(dato)`
7. `flujo.filter(es_valido).map(formatear).subscribe(pintar)`
8. `def inc(): global total; total += 1`

## 0.2 · Böhm-Jacopini

1. Enumera las tres estructuras de control del teorema.
2. ¿Qué instrucción elimina la programación estructurada y qué problema causaba?
3. Reescribe este pseudocódigo sin `goto`:

```
inicio:
  si n == 0: ir a fin
  print(n)
  n = n - 1
  ir a inicio
fin:
```

## 0.3 · Polling vs. reactivo

Un programa de consola comprueba cada 10 ms si llegó un mensaje de un socket
(`if hay_dato(): leer()`), aunque no llegue nada en minutos.

1. ¿Qué paradigma de E/S representa ese bucle?
2. Explica por qué desperdicia CPU y cómo lo resuelve el patrón Observer.
3. ¿Quién "empuja" los datos al cliente en cada caso?

## 0.4 · R-R-E-M

Los sistemas reactivos son **Responsivos, Resilientes, Elásticos y Orientados a
mensajes**. Indica qué propiedad se está cuidando (o perdiendo) en cada caso:

1. Una API mantiene el tiempo de respuesta acordado aunque un servicio interno falle.
2. La misma API responde igual de rápido con 10 o con 10 000 usuarios concurrentes.
3. La interfaz muestra el spinner en menos de 100 ms siempre.
4. Los módulos se comunican con eventos asíncronos sin conocerse entre sí.

## 0.5 · Elige paradigma (y justifica)

¿Qué paradigma usarías como eje en cada caso?

1. Pipeline de limpieza y agregación de millones de registros.
2. Pantalla de login de una app web moderna.
3. Script que renombra ficheros paso a paso en un servidor.
4. Sistema de subastas en tiempo real con miles de pujas.
5. Aplicación de tienda online completa.

## 0.6 · Lenguajes

Completa qué paradigmas implementa cada lenguaje: `C`, `Java`, `Python`,
`JavaScript`, `SQL`, `HTML`. (No hace falta que sea exhaustivo; justifica los dos
más representativos de cada uno.)

## 0.7 · Verdadero o falso (razona)

1. Un lenguaje solo puede implementar un paradigma.
2. La programación declarativa es incompatible con la imperativa dentro de un mismo programa.
3. Python es un lenguaje interpretado.
4. La programación reactiva se basa en consultar periódicamente si hay datos.
5. Un programa imperativo es determinista en su salida si no depende de entradas externas.
6. La programación funcional evita los efectos secundarios por definición del paradigma.
