# Crear una skill

## Cuándo vale la pena

Cuando una tarea se repite y siempre hay que explicarle a Claude lo mismo: un formato, un criterio, unos pasos. Para algo de una sola vez alcanza con pedirlo.

## Dónde va cada cosa

```
plugins/<grupo>/skills/<skill>/
├── SKILL.md       obligatorio: qué hacer
├── references/    detalle que se lee sólo si hace falta
├── scripts/       lo que conviene que haga un programa
└── assets/        plantillas, imágenes, fuentes
docs/<grupo>/<skill>.md   la documentación
```

Claude ve siempre el nombre y la descripción de cada skill. Lee `SKILL.md` cuando el pedido coincide, y lo demás sólo si `SKILL.md` se lo indica. Por eso lo que se usa a veces va aparte.

## Pasos

1. **Elegir el grupo.** Si es un tema nuevo, crear `plugins/<grupo>/.claude-plugin/plugin.json` con `name`, `description` y `author`, y agregarlo en `.claude-plugin/marketplace.json` con el mismo nombre.
2. **Nombrarla** en minúsculas, sin tildes y con guiones. Igual en la carpeta y en `name`. No puede repetirse en otro grupo, porque al copiarlas a `.claude/skills` quedarían en el mismo lugar.
3. **Escribir `SKILL.md`:**

   ```
   ---
   name: mi-skill
   description: Qué hace. Usar cuando pida tal o cual cosa. No usar para tal otra.
   ---

   # Título

   ## Pasos
   ```
4. **Documentarla** a partir de la [plantilla](plantilla.md).
5. **Probarla** con pedidos reales en un chat nuevo, también con casos límite.
6. **Validar:** `python herramientas/validar.py`.
7. **Subirla** con un commit [bien nombrado](commits.md).

## Buenas prácticas

- **La descripción decide si se usa.** Poner las palabras que uno diría al pedirlo. Menos de 1024 caracteres, sin los signos menor y mayor.
- **Una skill, una tarea.** Varias enfocadas se combinan mejor que una grande. No se nombran entre sí, para que cambiar una no afecte a otra.
- **Corta.** Menos de 500 líneas, y sin explicar lo que Claude ya sabe.
- **Con el porqué.** Una regla con motivo se aplica bien en casos que no se previeron.
- **Lo que se puede controlar, que lo controle un script.** Que diga qué está mal, para poder corregir y volver a probar.
- **Con un ejemplo aprobado**, que muestra más que muchas reglas.

Las recomendaciones oficiales están en [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).
