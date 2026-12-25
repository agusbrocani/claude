---
name: consistencia-de-diagramas
description: Supervisa que los diagramas, las especificaciones y las skills relacionadas (las que los hacen y las que deciden el análisis, el diseño o los patrones) sean consistentes entre sí. Usar siempre que se pida crear, agregar, modificar, editar, cambiar, renombrar, eliminar, borrar o quitar algo, con esas palabras o cualquier sinónimo, en cualquiera de esos documentos si existe otro del mismo sistema, o en cualquiera de esas skills, para llevar el cambio a los relacionados, aunque no se pida revisar. También cuando se pida revisar o verificar consistencia. No dibuja, eso lo hace la skill de cada diagrama.
---

# Consistencia de diagramas

Un cambio en cualquier diagrama o especificación, o en la skill que los hace, puede afectar a los demás. Cada skill responde sólo por su diagrama y no sabe que las otras existen; ésta es la única que conoce al conjunto y la **única fuente del mapeo**.

**Alcance**, según cómo empieza el nombre:

- **Las que hacen un documento:** `diagrama-` y `especificacion-`. Se comparan sus documentos y sus reglas.
- **Las que deciden:** `analisis-` y `patrones-`. No hacen un documento, así que se comparan sólo sus reglas.

DCU es el diagrama de casos de uso. El de secuencia sólo corresponde si hay diagrama de clases, y va uno por cada caso que inicia un actor. El de estados va sólo para lo que depende de su estado, así que es normal que la mayoría de las clases no lo tenga. No necesita diagrama de clases.

## Recursos

| Archivo | Cuándo usarlo |
| --- | --- |
| `references/correspondencias.md` | Leerlo siempre: qué corresponde a qué y qué revisar ante cada cambio |
| `references/estructura-de-skills.md` | Leerlo al crear o modificar una skill |
| `references/resumenes.md` | Leerlo si cambia un script, o si un resumen falta o está incompleto |
| `scripts/verificar_sistema.py` | Correrlo al cambiar un diagrama o una especificación |
| `scripts/verificar_skills.py` | Correrlo al modificar skills |

## Pasos

Primero ver qué cambió. Si se creó o modificó un diagrama o una especificación de un sistema, seguir "Si cambia un diagrama". Si es el único que existe de ese sistema, no hay nada que comparar. Si es una regla, un nombre o un archivo de una skill, seguir "Si cambia una skill".

### Si cambia un diagrama

**Puede faltar cualquiera.** Revisar sólo los que existen, sin crear ni pedir los que faltan.

1. **Buscar el cambio** en `references/correspondencias.md` y ver qué revisar en los demás.
2. **Detectar.** Volver a correr el script del que cambió, para que su resumen esté al día, y comparar: `python3 scripts/verificar_sistema.py carpeta`. Si se renombró o quitó algo, agregar `--viejo "Nombre"` y pasar también los documentos.
3. **Corregir** lo que se desprende directamente, cada uno con las reglas de su propio diagrama. Si hay que tocar clases, eso va primero: la secuencia y los estados se controlan contra ese diagrama.
4. **Comparar con el código, si existe.** Clases, métodos, parámetros y estados se llaman igual que ahí. Los scripts no lo ven: leerlo. Si hay una diferencia, preguntar cuál de los dos manda.
5. **Preguntar** lo que depende de una decisión, por ejemplo si un caso nuevo es realmente precondición de otro.
6. **Volver a comparar** hasta que dé `OK`, y leer lo que la tabla marca como no detectable.
7. **Contar** en el chat qué se cambió en cada uno. Si alguno existe pero no está disponible, decir qué hay que revisar ahí.

### Si cambia una skill

1. **Leer la versión guardada** de todas las skills del alcance, no sólo la que cambia. Son la base: no trabajar de memoria.
2. **Precisar el cambio** y a qué elemento de `references/correspondencias.md` afecta.
3. **Decidir skill por skill.** Lo normal es que un cambio quede en una sola:
   - *Se desprende del cambio* (un nombre, una regla que tiene que decir lo mismo): corregirlo.
   - *Depende de una decisión del usuario*: preguntar, con una recomendación.
   - *No la afecta* (estilo, código o reglas propias de un diagrama): no tocarla.
4. **Mostrar una tabla corta**: skill, qué cambia y por qué. Incluir las que no cambian, para que se vea que se revisaron.
5. **Aplicar todo en copias** en la carpeta de trabajo, con `references/estructura-de-skills.md` como guía. Si cambió el mapeo, también en esta skill.
6. **Verificar** con el script de abajo y correr el `ejemplo_base.py` de cada skill que lo tenga: tienen que dar `OK`. Reemplazar la imagen y el resumen de referencia por los que genera.
7. **Entregar todas juntas.** Si las skills están en un repositorio o en una carpeta `.claude/skills`, aplicar los cambios ahí. Si son las guardadas en la cuenta de Claude, como propuesta de cambio cuando sólo cambia `SKILL.md`, o como paquete `.skill` completo cuando cambia otro archivo.
8. **Decir qué falta.** Las de la cuenta no cambian hasta que el usuario guarde cada una, y guardar sólo algunas deja el conjunto inconsistente. En un repositorio falta el commit. Si se renombró una, avisar que hay que borrar la vieja: la nueva se agrega aparte.

Nunca decir que quedó consistente sin haber corrido la verificación sobre las versiones finales.

## Reglas que tienen que decir lo mismo

Cada skill tiene su propia versión, para no depender de otra. Si una cambia, revisar las que se indican:

- **Qué es el actor principal, el secundario o de apoyo, y un sistema externo:** análisis, DCU y especificación.
- **Cuándo un caso es Include, Extend o de objetivo de usuario:** análisis, y cómo se muestra en DCU y especificación.
- **Cómo se nombra un caso de uso:** análisis, DCU, los métodos de los controladores en clases, y el título en secuencia.
- **Que un include o extend no tiene método en el controlador**, y por eso tampoco secuencia propia: clases y secuencia.
- **Que no se muestran getters ni setters:** clases y secuencia.
- **Que el evento es un método, con los mismos parámetros, si hay diagrama de clases:** secuencia y estados.
- **Cómo queda State** (la base rechaza, cada subclase redefine lo que acepta y devuelve el estado que sigue): patrones GoF, estados y secuencia.
- **Qué es composición, agregación y asociación, y cuál va ante la duda:** patrones y clases.
- **Qué pide cada patrón GoF y qué GRASP lo justifica:** entre las de patrones.
- **«include» y «extend» sin castellanizar, y qué se traduce en la variante en inglés:** las que hacen un documento.
- **Dudas y supuestos en el chat, no en el documento:** las que hacen un documento.
- **El ejemplo de referencia**, el Instituto de Jardinería: las que hacen un documento.

## Si se agrega una skill de otro diagrama

Por ejemplo, de actividades:

1. Nombrarla `diagrama-de-` y el tipo, para que entre en el alcance.
2. Agregar en `references/correspondencias.md` su columna y sus filas, o una tabla propia si se corresponde sólo con algunos.
3. Definir su resumen en `references/resumenes.md` y sumar la comparación a `scripts/verificar_sistema.py`.
4. Usar el mismo ejemplo de referencia. La skill nueva no nombra a ninguna otra.
5. Seguir los pasos de "Si cambia una skill".

## Verificar

```
python3 scripts/verificar_sistema.py carpeta                      # diagramas de un sistema
python3 scripts/verificar_sistema.py carpeta casos.md --viejo "Socio"   # y que no quede el nombre viejo
python3 scripts/verificar_skills.py                               # las skills guardadas
python3 scripts/verificar_skills.py guardadas copias              # las guardadas con los cambios encima
```

`verificar_skills.py` controla la estructura común, que los archivos citados existan, que ninguna skill dependa de otra, que no haya tablas repetidas y que los ejemplos coincidan.

Los scripts no entienden el contenido: que dos reglas no se contradigan hay que leerlo.
