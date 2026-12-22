---
name: diagrama-de-casos-de-uso
description: Dibuja diagramas de casos de uso UML con un estilo fijo, con sus actores, casos, relaciones include y extend y referencias. Usar siempre que pida un diagrama de casos de uso, pasar a diagrama un enunciado, un parcial o una lista de actores y casos, o corregir uno de esos diagramas, aunque no nombre a UML. También al cambiar una especificación de caso de uso, para verificar que el diagrama siga coincidiendo. También para la variante en inglés. No decide qué actores o casos hay. No usar para diagramas de clases, de secuencia o de actividades.
---

# Diagramas de casos de uso

Dibuja un análisis, no lo decide. El resultado es una imagen PNG con el mismo estilo de `assets/ejemplo-base.png`, la referencia de estilo.

## Recursos

| Archivo | Cuándo usarlo |
| --- | --- |
| `assets/ejemplo-base.png` | Mirarla antes de dibujar: fija el estilo |
| `references/dibujar.md` | Leerlo al empezar a dibujar: funciones y disposición |
| `scripts/casos_de_uso.py` | Dibuja y controla. Se importa desde acá, sin copiarlo, porque usa las fuentes de `assets/fuentes/`. No hace falta leerlo |
| `scripts/ejemplo_base.py` | Modelo para escribir el script del diagrama |
| `assets/ejemplo-base.resumen.json` | No hace falta leerlo. El script deja uno así junto a cada imagen: qué contiene el diagrama. No se entrega |

## Pasos

1. **Partir de un análisis:** límite del sistema, actores con sus objetivos, casos y relaciones. Si ya está definido, dibujarlo tal cual; si algo no cierra, decirlo en lugar de cambiarlo. Si sólo hay un enunciado, definirlo antes, según Larman: cada actor es un rol, y cada caso, un objetivo que se completa de una vez.
2. **Dibujar** con `scripts/casos_de_uso.py`. Las funciones están en `references/dibujar.md`.
3. **Corregir hasta que imprima `OK`.** Avisa por reglas que no se cumplen y por superposiciones. Una `NOTA` es algo para pensar, no un error.
4. **Abrir la imagen y mirarla**, y recién ahí entregar.

Dibujar sólo lo pedido, y mantenerlo sencillo: para Larman lo importante es el texto de los casos, y el diagrama da el contexto.

## Notación

- **Actor principal**, el que inicia, a la izquierda. También el `Reloj`, que inicia lo que ocurre por el paso del tiempo.
- **Actor de apoyo**, el que le presta un servicio al sistema, a la derecha.
- **Una persona** se dibuja como monigote. **Lo que no es una persona** va en una caja con «actor».
- **El nombre de un caso** empieza con un verbo en infinitivo: Solicitar Préstamo.
- **Colores:** verde, los casos de objetivo de usuario. Naranja, los de subfunción: los que sólo se alcanzan desde otro caso.
- **El orden entre casos no se dibuja:** el diagrama no lo expresa.

## «include» y «extend»

Los estereotipos van siempre así, sin castellanizar. El resto del diagrama va en español.

- **«include»:** la flecha va del caso base al incluido.
- **«extend»:** la flecha va del que extiende al caso base. Sobre la línea, la etiqueta del punto de extensión y la condición: `Condición de devolución, si la herramienta está dañada`.
- **Punto de extensión:** en el óvalo del caso base va sólo la etiqueta, `Condición de devolución`, escrita igual que en la línea.
- **Las referencias de abajo** explican para qué sirve cada uno.

## Entregar

Nombre de archivo: `casos-de-uso-<tema>.png`, con `-v2`, `-v3` en las correcciones.

Con el diagrama, una respuesta corta y directa, con el resumen primero:
1. Qué es, en una o dos frases.
2. Lista actor-objetivo en una tabla.
3. Las decisiones del análisis que se pueden discutir, con el motivo.
4. Supuestos sobre lo que el enunciado no aclara.

En una corrección alcanza con decir qué cambió. Nombrar los actores, casos y relaciones que se agregaron, renombraron o quitaron, porque otros documentos del mismo sistema pueden usarlos.
