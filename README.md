# Biblioteca para Claude

Para usar en cualquier proyecto. Tiene la misma estructura que la carpeta `.claude`.

## Skills

1. **Copiar** la carpeta de la skill a `.claude/skills/` del proyecto.
2. **Invocarla** pidiendo la tarea con palabras propias, o con `/` y su nombre: `/diagrama-de-clases`.

### Árbol de skills

- [Documentación](#documentación)
  - [diagrama-de-casos-de-uso](#diagrama-de-casos-de-uso)
  - [especificacion-de-casos-de-uso](#especificacion-de-casos-de-uso)
  - [diagrama-de-clases](#diagrama-de-clases)
  - [consistencia-de-diagramas](#consistencia-de-diagramas)
- [Diseño](#diseño)
  - [patrones-grasp](#patrones-grasp)
  - [patrones-gof](#patrones-gof)
- [Creación de skills](#creación-de-skills)
  - [creacion-de-skills](#creacion-de-skills)

### Documentación

Para documentar el análisis y el diseño de un sistema.

```
consistencia-de-diagramas
├── diagrama-de-casos-de-uso
├── especificacion-de-casos-de-uso
└── diagrama-de-clases
```

La de arriba depende de las de abajo, que funcionan solas. Las que dibujan necesitan Python 3.10 o más, Pillow y Chrome, Edge o Chromium.

#### diagrama-de-casos-de-uso

Dibuja actores, casos de uso, «include» y «extend».

- **Ejemplo de pedido:** "Hacé el diagrama de casos de uso de este enunciado"
- **Colabora con:** `especificacion-de-casos-de-uso` y `diagrama-de-clases`, les da los nombres
- **Detalle:** [SKILL.md](.claude/skills/diagrama-de-casos-de-uso/SKILL.md)

#### especificacion-de-casos-de-uso

Escribe el detalle de un caso de uso.

- **Ejemplo de pedido:** "Especificá Registrar Devolución"
- **Colabora con:** `diagrama-de-casos-de-uso`, toma sus nombres
- **Detalle:** [SKILL.md](.claude/skills/especificacion-de-casos-de-uso/SKILL.md)

#### diagrama-de-clases

Dibuja el diagrama de clases de diseño, con sus relaciones, cardinalidades y referencias. No decide el diseño.

- **Ejemplo de pedido:** "Hacé el diagrama de clases en Java"
- **Colabora con:** `patrones-grasp` y `patrones-gof`, dibuja lo que deciden, y `diagrama-de-casos-de-uso`, nombra igual los métodos de los controladores
- **Detalle:** [SKILL.md](.claude/skills/diagrama-de-clases/SKILL.md)

#### consistencia-de-diagramas

Revisa que toda la documentación de un sistema diga lo mismo. Si cambia un documento o una skill de este grupo, actualiza los relacionados.

- **Ejemplo de pedido:** "Verificá la consistencia" o "Modificá, agregá o eliminá..." en cualquier documento o skill de este grupo
- **Colabora con:** todas las de este grupo
- **Detalle:** [SKILL.md](.claude/skills/consistencia-de-diagramas/SKILL.md)

### Diseño

#### patrones-grasp

Guía general de buen diseño: decide responsabilidades, relaciones, y si va una interfaz o una clase abstracta. Tiene en cuenta el lenguaje, si se conoce.

- **Ejemplo de pedido:** "Diseñá las clases de este enunciado" o "¿Interfaz o clase abstracta?"
- **Colabora con:** `diagrama-de-clases`, le da el diseño justificado para dibujar
- **Detalle:** [SKILL.md](.claude/skills/patrones-grasp/SKILL.md)

#### patrones-gof

Aplica el patrón GoF que corresponde cuando reconoce un problema común, y evalúa si conviene combinarlo con otro.

- **Ejemplo de pedido:** "¿Qué patrón conviene acá?" o "¿Strategy o State?"
- **Colabora con:** `patrones-grasp`, justifica cada patrón con sus principios, y `diagrama-de-clases`, le da la estructura para dibujar
- **Detalle:** [SKILL.md](.claude/skills/patrones-gof/SKILL.md)

### Creación de skills

#### creacion-de-skills

Crea una skill con las buenas prácticas de Anthropic, la valida y la prueba.

- **Ejemplo de pedido:** "Creá una skill para..." o "Convertí esto en una skill"
- **Colabora con:** ninguna, funciona sola
- **Detalle:** [SKILL.md](.claude/skills/creacion-de-skills/SKILL.md)

## Commits

Ver la [política de nombres](docs/commits.md).
