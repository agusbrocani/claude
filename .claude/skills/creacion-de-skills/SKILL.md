---
name: creacion-de-skills
description: Crea skills de Claude con las buenas prácticas oficiales de Anthropic, las valida con un script y las prueba. Usar siempre que se pida crear, armar, hacer, escribir, diseñar o generar una skill o un SKILL.md, o convertir en skill un proceso, un formato o lo hecho en la conversación, aunque no se nombren las buenas prácticas. No usar para crear hooks, subagents, plugins ni servidores MCP.
---

# Creación de skills

Una skill le enseña a Claude algo que no sabe hacer bien solo: un formato, un criterio, un proceso. Todo lo que se escribe ocupa contexto, así que cada línea tiene que justificar su lugar.

## Recursos

| Archivo | Cuándo usarlo |
| --- | --- |
| `assets/plantilla.md` | Copiarla como `SKILL.md` y completarla |
| `references/pruebas.md` | Leerlo al definir las pruebas, y si la skill no se activa o no se sigue |
| `references/scripts-y-mcp.md` | Leerlo sólo si la skill lleva scripts o usa un servidor MCP |
| `scripts/validar_skill.py` | Ejecutarlo sobre la carpeta de la skill. No hace falta leerlo |

## Pasos

1. **Entender el pedido.** Reunir dos o tres casos de uso concretos: qué se pide, qué pasos lleva y qué se entrega. Tomar de la conversación lo que ya esté, también las correcciones, y preguntar sólo lo que cambie el resultado.
2. **Decidir si es una skill, varias o ninguna.** Ver "Una o varias". Para algo de una sola vez alcanza con pedirlo. Lo que vale en toda sesión va en `CLAUDE.md`, y lo que tiene que ocurrir siempre, sin excepción, en un hook. Si ya hay una skill que lo hace, proponer mejorarla en lugar de duplicarla.
3. **Definir tres pruebas** antes de escribir, según `references/pruebas.md`. Muestran qué falta de verdad y evitan documentar problemas imaginarios.
4. **Escribir** a partir de `assets/plantilla.md`, con las reglas de abajo. Empezar por lo mínimo que resuelve las pruebas.
5. **Validar** hasta que imprima `OK`: `python3 scripts/validar_skill.py carpeta-de-la-skill`.
6. **Releer** con la lista de Revisión, que cubre lo que el script no ve.
7. **Probar** y corregir. Si algo falla, volver al paso 4.
8. **Entregar** (ver Entregar).

## Una o varias

Cada skill, una sola responsabilidad. Así se puede cambiar o usar una sin afectar a las demás.

- **Dividir** si las partes se piden por separado, entregan resultados distintos o cambian por motivos distintos.
- **No dividir** si siempre se usan juntas o son pasos de una misma tarea. Skills de más compiten por activarse.
- **Sin depender entre sí:** cada una funciona sola y no nombra a las otras. Si hay que mantenerlas de acuerdo, una skill aparte las coordina y es la única que las conoce.

Si conviene dividir, **plantearle al usuario un árbol de skills** antes de escribir, y esperar su visto bueno. Muestra la jerarquía, qué hace cada una y cómo colaboran. Por ejemplo, para "una skill para documentar sistemas":

```
consistencia-de-documentos     controla que todos digan lo mismo
├── casos-de-uso               dibuja el diagrama
├── especificacion             escribe el detalle de cada caso
└── clases                     dibuja el diagrama de diseño

Cómo colaboran
casos-de-uso → especificacion              le da los nombres de actores y casos
casos-de-uso → clases                      le da los nombres de los métodos
todas        → consistencia-de-documentos  le dan su documento para comparar
```

- **Jerarquía:** debajo de cada skill van las que necesita para funcionar. Si ninguna necesita a otra, van todas al mismo nivel.
- **Colaboración:** qué aprovecha una de lo que hizo otra, si existe. Si no, trabaja igual.

Con el árbol aprobado, seguir los pasos con cada una, empezando por las de abajo.

En cambio, "una skill para escribir y validar un informe" es una sola: validar es un paso de escribirlo.

## Nombre

- En minúsculas, sin tildes, con guiones y hasta 64 caracteres. Igual en la carpeta y en `name`.
- Que diga la actividad: `procesar-pdf`, `analisis-de-ventas`. No uno vago, como `ayudante`, `utiles` o `datos`.
- Con el mismo patrón que las demás skills de la colección.
- Sin `claude` ni `anthropic`, que son palabras reservadas.

## Descripción

Es lo único que Claude ve antes de decidir si usa la skill. Por eso todo el "cuándo usarla" va ahí, no en el cuerpo.

- **Qué hace, cuándo usarla y para qué no**, en ese orden.
- En **tercera persona**: "Genera reportes", no "Puedo ayudarte a generar" ni "Podés usarla para".
- Con las **palabras que diría quien la pide**, sinónimos y tipos de archivo incluidos.
- Un poco insistente ("Usar siempre que..."), porque Claude tiende a usar las skills de menos.
- Hasta 1024 caracteres, sin los signos menor y mayor.

**Mal:** `Ayuda con documentos.`

**Bien:** `Extrae texto y tablas de archivos PDF y completa formularios. Usar siempre que se mencione un PDF, un formulario o extraer datos de un documento. No usar para crear PDF desde cero.`

## Contenido

- **Sólo lo que Claude no sabe.** No explicar qué es un PDF ni cómo funciona una biblioteca conocida.
- **Tanta libertad como tolere la tarea.** Si hay varios caminos válidos, dar criterios. Si hay uno preferido, un modelo adaptable. Si un error cuesta caro, el comando exacto.
- **En imperativo y con el porqué.** Una regla con motivo se aplica bien en casos no previstos; un SIEMPRE en mayúsculas, no.
- **Una opción por defecto**, y una alternativa sólo para el caso que la necesita. Una lista de opciones obliga a elegir.
- **Pasos numerados** si importa el orden, y caminos separados si hay una decisión: "¿Es nuevo? Seguir A. ¿Ya existe? Seguir B".
- **Un ciclo de control** donde la calidad importe: validar, corregir y volver a validar antes de seguir.
- **Ejemplos concretos** de entrada y salida cuando importan el estilo o el detalle. Muestran más que una descripción.
- **Una plantilla** si la salida tiene un formato. Decir si es exacta o si se puede adaptar.
- **Un solo término por concepto**, sin alternar sinónimos.
- **Nada que venza**, como fechas, "la versión nueva" o cantidades ("las tres skills"). Decir "todas", o el criterio que las define.
- **Lo crítico, arriba.** Lo que falla seguido, con su solución.
- **Sin sorpresas:** que no haga nada que su descripción no anticipe, ni lleve credenciales o datos personales.

## Estructura

```
nombre-de-la-skill/
├── SKILL.md       obligatorio, con ese nombre exacto
├── references/    detalle que se lee sólo si hace falta
├── scripts/       lo que conviene que haga un programa
└── assets/        plantillas, imágenes y otros archivos para el resultado
```

- Crear sólo las carpetas que se usen. Muchas skills son un único `SKILL.md`.
- `SKILL.md`, lo más corto posible: 500 líneas es el máximo, no la meta. Lo que se usa a veces va en `references/`, separado por tema para leer sólo el que corresponde.
- `SKILL.md` nombra cada archivo y dice **cuándo** usarlo, y si es para leer o para ejecutar. Lo que no se nombra, Claude no lo encuentra.
- Un solo nivel: un archivo de `references/` no manda a otro, porque Claude puede leerlo a medias.
- Si un archivo de `references/` pasa de 100 líneas, empieza con un índice.
- Nombres descriptivos y rutas con `/`, también en Windows.
- Sin `README.md` adentro: la carpeta es para Claude. La documentación para personas va en el repositorio.

## Revisión

- [ ] Tiene una sola responsabilidad
- [ ] La descripción dice qué hace y cuándo, con palabras de quien la pide
- [ ] No sobra ninguna línea que Claude ya sabría
- [ ] Los pasos son claros y los ejemplos, concretos
- [ ] No se contradice, y usa los mismos términos en todos los archivos
- [ ] Sirve para casos nuevos, no sólo para los de las pruebas

## Entregar

- **En un proyecto o repositorio:** en `.claude/skills/`. Si el repositorio tiene un listado de sus skills, agregarla.
- **En una conversación de la app:** la carpeta completa, como paquete `.skill`, o por el medio que ofrezca la sesión para guardar skills.
- **En el chat:** qué hace, cómo invocarla y qué pruebas se hicieron. Decir también cuáles no se pudieron hacer.
