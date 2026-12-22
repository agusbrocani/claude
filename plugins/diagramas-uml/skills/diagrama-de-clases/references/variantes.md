# Variantes: inglés y según un lenguaje

**Base (si no aclara nada).** Todo en español, también las restricciones y estereotipos: `{ordenada}`, `{constante}`, `«interfaz»`. Tipos genéricos: Texto, Entero, Booleano, Fecha, Dinero.

**En inglés.** `Diagrama(..., idioma='en')`. Traducir clases, miembros, relaciones y restricciones (`{ordered}`, `{frozen}`). Misma estructura.

**Según un lenguaje.** `Diagrama(..., lenguaje='java')`. Si no dice cuál, preguntar.
- Se respeta la notación UML, `nombre: Tipo`, pero con los tipos reales del lenguaje.
- Todos los parámetros con tipo y todos los métodos con retorno, incluido `void`.
- Sin ñ ni tildes en ningún nombre: `Danio`, `anio`.

| Concepto | Java | C# | TypeScript | Python |
| --- | --- | --- | --- | --- |
| Texto | `String` | `string` | `string` | `str` |
| Entero | `int` | `int` | `number` | `int` |
| Booleano | `boolean` | `bool` | `boolean` | `bool` |
| Dinero | `BigDecimal` | `decimal` | `number` | `Decimal` |
| Fecha | `LocalDate` | `DateOnly` | `Date` | `date` |
| Opcional `[0..1]` | `Optional<T>` en retornos | `T?` | `T \| undefined` | `T \| None` |
| Varios `[0..*]` | `List<T>` | `List<T>` | `T[]` | `list[T]` |

Seguir la convención de nombres del lenguaje: en C# los métodos empiezan con mayúscula y en Python van con guion bajo.

Las variantes se combinan, por ejemplo Java con nombres en inglés.
