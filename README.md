# Biblioteca para Claude

Para usar en cualquier proyecto. Tiene la misma estructura que la carpeta `.claude`.

## Skills

1. **Copiar** la carpeta de la skill a `.claude/skills/` del proyecto.
2. **Invocarla** pidiendo la tarea con palabras propias, o con `/` y su nombre: `/diagrama-de-clases`.

### Documentación

Para documentar el análisis y el diseño de un sistema, según Larman y GRASP.

| Skill | Qué hace | Ejemplo de pedido | Colabora con |
| --- | --- | --- | --- |
| [diagrama-de-casos-de-uso](.claude/skills/diagrama-de-casos-de-uso/SKILL.md) | Dibuja actores, casos de uso, «include» y «extend» | "Hacé el diagrama de casos de uso de este enunciado" | `especificacion-de-casos-de-uso` y `diagrama-de-clases`: les da los nombres |
| [especificacion-de-casos-de-uso](.claude/skills/especificacion-de-casos-de-uso/SKILL.md) | Escribe el detalle de un caso de uso | "Especificá Registrar Devolución" | `diagrama-de-casos-de-uso`: toma sus nombres |
| [diagrama-de-clases](.claude/skills/diagrama-de-clases/SKILL.md) | Dibuja el diagrama de clases de diseño | "Hacé el diagrama de clases en Java" | `diagrama-de-casos-de-uso`: nombra igual los métodos de los controladores |
| [consistencia-de-diagramas](.claude/skills/consistencia-de-diagramas/SKILL.md) | Revisa que toda la documentación hecha con las tres anteriores diga lo mismo. Si cambia un documento o una de esas skills, actualiza los relacionados | "Verificá la consistencia" o "Modificá, agregá o eliminá..." en cualquier diagrama, especificación o skill de las tres | Las tres |

**Dependencias**

```
consistencia-de-diagramas
├── diagrama-de-casos-de-uso
├── especificacion-de-casos-de-uso
└── diagrama-de-clases
```

Las tres de abajo funcionan solas. Las que dibujan necesitan Python 3.10 o más, Pillow y Chrome, Edge o Chromium.

### Creación de skills

| Skill | Qué hace | Ejemplo de pedido | Colabora con |
| --- | --- | --- | --- |
| [creacion-de-skills](.claude/skills/creacion-de-skills/SKILL.md) | Crea una skill con las buenas prácticas de Anthropic, la valida y la prueba | "Creá una skill para..." o "Convertí esto en una skill" | Ninguna: funciona sola |

## Commits

Ver la [política de nombres](docs/commits.md).
