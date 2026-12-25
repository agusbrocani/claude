# Resúmenes

Es lo único que esta skill sabe de las otras por dentro. Cada script deja un `.resumen.json` al dibujar o verificar, con lo que contiene el diagrama y nada de cómo se dibuja. Así una skill puede cambiar su código, su estilo o sus archivos sin afectar a ésta ni a las demás, siempre que su resumen siga trayendo estos campos.

| `diagrama` | Campos |
| --- | --- |
| `casos-de-uso` | `casos` (nombre, subfuncion, puntos), `actores` (nombre, externo), `comunica` [actor, caso], `incluye` [base, incluido], `extiende` [extensión, base, etiqueta] |
| `especificacion` | `nombre`, `tipo`, `principales`, `secundarios`, `incluidos`, `puntos`, `precondiciones`, `externos`, `texto` |
| `clases` | `clases` {clase: miembros}, `controladores` {clase: métodos}, `casos` y `gestionar` (los del diagrama de casos de uso, si se indicaron), `pasos` {caso: otros métodos que necesita}, que puede faltar. Para la secuencia, `relaciones` [de, a], `hereda` [hija, base], `roles` {clase: rol}, `abstractas`, con las interfaces, y `activas` |
| `secuencia` | `caso`, `actor`, `participantes` (clases), `eventos` (métodos que llama el actor), `mensajes` [emisor, receptor, texto], `incluye`, `extiende`, y `usa`: las clases, cuáles son activas, los miembros, las relaciones y las herencias que toma del diagrama de clases |
| `estados` | `sujeto`, `de` (objeto o caso), `estados`, `compuestos` {compuesto: estados}, `eventos`, `transiciones` [de, a, texto], y `usa`: si se hizo con el diagrama de `clases`, y la `enumeracion` o la clase `base` de donde salen los estados, los miembros y las herencias que toma de él |

Todos llevan además `avisos`: lo que el propio script encontró mal.

- `precondiciones` tiene sólo los nombres de los casos: el estado que deja cada uno está en `texto`.
- `externo` es verdadero sólo si un tercero le presta un servicio al sistema. El Reloj no lo es, porque inicia.
- `usa` guarda cada método con su firma completa. Así alcanza con ver que siga igual en el diagrama de clases, sin repetir acá los controles que ya hizo el script de la secuencia o el de estados.
- Si falta un campo, `verificar_sistema.py` lo dice en vez de dar por buena la comparación.
- Un resumen es de la última vez que se corrió el script: si se editó el diagrama, correrlo de nuevo antes de comparar.
