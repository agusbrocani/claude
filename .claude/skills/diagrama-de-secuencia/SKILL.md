---
name: diagrama-de-secuencia
description: Dibuja el diagrama de secuencia UML de un caso de uso, con la notación de Larman, y controla que cada mensaje exista en el diagrama de clases. Usar siempre que se pida un diagrama de secuencia o de interacción, la realización de un caso de uso, o ver qué objetos colaboran, qué mensajes se envían y en qué orden, o corregir uno de esos diagramas, aunque no se nombre a UML. También al cambiar el diagrama de clases de un sistema que ya tiene secuencias. También para la variante en inglés. No decide el diseño. No usar para sistemas sin objetos ni para diagramas de clases, de casos de uso, de actividades o de flujo.
---

# Diagramas de secuencia

Muestra cómo los objetos del diagrama de clases resuelven un caso de uso. El resultado es una imagen PNG con el mismo estilo de `assets/ejemplo-base.png`, la referencia de estilo.

**Todo sale del diagrama de clases:** cada rectángulo es una clase que existe ahí, y cada mensaje, un método suyo con los mismos parámetros y el mismo retorno. No se agrega ni se renombra nada.

**Uno por caso de uso**, con todos los mensajes que envía el actor, y sólo si el sistema se diseña con objetos.

## Recursos

| Archivo | Cuándo usarlo |
| --- | --- |
| `assets/ejemplo-base.png` | Mirarla antes de dibujar: fija el estilo |
| `references/dibujar.md` | Leerlo al empezar a dibujar: funciones, disposición y variantes |
| `scripts/secuencia.py` | Dibuja y controla. Se importa desde acá, sin copiarlo, porque usa las fuentes de `assets/fuentes/`. No hace falta leerlo |
| `scripts/ejemplo_base.py` | Modelo para escribir el script del diagrama |
| `assets/ejemplo-clases.json` | No hace falta leerlo. Es el diagrama de clases del que sale el ejemplo |
| `assets/ejemplo-base.resumen.json` | No hace falta leerlo. El script deja uno así junto a cada imagen: qué contiene el diagrama. No se entrega |

## Pasos

1. **Ver si corresponde.** Sin programación orientada a objetos no hay objetos que se envíen mensajes: decirlo y no dibujarlo.
2. **Partir del diagrama de clases.** De ahí salen las clases, los métodos, los parámetros y los retornos. El script lee su `.resumen.json`; si no está, volver a correr el script que dibujó ese diagrama. Si el sistema es con objetos y todavía no hay diagrama de clases, hace falta hacerlo antes: avisar.
3. **Tomar el nombre del caso de uso**, letra por letra, del diagrama de casos de uso. Leer también su especificación, si hay: da los datos que ingresa el actor, el orden y las condiciones.
4. **Repartir los mensajes.** El actor le habla al controlador, y éste delega en quien tiene la información. Cada mensaje es un método del que lo recibe.
5. **Dibujar** con `scripts/secuencia.py`. Las funciones están en `references/dibujar.md`.
6. **Corregir hasta que imprima `OK`.** Una `NOTA` es algo para pensar, no un error.
7. **Abrir la imagen y mirarla**, y repasar la Revisión.

Dibujar sólo lo pedido: si piden un caso de uso, uno.

## Si algo no está en el diagrama de clases

Al seguir los mensajes aparecen métodos o relaciones que faltan: es una de las utilidades de este diagrama. **No inventarlos ni forzar el mensaje para que dé `OK`.** Decir qué falta, en qué clase y por qué hace falta, y proponer el cambio. Con el visto bueno, corregir primero el diagrama de clases y después volver a correr éste.

## Qué mostrar

- **El flujo normal**, y las alternativas que cambian qué objetos colaboran, como condiciones o en un `alt`. Una que sólo muestra un mensaje de error no va: llenaría el dibujo sin decir nada del diseño.
- **Todos los eventos del caso**, uno debajo del otro. En un Gestionar X, un mensaje del actor por operación.
- **Los casos incluidos y los que extienden**, dentro del caso que los usa, marcados con su nombre a la derecha. No llevan diagrama propio, porque los resuelven los mismos objetos. Si además uno lo inicia un actor por su cuenta, sí lleva el suyo.
- **Hasta el límite del sistema.** Con uno externo, el último mensaje es el que recibe su adaptador.
- **Lo que no va:** la interfaz de usuario, getters, setters y las operaciones de una colección, como agregar o recorrer. El diagrama de clases tampoco las muestra.

## Notación

La de Larman, *UML y Patrones*, capítulo 15: la segunda edición, y de la tercera, los marcos `alt` y `loop` y los mensajes asíncronos:

- **Objeto:** `socio : Socio`, o `:Instituto` si no hace falta distinguirlo. Subrayado, porque es una instancia y no la clase.
- **Numeración:** cada mensaje y cada retorno lleva su número de orden, corrido, de arriba a abajo: `2: buscarSocio(dni)` y `3: Socio`. El script los pone.
- **Mensaje síncrono:** `metodo(parametros)`, con línea llena y punta llena. Si el método lleva parámetros, van todos, con el nombre y el orden del diagrama de clases. Los tipos quedan allá. Nunca `algo := metodo()`: lo que devuelve va sólo en el retorno, para no decirlo dos veces.
- **Retorno:** línea punteada y punta abierta, siempre: todo mensaje tiene respuesta, también un `create` y un asíncrono. La única excepción es el mensaje de un objeto a sí mismo.
  - Un objeto vuelve con el nombre de su clase, en PascalCase: `Devolucion`. Varios, con su cantidad: `Socio [0..*]`.
  - Un dato, con el tipo que tiene en el diagrama de clases: `Booleano`.
  - Si el método no devuelve nada (void), `ok`.
- **Mensaje asíncrono:** línea llena y punta abierta. Quien envía no se bloquea: sigue con lo próximo sin esperar.
  - Sólo si el diseño lo pide, como un aviso que tarda y del que nadie espera el resultado. Si lo que sigue lo necesita, por ejemplo para decir que falló un envío, es síncrono.
  - No puede traer un objeto o un dato para usar después. Su respuesta, `ok`, sólo dice que terminó.
- **Objeto activo:** el que corre en su propio hilo, y suele recibir los asíncronos. Doble línea a los costados del rectángulo. El script lo pone si su clase es activa en el diagrama de clases.
- **Creación:** el mensaje `create`, y el objeto aparece a esa altura. Como el diagrama de clases no muestra constructores, sus parámetros son atributos de esa clase u objetos con los que se relaciona: `create(motivo, monto)`.
- **Condición:** entre el número y el mensaje, `14 [hay atraso]: agregarCargo(...)`. Es para un solo camino, que puede ocurrir o no.
- **Alternativas:** si hay dos caminos o más que se excluyen, un marco `alt` con una rama por condición. Puede ir en el medio, entre un mensaje y su respuesta.
- **Repetición:** un marco `loop` alrededor de lo que se repite, sea un mensaje o varios, con su respuesta y lo que ocurre adentro. Al lado de `loop`, la condición con la que sigue: `[hay más recursos]`. Es algo verdadero o falso, no "por cada recurso". El objeto que recibe es uno solo, `recurso : Recurso`, y no la colección.
- **Activación:** el rectángulo sobre la línea de vida, mientras el objeto tiene el control.
- **Sin colores, referencias ni leyendas:** rectángulos blancos, y el dibujo termina con las líneas de vida.
- **Sin otros marcos.** `alt` y `loop` muestran de un vistazo qué abarcan. Para un camino que puede no ocurrir alcanza la condición en el mensaje, sin `opt`, y no se usa el `*[...]` de la segunda edición: es la forma anterior de `loop`.

Larman deja los retornos como opcionales y numera sobre todo en los diagramas de colaboración. Acá van siempre los dos: se ve qué vuelve de cada mensaje, y se lo puede nombrar por su número.

**«include» y «extend»** van siempre así, sin castellanizar. No son de Larman para este diagrama: se agregan para poder seguir un caso desde el diagrama de casos de uso.

## Si el estado es un objeto (patrón State)

- El objeto recibe el mensaje y se lo delega a su estado: `entregar()` y después `entregar(trabajo)`.
- El estado es de la **subclase concreta** en la que está en ese momento, `listo : Listo`, y no de la clase base: de cuál sea depende todo lo que sigue.
- El estado le pide al objeto lo que haga falta, crea el que sigue y lo devuelve. El objeto lo guarda, sin otro mensaje.

Si cambia según el estado y hace falta ver más de un camino, un `alt` con una rama por estado.

## Quién puede enviarle un mensaje a quién

Un objeto sólo le habla a otro que conoce. El script lo controla con el diagrama de clases:

- **Atributo:** hay una relación entre las dos clases, propia o heredada.
- **Parámetro:** lo recibió en el mensaje que está resolviendo.
- **Local:** se lo devolvió otro mensaje, o lo creó.

Si no se da ninguna, falta una relación, falta un parámetro, o el mensaje lo tiene que enviar otro.

## Revisión

Lo que el script no ve:

- [ ] Se cumple todo lo que dicen las postcondiciones de la especificación
- [ ] El orden es posible: nadie usa un dato antes de tenerlo
- [ ] Cada condición coincide con las reglas del caso, también combinada con las otras
- [ ] Cada mensaje asíncrono lo es en el diseño y en el código, y se entiende qué pasa si falla, porque quien lo envió ya siguió
- [ ] El controlador delega. Si casi todos los mensajes salen de él, el diseño está mal repartido
- [ ] Quien envía cada mensaje tiene, o puede calcular, el dato de cada parámetro

## Entregar

Nombre de archivo: `diagrama-secuencia-<caso-de-uso>.png`, con `-v2`, `-v3` en las correcciones.

Con el diagrama, una respuesta corta y directa, con el resumen primero:
1. Qué caso es y cómo se resuelve, en dos o tres frases.
2. Los mensajes que definen el diseño, por su número: quién lo recibe, y qué patrón GRASP lo justifica.
3. Supuestos, y lo que falte en el diagrama de clases.

En una corrección alcanza con decir qué cambió.
