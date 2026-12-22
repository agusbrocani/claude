# Pruebas

## Definirlas

Antes de escribir la skill, tres pedidos como los haría una persona, con datos reales, no "probá la skill":

1. **El caso típico.**
2. **El mismo objetivo con otras palabras**, sin nombrar la skill.
3. **Un caso límite:** un dato que falta, un archivo raro, un pedido ambiguo.

De cada uno, anotar qué tiene que cumplir el resultado, en frases que se puedan comprobar: "la tabla tiene una fila por cliente", no "queda bien".

Sumar uno o dos pedidos **parecidos que no deben activarla**. Sirven los que comparten palabras; uno sin relación no prueba nada.

## Hacerlas

- **Primero sin la skill**, para tener contra qué comparar. Si ya sale bien, la skill no hace falta.
- **En una conversación nueva.** Quien la escribió ya conoce el contexto y no nota lo que falta. Si no se puede, seguir la skill al pie de la letra y avisar que falta esa prueba.
- **Con los modelos que se van a usar.** Uno chico puede necesitar más detalle; a uno grande le sobran explicaciones.
- **Empezar por el caso más difícil** hasta que salga bien, y recién después ampliar.
- **Mirar el recorrido, no sólo el resultado:** qué archivos abrió, cuáles ignoró y dónde perdió tiempo.

Como referencia, apuntar a que se active en 9 de cada 10 pedidos que corresponden, y a que varias corridas del mismo pedido den resultados equivalentes.

## Corregir

| Qué pasa | Qué hacer |
| --- | --- |
| No se activa | Sumar a la descripción las palabras del pedido que falló. Preguntarle a Claude cuándo la usaría muestra qué falta |
| Se activa de más | Acotar la descripción y agregar para qué no usarla |
| No sigue una regla | Subirla, acortarla o explicar el motivo. Si es crítica, controlarla con un script |
| Ignora un archivo | Decir en `SKILL.md` cuándo usarlo, o borrarlo |
| Lee siempre el mismo archivo de `references/` | Pasar ese contenido a `SKILL.md` |
| Escribe el mismo código en cada corrida | Incluirlo como script |
| Resultados distintos cada vez | Dar una plantilla o un ejemplo |

Corregir la causa general, no agregar una excepción para cada prueba: la skill se va a usar con pedidos que nadie probó.

## Mantenerla

Volver a correr las pruebas después de cada cambio. Con más de 20 a 50 skills activas a la vez conviene desactivar las que no se usan, porque compiten por activarse.
