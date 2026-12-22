# Skills para Claude

Biblioteca de skills de Agustín Brocani, documentadas y listas para usar en cualquier proyecto.

Una **skill** es una carpeta con instrucciones, y a veces scripts, que Claude lee cuando el pedido coincide con lo que hace.

## Índice

- [Usarlas en un proyecto](#usarlas-en-un-proyecto)
- [Cómo invocarlas](#cómo-invocarlas)
- [Documentación](#documentación): skills para documentar el análisis y el diseño de un sistema
  - [Árbol de dependencias](#árbol-de-dependencias)
  - [Cómo colaboran](#cómo-colaboran)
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

Las dos que dibujan necesitan Pillow (`pip install pillow`) y están probadas en Linux; en Windows y Mac todavía no.

## Cómo invocarlas

| Forma | Cómo | Cuándo conviene |
| --- | --- | --- |
| Automática | Pedir la tarea con palabras propias. Claude elige la skill por su descripción | Casi siempre |
| Manual | Escribir `/` y el nombre, seguido del pedido: `/diagrama-de-clases del enunciado adjunto` | Si Claude no la activó, o para asegurarse de que use ésa |

## Documentación

Siguen a Larman (*UML y Patrones*) y los patrones GRASP. No hace falta tener los tres documentos ni hacerlos en orden.

### Árbol de dependencias

Qué skill necesita a cuál:

```
consistencia-de-diagramas
├── diagrama-de-casos-de-uso
├── especificacion-de-casos-de-uso
└── diagrama-de-clases
```

Las tres de abajo no dependen de ninguna: se puede copiar una sola y funciona. `consistencia-de-diagramas` compara lo que hacen las otras, así que sólo sirve si hay al menos dos.

### Cómo colaboran

Qué aprovecha cada una de las demás, si existe:

```mermaid
flowchart TD
    CU[diagrama-de-casos-de-uso]
    ES[especificacion-de-casos-de-uso]
    CL[diagrama-de-clases]
    CO{{consistencia-de-diagramas}}
    CU -->|casos de uso| CL
    CU -->|nombres| ES
    ES -->|pasos| CL
    CU -.->|resumen| CO
    ES -.->|resumen| CO
    CL -.->|resumen| CO
```

- **Línea continua:** usa el documento que hizo la otra. Si no está, trabaja con el enunciado.
- **Línea punteada:** cada script deja un `.resumen.json` con lo que contiene el documento, y `consistencia-de-diagramas` compara esos resúmenes. Por eso se puede cambiar una skill por dentro sin afectar a las demás.

### diagrama-de-casos-de-uso

**Qué hace:** dibuja el diagrama de casos de uso de un sistema, con sus actores, casos, «include» y «extend».

- **Cómo invocarla:** "Hacé el diagrama de casos de uso de este enunciado", "Agregá un extend a Registrar Devolución" o `/diagrama-de-casos-de-uso`.
- **Necesita:** un enunciado, o la lista de actores y objetivos.
- **Entrega:** una imagen PNG, la lista de actores y objetivos, y los supuestos.
- **No hace:** los pasos de cada caso, que van en la especificación.

**Colabora con:**

| Skill | Cómo |
| --- | --- |
| `especificacion-de-casos-de-uso` | Le da los nombres de actores y casos, los include y los puntos de extensión |
| `diagrama-de-clases` | Le da los casos de uso, de donde salen los métodos de los controladores |
| `consistencia-de-diagramas` | Le deja su resumen para comparar |

**Depende de:**

```
diagrama-de-casos-de-uso
├── scripts/casos_de_uso.py          dibuja y controla
│   ├── assets/fuentes/
│   ├── Python 3.10 o más, con Pillow
│   └── Chrome, Edge o Chromium
├── scripts/ejemplo_base.py          modelo para cada diagrama
├── references/dibujar.md            funciones y disposición
└── assets/ejemplo-base.png          estilo de referencia
```

Reglas completas: [SKILL.md](skills/documentacion/diagrama-de-casos-de-uso/SKILL.md)

![Ejemplo de diagrama de casos de uso](skills/documentacion/diagrama-de-casos-de-uso/assets/ejemplo-base.png)

### especificacion-de-casos-de-uso

**Qué hace:** escribe el detalle de un caso de uso: quién lo inicia, qué hace cada parte paso a paso, qué puede salir distinto y qué queda hecho. Combina la plantilla de Larman con la de Análisis de Sistemas de la UNLaM.

- **Cómo invocarla:** "Especificá el caso de uso Registrar Devolución", "Agregá un flujo alternativo por si no hay stock" o `/especificacion-de-casos-de-uso`.
- **Necesita:** el caso de uso y el enunciado.
- **Entrega:** la especificación completa y, en el chat, las dudas del enunciado.
- **No hace:** diagramas, ni la interfaz tentativa salvo que se pida.

**Colabora con:**

| Skill | Cómo |
| --- | --- |
| `diagrama-de-casos-de-uso` | Toma de ahí los nombres, letra por letra |
| `diagrama-de-clases` | Si un caso tiene varios eventos, sus pasos dan nombre a los métodos que no son el principal |
| `consistencia-de-diagramas` | Le deja su resumen para comparar |

**Depende de:**

```
especificacion-de-casos-de-uso
├── assets/plantilla.md                      secciones, orden y numeración
├── references/ejemplo.md                    especificación aprobada
└── scripts/verificar_especificacion.py      controla el formato
    └── Python 3
```

Reglas completas: [SKILL.md](skills/documentacion/especificacion-de-casos-de-uso/SKILL.md). Ejemplo: [Registrar Devolución](skills/documentacion/especificacion-de-casos-de-uso/references/ejemplo.md)

### diagrama-de-clases

**Qué hace:** dibuja el diagrama de clases de diseño de un sistema, con las responsabilidades asignadas según GRASP. También en inglés o según un lenguaje: Java, C#, TypeScript o Python.

- **Cómo invocarla:** "Hacé el diagrama de clases de este enunciado", "Hacelo en Java" o `/diagrama-de-clases`.
- **Necesita:** un enunciado.
- **Entrega:** una imagen PNG, qué patrón justifica cada decisión y los supuestos.
- **No hace:** el código de las clases, ni diagramas de secuencia o de base de datos.

**Colabora con:**

| Skill | Cómo |
| --- | --- |
| `diagrama-de-casos-de-uso` | Los métodos de los controladores llevan los nombres de esos casos |
| `especificacion-de-casos-de-uso` | Si un caso tiene varios eventos, usa las palabras de sus pasos |
| `consistencia-de-diagramas` | Le deja su resumen para comparar |

**Depende de:**

```
diagrama-de-clases
├── scripts/uml.py                           dibuja y controla
│   ├── assets/fuentes/
│   ├── Python 3.10 o más, con Pillow
│   └── Chrome, Edge o Chromium
├── scripts/ejemplo_base.py                  modelo para cada diagrama
├── references/dibujar.md                    funciones y disposición
├── references/controladores-y-dcu.md        sólo si hay diagrama de casos de uso
├── references/variantes.md                  sólo en inglés o según un lenguaje
└── assets/ejemplo-base.png                  estilo de referencia
```

Reglas completas: [SKILL.md](skills/documentacion/diagrama-de-clases/SKILL.md)

![Ejemplo de diagrama de clases](skills/documentacion/diagrama-de-clases/assets/ejemplo-base.png)

### consistencia-de-diagramas

**Qué hace:** revisa que los tres documentos digan lo mismo, y lleva cada cambio de uno a los relacionados. Hace lo mismo cuando se modifica una de esas skills.

- **Cómo invocarla:** "Verificá la consistencia", "Cambiá el actor Encargado por Administrador" o `/consistencia-de-diagramas`. También se activa sola después de un cambio, aunque no está garantizado.
- **Necesita:** los diagramas y especificaciones que existan. Puede faltar cualquiera.
- **Entrega:** los documentos actualizados, y qué cambió en cada uno.
- **No hace:** los diagramas que faltan.

**Colabora con:** las otras tres. Es la única que las conoce a todas.

**Depende de:**

```
consistencia-de-diagramas
├── scripts/verificar_sistema.py             compara los documentos de un sistema
│   ├── Python 3
│   └── los .resumen.json de las otras tres
├── scripts/verificar_skills.py              compara las skills entre sí
│   ├── scripts/verificar_sistema.py
│   └── las carpetas de las otras tres
├── references/correspondencias.md           qué corresponde a qué
├── references/resumenes.md                  qué trae cada resumen
└── references/estructura-de-skills.md       cómo tiene que ser cada skill
```

Reglas completas: [SKILL.md](skills/documentacion/consistencia-de-diagramas/SKILL.md)

## Commits

Los nombres siguen [esta política](docs/commits.md).
