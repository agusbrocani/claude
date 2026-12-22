---
name: especificacion-de-casos-de-uso
description: Escribe especificaciones de casos de uso con el formato aprobado (Larman + UNLaM). Usar al pedir especificar, detallar o corregir un caso de uso, sus flujos, precondiciones o postcondiciones, y al cambiar un diagrama de casos de uso que ya tiene especificaciones. No dibuja diagramas.
---

# Especificación de casos de uso

Combina la claridad de Larman con la estructura de la plantilla de Análisis de Sistemas de la UNLaM. El formato es fijo: no agregar secciones, títulos ni campos.

## Recursos

| Archivo | Cuándo usarlo |
| --- | --- |
| `assets/plantilla.md` | Copiarla y completarla: tiene las secciones, el orden y la numeración |
| `references/ejemplo.md` | Leerlo antes de escribir la primera: es una especificación completa y aprobada |
| `scripts/verificar_especificacion.py` | Correrlo sobre el resultado en Markdown. No hace falta leerlo |
| `references/ejemplo.resumen.json` | No hace falta leerlo. El script deja uno así junto a cada especificación: qué contiene. No se entrega |

## Pasos

1. **Leer el diagrama de casos de uso, si hay.** Los nombres de actores, casos incluidos, precondiciones y puntos de extensión salen de ahí, letra por letra. Si no hay, usar los del enunciado y avisar en el chat.
2. **Definir el autor.** Siempre una persona, con nombre y apellido, nunca una IA aunque el texto se haya generado con una. Si ya se conoce el nombre del usuario, poner ése. Si no, preguntarlo.
3. **Escribir** a partir de `assets/plantilla.md`, con las reglas de abajo.
4. **Corregir hasta que el script imprima `OK`:** `python3 scripts/verificar_especificacion.py archivo.md`.
5. **Releer** lo que el script no puede ver (ver Revisión).
6. **Entregar.** Las dudas del enunciado van en el chat, nunca en el documento: son algo interno del analista.

## Campos

- **Tipo:** Base si lo inicia un actor por su cuenta, aunque otro caso también lo incluya. Include o Extend si sólo se llega desde otro caso.
- **Descripción general:** resumen breve de cómo se desarrolla, desde que el actor lo inicia hasta que finaliza y obtiene el/los beneficio/s.
- **Actor principal:** quien inicia el caso de uso. Si lo pueden iniciar varios, van todos, separados por coma, y los pasos usan el primero.
- **Actor secundario:** quien debe participar obligatoriamente para finalizarlo, o "No aplica". Si participa sólo en un alternativo, como la pasarela cuando se paga con tarjeta, no es secundario: se lo nombra en ese alternativo, con su aclaración.
- **Casos incluidos:** sólo los que este caso incluye directamente.
- **Puntos de extensión:** la etiqueta y el paso. El caso base no nombra al que lo extiende: los pasos, los datos y las postcondiciones de ése van en su propia especificación.

## Precondiciones

El caso o los casos de uso **inmediatos anteriores**, cada uno con el estado que deja y que éste necesita: *Solicitar Préstamo: el socio tiene un préstamo activo*. El estado dice qué tiene que ser cierto al empezar; el nombre solo no alcanza, porque ese caso pudo terminar de otra forma. Uno por renglón. Si no hay ninguna, "No tiene".

No va toda la cadena: si una precondición ya exige otro caso, ese otro no se repite, porque ya está implícito.

| Para | Va | No va |
| --- | --- | --- |
| Registrar Artículo | Iniciar Sesión: el usuario está identificado | |
| Agregar Multa Artículo | Registrar Artículo: el artículo está cargado | Iniciar Sesión, porque ya la exige Registrar Artículo |

## Flujo normal

- **Ping pong:** un paso del actor, uno del sistema. Sólo acciones entre ellos, nunca dos seguidos del mismo ni pasos entre dos personas.
- **El actor inicia y el sistema finaliza:** *El Encargado selecciona "Registrar Devolución" e inicia el caso de uso*, y *El sistema muestra el mensaje "Devolución registrada" y finaliza el caso de uso*.
- **En un Include o Extend** el actor no elige el nombre del caso, porque se dispara desde otro. El paso 1 es la acción que lo dispara: *El Encargado selecciona la condición "Dañado" e inicia el caso de uso*.
- **Si lo inicia el Reloj:** *El Reloj marca la hora de "Enviar Recordatorios" e inicia el caso de uso*.
- **Nombre real del actor**, el del diagrama, nunca la palabra "actor". Si interviene más de uno, cada paso lleva el que hace la acción.
- **Lo interno no es un paso:** registrar, cerrar o actualizar no lo ve el actor. Su resultado va en las postcondiciones.
- **Para cada** es una iteración: sus pasos se numeran 5.1), 5.2) y mantienen el ping pong.
- **Aclaraciones**, en cursiva y debajo del paso, sin número: el caso incluido, el punto de extensión, o los datos de un sistema externo: *[Se incluye comunicación con el sistema de vuelos, a los efectos de obtener el listado]*. Si en vez de traer datos los manda, *a los efectos de enviar el aviso*. Algo que hace el propio sistema, como un aviso interno, no lleva aclaración.

El verbo depende del caso de uso y de lo que se construye; no repetir siempre los mismos. Según la interfaz pueden ir otros, como presiona o elige.

Los ligados a la pantalla (oprime un botón, lista desplegable, caja de texto) son una convención de la UNLaM. Larman recomienda escribir la intención, sin la interfaz: "el Encargado confirma". Acá se usan los de la UNLaM.

| Quién | Verbo | Cuándo se usa |
| --- | --- | --- |
| Actor | inicia | Empieza el caso de uso |
| Actor | selecciona | Elige una opción de una lista desplegable |
| Actor | ingresa | Escribe un dato en una caja de texto |
| Actor | oprime | Dispara una acción con un botón |
| Sistema | muestra | Presenta la interfaz, un dato o un mensaje |
| Sistema | carga | Llena una lista desplegable con opciones |
| Sistema | imprime | Emite un comprobante o una etiqueta |
| Sistema | finaliza | Termina el caso de uso |

## Postcondiciones

Primero el/los beneficio/s que obtuvo el actor. Después los registros, notificaciones y demás cambios que quedaron hechos. En pasado, y sin contradecir a los alternativos que también terminan bien.

## Flujos alternativos

Para encontrarlos, preguntar en cada paso: **¿qué puede fallar?** y **¿de qué otra forma puede seguir?** Van sólo los que el enunciado o el negocio hacen posibles.

- **A0: Cancelación** va primero, con `*.1)` y `*.2)`, en cualquier momento antes del paso de confirmación. No va si el actor no vuelve a actuar después de iniciar, como con el Reloj: no habría cuándo cancelar. En ese caso se empieza en A1.
- Si no hay ningún alternativo, poner "No tiene".
- **En un Gestionar X** (alta, baja y modificación), el flujo normal es el alta. La modificación y la baja son alternativos del paso en que el actor elige la operación.
- Los demás, A1, A2, etc., llevan un título que dice la situación.
- **Numeración `paso.alternativa.subpaso`:** 6.2.1 es paso 6, alternativa 2, subpaso 1. Dentro de un Para cada, 5.2.1.1 es paso 5.2, alternativa 1, subpaso 1.
- Cada uno **reemplaza la respuesta del sistema** en ese paso, y termina diciendo en qué paso continúa o que el sistema finaliza el caso de uso.
- Los requisitos especiales se aplican acá o en el flujo normal: si puede fallar un aviso externo, va un alternativo que lo contemple.

## Qué no va

Interesados e intereses, temas abiertos, requisitos especiales como sección, un título para la tabla inicial, ni interfaz tentativa, salvo que la pidan.

## Estilo

Todo en español, salvo Include y Extend. "El [nombre del actor]" en verde azulado y "El sistema" en rojo, con el nombre, "sistema" y los verbos en negrita. Textos de botones y mensajes en cursiva y entre comillas. Si el destino no admite color, alcanza con la negrita.

## Revisión

Lo que el script no controla:

- ¿Actores, casos incluidos, precondiciones y puntos de extensión coinciden con el diagrama?
- ¿Las precondiciones son sólo las inmediatas, y ese caso deja de verdad el estado que dicen?
- ¿Los alternativos siguen siendo ciertos combinados entre sí, por ejemplo, un libro que además está vencido?
- ¿Todo lo que dicen las postcondiciones sale de algún flujo?

## Entregar

La especificación en el formato pedido; si no aclara, un documento. Con ella, una respuesta corta: qué caso es, supuestos y dudas del enunciado. En una corrección alcanza con decir qué cambió. Nombrar los actores, casos y términos que se agregaron, renombraron o quitaron, porque otros documentos del mismo sistema pueden usarlos.
