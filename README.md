# Skills para Claude

Biblioteca de skills de Agustín Brocani, documentadas y listas para usar en cualquier proyecto.

Una **skill** es una carpeta con instrucciones, y a veces scripts, que Claude lee cuando el pedido coincide con lo que hace. No hay que invocarla: alcanza con pedir la tarea.

## Catálogo

| Grupo | Skill | Para qué sirve |
| --- | --- | --- |
| [documentacion](docs/documentacion/README.md) | [diagrama-de-casos-de-uso](docs/documentacion/diagrama-de-casos-de-uso.md) | Dibujar actores, casos de uso, include y extend |
| | [especificacion-de-casos-de-uso](docs/documentacion/especificacion-de-casos-de-uso.md) | Escribir el detalle de un caso de uso |
| | [diagrama-de-clases](docs/documentacion/diagrama-de-clases.md) | Dibujar el diagrama de clases de diseño |
| | [consistencia-de-diagramas](docs/documentacion/consistencia-de-diagramas.md) | Mantener los tres anteriores de acuerdo entre sí |

## Usarlas en un proyecto

Copiar las carpetas de las skills que hagan falta, de `skills/documentacion/` a `.claude/skills/` del proyecto. Cada skill va directamente ahí, sin la carpeta del grupo:

```
mi-proyecto/.claude/skills/diagrama-de-clases/SKILL.md
```

Para tenerlas en todos los proyectos, copiarlas a `.claude/skills/` de la carpeta personal.

## Requisitos

Los scripts de dibujo necesitan Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Están probados en Linux; en Windows y Mac buscan el navegador en sus carpetas habituales, pero todavía no se probaron ahí.

## Commits

Los nombres siguen [esta política](docs/commits.md).
