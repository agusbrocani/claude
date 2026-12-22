# Skills para Claude

Biblioteca de skills de Agustín Brocani, documentadas y listas para usar en cualquier proyecto.

Una **skill** es una carpeta con instrucciones, y a veces scripts, que Claude lee cuando el pedido coincide con lo que hace. No hay que invocarla: alcanza con pedir la tarea.

## Índice

- [Usarlas en un proyecto](#usarlas-en-un-proyecto)
- [Documentación](#documentación): skills para documentar el análisis y el diseño de un sistema
  - [diagrama-de-casos-de-uso](#diagrama-de-casos-de-uso)
  - [especificacion-de-casos-de-uso](#especificacion-de-casos-de-uso)
  - [diagrama-de-clases](#diagrama-de-clases)
  - [consistencia-de-diagramas](#consistencia-de-diagramas)
- [Commits](#commits)

## Usarlas en un proyecto

Copiar las carpetas de las skills que hagan falta, de `skills/documentacion/` a `.claude/skills/` del proyecto. Cada skill va directamente ahí, sin la carpeta del grupo:

```
mi-proyecto/.claude/skills/diagrama-de-clases/SKILL.md
```

Para tenerlas en todos los proyectos, copiarlas a `.claude/skills/` de la carpeta personal.

## Documentación

Siguen a Larman (*UML y Patrones*) y los patrones GRASP. Cada una se puede usar sola, y no hace falta tener los tres documentos ni hacerlos en orden.

Las dos que dibujan necesitan Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Están probadas en Linux; en Windows y Mac todavía no.

### diagrama-de-casos-de-uso

Dibuja el diagrama de casos de uso de un sistema: actores, casos, «include» y «extend».

- **Cómo pedirla:** "Hacé el diagrama de casos de uso de este enunciado", "Agregá un extend a Registrar Devolución".
- **Necesita:** un enunciado, o la lista de actores y objetivos.
- **Entrega:** una imagen PNG, la lista de actores y objetivos, y los supuestos.
- **No hace:** los pasos de cada caso, que van en la especificación.
- **Reglas completas:** [SKILL.md](skills/documentacion/diagrama-de-casos-de-uso/SKILL.md)

![Ejemplo de diagrama de casos de uso](skills/documentacion/diagrama-de-casos-de-uso/assets/ejemplo-base.png)

### especificacion-de-casos-de-uso

Escribe el detalle de un caso de uso: quién lo inicia, qué hace cada parte paso a paso, qué puede salir distinto y qué queda hecho. Combina la plantilla de Larman con la de Análisis de Sistemas de la UNLaM.

- **Cómo pedirla:** "Especificá el caso de uso Registrar Devolución", "Agregá un flujo alternativo por si no hay stock".
- **Necesita:** el caso de uso y el enunciado. Si hay diagrama, toma los nombres de ahí.
- **Entrega:** la especificación completa y, en el chat, las dudas del enunciado.
- **No hace:** diagramas, ni la interfaz tentativa salvo que se pida.
- **Reglas completas:** [SKILL.md](skills/documentacion/especificacion-de-casos-de-uso/SKILL.md)
- **Ejemplo:** [Registrar Devolución](skills/documentacion/especificacion-de-casos-de-uso/references/ejemplo.md)

### diagrama-de-clases

Dibuja el diagrama de clases de diseño de un sistema, con las responsabilidades asignadas según GRASP. También en inglés o según un lenguaje: Java, C#, TypeScript o Python.

- **Cómo pedirla:** "Hacé el diagrama de clases de este enunciado", "Hacelo en Java".
- **Necesita:** un enunciado. Si hay diagrama de casos de uso, lo usa para nombrar los métodos de los controladores.
- **Entrega:** una imagen PNG, qué patrón justifica cada decisión y los supuestos.
- **No hace:** el código de las clases, ni diagramas de secuencia o de base de datos.
- **Reglas completas:** [SKILL.md](skills/documentacion/diagrama-de-clases/SKILL.md)

![Ejemplo de diagrama de clases](skills/documentacion/diagrama-de-clases/assets/ejemplo-base.png)

### consistencia-de-diagramas

Revisa que los tres anteriores digan lo mismo, y lleva cada cambio de uno a los relacionados. Hace lo mismo cuando se modifica una de esas skills.

- **Cómo pedirla:** "Verificá la consistencia", "Cambiá el actor Encargado por Administrador". También se activa sola después de un cambio, aunque no está garantizado.
- **Necesita:** los diagramas y especificaciones que existan. Puede faltar cualquiera.
- **Entrega:** los documentos actualizados, y qué cambió en cada uno.
- **No hace:** los diagramas que faltan.
- **Reglas completas:** [SKILL.md](skills/documentacion/consistencia-de-diagramas/SKILL.md)

## Commits

Los nombres siguen [esta política](docs/commits.md).
