# Biblioteca para Claude

Para usar en cualquier proyecto. Tiene la misma estructura que la carpeta `.claude`.

## Skills

1. **Copiar** la carpeta de la skill a `.claude/skills/` del proyecto.
2. **Invocarla** pidiendo la tarea con palabras propias, o con `/` y su nombre: `/diagrama-de-clases`.

**Requisitos:** las que dibujan necesitan Python 3.10 o más, Pillow (`pip install pillow`) y Chrome, Edge o Chromium. Las demás que tienen scripts, sólo Python. El resto, nada.

### Árbol de skills

- [Análisis y diseño](#análisis-y-diseño)
  - [analisis-de-casos-de-uso](#analisis-de-casos-de-uso)
  - [patrones-grasp](#patrones-grasp)
  - [patrones-gof](#patrones-gof)
- [Documentación](#documentación)
  - [diagrama-de-casos-de-uso](#diagrama-de-casos-de-uso)
  - [especificacion-de-casos-de-uso](#especificacion-de-casos-de-uso)
  - [diagrama-de-clases](#diagrama-de-clases)
  - [diagrama-de-secuencia](#diagrama-de-secuencia)
  - [diagrama-de-estados](#diagrama-de-estados)
  - [consistencia-de-diagramas](#consistencia-de-diagramas)
- [Autoría](#autoría)
  - [control-de-autoria](#control-de-autoria)
- [Creación de skills](#creación-de-skills)
  - [creacion-de-skills](#creacion-de-skills)

### Análisis y diseño

Deciden qué tiene sentido, y por qué. No dibujan.

#### analisis-de-casos-de-uso

Identifica los actores, los casos de uso, y cuándo va «include» o «extend».

- **Ejemplo de pedido:** "¿Quién usa este sistema y para qué?" o "¿Esto es un caso de uso o un paso?"
- **Colabora con:** `diagrama-de-casos-de-uso` y `especificacion-de-casos-de-uso`, les da los actores y los casos
- **Detalle:** [SKILL.md](.claude/skills/analisis-de-casos-de-uso/SKILL.md)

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

### Documentación

Para documentar el análisis y el diseño de un sistema. Muestran lo que ya se decidió.

```
consistencia-de-diagramas
├── diagrama-de-casos-de-uso
├── especificacion-de-casos-de-uso
├── diagrama-de-clases
├── diagrama-de-secuencia
└── diagrama-de-estados
```

La de arriba depende de las de abajo, que funcionan solas. `diagrama-de-secuencia` necesita un diagrama de clases ya hecho.

#### diagrama-de-casos-de-uso

Dibuja actores, casos de uso, «include» y «extend». No decide cuáles hay.

- **Ejemplo de pedido:** "Hacé el diagrama de casos de uso de este enunciado"
- **Colabora con:** `analisis-de-casos-de-uso`, dibuja lo que decidió. A `especificacion-de-casos-de-uso` y `diagrama-de-clases` les da los nombres
- **Detalle:** [SKILL.md](.claude/skills/diagrama-de-casos-de-uso/SKILL.md)

#### especificacion-de-casos-de-uso

Escribe el detalle de un caso de uso: precondiciones con el estado que necesita, flujo normal, postcondiciones y alternativos.

- **Ejemplo de pedido:** "Especificá Registrar Devolución"
- **Colabora con:** `analisis-de-casos-de-uso` y `diagrama-de-casos-de-uso`, toma sus nombres
- **Detalle:** [SKILL.md](.claude/skills/especificacion-de-casos-de-uso/SKILL.md)

#### diagrama-de-clases

Dibuja el diagrama de clases de diseño, con sus relaciones, cardinalidades y referencias. No decide el diseño.

- **Ejemplo de pedido:** "Hacé el diagrama de clases en Java"
- **Colabora con:** `patrones-grasp` y `patrones-gof`, dibuja lo que deciden, y `diagrama-de-casos-de-uso`, nombra igual los métodos de los controladores
- **Detalle:** [SKILL.md](.claude/skills/diagrama-de-clases/SKILL.md)

#### diagrama-de-secuencia

Dibuja cómo los objetos resuelven un caso de uso, con la notación de Larman, y cada mensaje y su retorno numerados. Va uno por caso de uso, y sólo si el sistema tiene diagrama de clases. Controla que cada mensaje exista en ese diagrama.

- **Ejemplo de pedido:** "Hacé el diagrama de secuencia de Registrar Devolución"
- **Colabora con:** `diagrama-de-clases`, toma las clases, los métodos y las relaciones, `diagrama-de-casos-de-uso`, lleva el nombre exacto del caso, y `especificacion-de-casos-de-uso`, sigue sus pasos
- **Detalle:** [SKILL.md](.claude/skills/diagrama-de-secuencia/SKILL.md)

#### diagrama-de-estados

Dibuja por qué estados pasa un objeto y qué evento lo lleva de uno a otro, con la notación de Larman. Dice si vale la pena hacerlo. Si hay diagrama de clases, los eventos son sus métodos y los estados, los de su enumeración o las subclases del patrón State, y controla que coincidan. Si no hay, usa los nombres del código o los del sistema.

- **Ejemplo de pedido:** "Hacé el diagrama de estados de la orden de compra" o "¿Por qué estados pasa un trabajo?"
- **Colabora con:** `diagrama-de-clases`, toma los estados y los métodos, `diagrama-de-secuencia`, cada cambio de estado es el mismo en los dos, y `especificacion-de-casos-de-uso`, sigue sus postcondiciones
- **Detalle:** [SKILL.md](.claude/skills/diagrama-de-estados/SKILL.md)

#### consistencia-de-diagramas

Revisa que toda la documentación de un sistema diga lo mismo. Si cambia un documento o una de las skills de análisis, diseño o documentación, actualiza los relacionados.

- **Ejemplo de pedido:** "Verificá la consistencia" o "Modificá, agregá o eliminá..." en cualquiera de esos documentos o skills
- **Colabora con:** todas las de documentación, compara lo que hacen. De las de análisis y diseño, compara las reglas
- **Detalle:** [SKILL.md](.claude/skills/consistencia-de-diagramas/SKILL.md)

### Autoría

#### control-de-autoria

Deja commits y artefactos a nombre del usuario, sin Claude como autor ni coautor y sin marcas de agua de IA. Se ejecuta antes de un commit, de un push y de generar cualquier artefacto.

- **Ejemplo de pedido:** "Commiteá los cambios" o "Sacá a Claude de los coautores"
- **Colabora con:** ninguna, funciona sola
- **Detalle:** [SKILL.md](.claude/skills/control-de-autoria/SKILL.md)

### Creación de skills

#### creacion-de-skills

Crea una skill con las buenas prácticas de Anthropic, la valida y la prueba.

- **Ejemplo de pedido:** "Creá una skill para..." o "Convertí esto en una skill"
- **Colabora con:** ninguna, funciona sola
- **Detalle:** [SKILL.md](.claude/skills/creacion-de-skills/SKILL.md)

## Hooks

Una skill la activa Claude cuando le parece que corresponde. Un hook se ejecuta siempre.

### frenar_marcas_de_ia

Frena un commit o un push de Claude Code si queda una IA como autora, coautora o en el pie del mensaje. Le dice a Claude qué corregir, y no modifica nada.

- **Antes de un commit:** mira el mensaje y con qué identidad va a firmar git.
- **Antes de un push:** mira los commits que todavía no se subieron.
- **No controla** lo que se hace fuera de Claude Code, los pull requests ni los documentos.
- **Colabora con:** `control-de-autoria`, que explica cómo dejar la entrega sin marcas
- **Detalle:** [frenar_marcas_de_ia.py](.claude/hooks/frenar_marcas_de_ia.py)

En este repositorio ya está activo. **Para usarlo en todos los proyectos:**

1. **Copiar** `frenar_marcas_de_ia.py` a `~/.claude/hooks/`. En Windows, `~` es `C:\Users\usuario`.
2. **Sumar** a `~/.claude/settings.json` lo que tiene [settings.json](.claude/settings.json), sin borrar lo que ya haya, y cambiar la ruta por la completa: `C:/Users/usuario/.claude/hooks/frenar_marcas_de_ia.py`.

Necesita Python 3 y git. Si el comando `python` no existe, como en algunas Mac y Linux, poner `python3`.

`attribution`, en el mismo archivo, evita que Claude Code agregue sus marcas. El hook controla que no quede ninguna.

## Pruebas

```
python3 -m unittest discover pruebas
```

Controlan los scripts, los hooks, los ejemplos y que este README nombre todas las skills. `pruebas/activacion.json` tiene pedidos de ejemplo y la skill que corresponde a cada uno, para medir si se activa la correcta.

## Commits

Ver la [política de nombres](docs/commits.md).
