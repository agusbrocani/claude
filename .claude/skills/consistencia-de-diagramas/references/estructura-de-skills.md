# Estructura común de las skills de diagramas

Se aplica al crear o modificar cualquiera, para que sigan siendo parecidas y fáciles de mantener.

- **Cada skill responde sólo por su diagrama.** No nombra a otra skill, no lee sus archivos ni explica las reglas de otro diagrama. Puede usar como dato lo que dice otro documento del sistema, por ejemplo los nombres de los casos de uso, o leer su resumen. La única que conoce al conjunto es `consistencia-de-diagramas`. Así un cambio en una no tiene efectos en las demás, y cada una funciona sola.
- **Hacia afuera, sólo el resumen** (`references/resumenes.md`). Cambiar el código o el estilo no afecta a nadie mientras traiga los mismos campos.
- **Decidir y mostrar van separados.** Las que deciden (`analisis-`, `patrones-`) dicen qué tiene sentido y por qué. Las que hacen un documento parten de eso, y si no está, lo definen antes con lo mínimo.
- **Nombre:** `diagrama-de-`, `especificacion-de-`, `analisis-de-` o `patrones-` más el tema, en minúsculas y sin tildes. Igual en la carpeta y en `name`.
- **Descripción:** qué hace, cuándo usarla, con palabras que el usuario diría, y para qué no. Menos de 1024 caracteres, sin los signos menor y mayor, y sin dos puntos seguidos de espacio.
- **`SKILL.md` corto**, menos de 500 líneas: sólo lo que hace falta siempre. Lo que se usa a veces (variantes, funciones de un script, casos particulares) va en `references/`, nombrado desde `SKILL.md`, y la tabla Recursos dice cuándo leerlo.
- **Secciones fijas:** Pasos, las reglas propias y Entregar. Recursos, si tiene más archivos.
- **Explicar el porqué** de cada regla que no sea obvia. Una regla con motivo se aplica bien en casos que no estaban previstos.
- **Lo que se puede controlar, lo controla un script** que imprime `OK` o un `AVISO` por problema.
- **Un ejemplo aprobado** del Instituto de Jardinería, con su resumen, que pase su propio control. Sólo las que hacen un documento.
