# Nombres de los commits

Se usa [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/), con la descripción en español:

```
tipo(alcance): descripción
```

## Tipo

| Tipo | Cuándo |
| --- | --- |
| `feat` | Una skill nueva, o algo que una skill antes no hacía |
| `fix` | Algo que estaba mal |
| `docs` | Sólo documentación |
| `refactor` | Cambia por dentro y hace lo mismo |
| `chore` | Herramientas y configuración del repositorio |

Si cambia una skill y su documentación juntas, vale el tipo del cambio en la skill.

## Alcance

El nombre de la skill. Si son varias del mismo grupo, el grupo. Si es de todo el repositorio, se omite.

## Descripción

- Empieza con un verbo en infinitivo y en minúscula: agregar, corregir, quitar.
- Dice qué cambia, no qué archivo se tocó.
- Sin punto final. Toda la línea, en 72 caracteres o menos.
- Si el motivo no es obvio, va en el cuerpo, después de una línea en blanco.

Un cambio que obliga a hacer algo a quien ya la usa, como renombrar una skill, lleva `!` antes de los dos puntos y se explica en el cuerpo.

## Ejemplos

```
feat(diagrama-de-secuencia): agregar la skill
fix(diagrama-de-clases): buscar el navegador también en Windows
docs(especificacion-de-casos-de-uso): explicar la numeración
refactor(diagramas-uml): unificar la búsqueda de fuentes
chore: validar los enlaces de la documentación
feat(diagrama-de-clases)!: renombrar a diagrama-de-diseno
```

Un commit, un cambio. Si la descripción necesita una "y", probablemente sean dos.
