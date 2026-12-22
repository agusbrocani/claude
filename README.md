# Skills para Claude

Biblioteca de skills de Agustín Brocani, listas para usar en cualquier proyecto.

## Cómo usarlas

1. **Copiar** la carpeta de la skill a `.claude/skills/` del proyecto.
2. **Invocarla** pidiendo la tarea con palabras propias, o con `/` y su nombre: `/diagrama-de-clases`.

## Documentación

Para documentar el análisis y el diseño de un sistema, según Larman y GRASP.

| Skill | Qué hace | Ejemplo de pedido | Colabora con |
| --- | --- | --- | --- |
| [diagrama-de-casos-de-uso](skills/documentacion/diagrama-de-casos-de-uso/SKILL.md) | Dibuja actores, casos de uso, «include» y «extend» ([ver](skills/documentacion/diagrama-de-casos-de-uso/assets/ejemplo-base.png)) | "Hacé el diagrama de casos de uso de este enunciado" | `especificacion-de-casos-de-uso` y `diagrama-de-clases`: les da los nombres |
| [especificacion-de-casos-de-uso](skills/documentacion/especificacion-de-casos-de-uso/SKILL.md) | Escribe el detalle de un caso de uso ([ver](skills/documentacion/especificacion-de-casos-de-uso/references/ejemplo.md)) | "Especificá Registrar Devolución" | `diagrama-de-casos-de-uso`: toma sus nombres |
| [diagrama-de-clases](skills/documentacion/diagrama-de-clases/SKILL.md) | Dibuja el diagrama de clases de diseño ([ver](skills/documentacion/diagrama-de-clases/assets/ejemplo-base.png)) | "Hacé el diagrama de clases en Java" | `diagrama-de-casos-de-uso`: nombra igual los métodos de los controladores |
| [consistencia-de-diagramas](skills/documentacion/consistencia-de-diagramas/SKILL.md) | Revisa que los tres anteriores digan lo mismo | "Verificá la consistencia" | Las tres |

### Dependencias

```
consistencia-de-diagramas
├── diagrama-de-casos-de-uso
├── especificacion-de-casos-de-uso
└── diagrama-de-clases
```

Las tres de abajo funcionan solas. Las que dibujan necesitan Python 3.10 o más, Pillow y Chrome, Edge o Chromium.

## Commits

Ver la [política de nombres](docs/commits.md).
