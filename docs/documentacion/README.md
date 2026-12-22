# documentacion

Cuatro skills para documentar el análisis y el diseño de un sistema según Larman (*UML y Patrones*) y los patrones GRASP. La especificación usa además la estructura de la plantilla de Análisis de Sistemas de la UNLaM.

| Skill | Qué responde |
| --- | --- |
| [diagrama-de-casos-de-uso](diagrama-de-casos-de-uso.md) | ¿Quién usa el sistema y para qué? |
| [especificacion-de-casos-de-uso](especificacion-de-casos-de-uso.md) | ¿Cómo se desarrolla cada caso de uso? |
| [diagrama-de-clases](diagrama-de-clases.md) | ¿Qué clases lo resuelven y qué hace cada una? |
| [consistencia-de-diagramas](consistencia-de-diagramas.md) | ¿Dicen todos lo mismo? |

No hace falta tener los tres documentos ni hacerlos en orden.

## Cómo se relacionan

```mermaid
flowchart TD
    A[diagrama-de-casos-de-uso] -- resumen --> C{{consistencia-de-diagramas}}
    B[especificacion-de-casos-de-uso] -- resumen --> C
    D[diagrama-de-clases] -- resumen --> C
```

- **Las tres primeras no se conocen entre sí.** Cada una responde por su documento y se puede usar sola.
- **Cada script deja un resumen** (`.resumen.json`) con lo que contiene el documento, sin nada del formato.
- **La de consistencia lee sólo esos resúmenes.** Por eso se puede cambiar el código o el estilo de una sin afectar a las demás.

## Ejemplo de uso

1. "Hacé el diagrama de casos de uso de este enunciado."
2. "Especificá Registrar Devolución."
3. "Ahora el diagrama de clases."
4. "Cambiá el actor Encargado por Administrador." Se actualiza en los tres.

Todas usan el mismo ejemplo de referencia, un Instituto de Jardinería que presta libros y herramientas.
