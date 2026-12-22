# Controladores y diagrama de casos de uso (DCU)

**Si hay DCU, los métodos de los controladores llevan los nombres de los casos de uso**, para que se pueda seguir un caso de un diagrama al otro. Verificarlo siempre, al crear el diagrama y en cada corrección.

| En el DCU | En el controlador |
| --- | --- |
| Registrar Devolución | `registrarDevolucion(...)`: el mismo verbo y las mismas palabras, no un sinónimo |
| Gestionar Socios | Un método por operación, con los términos del dominio: `registrarAlumno`, `cambiarEstadoSocio` |
| Caso que inicia el Reloj, como Controlar Vencimientos | `controlarVencimientos(...)` |
| Caso de subfunción (include o extend) | Sin método en el controlador: lo resuelven los objetos en los que delega. Los datos que ingresa un actor en ese caso son parámetros del método del caso base. Si además lo inicia un actor por su cuenta, sí lleva |

- Todos los eventos de un mismo caso de uso van al mismo controlador. Un controlador puede abarcar varios casos relacionados.
- Si un caso tiene varios eventos, el principal lleva el nombre del caso y los otros, las palabras de los pasos de su especificación. Se indican en `pasos`.
- **Una consulta es uno de esos otros.** Si el sistema muestra datos antes de que el actor confirme y en el diagrama no se ve de dónde salen, ponerla: `consultarPresupuesto(codigo)` para Responder Presupuesto. En el Gestionar X, igual.
- Un método que no es de ningún caso ni de ninguno de sus pasos es una inconsistencia: sobra el método o falta el caso en el DCU. Decirlo y preguntar cuál de los dos.
- Respetar la convención del lenguaje y, si es según un lenguaje, sin ñ ni tildes. En inglés, usar los nombres del DCU en inglés.

`verificar_casos` controla todo esto y avisa al guardar.
