---
name: analisis-de-casos-de-uso
description: Identifica los actores, los casos de uso y las relaciones include y extend de un sistema, y justifica cada decisión según Larman. Usar siempre que haya que analizar un enunciado o requerimientos, saber quién usa un sistema y para qué, decidir si algo es un actor, un caso de uso o un paso, o elegir entre include y extend, también antes de dibujar un diagrama de casos de uso o de escribir una especificación, aunque no se nombren los casos de uso. No dibuja diagramas ni escribe los pasos de cada caso.
---

# Análisis de casos de uso

Decide qué actores y casos tiene un sistema, y por qué. Se parte de los objetivos de las personas, no de las pantallas ni de las funciones.

## Pasos

1. **Leer el enunciado completo** y anotar lo que no aclara: serán supuestos.
2. **Definir el límite del sistema:** qué se construye y qué queda afuera. Lo de afuera que participa son actores.
3. **Listar los actores y sus objetivos.** De cada objetivo sale un caso de uso.
4. **Repasar los eventos de afuera** a los que el sistema tiene que reaccionar. Muestran casos que ningún actor pide, como un aviso automático.
5. **Buscar relaciones** «include» y «extend». Lo habitual es que haya pocas o ninguna.
6. **Revisar** con la lista de Revisión. Si algo falla, volver al paso 3.
7. **Entregar.**

## Actores

- **Principal:** inicia el caso de uso para cumplir un objetivo.
- **De apoyo:** le presta un servicio al sistema, como WhatsApp o un servicio de pagos.
- Un actor es un **rol**, no una persona ni un cargo. Si dos tipos de persona tienen los mismos objetivos, es un solo actor: las diferencias de plazos o límites son reglas.
- **Lo que ocurre por el paso del tiempo**, como controlar vencimientos, lo inicia el actor `Reloj`.
- **Un servicio interno** del sistema, como un aviso dentro de la aplicación, no es un actor. Si lo hace un **tercero**, como un servicio de correo, sí: es de apoyo.
- Si el enunciado no nombra a quien hace una tarea, elegir un rol y declararlo como supuesto.

## Casos de uso

- **Un objetivo que se completa de una vez** y deja un resultado útil. Validar un dato o calcular una fecha son pasos, no casos de uso.
- **Para reconocerlo**, preguntar para qué lo hace el actor. Si la respuesta es otra cosa que también hace en el sistema, ese es el caso.
- **El nombre** empieza con un verbo en infinitivo y dice el objetivo: Solicitar Préstamo.
- Altas, bajas, cambios y consultas de lo mismo se agrupan en **Gestionar X**.

## «include» y «extend»

| | «include» | «extend» |
| --- | --- | --- |
| **Para qué sirve** | No repetir pasos que comparten varios casos | Agregar pasos opcionales sin tocar el caso base |
| **Cuándo ocurre** | Cada vez que el caso base llega a ese paso, que puede estar en un alternativo | Sólo si se cumple la condición |
| **Quién conoce a quién** | El base conoce al incluido | El que extiende conoce al base; el base está completo solo |
| **Cuándo usarlo** | Los pasos se repiten en dos o más casos, o el base es muy largo | El enunciado marca algo opcional: "puede generar", "en caso de" |

- **Ante la duda, «include» o ninguna.** Larman prefiere anotar lo opcional en el texto del caso base, así que «extend» va sólo si aporta: lo opcional tiene varios pasos, lo hace otro actor o el caso base no se puede tocar. Si son uno o dos pasos del mismo actor, es un flujo alternativo. Se dice al entregar.
- **No indican orden.** Que un caso vaya después de otro es una precondición, no una relación.
- **Punto de extensión:** una etiqueta corta que nombra un momento del caso base, no una acción ni una condición, con las palabras del enunciado. El ejemplo de Larman es "Pago".
- Los casos a los que sólo se llega desde otro son de **subfunción**. Si además los inicia un actor por su cuenta, son de objetivo de usuario.

## Revisión

- [ ] Cada actor tiene al menos un caso, y a cada caso llega un actor u otro caso
- [ ] Ningún caso es un paso, una pantalla o una validación
- [ ] Cada «include» se repite o acorta de verdad al base
- [ ] Sin sus «extend», el caso base sigue completo
- [ ] Cada cosa que el enunciado pide hacer está en algún caso

## Entregar

Corto, con el resumen primero:

1. Qué hace el sistema y cuál es su límite, en una o dos frases.
2. Tabla de actor, objetivo y caso de uso.
3. Relaciones, si hay, con el motivo de cada una.
4. Decisiones que se pueden discutir, y supuestos sobre lo que el enunciado no aclara.

Si el pedido es una consulta puntual, responder sólo eso, con el motivo.
