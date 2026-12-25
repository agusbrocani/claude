---
name: diagrama-de-estados
description: Dibuja el diagrama de estados UML de un objeto o de un caso de uso, con la notación de Larman, y controla que coincida con el diagrama de clases, si hay. Usar siempre que se pida un diagrama de estados, de transición de estados o una máquina de estados, el ciclo de vida de algo, o ver por qué estados pasa un pedido, una orden, una reserva o un turno, qué lo hace cambiar y qué se puede hacer en cada uno, o corregir uno de esos diagramas, aunque no se nombre a UML. También al cambiar los estados de una clase que ya tiene su diagrama. También para la variante en inglés. No decide si conviene el patrón State. No usar para diagramas de flujo, de actividades, de secuencia o de clases.
---

# Diagramas de estados

Muestra el ciclo de vida de un objeto: en qué estados puede estar, qué evento lo pasa de uno a otro y con qué condición. El resultado es una imagen PNG con el mismo estilo de `assets/ejemplo-base.png`, la referencia de estilo.

## Recursos

| Archivo | Cuándo usarlo |
| --- | --- |
| `assets/ejemplo-base.png` | Mirarla antes de dibujar: fija el estilo |
| `references/dibujar.md` | Leerlo al empezar a dibujar: funciones, disposición y variantes |
| `scripts/estados.py` | Dibuja y controla. Se importa desde acá, sin copiarlo, porque usa las fuentes de `assets/fuentes/`. No hace falta leerlo |
| `scripts/ejemplo_base.py` | Modelo para escribir el script del diagrama |
| `scripts/ejemplos_cerrajeria.py` | Modelo si el diagrama de clases usa el patrón State, o si un mismo evento lleva a dos lugares |
| `assets/ejemplo-trabajo.png`, `assets/ejemplo-orden-de-compra.png` | Lo que dibuja el anterior. Mirarlas si se parte de ese modelo |
| `assets/ejemplo-clases.json`, `assets/ejemplo-clases-cerrajeria.json` | No hace falta leerlos. Son los diagramas de clases de los que salen los ejemplos |
| `assets/ejemplo-base.resumen.json` | No hace falta leerlo. El script deja uno así junto a cada imagen: qué contiene el diagrama. No se entrega |

## Pasos

1. **Ver si corresponde**, con el criterio de abajo. Si no, decirlo con el motivo. Si lo piden igual, hacerlo.
2. **Buscar el diagrama de clases del sistema.** Si hay, los estados, los eventos y las acciones salen de ahí, y es obligatorio pasarle su `.resumen.json` al script; si no está, volver a correr el script que dibujó ese diagrama. Si no hay, ver "De dónde salen los nombres".
3. **Recorrer los estados.** En cada uno, preguntar qué eventos acepta, a dónde lleva cada uno, con qué condición y qué más ocurre.
4. **Dibujar** con `scripts/estados.py`. Las funciones están en `references/dibujar.md`.
5. **Corregir hasta que imprima `OK`.** Una `NOTA` es algo para pensar, no un error.
6. **Abrir la imagen y mirarla**, y repasar la Revisión.

Dibujar sólo lo pedido: uno por objeto o por caso de uso. **Lo que no está definido no se inventa**: si no se sabe qué pasa con un evento en un estado, preguntarlo o anotarlo como supuesto.

## Cuándo corresponde

Según Larman, cuando el objeto **depende del estado**: ante el mismo evento reacciona distinto según en cuál esté. Si reacciona siempre igual, el diagrama no agrega nada. En un sistema de gestión son pocos.

Por ejemplo, en la aplicación de una cerrajería:

| Clase | ¿Va? | Por qué |
| --- | --- | --- |
| OrdenDeCompra | Sí | Sólo PENDIENTE admite una recepción, un cambio o cancelarla |
| Trabajo | Sí | Cancelarlo devuelve los productos al stock sólo si estaba Entregado |
| Venta | No | Está registrada o anulada, y se anula una vez. Alcanza con una oración |
| Articulo | No | Cambian su stock y su precio, que son datos: responde siempre igual |

**De un caso de uso** se hace si importa el orden de los eventos, como en un asistente de varios pasos: muestra cuáles acepta el sistema en cada momento. Un caso de ida y vuelta simple no lo necesita.

## Qué mostrar

- **Estado:** una condición en la que el objeto permanece entre dos eventos. Se nombra con un adjetivo o participio, `Pendiente`, no con una acción.
- **Evento:** algo que ocurre y al objeto le importa.
  - *Externo*, lo provoca un actor. *Temporal*, lo provoca el paso del tiempo. Son los que hay que mostrar.
  - *Interno*, lo provoca otro objeto del sistema. Mostrarlo sólo si cambia el estado: cómo colaboran los objetos lo cuenta un diagrama de interacción.
- **Los que cambian el estado, y los que sólo se aceptan en alguno.** Uno que se acepta siempre y no lo cambia, como corregir un teléfono, no va.
- **Lo que no se dibuja, no se considera.** El diagrama no necesita todos los eventos posibles. Si hay que rechazar uno y no es obvio, decirlo en el chat.

## De dónde salen los nombres

El diagrama tiene que decir lo mismo que el código y que los demás diagramas, letra por letra. Usar lo primero que exista:

1. **El diagrama de clases.** El evento es un método de la clase, con los mismos parámetros: `habilitarRetiro(limite)`. En las condiciones y las acciones también van métodos, si alguno lo hace: `entregar() / descontarProductos()`. En un caso de uso, el evento es un método de un controlador.
2. **El código**, si no hay diagrama de clases: el nombre del método o la función que lo provoca, y los estados como están guardados.
3. **Las palabras del sistema**, sólo si no hay ninguno de los dos: un verbo en infinitivo, `registrar recepción`. No hace falta pedir ni hacer el diagrama de clases.

Un evento de tiempo que ningún método representa va como `después de 48 horas` o `cuando hoy > fechaLimite`.

**Los estados, en el diagrama de clases, están de una de dos formas:**

- **Una enumeración** en el atributo de estado: un estado por cada valor.
- **El patrón State:** la clase tiene una relación con una clase abstracta de estado.
  - Cada subclase concreta es un estado, y una abstracta que agrupa a otras, un estado compuesto. Todas con el nombre de su clase.
  - De un estado salen los métodos que su clase redefine. Los que no redefine, los rechaza la base, y no se dibujan.
  - El evento se escribe como lo recibe el objeto, `entregar()`, y no como se lo delega a su estado.

El script controla las dos.

## Notación

La de Larman, *UML y Patrones*, segunda edición, capítulo 29:

- **Estado:** rectángulo de esquinas redondeadas con su nombre.
- **Inicio:** círculo lleno, uno solo. Su flecha va sin evento: es el estado en el que nace.
- **Transición:** flecha con `evento [condición] / acción`. La condición y la acción, sólo si hacen falta.
  - **Condición:** tiene que cumplirse para que cambie. Si un evento lleva a dos lugares, cada salida tiene la suya y no pueden cumplirse las dos a la vez.
  - **Acción:** lo que ocurre al pasar. Sólo la que importa.
- **A sí mismo:** el evento se acepta y el estado no cambia. En un compuesto se escribe adentro, sin flecha, porque sigue en el mismo de los de adentro.
- **Estado compuesto:** agrupa a otros. Una flecha que sale de su borde vale para todos los de adentro. Usarlo si ahorra repetir flechas, y con un nombre que no sea el de otro estado.
- **Fin:** círculo con borde. Va si desde un estado ya no se sale. Es de UML.
- **Sin colores, referencias ni leyendas.** El título es el nombre de la clase o del caso de uso.

## Si algo no coincide

Al recorrer los estados aparecen huecos: un valor al que nunca se llega, un método o una redefinición que faltan, un estado del que no se sale. Es la utilidad de este diagrama. **No forzar el dibujo para que dé `OK`:** decir qué falta y dónde, y proponer el cambio. Con el visto bueno, corregir primero el diagrama de clases y después volver a correr éste.

Si el código permite más que las reglas del negocio, por ejemplo pasar de cualquier estado a cualquiera, dibujar el recorrido previsto y avisar la diferencia.

## Revisión

Lo que el script no ve:

- [ ] Por cada estado, se pensó qué pasa con cada evento, también con los que no se esperan
- [ ] Las condiciones de un mismo evento cubren todos los casos, o el que falta se rechaza a propósito
- [ ] Coincide con las postcondiciones de los casos de uso que lo cambian, si están especificados
- [ ] Lo que hace una transición se deshace en la que vuelve atrás, por ejemplo el stock

## Entregar

Nombre de archivo: `diagrama-estados-<objeto>.png`, con `-v2`, `-v3` en las correcciones.

Con el diagrama, una respuesta corta y directa, con el resumen primero:
1. De qué es y por qué depende del estado, en una o dos frases.
2. Las reglas que se ven en el dibujo y conviene confirmar.
3. Supuestos, y lo que no coincide con otro documento o con el código.

En una corrección alcanza con decir qué cambió. Nombrar los estados y eventos que se agregaron, renombraron o quitaron, porque otros documentos del mismo sistema pueden usarlos.
